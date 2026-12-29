"""Fração V: junta às zonas tapadas pelas cabeceiras (tapar_luz_u.py) as faixas de parede por trás dos aros das portas, que deixavam pontas escuras ao lado do aro.
Uso: tapar_luz_v.py <trabalho>   (depois de tapar_luz_u.py; serve para dia e noite)"""
import sys, os, numpy as np, bpy, cena_v as C; W = sys.argv[1]; R = 3072; bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend'); M = np.load(f'{W}/r/tapar_casca.npy'); a0 = M.sum()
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
