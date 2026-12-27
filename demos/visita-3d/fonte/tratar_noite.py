#!/usr/bin/env python3
"""Vista exterior à noite: clareia a panorâmica original (HDR), ligeiro desfoque. Uso: tratar_noite.py <pano_fora.exr da noite> <pano_fora_n.webp> [ganho]"""
import sys, bpy, numpy as np; from PIL import Image; from scipy import ndimage as ndi
im = bpy.data.images.load(sys.argv[1]); w, h = im.size; a = np.array(im.pixels[:]).reshape(h, w, im.channels)[::-1, :, :3]; a = np.roll(a, -w // 4, axis=1); g = float(sys.argv[3]) if len(sys.argv) > 3 else 3.2
a = ndi.gaussian_filter(np.minimum(a, 3), (.8, .8, 0)) * g; l = np.clip(a / 6, 0, 1); e = np.where(l <= .0031308, l * 12.92, 1.055 * l**(1 / 2.4) - .055)
Image.fromarray((e * 255 + np.random.default_rng(0).random(e.shape) - .5).clip(0, 255).astype('uint8')).save(sys.argv[2], quality=92, method=6)
