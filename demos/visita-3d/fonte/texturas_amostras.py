#!/usr/bin/env python3
"""Pavimento e madeira dos móveis a partir da imagem de amostras do cliente (carvalho natural), em alta resolução.
Cor e desenho do veio vêm da amostra; ampliada, recebe fibra e poros finos para não perder nitidez de perto.
Uso: python3 -I texturas_amostras.py <amostras.jpg> <pasta>   -> soalho_g (4096), soalho, soalho_n, carvalho"""
import sys, numpy as np; from PIL import Image; from scipy import ndimage as ndi
A = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype('float32') / 255; out = sys.argv[2]; R = np.random.default_rng(3)
def plano(a, alvo, s):                     # tira a luz da fotografia, mantém o desenho, acerta a cor média
    b = np.dstack([ndi.gaussian_filter(a[..., i], s, mode='nearest') for i in range(3)]); a = a - b * .85 + b.mean((0, 1)) * .85; return a - a.mean((0, 1)) + alvo
def amplia(a, h, w): return np.dstack([np.asarray(Image.fromarray(a[..., i]).resize((w, h), Image.LANCZOS)) for i in range(3)])
def fibra(h, w):                           # fibra e poros ao longo de x
    f = ndi.gaussian_filter(R.standard_normal((h, w)).astype('float32'), (.8, 38)); f /= f.std(); p = ndi.gaussian_filter(R.standard_normal((h, w)).astype('float32'), (1.0, 13)); p /= p.std(); return f, np.clip(p - 1.35, 0, 2)
def nitida(a, h, w, forca=1.0):
    a = ndi.gaussian_filter(a, (.25, 1.3, 0)); b = amplia(a, h, w); l = b.mean(2); d = l - ndi.gaussian_filter(l, (2.2, 5)); b = b + (d * 1.3)[..., None]
    esc = np.clip((l.mean() - l) / l.std(), -.5, 2.5) + .8; f, p = fibra(h, w)       # poros mais fortes no veio escuro
    return b + (f * .0095 * forca)[..., None] - (p * esc * .030 * forca)[..., None] * np.array([.85, 1, 1.1], 'float32')
def grava(n, a, q=93): Image.fromarray((np.clip(a, 0, 1) * 255 + R.random(a.shape) - .5).clip(0, 255).astype('uint8')).save(f'{out}/{n}.jpg', quality=q, subsampling=0)
# pavimento: 8 réguas de 23 cm x 2 comprimentos (1,84 x 3,66 m), veio em y
alvo = A[5:665, 5:440].mean((0, 1)); alvo = alvo + (np.array([188, 155, 119]) / 255 - alvo) * .5
P = [plano(A[y0:y1, x0:x1], alvo, 45) for y0, y1, x0, x1 in ((4, 103, 2, 442), (222, 332, 2, 442), (337, 446, 2, 442), (566, 668, 2, 442), (109, 217, 157, 442), (451, 560, 2, 282))]
L, C = 512, 2048; pav = np.zeros((4096, 4096, 3), 'float32'); alt = np.zeros((4096, 4096), 'float32'); ordem = []
while len(ordem) < 16: ordem += [(i, v) for i, v in zip(R.permutation(6), R.integers(0, 4, 6))]
for k in range(16):
    c, l = k % 8, k // 8; i, v = ordem[k]; a = P[i]; a = a[::-1] if v & 1 else a; a = a[:, ::-1] if v & 2 else a
    r = nitida(np.ascontiguousarray(a), L, C) * (1 + R.normal(0, .022)); e = np.ones((L, C), 'float32'); e[:2] = e[-2:] = .62; e[:, :2] = e[:, -2:] = .62; e = ndi.gaussian_filter(e, 1.0)
    h = r.mean(2); h = ndi.gaussian_filter(h - ndi.gaussian_filter(h, 12), 1.0) * 26 + e * 5; ys = (np.arange(C) + l * C + int(((c * .37) % 1) * C)) % 4096
    pav[ys, c * L:(c + 1) * L] = (r * e[..., None]**np.array([.85, 1, 1.15], 'float32')).transpose(1, 0, 2); alt[ys, c * L:(c + 1) * L] = h.T
grava('soalho_g', pav, 91); m = pav.reshape(2048, 2, 2048, 2, 3).mean((1, 3)); grava('soalho', m, 92); hh = alt.reshape(2048, 2, 2048, 2).mean((1, 3))
dx = (np.roll(hh, -1, 1) - np.roll(hh, 1, 1)) * .35; dy = (np.roll(hh, -1, 0) - np.roll(hh, 1, 0)) * .35; n = np.dstack([-dx, dy, np.ones_like(hh)]); n /= np.linalg.norm(n, axis=2, keepdims=True); grava('soalho_n', n * .5 + .5)
# móveis: folheado com veio vertical, repetível (margens fundidas)
a = plano(A[4:668, 455:890], A[5:665, 456:888].mean((0, 1)), 70); fx, fy = 50, 90
def funde(a, f):                           # funde o fim com o início, ao longo do primeiro eixo
    t = np.linspace(0, 1, f, dtype='float32')[:, None, None]; t = t * t * (3 - 2 * t); c = a[f:].copy(); c[-f:] = a[-f:] * (1 - t) + a[:f] * t; return c
a = funde(a, fy); a = funde(a.transpose(1, 0, 2), fx); b = nitida(np.ascontiguousarray(a), 2048, 2048, .8); grava('carvalho', b.transpose(1, 0, 2))
