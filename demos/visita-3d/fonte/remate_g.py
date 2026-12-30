"""Fração G, já cozida: fecha os cantos entre armários da cozinha com remates em carvalho, com a luz da frente ao lado (espelhada pela aresta). Não é preciso voltar a calcular.
Uso: remate_g.py <trabalho>   (depois de repor_faces.py; lê r/pronta2.blend e grava r/bruto.glb e r/pronta3.blend)"""
import bpy, bmesh, sys, os, numpy as np
from mathutils import Vector
W = sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta2.blend'); ob = bpy.data.objects['G_fixo']; me = ob.data
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); L = [bm.loops.layers.uv[u.name] for u in me.uv_layers]
def remate(ref, y0, y1, eixo):          # faixa vertical na parede poente (x = 1,399), de y0 a y1; ref: ponto da frente vizinha; eixo: aresta por onde se espelha a luz
    bm.faces.ensure_lookup_table(); ok, p, n, i = ob.ray_cast(Vector((1.9, *ref)), Vector((-1, 0, 0))); f = bm.faces[i]; assert me.materials[f.material_index].name == 'carvalho@cozinha' and n.x > .99, (p, n)
    M = np.array([[*l.vert.co.yz, 1] for l in f.loops]); A = [np.linalg.lstsq(M, np.array([l[u].uv[:] for l in f.loops]), rcond=1e-6)[0] for u in L]
    q = bm.faces.new([bm.verts.new((p.x, y, z)) for y, z in ((y0, .1), (y1, .1), (y1, .868), (y0, .868))]); q.material_index = f.material_index; q.normal_update()
    if q.normal.x < 0: q.normal_flip()
    for l in q.loops:
        for u, a in zip(L, A): l[u].uv = np.array([2 * eixo - l.vert.co.y, min(max(l.vert.co.z, M[:, 1].min()), M[:, 1].max()), 1]) @ a
    print('remate', round(p.x, 3), y0, y1, 'ref', [round(M[:, 0].min(), 3), round(M[:, 0].max(), 3)])
remate((-3.52, .5), -3.6135, -3.579, -3.579); remate((-1.622, .5), -1.6105, -1.6035, -1.6105)
bm.to_mesh(me); bm.free(); me.update(); bpy.ops.wm.save_as_mainfile(filepath=f'{W}/r/pronta3.blend', copy=True)
for m in bpy.data.materials:
    if ('@' in m.name or m.name == 'espelho') and m.node_tree: m.node_tree.nodes.clear()
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith(('G_', 'espelho')): o.select_set(True); o.data.uv_layers.active = o.data.uv_layers[0]
bpy.ops.export_scene.gltf(filepath=f'{W}/r/bruto.glb', use_selection=True, export_image_format='NONE', export_yup=True, export_apply=False, export_animations=False, export_tangents=False); sys.stdout.flush(); os._exit(0)
