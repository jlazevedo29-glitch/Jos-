#!/usr/bin/env python3
"""Frações U e D, já cozidas: aparelhos que estavam em L passam a uma fila direita, como permite a série Siza da Efapel. As teclas deslocam-se com a sua luz; o espelho é refeito e fica com a luz do anterior, pela direção de cada face. O resto do modelo não muda.
Uso: espelhos_fila.py u|d <modelo.blend> <pasta de saída> <luz_fixo.webp de dia>"""
import bpy, bmesh, sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pecas_y as P; from mathutils import Vector
q, f, D = sys.argv[1:4]
if q == 'd': M = P._vira('s', 417, 630, 1.10)
else: M = P._vira('e', 1064.4, 446, 1.10)
bpy.ops.wm.open_mainfile(filepath=f); me = bpy.data.objects['G_fixo'].data; I = M.inverted()
if q == 'd': par = [((4.17, -6.30, 1.10), (4.17, -6.30, 1.10)), ((4.17, -6.30, 1.171), (4.099, -6.30, 1.10)), ((4.099, -6.30, 1.10), (4.028, -6.30, 1.10)), ((4.099, -6.30, 1.171), (3.957, -6.30, 1.10))]
else: par = [((10.644, -4.46, 1.10), (10.644, -4.46, 1.10)), ((10.644, -4.531, 1.10), (10.644, -4.46, 1.171)), ((10.644, -4.46, 1.171), (10.644, -4.46, 1.242))]
falsos = [(4.099, -6.30, 1.242), (4.099, -6.30, 1.313), (4.17, -6.30, 1.242), (4.17, -6.30, 1.313)] if q == 'd' else [(10.644, -4.389, 1.10), (10.644, -4.602, 1.10)]      # discos a mais do espelho antigo, sem aparelho
par = [(Vector(a), Vector(b)) for a, b in par]; nomes = [m.name for m in me.materials]
bm = bmesh.new(); bm.from_mesh(me); LM = bm.loops.layers.uv['LM']; bm.faces.ensure_lookup_table(); n0 = len(bm.faces)
perto = lambda c: any(abs((I @ c - I @ a).x) < .049 and abs((I @ c - I @ a).z) < .049 for a in [p[0] for p in par] + [Vector(k) for k in falsos]) and -.02 < (I @ par[0][0]).y - (I @ c).y < .02
F = {x for x in bm.faces if nomes[x.material_index].split('@')[0] in ('aparelho', 'gravado', 'junta') and perto(x.calc_center_median())}; print('faces', len(F))
comps = []; falta = set(F)
while falta:
    pilha = [falta.pop()]; c = [pilha[0]]
    while pilha:
        for e in pilha.pop().edges:
            for g in e.link_faces:
                if g in falta: falta.discard(g); pilha.append(g); c.append(g)
    comps.append(c)
box = lambda c: [(min(v), max(v)) for v in zip(*[(I @ v.co)[:] for x in c for v in x.verts])]
moldura, teclas = [], []
for c in comps: b = box(c); (moldura if b[0][1] - b[0][0] > .046 or b[2][1] - b[2][0] > .046 or max(-b[1][0], -b[1][1]) < .0073 else teclas).append(c)
print('partes', len(comps), 'moldura', [len(c) for c in moldura], 'teclas', len(teclas))
ref = [(x.normal.copy(), x.calc_center_median(), sum((l[LM].uv for l in x.loops), Vector((0, 0))) / len(x.loops), x.calc_area()) for c in moldura for x in c]; mi = moldura[0][0].material_index
fren = max((r for r in ref), key=lambda r: r[3])
from PIL import Image; import numpy as np; L = np.asarray(Image.open(sys.argv[4]).convert('L')).astype(float); lum = lambda u: L[int((1 - u[1]) * L.shape[0]), int(u[0] * L.shape[1])]
ref = [r for r in ref if lum(r[2]) > .85 * lum(fren[2])]; print('faces de referência com luz', len(ref))      # sem os pontos que o espelho antigo tapava
for c in teclas:                                                        # cada peça segue com o aparelho mais próximo
    b = box(c); o = M @ Vector(((b[0][0] + b[0][1]) / 2, 0, (b[2][0] + b[2][1]) / 2)); a, d = min(par, key=lambda p: (p[0] - o).length)
    for v in {v for x in c for v in x.verts}: v.co += d - a
bmesh.ops.delete(bm, geom=[x for c in moldura for x in c], context='FACES')
C = sorted(((lambda p: (round(p.x * 100, 3), round(p.z * 100, 3)))(I @ d) for _, d in par)); h = 2.27; ext, bis = P._contorno(C, P.R_S), P._contorno(C, P.R_S - .05); b2 = bmesh.new()
V = P._face(b2, [bis, *[P._quad(x, z, h) for x, z in C]], P.ESP); w = P._lado(b2, V[0], ext, P.ESP - .05); P._lado(b2, w, ext, 0)
for v, (x, z) in zip(V[1:], C): P._lado(b2, v, P._quad(x, z, h), .05)
bmesh.ops.remove_doubles(b2, verts=b2.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b2, faces=b2.faces)
if sum(-x.normal.y * x.calc_area() for x in b2.faces) < 0: bmesh.ops.reverse_faces(b2, faces=b2.faces)
R = M.to_3x3(); T = {v: bm.verts.new(M @ v.co) for v in b2.verts}; novas = []
for x in b2.faces:
    g = bm.faces.new([T[v] for v in x.verts]); g.material_index = mi; g.smooth = True; g.normal_update(); novas.append(g); n = g.normal
    if x.normal.y < -.99: u = fren[2]
    else: u = min(ref, key=lambda r: (1 - r[0].dot(n)) * 4 + min(.1, (r[1] - g.calc_center_median()).length))[2]
    for l in g.loops: l[LM].uv = u
for e in {e for g in novas for e in g.edges}: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(35)
print('espelho novo', len(novas), 'antes', n0, 'depois', len(bm.faces)); bm.to_mesh(me); bm.free(); me.update()
os.makedirs(D + '/r', exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=D + '/r/pronta.blend')
for m in bpy.data.materials:
    if ('@' in m.name or m.name == 'espelho') and m.node_tree: m.node_tree.nodes.clear()
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith(('G_', 'espelho')): o.select_set(True); o.data.uv_layers.active = o.data.uv_layers[0]
bpy.ops.export_scene.gltf(filepath=D + '/r/bruto.glb', use_selection=True, export_image_format='NONE', export_yup=True, export_apply=False, export_animations=False, export_tangents=False)
