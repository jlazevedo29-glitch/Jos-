#!/usr/bin/env python3
"""Limpa o ruído dos mapas de luz ilha a ilha (para não misturar superfícies), preenche margens e grava em WebP sRGB (raiz quadrada da luz).
Uso: codificar.py <trabalho> <saída> [grupos]"""
import sys, os, numpy as np, pyoidn; from PIL import Image; from scipy import ndimage as ndi
W, S = sys.argv[1:3]; K = 2.5; N = '_n' if os.environ.get('NOITE') else ''
def suave(c, m, s):
    w = np.maximum(ndi.gaussian_filter(m.astype('float32'), s, truncate=4), 1e-6)[..., None]; return ndi.gaussian_filter(c * m[..., None], (s, s, 0), truncate=4) / w
def faixa(d, q):          # aros, rodapés e réguas: poucos texels de largura, o ruído alisa-se ao comprido sem apagar sombras nítidas
    h, w = np.ptp(np.nonzero(q), axis=1) + 1; a, b = max(h, w), min(h, w)
    if b > 32 or a < 5 * b: return d
    l = min(26. if b > 20 else 14., a / 8); s = (l, 3.) if h > w else (3., l); p = np.maximum(ndi.gaussian_filter(q.astype('float32'), s, truncate=3), 1e-6)[..., None]; e = ndi.gaussian_filter(d * q[..., None], (*s, 0), truncate=3) / p
    r = np.abs(d.sum(2) - e.sum(2)) / np.maximum(e.sum(2), 1e-4); k = np.clip((.7 - r) / .3, 0, 1)[..., None]; return e * k + d * (1 - k)
