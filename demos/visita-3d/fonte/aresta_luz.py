"""Arestas de parede quase todas tapadas por um armário ou aro: a limpeza de ruído tomava a faixa visível (1 a 2 cm) por fundo escuro e ficava uma risca preta.
Repõe nelas a luz calculada, alisada só ao comprido. Uso: [NOITE=1] aresta_luz.py <trabalho> <mapas> <face da casca> [...]   (depois de codificar.py casca; a seguir repete-se codificar.py casca)"""
import sys, os, numpy as np, bpy; from PIL import Image; from scipy import ndimage as ndi
W, O, F = sys.argv[1], sys.argv[2], [int(f) for f in sys.argv[3:]]; N = '_n' if os.environ.get('NOITE') else ''; R = 3072
bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend'); me = bpy.data.objects['G_casca'].data; uv = me.uv_layers['LM'].data; a = np.nan_to_num(np.load(f'{W}/r/lm_casca{N}.npy')); c = a[..., :3]; ok = a[..., 3] > .5
e = np.asarray(Image.open(f'{O}/luz_casca{N}.webp')).astype('f') / 255; e = 2.5 * np.where(e <= .04045, e / 12.92, ((e + .055) / 1.055)**2.4)**2; out = np.zeros((R, R, 4), 'f'); lim = .02 if N else .08
for f in F:
    q = me.polygons[f]; u = np.array([uv[k].uv[:] for k in q.loop_indices]) * R; u[:, 1] = R - u[:, 1]; (x0, y0), (x1, y1) = np.floor(u.min(0)).astype(int) - 3, np.ceil(u.max(0)).astype(int) + 4; r = np.s_[max(y0, 0):y1, max(x0, 0):x1]
    v, l = c[r], c[r].mean(-1); b = ok[r] & (l > lim); med = np.maximum(ndi.median_filter(l, (7, 1)), ndi.median_filter(l, (1, 7))); m = b & (med > lim) & (med > 2.5 * e[r].mean(-1)); m = ndi.binary_opening(m, np.ones((5, 1))) | ndi.binary_opening(m, np.ones((1, 5)))
    if m.sum() < 30: print(f, 'nada a repor', m.sum()); continue
    v = np.where((l > 3 * np.maximum(med, lim))[..., None], 0, v); p = b & (v.sum(-1) > 0); s = (14, 3) if m.any(1).sum() > m.any(0).sum() else (3, 14); g = ndi.gaussian_filter(v * p[..., None], (*s, 0)) / np.maximum(ndi.gaussian_filter(p.astype('f'), s), 1e-4)[..., None]
    z = ndi.binary_dilation(m, iterations=3) & (ndi.gaussian_filter(p.astype('f'), s) > 1e-3); out[r][z] = np.c_[g[z], np.ones(z.sum())]; print(f, me.materials[q.material_index].name, 'texels', z.sum(), 'luz', g[z].mean().round(3), 'antes', e[r][z].mean().round(3))
np.save(f'{W}/r/liso_casca{N}.npy', out); sys.stdout.flush(); os._exit(0)
