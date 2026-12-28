#!/usr/bin/env python3
"""Luz contínua em peças estofadas lisas (ex.: pele clara): as ilhas pequenas do mapa davam manchas e costuras visíveis.
Junta as amostras vizinhas no espaço (raio de 5 cm, normais próximas) e volta a pintar cada triângulo com valores por vértice.
Uso: [NOITE=1] alisar_luz.py <trabalho> <grupo> <material> [...]   (depois de cozer.py luz e antes de codificar.py)"""
import sys, os, numpy as np, bpy; from scipy.spatial import cKDTree
W, g, mats = sys.argv[1], sys.argv[2], sys.argv[3:]; N = '_n' if os.environ.get('NOITE') else ''
a = np.load(f'{W}/r/lm_{g}{N}.npy'); R = len(a); ok = a[..., 3] > .5; bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend'); o = bpy.data.objects['G_' + g]; me = o.data; me.calc_loop_triangles()
alvo = {i for i, m in enumerate(me.materials) if m.name.split('@')[0] in mats}; T = [t for t in me.loop_triangles if t.material_index in alvo]; lm = me.uv_layers['LM'].data
P = np.array([[me.vertices[v].co[:] for v in t.vertices] for t in T]); VN = np.array([[me.vertices[v].normal[:] for v in t.vertices] for t in T]); FN = np.array([t.normal[:] for t in T]); A = np.array([t.area for t in T])
U = np.array([[lm[l].uv[:] for l in t.loops] for t in T]); U = np.stack([U[..., 0] * R - .5, (1 - U[..., 1]) * R - .5], -1)
B = np.array([(1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)]); sp = np.einsum('kb,tbc->tkc', B, P).reshape(-1, 3); su = np.einsum('kb,tbc->tkc', B, U).reshape(-1, 2).round().astype(int).clip(0, R - 1); sn = np.repeat(FN, 4, 0); w = np.repeat(A / 4, 4); val = np.nan_to_num(a[su[:, 1], su[:, 0], :3]); b = ok[su[:, 1], su[:, 0]] & (val.sum(1) > .012)
sp, sn, w, val = sp[b], sn[b], w[b], val[b]; arv = cKDTree(sp); chave, inv = np.unique(np.concatenate([P.reshape(-1, 3).round(4), VN.reshape(-1, 3).round(1)], 1), axis=0, return_inverse=True); inv = inv.ravel(); C = np.zeros((len(chave), 3))
for i, k in enumerate(chave):
    j = np.array(arv.query_ball_point(k[:3], .11), int)
    if len(j): j = j[sn[j] @ k[3:] > .5]
    if len(j) < 12: j = arv.query(k[:3], 40)[1]
    q = val[j]; l = q.sum(1); u_ = np.argsort(l); ac = np.cumsum(w[j][u_]); med = l[u_][np.searchsorted(ac, ac[-1] * .5)]; s = (l > med * .7) & (l < med * 2.5)      # mediana pesada pela área: ignora o fundo escuro dos botões
    j, q = j[s], q[s]; p = w[j] * np.exp(-((sp[j] - k[:3])**2).sum(1) / (2 * .035**2)) + 1e-12; C[i] = (q * p[:, None]).sum(0) / p.sum()
C = C[inv].reshape(-1, 3, 3); out = np.zeros((R, R, 4), 'f')
for margem in (True, False):
    for u, c in zip(U, C):
        x0, y0 = np.floor(u.min(0)).astype(int) - 2; x1, y1 = np.ceil(u.max(0)).astype(int) + 3; x0, y0 = max(x0, 0), max(y0, 0); X, Y = np.meshgrid(np.arange(x0, min(x1, R)), np.arange(y0, min(y1, R))); (ax, ay), (bx, by), (cx, cy) = u; d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-6: continue
        l0 = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / d; l1 = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / d; L = np.stack([l0, l1, 1 - l0 - l1], -1); dentro = (L >= -.02).all(-1); f = ~ok[Y, X] if margem else dentro
        q = np.clip(L, 0, 1); q /= q.sum(-1, keepdims=True); v = q @ c; out[Y[f], X[f], :3] = v[f]; out[Y[f], X[f], 3] = 1
np.save(f'{W}/r/liso_{g}{N}.npy', out); print('triângulos', len(T), 'texels', int(out[..., 3].sum())); sys.stdout.flush(); os._exit(0)
