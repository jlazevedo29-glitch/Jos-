"""Emenda visível entre dois troços da mesma parede: acerta a luz do troço A pela do B ao longo da aresta comum, a desvanecer para o lado oposto. Correr uma vez, depois de codificar.py casca.
Uso: junta_luz.py <trabalho> <luz_casca[_n].webp> <face A> <face B>"""
import sys, os, numpy as np, bpy; from PIL import Image; from scipy import ndimage as ndi
W, M, A, B = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend'); me = bpy.data.objects['G_casca'].data; uv = me.uv_layers['LM'].data
I = np.asarray(Image.open(M).convert('RGB')).astype('f').copy(); H = len(I)
def af(f):      # (cota ao longo da parede, z) -> pixel
    q = me.polygons[f]; e = int(abs(q.normal.x) > .5); X = np.array([[*(me.vertices[i].co[k] for k in (e, 2)), 1] for i in q.vertices]); U = np.array([uv[k].uv[:] for k in q.loop_indices]) * H; U[:, 1] = H - U[:, 1]
    return np.linalg.lstsq(X, U, rcond=None)[0], X[:, 0].min(), X[:, 0].max()
(a, a0, a1), (b, b0, b1) = af(A), af(B); s, sa, sb, L = (a1, -1, 1, a1 - a0) if abs(a1 - b0) < .01 else (a0, 1, -1, a1 - a0)
z = np.linspace(.0, 2.4, 1000); am = lambda m, c: np.stack([ndi.map_coordinates(I[..., k], ((np.c_[np.full(1000, c), z, np.ones(1000)] @ m) - .5)[:, ::-1].T, order=1) for k in range(3)], -1)
ma, mb = (np.mean([am(m, s + d * t) for t in np.linspace(.01, .04, 7)], 0) for m, d in ((a, sa), (b, sb))); r = ndi.gaussian_filter1d(mb, 25, axis=0) / np.maximum(ndi.gaussian_filter1d(ma, 25, axis=0), 1); print('razão', r.mean(0).round(3), r.min().round(3), r.max().round(3))
C = np.array([[c, h, 1] for c in (a0, a1) for h in (-.01, 2.41)]) @ a; (x0, y0), (x1, y1) = np.floor(C.min(0)).astype(int) - 2, np.ceil(C.max(0)).astype(int) + 2; yy, xx = np.mgrid[y0:y1, x0:x1]; Q = np.stack([xx + .5, yy + .5], -1) - a[2]; T = Q @ np.linalg.inv(a[:2])
k = np.clip(1 - np.abs(T[..., 0] - s) / L, 0, 1); k = k * k * (3 - 2 * k); R = np.stack([np.interp(T[..., 1], z, r[:, i]) for i in range(3)], -1); I[y0:y1, x0:x1] *= 1 + (np.clip(R, .85, 1.18) - 1) * k[..., None]
Image.fromarray(I.clip(0, 255).round().astype('uint8')).save(M, lossless=True, quality=60, method=4); sys.stdout.flush(); os._exit(0)
