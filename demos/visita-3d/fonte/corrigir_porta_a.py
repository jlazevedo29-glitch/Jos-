"""Fração A: refaz a frente da porta de correr como uma superfície única (as juntas entre peças abriam linhas de pontos) e volta a exportar o GLB.
O rasgo do puxador fica recortado na frente e lacado à cor da folha. Não altera pronta.blend. Uso: corrigir_porta_a.py <trabalho>"""
import sys, os, bpy, bmesh; from mathutils import Vector
W = sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend'); me = bpy.data.objects['G_fixo'].data
X0, XM, X1 = 9.833, 9.847, 9.876; YS = (-5.95, -5.88, -5.84, -5.07); ZS = (.008, .95, 1.17, 2.394); perto = lambda a, b: abs(a - b) < .0006
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); UV = list(bm.loops.layers.uv); LM = bm.loops.layers.uv['LM']; nomes = [m.name.split('@')[0] for m in me.materials]
def lim(f, k): c = [v.co[k] for v in f.verts]; return min(c), max(c)
folha = [f for f in bm.faces if nomes[f.material_index] == 'lacado' and X0 - .001 < lim(f, 0)[0] and lim(f, 0)[1] < X1 + .001 and lim(f, 1)[0] > -5.951 and lim(f, 1)[1] < -5.069 and lim(f, 2)[0] > .007 and lim(f, 2)[1] < 2.395]
frente = [f for f in folha if perto(lim(f, 0)[1], X0)]; ref = max(frente, key=lambda f: f.calc_area()); topo = {y: max((f for f in folha if perto(lim(f, 1)[0], y) and perto(lim(f, 1)[1], y) and perto(lim(f, 0)[0], XM)), key=lambda f: f.calc_area()) for y in (YS[0], YS[3])}
def mapa(f, eixos, enc=3 / 3072):      # interpolação bilinear do UV da face de referência, 3 texels para dentro
    a, b = eixos; (a0, a1), (b0, b1) = lim(f, a), lim(f, b); q = {(l.vert.co[a] > (a0 + a1) / 2, l.vert.co[b] > (b0 + b1) / 2): l for l in f.loops}; r = {}
    for u in UV:
        c = {k: l[u].uv.copy() for k, l in q.items()}; m = sum(c.values(), Vector((0, 0))) / 4
        if u == LM or u.name == 'LM':
            for k in c: c[k] = Vector([m[i] + (0 if abs(c[k][i] - m[i]) < 2 * enc else (abs(c[k][i] - m[i]) - enc) * (1 if c[k][i] > m[i] else -1)) for i in (0, 1)])
        r[u.name] = c
    return lambda s, t: {n: (c[0, 0] * (1 - s) + c[1, 0] * s) * (1 - t) + (c[0, 1] * (1 - s) + c[1, 1] * s) * t for n, c in r.items()}
mf = mapa(ref, (1, 2)); mt = {y: mapa(f, (0, 2)) for y, f in topo.items()}; mat = ref.material_index; assert len(frente) == 4
costas = max((f for f in folha if perto(lim(f, 0)[0], X1)), key=lambda f: f.calc_area()); novos = {}
def v(x, y, z): k = (round(x, 4), round(y, 4), round(z, 4)); novos[k] = novos.get(k) or bm.verts.new((x, y, z)); return novos[k]
def quad(pts, normal, uvs):
    f = bm.faces.new([v(*p) for p in pts]); f.normal_update()
    if f.normal.dot(Vector(normal)) < 0: f.normal_flip()
    f.material_index = mat; f.smooth = False
    for l in f.loops:
        for n, c in uvs(l.vert.co).items(): l[bm.loops.layers.uv[n]].uv = c
nf = lambda c: mf((c.y - YS[0]) / (YS[3] - YS[0]), (c.z - ZS[0]) / (ZS[3] - ZS[0]))
for i in range(3):
    for j in range(3):
        if (i, j) != (1, 1): quad([(X0, YS[i], ZS[j]), (X0, YS[i + 1], ZS[j]), (X0, YS[i + 1], ZS[j + 1]), (X0, YS[i], ZS[j + 1])], (-1, 0, 0), nf)
for y, s in ((YS[0], -1), (YS[3], 1)):
    for j in range(3): quad([(X0, y, ZS[j]), (X1, y, ZS[j]), (X1, y, ZS[j + 1]), (X0, y, ZS[j + 1])], (0, s, 0), lambda c, y=y: mt[y](.5, (c.z - ZS[0]) / (ZS[3] - ZS[0])))
ino = max((f for f in bm.faces if nomes[f.material_index] == 'inox' and perto(lim(f, 0)[0], 9.8445) and perto(lim(f, 0)[1], 9.8445) and perto(lim(f, 1)[0], YS[1]) and perto(lim(f, 1)[1], YS[2])), key=lambda f: f.calc_area())
mi = mapa(ino, (1, 2), 2 / 3072); nr = lambda c: {**nf(c), 'LM': mi((c.y - YS[1]) / (YS[2] - YS[1]), (c.z - ZS[1]) / (ZS[2] - ZS[1]))['LM']}
XR = X0 + .0115; a, b, c, d = YS[1], YS[2], ZS[1], ZS[2]      # rasgo: fundo e quatro lados, com a sombra calculada no próprio rasgo
quad([(XR, a, c), (XR, b, c), (XR, b, d), (XR, a, d)], (-1, 0, 0), nr)
for p, n in (([(X0, a, c), (XR, a, c), (XR, a, d), (X0, a, d)], (0, 1, 0)), ([(X0, b, c), (XR, b, c), (XR, b, d), (X0, b, d)], (0, -1, 0)), ([(X0, a, c), (XR, a, c), (XR, b, c), (X0, b, c)], (0, 0, 1)), ([(X0, a, d), (XR, a, d), (XR, b, d), (X0, b, d)], (0, 0, -1))): quad(p, n, nr)
for x, y0, y1, z0, z1 in ((X0 + .003, YS[0] + .002, YS[3] - .002, ZS[2] + .002, ZS[3]), (X0 + .003, YS[0] + .002, YS[3] - .002, ZS[0], ZS[1] - .002), (X0 + .004, YS[0] + .002, YS[1] - .002, ZS[0], ZS[3]), (X0 + .004, YS[2] + .002, YS[3] - .002, ZS[0], ZS[3])):
    quad([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (-1, 0, 0), nf)      # chapa da mesma cor atrás da frente: uma microfenda de desenho nunca mostra escuro
velho = [f for f in folha if f is not costas] + [f for f in bm.faces if nomes[f.material_index] == 'inox' and 9.84 < lim(f, 0)[0] and lim(f, 0)[1] < 9.85 and lim(f, 1)[0] > -5.881 and lim(f, 1)[1] < -5.839 and .94 < lim(f, 2)[0] and lim(f, 2)[1] < 1.18]
print('faces retiradas', len(velho)); bmesh.ops.delete(bm, geom=velho, context='FACES'); bm.to_mesh(me); bm.free()
for m in bpy.data.materials: m.node_tree.nodes.clear() if '@' in m.name or m.name == 'espelho' else None
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith(('G_', 'espelho')): o.select_set(True); o.data.uv_layers.active = o.data.uv_layers[0]
bpy.ops.export_scene.gltf(filepath=f'{W}/r/bruto.glb', use_selection=True, export_image_format='NONE', export_yup=True, export_apply=False, export_animations=False, export_tangents=False); print('exportado'); sys.stdout.flush(); os._exit(0)