for g in sys.argv[3:] or ['casca', 'fixo', 'movel', 'fora']:
    a = np.load(f'{W}/r/lm_{g}{N}.npy'); m = a[..., 3] > .5; m0 = m.copy(); c = np.nan_to_num(a[..., :3]); t = 9 if g == 'casca' else 3; m &= ndi.uniform_filter(c.sum(2), t) > .012          # texels tapados por outra peça
    if g == 'casca': m = ndi.binary_erosion(ndi.binary_opening(ndi.binary_closing(m, iterations=2), iterations=2), iterations=1)
    out = np.zeros_like(c)
    lab, n = ndi.label(m, np.ones((3, 3))); tom = c[m].mean(0); tom = tom / tom.mean(); mistura = lambda v: v * .2 + v.mean(-1, keepdims=True) * tom * .8     # faces pequenas: poucas amostras, a cor vem da média do grupo
    for i, (sy, sx) in enumerate(ndi.find_objects(lab), 1):
        P = 24; y0, x0 = max(sy.start - P, 0), max(sx.start - P, 0); cx = np.s_[y0:sy.stop + P, x0:sx.stop + P]; q = lab[cx] == i; v = c[cx]; ar = q.sum()
        if ar < 20: w = v[q]; out[cx][q] = mistura(np.minimum(w, np.median(w, axis=0) * 3).mean(0)); continue
        med = suave(v, q, 4.0); v = np.where((v.sum(2) > med.sum(2) * 6)[..., None] & (med.sum(2) < .9)[..., None], med, v)         # pirilampos
        esp = 2 * ndi.distance_transform_edt(q).max()
        if esp < 14 or ar < 500: d = suave(v, q, 3.5 if ar < 500 else 2.5); d = mistura(d) if ar < 500 else d
        else:
            near = ndi.distance_transform_edt(~q, return_distances=False, return_indices=True); b = suave(v, q, 2.5); f = np.where(q[..., None], v, b[tuple(near)])
            d = pyoidn.denoise(np.ascontiguousarray(f, dtype='float32'), hdr=True, filter_type='RTLightmap')
        if g in ('fixo', 'movel'): d = faixa(d, q)
        out[cx][q] = d[q]
    if g == 'casca':                                               # arestas: a faixa meio tapada por outra superfície (escura) recebe a média suave da luz ao lado, sem traço nem riscos
        l_, n_ = ndi.label(m0, np.ones((3, 3))); nuc = ndi.binary_erosion(ndi.binary_opening(ndi.binary_closing(ndi.uniform_filter(c.sum(2), 5) > .012, iterations=2) & m0, iterations=2), iterations=5) & m
        for i, r in enumerate(ndi.find_objects(l_), 1):
            q = l_[r] == i; b = nuc[r] & q
            sol, k = ndi.label(m[r] & q); toca = set(np.unique(sol[b])); s_ = np.zeros_like(q)      # troço que ficou do outro lado de uma parede encostada: tem luz própria
            for j, z in enumerate(ndi.find_objects(sol), 1):
                if j not in toca and ndi.binary_opening(np.pad(sol[z] == j, 2), iterations=2).sum() > 80: s_[z] |= sol[z] == j
            f = q & ~b & ~s_
            if b.sum() < 200: continue
            near = ndi.distance_transform_edt(~b, return_distances=False, return_indices=True); v = suave(out[r], b, 6.0)[tuple(near)]; v = suave(v, q, 2.0); out[r][f] = v[f]; m[r] |= q
            if s_.any(): z = ndi.distance_transform_edt(~s_, return_indices=True); w = f & (z[0] < 7); out[r][w] = out[r][tuple(z[1])][w]
    lab0, n0 = ndi.label(m0, np.ones((3, 3)))                      # texels tapados: preencher só com luz da própria superfície
    for i, s in enumerate(ndi.find_objects(lab0), 1):
        q = lab0[s] == i; b = m[s] & q; f = q & ~b
        if f.any() and b.any(): near = ndi.distance_transform_edt(~b, return_distances=False, return_indices=True); out[s][f] = out[s][tuple(near)][f]
    near = ndi.distance_transform_edt(~m0, return_distances=False, return_indices=True); d = out[tuple(near)]
    if os.path.exists(f'{W}/r/tapar_{g}.npy'):                       # atrás das cabeceiras (tapar_luz.py): continua a luz da parede vizinha
        T = np.load(f'{W}/r/tapar_{g}.npy')
        for z in ndi.find_objects(ndi.label(T)[0]):
            z = tuple(np.s_[max(k.start - 30, 0):k.stop + 30] for k in z); b = m0[z] & ~T[z]; l_ = ndi.label(m0[z])[0]; k = np.bincount(l_[T[z] & m0[z]]).argmax(); b &= l_ == k; near = ndi.distance_transform_edt(~b, return_distances=False, return_indices=True); q = T[z]; d[z][q] = suave(d[z], b, 3.0)[tuple(near)][q]
    liso = f'{W}/r/liso_{g}{N}.npy'
    if os.path.exists(liso): z = np.load(liso); q = z[..., 3] > 0; d[q] = z[q][:, :3]      # peças tratadas por alisar_luz.py
    s_ = dict(fora=.3, movel=.3).get(g, .5) if os.environ.get('CENA') in ('cena_u', 'cena_x', 'cena_g', 'cena_i') else .3 if g == 'fora' and os.environ.get('CENA') in ('cena_ag', 'cena_af', 'cena_h') else 1 if g == 'fora' else .5      # frações U, X, G e I, viradas a norte: luz do céu, azulada na varanda e nos tecidos; AG e AF: terraço a norte
    if not N: y = d.mean(-1, keepdims=True); d = y + (d - y) * s_      # equilíbrio de brancos: a luz devolvida pelo carvalho não pode alaranjar os materiais
    e = np.sqrt(np.clip(d / K, 0, 1));                 # raiz: mais detalhe nas sombras; a página eleva ao quadrado
    e = np.where(e <= .0031308, e * 12.92, 1.055 * e**(1 / 2.4) - .055); e = e * 255 + np.random.default_rng(0).random(e.shape) - .5
    Image.fromarray(e.clip(0, 255).astype('uint8')).save(f'{S}/luz_{g}{N}.webp', **(dict(lossless=True, quality=60, method=4) if g in ('casca', 'fixo') else dict(quality=96, method=5)))      # paredes, tetos e armários sem perdas: superfícies lisas mostram qualquer mancha
    print(g, 'ilhas', n, np.median(d[m]))
