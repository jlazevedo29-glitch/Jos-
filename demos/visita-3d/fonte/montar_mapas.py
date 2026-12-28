#!/usr/bin/env python3
"""Leva os mapas de luz cozidos para a pasta da página: 3072 px (computador, sufixo _g) e 2048 px (telemóvel), reduzidos em luz linear.
Uso: montar_mapas.py <cozidos> <página> [_n <pano_fora.exr>]"""
import sys, glob, os, shutil, subprocess, numpy as np; from PIL import Image
O, D = sys.argv[1:3]; N = sys.argv[3] if len(sys.argv) > 3 else ''; aqui = os.path.dirname(os.path.abspath(__file__))
def linear(a): a = a / 255.; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055)**2.4)**2
def codifica(l): e = np.sqrt(np.clip(l, 0, 1)); return np.where(e <= .0031308, e * 12.92, 1.055 * e**(1 / 2.4) - .055) * 255
for g in ('casca', 'fixo', 'movel'):
    f = f'{O}/luz_{g}{N}.webp'; shutil.copy(f, f'{D}/luz_{g}{N}_g.webp'); l = linear(np.asarray(Image.open(f)).astype('float32')).astype('float32')
    r = np.stack([np.asarray(Image.fromarray(l[..., i], 'F').resize((2048, 2048), Image.BOX)) for i in range(3)], -1); e = codifica(r) + np.random.default_rng(0).random(r.shape) - .5
    Image.fromarray(e.clip(0, 255).round().astype('uint8')).save(f'{D}/luz_{g}{N}.webp', **(dict(quality=96, method=5) if g == 'movel' else dict(lossless=True, quality=60, method=4)))
shutil.copy(f'{O}/luz_fora{N}.webp', D)
for f in glob.glob(f'{O}/pano_*{N}.webp'):
    if 'pano_fora' not in f: shutil.copy(f, D)
if N: subprocess.run([sys.executable, f'{aqui}/tratar_noite.py', sys.argv[4], f'{D}/pano_fora{N}.webp'], check=True)
else: subprocess.run([sys.executable, f'{aqui}/tratar_vista.py', f'{O}/pano_fora.webp', f'{D}/pano_fora.webp'], check=True)
