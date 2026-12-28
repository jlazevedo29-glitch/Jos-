#!/usr/bin/env python3
"""Fração A, luz de dia: tira às zonas exteriores o azul da sombra e o verde devolvido pela relva, como na D.
Uso: tratar_luz_a.py <trabalho>   (depois de cozer.py luz fora; repetir codificar.py fora; guarda o original em lm_fora_cru.npy)"""
import sys, os, numpy as np
W = sys.argv[1]; f, o = f'{W}/r/lm_fora.npy', f'{W}/r/lm_fora_cru.npy'
if not os.path.exists(o): os.rename(f, o)
a = np.load(o); r, b = a[..., 0], a[..., 2]; k = np.clip((b / np.maximum(r, 1e-5) - .85) / .5, 0, 1)[..., None]
a[..., :3] *= 1 + k * (np.array([1.22, 1.0, .70], 'f') - 1); c = a[..., :3]; y = c.mean(-1, keepdims=True); a[..., :3] = y + (c - y) * .5; np.save(f, a); print('exterior corrigido', round(float((k > .1).mean()), 2))
