#!/usr/bin/env python3
"""Terraços da AF e da AG, depois de cozida a luz do exterior (dia e noite): repõe o corpo dos apliques de fachada e dá à laje por baixo das lajetas a luz de uma lajeta à sombra (juntas cinzentas em vez de pretas).
Uso: CENA=cena_af arranjos_terraco.py <pronta.blend> <luz_fora.webp de dia> <luz_fora_n.webp ou -> """
import bpy, sys, os, importlib, shutil, numpy as np
from PIL import Image
f, dia, noite = sys.argv[1:4]; C = importlib.import_module(os.environ['CENA']); bpy.ops.wm.open_mainfile(filepath=f)
me = bpy.data.objects['G_fora'].data; uv = me.uv_layers['LM'].data; mats = [m.name for m in me.materials]
ler = lambda q: np.asarray(Image.open(q).convert('L')).astype(float); D = ler(dia); N = ler(noite) if noite != '-' else None; H = D.shape[0]
val = lambda I, u: I[min(H - 1, max(0, int((1 - u[1]) * H))), min(H - 1, max(0, int(u[0] * H)))]
laj = []
for p in me.polygons:
    if 'betao' in mats[p.material_index] and p.normal.z > .9 and abs(p.center.z + .02) < .003 and p.area > .15:
        u = np.mean([uv[i].uv[:] for i in p.loop_indices], 0); laj.append((p.center.x, p.center.y, val(D, u), val(N, u) if N is not None else 0, u))
print('lajetas', len(laj)); s = min((l for l in laj if l[2] > 60), key=lambda l: abs(l[2] - np.percentile([k[2] for k in laj], 5))); print('sombra', s)
for p in me.polygons:
    if 'betao' in mats[p.material_index] and p.normal.z > .9 and abs(p.center.z + .075) < .003 and p.area > 50:
        for i in p.loop_indices: uv[i].uv = s[4]
        print('laje', p.index)
import bmesh; bm = bmesh.new(); bm.from_mesh(me); L = bm.loops.layers.uv['LM']; U = next(l for n, l in bm.loops.layers.uv.items() if n != 'LM'); mb = next(i for i, m in enumerate(mats) if 'bronze' in m)
for x, y, v in C.PLP_EXT:
    M = C._vira(v, x, y, 2.0); c = M.translation; q = min(laj, key=lambda l: (l[0] - c.x)**2 + (l[1] - c.y)**2); a, b, h = .05, .08, .08
    P = lambda i, j, k: bm.verts.new(M @ __import__('mathutils').Vector((i * a, -b * j, k * h)))
    for F, n in ((((-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)), (0, -1, 0)), (((-1, 0, -1), (-1, 1, -1), (-1, 1, 1), (-1, 0, 1)), (-1, 0, 0)), (((1, 1, -1), (1, 0, -1), (1, 0, 1), (1, 1, 1)), (1, 0, 0)), (((-1, 0, -1), (1, 0, -1), (1, 1, -1), (-1, 1, -1)), (0, 0, -1)), (((-1, 1, 1), (1, 1, 1), (1, 0, 1), (-1, 0, 1)), (0, 0, 1))):
        g = bm.faces.new([P(*k) for k in F]); g.material_index = mb; g.normal_update(); w = M.to_3x3() @ __import__('mathutils').Vector(n)
        if g.normal.dot(w) < 0: g.normal_flip()
        for l in g.loops: l[L].uv = q[4]; l[U].uv = (0, 0)
bm.to_mesh(me); bm.free(); shutil.copy(f, f[:-6] + '_antes_terraco.blend'); bpy.ops.wm.save_as_mainfile(filepath=f + '.tmp.blend', copy=True); os.replace(f + '.tmp.blend', f)
