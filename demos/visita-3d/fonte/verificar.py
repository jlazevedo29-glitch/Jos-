#!/usr/bin/env python3
"""Procura faces sobrepostas no mesmo plano (causam cintilação e manchas pretas). Uso: verificar.py <cena.blend>"""
import sys, os, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); F = {}
for o in bpy.data.objects:
    if o.get('grupo') not in ('casca', 'fixo', 'movel', 'fora'): continue
    for f in o.data.polygons:
        a = max(range(3), key=lambda i: abs(f.normal[i]))
        if abs(f.normal[a]) < .9999 or len(f.vertices) != 4 or f.area < .0008: continue
        v = [o.data.vertices[i].co for i in f.vertices]; b, c = [i for i in range(3) if i != a]
        F.setdefault((a, f.normal[a] > 0), []).append((v[0][a], min(p[b] for p in v), max(p[b] for p in v), min(p[c] for p in v), max(p[c] for p in v), o.name, o['mat']))
R = {}
for (a, s), L in F.items():
    L.sort()
    for i, p in enumerate(L):
        for q in L[i + 1:]:
            if q[0] - p[0] > .0008: break
            x, y = min(p[2], q[2]) - max(p[1], q[1]), min(p[4], q[4]) - max(p[3], q[3])
            if x > .002 and y > .002 and x * y > .0006 and p[5] != q[5]: R[p[5], q[5], a, s] = (round(x * y, 4), p[6], q[6], 'XYZ'[a] + ('+' if s else '-'), round(p[0], 3), [round(max(p[1], q[1]), 2), round(min(p[2], q[2]), 2)], [round(max(p[3], q[3]), 2), round(min(p[4], q[4]), 2)])
for k, v in sorted(R.items(), key=lambda t: -t[1][0]): print(*k[:2], *v)
print('total', len(R)); sys.stdout.flush(); os._exit(0)
