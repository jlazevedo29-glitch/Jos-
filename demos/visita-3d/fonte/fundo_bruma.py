#!/usr/bin/env python3
"""Fundo B (céu e bruma), igual em todas as visitas: sem casas, para não sugerir uma vista que não é a real. Uso: fundo_bruma.py <verde.npy de fundo_arvoredo.py> <pasta de saída>
Grava pano_fora.webp (dia) e pano_fora_n.webp (noite). As copas dissolvem-se na bruma do horizonte."""
import sys, numpy as np, subprocess, os; from PIL import Image; from scipy import ndimage as ndi
E, D = sys.argv[1:3]; aqui = os.path.dirname(os.path.abspath(__file__)); rg = np.random.default_rng(1)
sr = lambda a: (lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * a**(1 / 2.4) - .055))(np.clip(a, 0, 1)); li = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055)**2.4)
G = lambda a, s: ndi.gaussian_filter(a, (s, s, 0)[:a.ndim], mode=('nearest', 'wrap', 'nearest')[:a.ndim])
def grava(b, f): Image.fromarray((sr(b) * 255 + rg.random(b.shape) - .5).clip(0, 255).round().astype('uint8')).save(f, quality=95, method=6)     # ruído de meio nível: gradientes sem faixas
a = np.load(E) / 6.0; h, w = a.shape[:2]; e = h / 1536; el = ((.5 - (np.arange(h) + .5) / h) * 180)[:, None, None]
Image.fromarray((sr(a) * 255).round().astype('uint8')).save('/tmp/_v0.webp', quality=95); subprocess.run([sys.executable, f'{aqui}/tratar_vista.py', '/tmp/_v0.webp', '/tmp/_v1.webp'], check=True); v = li(np.asarray(Image.open('/tmp/_v1.webp').convert('RGB')) / 255.)
g = np.median(v[int(h * .60):int(h * .66)].mean(2))
masc = (G(v.mean(2), 1.2 * e) < g * 2.6).astype(float); masc[el[:, 0, 0] > 9] = 0; masc[el[:, 0, 0] < -.6] = 1; masc = G(masc, 2.2 * e)[..., None]      # 1 = copas e chão, 0 = céu
# cor das copas sem o céu misturado na orla: evita a risca clara no horizonte
v2 = G(v * masc**3, 2 * e) / np.maximum(G(masc**3, 2 * e), 1e-3); v2 = np.minimum(v2, g * 1.5); k = np.clip(el / 45, 0, 1)**.8; t = np.clip(-el / 34, 0, 1)**.8
H = g * np.array([2.98, 3.02, 3.0]); Z = g * np.array([2.05, 2.55, 3.05]); p = .30 + .45 * t; verde = np.array([1.04, 1.05, .9]) * v2 * 1.25
grava((H * (1 - k) + Z * k) * (1 - masc) + (H * (1 - p) + verde * p) * masc, f'{D}/pano_fora.webp')
# noite: mesmo recorte, azul escuro com um resto de claridade no horizonte e copas em silhueta
Hn = np.array([.0062, .0078, .0125]); Zn = np.array([.0026, .0034, .0078]); kn = np.clip(el / 50, 0, 1)**.7; m = v2.mean(2, keepdims=True) / g
arv = Hn * .42 * (1 - .6 * t) * (.55 + .45 * np.clip(m, 0, 1.6)); grava((Hn * (1 - kn) + Zn * kn) * (1 - masc) + arv * masc, f'{D}/pano_fora_n.webp')
