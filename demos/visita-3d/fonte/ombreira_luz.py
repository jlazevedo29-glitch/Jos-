#!/usr/bin/env python3
"""Ombreiras exteriores (faces estreitas do betão, 12 cm): o limite do sol fica em serrilha por falta de texels; mediana e média ao comprido. Grava r/liso_fora[_n].npy, que o codificar.py aplica.
Uso: ombreira_luz.py <trabalho>"""
import bpy, sys, os, numpy as np; from scipy import ndimage as ndi
W = sys.argv[1]; N = '_n' if os.environ.get('NOITE') else ''; bpy.ops.wm.open_mainfile(filepath=W + '/r/pronta.blend'); me = bpy.data.objects['G_fora'].data; uv = me.uv_layers['LM'].data
a = np.nan_to_num(np.load(f'{W}/r/lm_fora{N}.npy')); H, L = a.shape[:2]; out = np.zeros((H, L, 4), 'float32'); n = 0
for p in me.polygons:
    if 'betao' not in me.materials[p.material_index].name or abs(p.normal.z) > .5 or not .15 < p.area < .6: continue
    c = np.array([me.vertices[i].co[:] for i in p.vertices]); s = np.ptp(c, axis=0)
    if not (2.4 < s[2] < 2.9 and .08 < max(s[0], s[1]) < .22): continue
    u = np.array([uv[i].uv[:] for i in p.loop_indices]) * (L, -H) + (0, H); x0, y0 = np.floor(u.min(0)).astype(int); x1, y1 = np.ceil(u.max(0)).astype(int); r = np.s_[max(y0, 0):y1, max(x0, 0):x1]
    q = a[r]; v = q[..., :3].copy(); m = (q[..., 3] > .5) & (v.sum(2) > .012); k = 0 if q.shape[0] > q.shape[1] else 1
    if k: v, m = v.transpose(1, 0, 2), m.T
    for j in range(v.shape[1]):                                     # colunas ao comprido
        if m[:, j].sum() < 8: v[:, j] = np.nan; continue
        t = np.flatnonzero(m[:, j]); w = np.stack([np.interp(np.arange(len(v)), t, v[t, j, z]) for z in range(3)], 1); w = ndi.median_filter(w, (min(61, len(v) // 2 * 2 - 1), 1), mode='nearest'); v[:, j] = ndi.gaussian_filter1d(w, 14, axis=0, mode='nearest')
    g = np.nanmedian(v.sum(2), axis=0); print(np.round(g, 2)); v[:, ~(g > .3)] = np.nan      # texels tapados pelo caixilho
    b = np.flatnonzero(~np.isnan(v[0, :, 0]))
    for j in range(v.shape[1]):
        if len(b) and np.isnan(v[0, j, 0]): v[:, j] = v[:, b[np.abs(b - j).argmin()]]
    if k: v = v.transpose(1, 0, 2)
    if len(b): out[r][..., :3] = v; out[r][..., 3] = 1; n += 1; print('ombreira', p.index, q.shape)
np.save(f'{W}/r/liso_fora{N}.npy', out); print(n)
