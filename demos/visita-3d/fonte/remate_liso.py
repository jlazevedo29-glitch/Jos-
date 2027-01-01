#!/usr/bin/env python3
"""Face de baixo dos remates das portas: fica muito escura e a limpeza de ruído deixa-lhe ondas.
Mede a ondulação de cada uma e alisa só as sujas, ao comprido, mantendo o degradé largo.
Uso: remate_liso.py <modelo.blend> <mapa.webp> [...]   VER=1 só mede; MIN=limite (2.5). Depois de codificar.py, antes de montar_mapas.py."""
import bpy, sys, os, numpy as np; from PIL import Image; from scipy import ndimage as ndi
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); me = bpy.data.objects['G_fixo'].data; uv = me.uv_layers['LM'].data
P = [p for p in me.polygons if p.normal.z < -.9 and p.area > .05 and 2 < p.center.z < 2.3 and 'lacado' in me.materials[p.material_index].name]
for q in sys.argv[2:]:
    I = np.asarray(Image.open(q).convert('RGB')).astype('f').copy(); H = I.shape[0]; n = 0
    for p in P:
        U = np.array([uv[i].uv[:] for i in p.loop_indices]) * H; U[:, 1] = H - U[:, 1]
        x0, y0 = np.floor(U.min(0)).astype(int) - 1; x1, y1 = np.ceil(U.max(0)).astype(int) + 1; R = I[y0:y1, x0:x1]
        ax = 1 if x1 - x0 >= y1 - y0 else 0; D = R[2:-2, 2:-2]
        if min(D.shape[:2]) < 2: continue
        c = D.mean(1 - ax); L = ndi.gaussian_filter1d(c, 30, axis=0, mode='nearest'); T = D.mean(ax) - c.mean(0); F = L[None] + T[:, None] if ax else L[:, None] + T[None]; mau = float((D - F).mean(-1).std())   # T: sombra a atravessar, verdadeira
        suja = mau > float(os.environ.get('MIN', 2.5)); print(os.path.basename(q), p.index, me.materials[p.material_index].name, [round(v, 2) for v in p.center], 'media', round(float(D.mean())), 'onda', round(mau, 1), 'ALISA' if suja else '')
        if not suja or os.environ.get('VER'): continue
        I[y0:y1, x0:x1] = np.pad(F, ((2, 2), (2, 2), (0, 0)), mode='edge'); n += 1
    print(q, n, 'faces')
    if n: Image.fromarray(I.clip(0, 255).astype('uint8')).save(q, lossless=True, quality=60, method=4)
sys.stdout.flush(); os._exit(0)
