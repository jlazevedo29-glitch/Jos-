#!/usr/bin/env python3
"""Terraços da AF e da AG, noite: a luz das lajetas é tão fraca que o codificar.py a toma por zona tapada e fica às manchas. Junta as lajetas num mapa em planta (2 cm), alisa e devolve a luz.
Acrescenta a r/liso_fora_n.npy. Uso: NOITE=1 lajetas_luz.py <trabalho>   (depois de ombreira_luz.py e antes de codificar.py fora)"""
import bpy, sys, os, numpy as np; from scipy import ndimage as ndi
W = sys.argv[1]; N = '_n'; bpy.ops.wm.open_mainfile(filepath=W + '/r/pronta.blend'); me = bpy.data.objects['G_fora'].data; uv = me.uv_layers['LM'].data
a = np.nan_to_num(np.load(f'{W}/r/lm_fora{N}.npy')); H, L = a.shape[:2]; f = f'{W}/r/liso_fora{N}.npy'; out = np.load(f) if os.path.exists(f) else np.zeros((H, L, 4), 'float32'); P = []
for p in me.polygons:
    if 'betao' not in me.materials[p.material_index].name or p.normal.z < .9 or abs(p.center.z + .02) > .003 or len(p.vertices) != 4: continue
    c = np.array([me.vertices[i].co[:2] for i in p.vertices]); u = np.array([uv[i].uv[:] for i in p.loop_indices]) * (L, -H) + (0, H); A = np.linalg.lstsq(np.c_[u, np.ones(4)], c, rcond=None)[0]
    x0, y0 = np.floor(u.min(0)).astype(int); x1, y1 = np.ceil(u.max(0)).astype(int); Y, X = np.mgrid[max(y0, 0):min(y1, H), max(x0, 0):min(x1, L)]; w = np.stack([X + .5, Y + .5, np.ones(X.shape)], -1) @ A; P.append((Y, X, w))
T = np.concatenate([w.reshape(-1, 2) for *_, w in P]); C = np.concatenate([a[Y, X].reshape(-1, 4) for Y, X, _ in P]); o = T.min(0) - .1; D = (np.ceil((T.max(0) + .1 - o) / .02)).astype(int) + 1
g = (C[:, 3] > .5) & (C[:, :3].sum(1) > 2e-4); i = ((T - o) / .02).astype(int); print('texels', len(g), g.mean().round(3), 'p5 p50 p95', np.percentile(C[g, :3].sum(1), [5, 50, 95]).round(4))
m = np.zeros(D); s = np.zeros((*D, 3)); np.add.at(m, tuple(i[g].T), 1); lim = np.percentile(C[g, :3].sum(1), 99.5); q = C[g, :3] * np.minimum(1, lim / C[g, :3].sum(1))[:, None]; np.add.at(s, tuple(i[g].T), q)
k = 5.; M = ndi.gaussian_filter(m, k, truncate=6); G = ndi.gaussian_filter(s, (k, k, 0), truncate=6) / np.maximum(M, 1e-9)[..., None]
for Y, X, w in P:
    j = ((w - o) / .02).T; out[Y, X, :3] = np.stack([ndi.map_coordinates(G[..., z], j, order=1, mode='nearest').T for z in range(3)], -1); out[Y, X, 3] = 1
np.save(f, out); print('lajetas', len(P))
