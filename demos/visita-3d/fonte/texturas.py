#!/usr/bin/env python3
"""Texturas procedimentais dos acabamentos (aproximações dos materiais do mapa de quantidades).
Uso: python3 texturas.py <pasta>"""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
R = np.random.default_rng(11)
def ruido(h, w, sy, sx, r=R):                 # ruído suave repetível nas margens, normalizado
    n = ndi.gaussian_filter(r.standard_normal((h, w)), (sy, sx), mode='wrap'); return (n - n.mean()) / n.std()
def fract(h, w, sy, sx, n=5, r=R):
    a = sum(ruido(h, w, max(sy / 2**i, .4), max(sx / 2**i, .4), r) * .55**i for i in range(n)); return a / a.std()
def guarda(nome, a, q=90): Image.fromarray((np.clip(a, 0, 1) * 255 + R.random(a.shape) - .5).clip(0, 255).astype('uint8')).save(f'{out}/{nome}.jpg', quality=q, subsampling=0)
def cor(*c): return np.array(c, float) / 255
def mistura(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]
def normal(nome, h, forca):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * forca; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * forca
    n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); guarda(nome, n * .5 + .5, 92)

def veio(h, w, r, escala=1.0, catedral=3.0, onda=9.0):
    """Veio de madeira ao longo de y: anéis deformados + poros finos."""
    x = np.arange(w)[None, :] / w; y = np.arange(h)[:, None] / h
    def_ = ruido(h, w, h * .16, w * .16, r) * .055 + ruido(h, w, h * .05, w * .05, r) * .008
    cat = np.exp(-((y - r.uniform(.2, .8)) / .33)**2) * np.exp(-((x - r.uniform(.3, .7)) / .24)**2)
    an = np.sin((x * r.uniform(5, 8) + def_ * onda + cat * catedral) * 2 * np.pi * escala)
    an = np.sign(an) * np.abs(an)**.8
    poros = np.clip(ndi.gaussian_filter(r.standard_normal((h, w)), (16, .7), mode='wrap') * 5.0 - .55, 0, 1.4)
    fibra = ruido(h, w, 45, 1.1, r)
    return an, poros, fibra

# 1. soalho: LICO Wood Longus "Cortina Oak Alabaster": carvalho claro, réguas largas (8 x 2 réguas: 1,84 x 3,66 m)
Wp, Hp, NC, NL = 256, 1024, 8, 2
W, H = NC * Wp, NL * Hp; pav = np.zeros((H, W, 3)); alt = np.zeros((H, W)); base = cor(200, 161, 119)
for c in range(NC):
    des = int(((c * .37) % 1) * Hp)
    for l in range(NL):
        an, po, fi = veio(Hp, Wp, R); t = R.normal(0, .028); q = R.normal(0, .003)
        p = base * (1 + t) + np.array([q, 0, -q]) + an[..., None] * np.array([-.013, -.016, -.019]) + fi[..., None] * .010
        p = p - po[..., None] * np.array([.05, .058, .066])
        if R.random() < .18:                       # nó discreto
            ky, kx = R.integers(200, Hp - 200), R.integers(60, Wp - 60); yy, xx = np.mgrid[:Hp, :Wp]
            k = np.exp(-(((yy - ky) / 17)**2 + ((xx - kx) / 7)**2)); p = p - k[..., None] * np.array([.17, .19, .2])
        e = np.ones((Hp, Wp)); e[:, :2] = e[:, -1:] = .62; e[:2] = e[-1:] = .62; e = ndi.gaussian_filter(e, .7)
        ys = (np.arange(Hp) + l * Hp + des) % H
        pav[ys, c * Wp:(c + 1) * Wp] = p * e[..., None]; alt[ys, c * Wp:(c + 1) * Wp] = -po * .35 + e * 2.5
guarda('soalho', pav, 88); normal('soalho_n', ndi.gaussian_filter(alt, .6), .55)

# 2. termolaminado a imitar carvalho (cozinha, móvel IS, mobiliário)
an, po, fi = veio(1024, 1024, R, 4.0, .10, 1.6)
c = cor(190, 156, 118) + an[..., None] * np.array([-.013, -.016, -.018]) + fi[..., None] * .014 - po[..., None] * np.array([.06, .068, .07])
guarda('carvalho', c)

