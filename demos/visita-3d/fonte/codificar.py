#!/usr/bin/env python3
"""Limpa o ruído dos mapas de luz (OIDN, filtro RTLightmap), preenche margens e grava em WebP sRGB. Uso: codificar.py <trabalho> <saída> [grupos]"""
import sys, numpy as np, pyoidn; from PIL import Image; from scipy import ndimage as ndi
W, S = sys.argv[1:3]; K = 2.5
for g in sys.argv[3:] or ['casca', 'fixo', 'movel', 'fora']:
    a = np.load(f'{W}/r/lm_{g}.npy'); m = a[..., 3] > .5; c = np.nan_to_num(a[..., :3])
    i = ndi.distance_transform_edt(~m, return_distances=False, return_indices=True); c = c[tuple(i)]
    d = pyoidn.denoise(np.ascontiguousarray(c, dtype='float32'), hdr=True, filter_type='RTLightmap'); d = d[tuple(i)]
    e = np.clip(d / K, 0, 1); e = np.where(e <= .0031308, e * 12.92, 1.055 * e**(1 / 2.4) - .055)
    e = e * 255 + np.random.default_rng(0).random(e.shape) - .5
    Image.fromarray(e.clip(0, 255).astype('uint8')).save(f'{S}/luz_{g}.webp', quality=94, method=6); print(g, 'ok', np.median(d[m]))
