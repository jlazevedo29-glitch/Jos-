#!/usr/bin/env python3
"""Fração D, luz de dia: baixa o poço da claraboia para se ler o volume (estava acima do máximo do mapa) e tira às zonas exteriores o azul da sombra e o verde devolvido pela relva.
Uso: tratar_luz_d.py <trabalho>   (depois de cozer.py luz casca/fora e antes de codificar.py; guarda os originais em *_cru.npy)"""
import sys, os, numpy as np, bpy
W = sys.argv[1]; crus = {}
for g in ('casca', 'fora'):
    f, o = f'{W}/r/lm_{g}.npy', f'{W}/r/lm_{g}_cru.npy'
    if not os.path.exists(o): os.rename(f, o)
    crus[g] = np.load(o)
bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend'); me = bpy.data.objects['G_casca'].data; lm = me.uv_layers['LM'].data; a = crus['casca']; N = len(a); n = 0
for f in me.polygons:
    c = f.center
    if 2.45 < c.z < 3.3 and 5.10 < c.x < 5.95 and -4.95 < c.y < -4.05:
        u = np.array([lm[i].uv[:] for i in f.loop_indices]) * N; (x0, y0), (x1, y1) = np.floor(u.min(0)).astype(int) - 2, np.ceil(u.max(0)).astype(int) + 2; b = a[N - y1:N - y0, x0:x1, :3]; b *= .30; n += 1
print('faces do poço', n); np.save(f'{W}/r/lm_casca.npy', a)
a = crus['fora']; r, b = a[..., 0], a[..., 2]; k = np.clip((b / np.maximum(r, 1e-5) - .85) / .5, 0, 1)[..., None]      # só onde o azul domina (sombra virada ao céu)
a[..., :3] *= 1 + k * (np.array([1.22, 1.0, .70], 'f') - 1); c = a[..., :3]; y = c.mean(-1, keepdims=True); a[..., :3] = y + (c - y) * .5; np.save(f'{W}/r/lm_fora.npy', a); print('exterior corrigido', round(float((k > .1).mean()), 2)); sys.stdout.flush(); os._exit(0)