# 3. frente de cozinha e tampo: pedra bege com veios diagonais (como nas imagens de referência)
n = 1536; y, x = np.mgrid[:n, :n] / n; w1, w2 = fract(n, n, 150, 150, 6), fract(n, n, 70, 70, 6); u = x * .75 + y * 1.0 + w1 * .045
c = cor(226, 208, 184) + (w2 * .022 + fract(n, n, 8, 8, 3) * .010)[..., None]
for fr, la, am, cc in ((5.3, .10, .55, (186, 146, 104)), (9.1, .06, .42, (170, 128, 90)), (3.1, .22, .5, (242, 231, 214)), (15.7, .05, .28, (196, 164, 128))):
    s = np.abs(np.sin((u * fr + w2 * .10) * np.pi)); m = np.clip(.55 + .5 * np.roll(w1, int(fr * 40), 0), 0, 1); c = mistura(c, cor(*cc), np.exp(-s / la) * am * m)
guarda('pedra', c, 90)

# 4. mármore de Estremoz: branco com veios rosados/cinza
f = fract(1024, 1024, 110, 110); v = np.exp(-(np.abs(fract(1024, 1024, 130, 130, 6)) / .06)); v2 = np.exp(-(np.abs(fract(1024, 1024, 70, 70, 6)) / .035))
c = cor(236, 230, 223) + f[..., None] * np.array([.012, .01, .008]); c = mistura(c, cor(196, 172, 156), v * .45); c = mistura(c, cor(170, 164, 160), v2 * .28); guarda('estremoz', c)

# 5. Aleluia "Specks" (parede IS): fundo claro com pintas tipo terrazzo, peça 60x120
def junta(a, ny, nx, cor_j, e=2):
    h, w = a.shape[:2]
    for i in range(ny): a[int(i * h / ny):int(i * h / ny) + e] = cor_j
    for i in range(nx): a[:, int(i * w / nx):int(i * w / nx) + e] = cor_j
    return a
from PIL import ImageDraw
N = 2048; im = Image.new('RGB', (N, N), (207, 194, 174)); d = ImageDraw.Draw(im)
def lasca(cx, cy, r, cc):
    an = np.sort(R.uniform(0, 6.283, R.integers(5, 9))); al = R.uniform(.55, 1); ro = R.uniform(0, 3.14); p = np.c_[np.cos(an) * r * R.uniform(.7, 1.1, len(an)), np.sin(an) * r * al * R.uniform(.7, 1.1, len(an))]
    p = p @ np.array([[np.cos(ro), -np.sin(ro)], [np.sin(ro), np.cos(ro)]]); d.polygon([(cx + a_, cy + b_) for a_, b_ in p], fill=tuple(int(np.clip(v + R.normal(0, 5), 0, 255)) for v in cc))
for q, rmin, rmax, cs in ((15000, 3, 12, ((214, 203, 186), (199, 185, 164), (220, 210, 194))), (2600, 10, 30, ((216, 205, 188), (200, 187, 167), (211, 197, 176))), (1500, 3, 9, ((172, 146, 118), (158, 132, 108))), (420, 10, 24, ((178, 152, 124), (160, 130, 104), (186, 168, 146))), (130, 10, 21, ((122, 92, 70), (140, 104, 78)))):
    for _ in range(q): lasca(*R.uniform(0, N, 2), rmin + (rmax - rmin) * R.random()**2, cs[R.integers(len(cs))])
a = ndi.gaussian_filter(np.asarray(im) / 255., (.8, .8, 0)) + fract(N, N, 3, 3, 3)[..., None] * .010 + fract(N, N, 90, 90)[..., None] * .008
guarda('specks', junta(a, 2, 2, cor(158, 145, 127), 3), 88)

# 6. Aleluia "Flow Stone Sand" 45x90 (pavimento IS): textura de 0,9 x 0,9 m
f = fract(1024, 1024, 120, 25); g2 = fract(1024, 1024, 6, 6, 3)
guarda('flowstone', junta(cor(199, 184, 162) + f[..., None] * .022 + g2[..., None] * .010, 2, 1, cor(168, 155, 138), 3))

