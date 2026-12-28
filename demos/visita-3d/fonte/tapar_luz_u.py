"""Fração U: zonas de parede tapadas pelas cabeceiras (mais 3 texels de folga), para codificar.py as preencher com a luz da parede ao lado.
Uso: tapar_luz_u.py <trabalho>   (grava r/tapar_casca.npy; serve para dia e noite)"""
import sys, os, numpy as np, bpy; W = sys.argv[1]; R = 3072; bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend'); M = np.zeros((R, R), bool)
mv, cs = bpy.data.objects['G_movel'].data, bpy.data.objects['G_casca'].data; nome = lambda me, f: me.materials[f.material_index].name
for div, X, s in (('suite', 14.58, -1), ('quarto', 8.861, 1)):       # face da parede e sentido da normal
    p = np.array([mv.vertices[i].co[:] for f in mv.polygons if nome(mv, f) == f'carvalho@{div}' for i in f.vertices]); p = p[np.abs(p[:, 0] - X) < .05]; y0, y1, z1 = p[:, 1].min(), p[:, 1].max(), p[:, 2].max(); print(div, 'cabeceira', y0, y1, z1)
    for f in cs.polygons:
        if not nome(cs, f).startswith('parede@') or f.normal.x * s < .9 or f.area < 1 or abs(f.center.x - X) > .004: continue
        v = np.array([cs.vertices[i].co[1:] for i in f.vertices])
        if v[:, 0].max() < y1 or v[:, 0].min() > y0: continue
        u = np.array([cs.uv_layers['LM'].data[i].uv[:] for i in f.loop_indices]) * R; u[:, 1] = R - u[:, 1]
        A = np.linalg.lstsq(np.c_[v, np.ones(len(v))], u, rcond=None)[0]; c = np.array([[y, z, 1] for y in (y0, y1) for z in (.0, z1)]) @ A; (a, b), (d, e) = c.min(0), c.max(0)
        M[int(b) - 3:int(e) + 4, int(a) - 3:int(d) + 4] = True; print(div, 'texels', int(a), int(d), int(b), int(e))
np.save(f'{W}/r/tapar_casca.npy', M); sys.stdout.flush(); os._exit(0)
