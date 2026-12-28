#!/usr/bin/env python3
"""Relva cortada para o jardim norte da fração D (2 x 2 m, repetível). Uso: python3 texturas_d.py <pasta>"""
import sys; from PIL import Image, ImageDraw
import numpy as np; from scipy import ndimage as ndi
N = 1024; r = np.random.default_rng(5); m = Image.new('RGB', (N, N), (62, 74, 34)); d = ImageDraw.Draw(m)
z = ndi.gaussian_filter(r.standard_normal((N, N)), 60, mode='wrap'); z /= z.std()
for i in range(90000):
    x, y = r.uniform(0, N, 2); a = r.normal(-1.57, .7); l = r.uniform(7, 17); q = .72 + .55 * i / 90000 + .07 * z[int(y), int(x)] + r.normal(0, .09); c = np.array((112, 124, 58)) * q + (r.random() < .08) * np.array((34, 18, 6)); t = tuple(int(v) for v in np.clip(c, 0, 255))
    for ox in (0, N) if x < 20 else (0, -N) if x > N - 20 else (0,):
        for oy in (0, N) if y < 20 else (0, -N) if y > N - 20 else (0,): d.line((x + ox, y + oy, x + ox + l * np.cos(a), y + oy + l * np.sin(a)), fill=t, width=2)
m.save(f'{sys.argv[1]}/relva.jpg', quality=90)