# 7. tecidos
def trama(n, p, r=R):
    y, x = np.mgrid[:n, :n]; a = np.sin(x * 2 * np.pi / p); b = np.sin(y * 2 * np.pi / p); s = np.sign(np.sin(x * np.pi / p) * np.sin(y * np.pi / p))
    return np.where(s > 0, np.abs(a), np.abs(b)) + ruido(n, n, 1, 6, r) * .13 + ruido(n, n, 6, 1, r) * .13
t = trama(1024, 16); t = (t - t.mean()) / t.std()
guarda('linho', np.ones((1024, 1024, 3)) * .90 + t[..., None] * .040 + fract(1024, 1024, 40, 40)[..., None] * .012); normal('linho_n', ndi.gaussian_filter(t, 1), .55)
b = np.zeros((1024, 1024))
for _ in range(9000):
    y0, x0 = R.integers(0, 1024, 2); rr = R.uniform(5, 10); y, x = np.ogrid[-12:13, -12:13]; bl = np.sqrt(np.clip(1 - (x * x + y * y) / rr**2, 0, 1)) * R.uniform(.6, 1)
    iy, ix = (np.arange(25) + y0) % 1024, (np.arange(25) + x0) % 1024; b[np.ix_(iy, ix)] = np.maximum(b[np.ix_(iy, ix)], bl)
guarda('boucle', np.ones((1024, 1024, 3)) * (.84 + .13 * b[..., None])); normal('boucle_n', ndi.gaussian_filter(b, 1), 2.2)
y, x = np.mgrid[:1024, :1024]; fi = y / 64.; ln = np.floor(fi).astype(int); fa = (x + (ln % 2) * 32 + ruido(1024, 1024, 5, 5) * 3) / 64. ; ce = np.floor(fa).astype(int) % 16
ri = np.sqrt(np.clip(np.sin((fi % 1) * np.pi) * np.sin(((fa + (fi % 1) * .35) % 1) * np.pi), 0, 1)); tom = R.normal(0, .055, (16, 16)); tm = np.where(R.random((16, 16)) < .13, -.12, 0)
guarda('tapete', cor(226, 211, 188) * (.70 + .36 * ri[..., None]) * (1 + (tom + tm)[ln % 16, ce])[..., None] + ruido(1024, 1024, .8, 3)[..., None] * .02); normal('tapete_n', ndi.gaussian_filter(ri, 1.5), 9)

# 8. betão bege da fachada/varanda e terracota
f = fract(1024, 1024, 60, 60); p = np.clip(ruido(1024, 1024, 1.6, 1.6) - 2.6, 0, 1)
guarda('betao', cor(205, 188, 166) + f[..., None] * .018 - p[..., None] * .18)
guarda('terracota', cor(176, 104, 70) + fract(512, 512, 30, 30)[..., None] * .025)

# 9. quadro: paisagem abstrata em creme e ocre (original)
h, w = 1536, 864; y, x = np.mgrid[:h, :w] / np.array([h, w])[:, None, None]; f1, f2, f3 = fract(h, w, 90, 90, 6), fract(h, w, 30, 60, 6), fract(h, w, 7, 14, 4)
q = np.ones((h, w, 3)) * cor(233, 216, 190); q = mistura(q, cor(212, 180, 138), np.clip(f1 * .45 + .15, 0, .75) * (y < .55)); q = mistura(q, cor(246, 238, 224), np.clip(f2 * .5, 0, .8))
for y0, am, fr, fa, cc in ((.56, .05, 1.2, 3.6, (206, 158, 88)), (.60, .035, 1.7, .6, (178, 126, 62)), (.635, .02, 2.3, 2.0, (150, 120, 84))):
    l = y0 + am * np.sin(x * 6.28 * fr + fa) + .012 * f1 + .006 * f3; m = np.clip((y - l) * 160, 0, 1) * np.clip((l + .085 + .02 * f2 - y) * 26, 0, 1); q = mistura(q, cor(*cc), m * np.clip(.75 + .25 * f3, 0, 1))
q = mistura(q, cor(243, 233, 216), np.clip((y - .69 - .01 * f2) * 40, 0, 1) * np.clip(.7 + .3 * f3, 0, 1)); q = mistura(q, cor(205, 178, 142), np.exp(-np.abs(y - .80 - .015 * f1) / .006) * .4)
guarda('quadro', q + (f3 * .016)[..., None] + trama(1536, 6)[:h, :w, None] * .010)
print('texturas ok')
