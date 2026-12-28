"""Fração A: sobrepõe 1,5 mm as peças da frente da porta de correr (as juntas abriam pontos escuros) e volta a exportar o GLB. Uso: corrigir_porta_a.py <trabalho>"""
import sys, os, bpy; from mathutils import Vector; W = sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend'); me = bpy.data.objects['G_fixo'].data; n = 0; e = .0015
for f in me.polygons:
    c = f.center
    if abs(c.x - 9.833) < .0004 and -5.96 < c.y < -5.06 and f.normal.x < -.9:
        q = [me.uv_layers['LM'].data[i] for i in f.loop_indices]; c0 = sum((l.uv for l in q), Vector((0, 0))) / len(q)      # a luz lê-se 3 texels para dentro: o rebordo do mapa apanha o interior escuro
        for l in q:
            for k in (0, 1): z = l.uv[k] - c0[k]; l.uv[k] = c0[k] + (1 if z > 0 else -1) * max(abs(z) - 3 / 3072, abs(z) * .3)
        lado = 1 if c.y > -5.84 else -1 if c.y < -5.88 else 0
        for v in (me.vertices[i] for i in f.vertices):
            if lado: v.co.x -= .001                                        # as laterais do rasgo ficam atrás do plano da frente
            if lado == 1 and abs(v.co.y + 5.84) < .0004: v.co.y -= e; n += 1
            elif lado == -1 and abs(v.co.y + 5.88) < .0004: v.co.y += e; n += 1
for f in me.polygons:                                                  # topos exteriores da folha acompanham a frente, sem fresta
    if abs(f.normal.y) > .9 and 9.838 < f.center.x < 9.842 and min(abs(f.center.y + k) for k in (5.95, 5.07)) < .0005:
        for v in (me.vertices[i] for i in f.vertices):
            if abs(v.co.x - 9.833) < .0004: v.co.x -= .0014
import bmesh; bm = bmesh.new(); bm.from_mesh(me)                        # laterais das peças por cima e por baixo do puxador: ficam dentro da folha, às escuras
L = [f for f in bm.faces if abs(f.normal.y) > .9 and 9.838 < f.calc_center_median().x < 9.842 and min(abs(f.calc_center_median().y + k) for k in (5.84, 5.88)) < .0005 and max(v.co.z for v in f.verts) - min(v.co.z for v in f.verts) < 1.5]
print('laterais escondidas', len(L)); assert len(L) == 4; bmesh.ops.delete(bm, geom=L, context='FACES'); bm.to_mesh(me); bm.free()
print('vértices movidos', n); assert n >= 4
for m in bpy.data.materials: m.node_tree.nodes.clear() if '@' in m.name or m.name == 'espelho' else None
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith(('G_', 'espelho')): o.select_set(True); o.data.uv_layers.active = o.data.uv_layers[0]
bpy.ops.export_scene.gltf(filepath=f'{W}/r/bruto.glb', use_selection=True, export_image_format='NONE', export_yup=True, export_apply=False, export_animations=False, export_tangents=False); sys.stdout.flush(); os._exit(0)
