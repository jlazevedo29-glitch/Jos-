"""Fração AG: zonas de parede tapadas pela cabeceira e pelos aros das portas (mais 3 texels de folga), para codificar.py as preencher com a luz da parede ao lado.
Uso: tapar_luz_ag.py <trabalho>   (grava r/tapar_casca.npy; serve para dia e noite)"""
import sys, os, numpy as np, bpy, cena_ag as C; W = sys.argv[1]; R = 3072; bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend'); M = np.zeros((R, R), bool)
mv, cs = bpy.data.objects['G_movel'].data, bpy.data.objects['G_casca'].data; nome = lambda me, f: me.materials[f.material_index].name
for div, X, s in (('suite', 1.169, 1), ('quarto', 9.751, -1)):       # face da parede e sentido da normal
    p = np.array([mv.vertices[i].co[:] for f in mv.polygons if nome(mv, f) == f'carvalho@{div}' for i in f.vertices]); p = p[np.abs(p[:, 0] - X) < .05]; y0, y1, z1 = p[:, 1].min(), p[:, 1].max(), p[:, 2].max(); print(div, 'cabeceira', y0, y1, z1)
    for f in cs.polygons:
        if not nome(cs, f).startswith('parede@') or f.normal.x * s < .9 or f.area < 1 or abs(f.center.x - X) > .004: continue
        v = np.array([cs.vertices[i].co[1:] for i in f.vertices])
        if v[:, 0].max() < y1 or v[:, 0].min() > y0: continue
        u = np.array([cs.uv_layers['LM'].data[i].uv[:] for i in f.loop_indices]) * R; u[:, 1] = R - u[:, 1]
        A = np.linalg.lstsq(np.c_[v, np.ones(len(v))], u, rcond=None)[0]; c = np.array([[y, z, 1] for y in (y0, y1) for z in (.0, z1)]) @ A; (a, b), (d, e) = c.min(0), c.max(0)
        M[int(b) - 3:int(e) + 4, int(a) - 3:int(d) + 4] = True; print(div, 'texels', int(a), int(d), int(b), int(e))
a0 = M.sum()
cs = bpy.data.objects['G_casca'].data; mv = bpy.data.objects['G_casca'].data; n = 0; AR, ZT = .062, 2.185      # largura do aro e topo, em metros
for e, x, y, l, es, *_ in C.PORTAS:
    k = 0 if e == 'x' else 1; u0, u1 = ((x / 100 - AR, (x + l) / 100 + AR) if k == 0 else (-(y + l) / 100 - AR, -y / 100 + AR)); c0, c1 = ((-(y + es) / 100, -y / 100) if k == 0 else (x / 100, (x + es) / 100))
    for f in cs.polygons:
        if abs(f.normal[1 - k]) < .9 or not cs.materials[f.material_index].name.startswith(('parede@', 'specks@')) or min(abs(f.center[1 - k] - c0), abs(f.center[1 - k] - c1)) > .02: continue
        v = np.array([(cs.vertices[i].co[k], cs.vertices[i].co[2]) for i in f.vertices]); (a, b), (d, g) = v.min(0), v.max(0); p, q, z = max(a, u0), min(d, u1), min(g, ZT)
        if q - p < .004 or z <= max(b, 0): continue
        u = np.array([cs.uv_layers['LM'].data[i].uv[:] for i in f.loop_indices]) * R; u[:, 1] = R - u[:, 1]; A = np.linalg.lstsq(np.c_[v, np.ones(len(v))], u, rcond=None)[0]
        t = np.array([[s, h, 1] for s in (p, q) for h in (max(b, 0), z)]) @ A; (x0, y0), (x1, y1) = t.min(0), t.max(0); lo, hi = u.min(0), u.max(0)
        if (x1 - x0) * (y1 - y0) > .92 * (hi[0] - lo[0]) * (hi[1] - lo[1]): continue                    # face toda tapada: não há luz ao lado para copiar
        M[max(int(y0) - 2, int(lo[1])):min(int(y1) + 3, int(hi[1]) + 1), max(int(x0) - 2, int(lo[0])):min(int(x1) + 3, int(hi[0]) + 1)] = True; n += 1
np.save(f'{W}/r/tapar_casca.npy', M); print('faces', n, 'texels', a0, '->', M.sum()); sys.stdout.flush(); os._exit(0)
