#!/usr/bin/env python3
"""Tampas laterais dos aparelhos de ar condicionado: peças pequenas, a limpeza de ruído deixa-lhes ondas.
Alisa cada tampa dentro do seu contorno, mantendo o degradé largo. Uso: tampa_lisa.py <modelo.blend> <mapa.webp> [...]  (antes de montar_mapas.py, uma vez)"""
import bpy, sys, os, numpy as np; from PIL import Image, ImageDraw; from scipy import ndimage as ndi
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); me = bpy.data.objects['G_fixo'].data; uv = me.uv_layers['LM'].data
P = [p for p in me.polygons if p.area > .03 and len(p.loop_indices) > 6 and abs(p.normal.z) < .1 and p.center.z > 1.9 and me.materials[p.material_index].name.startswith('aparelho')]
for q in sys.argv[2:]:
    I = np.asarray(Image.open(q).convert('RGB')).astype('f').copy(); H = I.shape[0]
    for p in P:
        U = np.array([uv[i].uv[:] for i in p.loop_indices]) * H; U[:, 1] = H - U[:, 1]; a = np.floor(U.min(0)).astype(int) - 3; b = np.ceil(U.max(0)).astype(int) + 3
        m = Image.new('L', tuple(int(v) for v in b - a)); ImageDraw.Draw(m).polygon([tuple(v) for v in U - a], fill=1); m = np.asarray(m).astype(bool); d = ndi.binary_erosion(m, iterations=2)
        R = I[a[1]:b[1], a[0]:b[0]]; med = np.median(R[d], 0); w = (d & (np.abs(R - med).mean(-1) < 45)).astype('f'); s = max(b - a) / 5
        g = ndi.gaussian_filter(w, s) + 1e-6; L = np.stack([ndi.gaussian_filter(R[..., c] * w, s) / g for c in range(3)], -1); t = ndi.binary_dilation(m, iterations=1)
        print(os.path.basename(q), p.index, me.materials[p.material_index].name, 'media', med.round(), 'onda', round(float((R - L)[d].std()), 1)); R[t] = L[t]
    Image.fromarray(I.clip(0, 255).astype('uint8')).save(q, lossless=True, quality=60, method=4)
sys.stdout.flush(); os._exit(0)
