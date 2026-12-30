#!/usr/bin/env python3
"""Depois de mudar aparelhos de sítio (espelhos_fila.py): apaga da luz da parede a sombra do espelho antigo, com a luz à volta.
Uso: parede_limpa.py u|d <modelo.blend> <mapa.webp>..."""
import bpy, sys, os, numpy as np; from PIL import Image; from scipy import ndimage as ndi; from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve
q, f, *I = sys.argv[1:]; bpy.ops.wm.open_mainfile(filepath=f); me = bpy.data.objects['G_casca' if q == 'd' else 'G_fixo'].data; uv = me.uv_layers['LM'].data
if q == 'd': e, plano, A, viz = 0, (1, -6.30), [(4.17, 1.10), (4.17, 1.171), (4.099, 1.10), (4.099, 1.171), (4.099, 1.242), (4.099, 1.313), (4.17, 1.242), (4.17, 1.313)], [(4.028, 1.10), (3.957, 1.10)]
else: e, plano, A, viz = 1, (0, 10.644), [(-4.46, 1.10), (-4.531, 1.10), (-4.46, 1.171), (-4.389, 1.10)], [(-4.46, 1.242)]
c = [p for p in me.polygons if p.area > .3 and all(abs(me.vertices[i].co[plano[0]] - plano[1]) < .04 for i in p.vertices) and min(me.vertices[i].co[e] for i in p.vertices) < A[0][0] < max(me.vertices[i].co[e] for i in p.vertices) and min(me.vertices[i].co.z for i in p.vertices) < 1.13 < max(me.vertices[i].co.z for i in p.vertices)]
print('paredes', [(p.index, me.materials[p.material_index].name, round(p.area, 2)) for p in c]); p = c[0]; H = 3072
u = np.array([uv[i].uv[:] for i in p.loop_indices]) * (H, -H) + (0, H); w = np.array([(me.vertices[i].co[e], me.vertices[i].co.z) for i in p.vertices]); T = np.linalg.lstsq(np.c_[u, np.ones(len(u))], w, rcond=None)[0]
x0, y0 = np.floor(u.min(0)).astype(int); x1, y1 = np.ceil(u.max(0)).astype(int); Y, X = np.mgrid[y0:y1, x0:x1]; P = np.stack([X + .5, Y + .5, np.ones(X.shape)], -1) @ T; print('cm por texel', round(100 * abs(P[0, 1] - P[0, 0]).max(), 2))
D = lambda L: np.min([np.hypot(P[..., 0] - a, P[..., 1] - b) for a, b in L], axis=0)
muda = D(A) < .085; cobre = muda | (D(viz) < .085)
l_ = [slice(max(s.start - 6, 0), s.stop + 6) for s in ndi.find_objects(cobre.astype(int))[0]]; l_ = tuple(l_); m = cobre[l_]; w_ = muda[l_]
n = -np.ones(m.shape, int); n[m] = np.arange(m.sum()); yy, xx = np.nonzero(m); lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055)**2.4); cod = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0)**(1 / 2.4) - .055)
for g in I:
    im = np.asarray(Image.open(g)).copy(); r = im[y0:y1, x0:x1][l_]; v = lin(r / 255.); R, C, V, b = [], [], [], np.zeros((m.sum(), 3))
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        a, d = yy + dy, xx + dx; ok = (a >= 0) & (a < m.shape[0]) & (d >= 0) & (d < m.shape[1]); k = np.arange(len(yy)); R += [*k[ok]]; C += [*k[ok]]; V += [1.] * ok.sum(); j = np.where(ok, n[np.clip(a, 0, m.shape[0] - 1), np.clip(d, 0, m.shape[1] - 1)], -1); s = ok & (j >= 0); R += [*k[s]]; C += [*j[s]]; V += [-1.] * s.sum(); t = ok & (j < 0); b[k[t]] += v[a[t], d[t]]
    s = spsolve(coo_matrix((V, (R, C)), shape=(m.sum(),) * 2).tocsc(), b); novo = v.copy(); novo[m] = s; e_ = cod(novo) * 255 + np.random.default_rng(1).random(novo.shape) - .5; ant = r[w_].min(); r[w_] = e_.clip(0, 255).round().astype('uint8')[w_]; print(os.path.basename(g), 'texels', w_.sum(), 'mínimo', ant, '->', r[w_].min())
    Image.fromarray(im).save(g, lossless=True, quality=60, method=4)
