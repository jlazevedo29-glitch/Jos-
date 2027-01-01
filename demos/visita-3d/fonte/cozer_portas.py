#!/usr/bin/env python3
"""Parede, rodapé e chão atrás de cada porta interior, iluminados sem a porta encostada (laboratório da U): remendos que a página mostra quando a porta se fecha.
Uso: [NOITE=1] cozer_portas.py <trabalho> <página> <amostras> <resolução>  (de dia grava também portas.json)"""
import sys, os, json, base64, subprocess; A_ = sys.argv[:]; W, D, AM, RES = A_[1], A_[2], int(A_[3]), int(A_[4]); os.environ['CENA'] = 'cena_u_lab'; sys.argv = [A_[0], 'nada', W, W]; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cozer.py')).read().split("if fase == 'preparar'")[0])
import bmesh, pyoidn; from scipy import ndimage as ndi
bpy.ops.wm.open_mainfile(filepath=f'{W}/r/lab.blend'); sc = bpy.context.scene; PO = []
for f in [f for f in json.load(open(f'{W}/abrir.json')) if f['tipo'] == 'porta']:
    o = bpy.data.objects[f"F_{f['id']}"]; c = np.array([v.co[:] for v in o.data.vertices]); a, b = c.min(0), c.max(0); m = (a + b) / 2; fe = (f['c'][0], -f['c'][2]); e = 0 if b[0] - a[0] > b[1] - a[1] else 1; d = 1 - e
    lo, hi = a.copy(), b.copy(); lo[e] -= .5; hi[e] += .5; lo[2], hi[2] = -.03, 2.39
    if m[d] > fe[d]: lo[d] -= .5; hi[d] += .075
    else: lo[d] -= .075; hi[d] += .5
    P = []
    for g in ('G_casca', 'G_fixo'):
        q = bpy.data.objects[g]; bm = bmesh.new(); bm.from_mesh(q.data); dentro = lambda fc, s: all(max(v.co[i] for v in fc.verts) > lo[i] + s and min(v.co[i] for v in fc.verts) < hi[i] - s for i in range(3))
        for i in range(3):
            for v in (lo[i], hi[i]):
                F = [x for x in bm.faces if dentro(x, 1e-5)]; n = [0, 0, 0]; n[i] = 1; co = [0, 0, 0]; co[i] = v; bmesh.ops.bisect_plane(bm, geom=F + list({x for y in F for x in y.edges}) + list({x for y in F for x in y.verts}), plane_co=co, plane_no=n, dist=1e-6)
        sai = [x for x in bm.faces if all(lo[i] - 1e-4 < x.calc_center_median()[i] < hi[i] + 1e-4 for i in range(3)) and dentro(x, -1e-4) and q.data.materials[x.material_index].name.split('@')[0] in ('parede', 'soalho', 'specks', 'lacado')]; bm.faces.index_update(); ids = {x.index for x in sai}; cp = bm.copy(); cp.faces.ensure_lookup_table()
        bmesh.ops.delete(cp, geom=[x for x in cp.faces if x.index not in ids], context='FACES'); bmesh.ops.delete(bm, geom=sai, context='FACES'); bm.to_mesh(q.data); bm.free(); me = q.data.copy(); cp.to_mesh(me); cp.free(); r = bpy.data.objects.new('t', me); sc.collection.objects.link(r)
        if me.polygons: P.append(r)
        else: bpy.data.objects.remove(r)
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in P]; bpy.context.view_layer.objects.active = P[0]; bpy.ops.object.join(); r = bpy.context.object; r.name = 'P_' + f['id']; PO.append(r); print(r.name, len(r.data.polygons), 'faces', round(sum(x.area for x in r.data.polygons), 2), 'm2', {r.data.materials[x.material_index].name for x in r.data.polygons}, flush=True)
bpy.ops.object.select_all(action='DESELECT')
for r in PO: r.select_set(True); r.data.uv_layers.active = r.data.uv_layers['LM']
bpy.context.view_layer.objects.active = PO[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=.006, area_weight=0, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
if not NOITE:
    for r in PO: r.data.uv_layers.active = r.data.uv_layers[0]; [r.data.attributes.remove(a) for a in list(r.data.attributes) if a.name in ('dono', 'peca')]
    bpy.ops.export_scene.gltf(filepath=f'{W}/r/portas.glb', use_selection=True, export_image_format='NONE', export_yup=True, export_apply=False, export_animations=False, export_tangents=False)
    subprocess.run(['npx', '-y', 'gltfpack@0.22', '-i', f'{W}/r/portas.glb', '-o', f'{W}/r/portas_p.glb', *'-vp 16 -vtf -vn 10 -km -kn -kv'.split()], check=True, stdout=subprocess.DEVNULL); g = open(f'{W}/r/portas_p.glb', 'rb').read(); json.dump({'glb': base64.b64encode(g).decode()}, open(f'{D}/portas.json', 'w')); print('portas.json', len(g) // 1000, 'kB', flush=True)
for o in bpy.data.objects:
    if o.name[:4] in ('F_p0', 'F_p1', 'F_p2', 'F_p3', 'F_p4'): o.hide_render = True
ciclos(AM); tapar(); anoitecer(candeeiros=False) if NOITE else amanhecer(False); im = bpy.data.images.new('lm', RES, RES, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0)
for m in {m for o in PO for m in o.data.materials if m}:
    nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; nt.nodes.active = n
    for b in nt.nodes:
        if b.type == 'BSDF_PRINCIPLED':
            b.inputs['Metallic'].default_value = 0; [nt.links.remove(l) for l in list(b.inputs['Normal'].links)]
bpy.ops.object.select_all(action='DESELECT')
for r in PO: r.select_set(True); r.data.uv_layers.active = r.data.uv_layers['LM']
bpy.context.view_layer.objects.active = PO[0]; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True); a = np.array(im.pixels[:], dtype='float32').reshape(RES, RES, 4)[::-1]; np.save(f'{W}/r/lm_portas{NOITE}.npy', a)
m = a[..., 3] > .5; c = np.nan_to_num(a[..., :3]); out = np.zeros_like(c); lab, n = ndi.label(m, np.ones((3, 3)))
for i, (sy, sx) in enumerate(ndi.find_objects(lab), 1):
    cx = np.s_[max(sy.start - 16, 0):sy.stop + 16, max(sx.start - 16, 0):sx.stop + 16]; q = lab[cx] == i; bom = ndi.binary_erosion(q & (c[cx].sum(2) > .004)); bom = bom if bom.any() else q; z = ndi.distance_transform_edt(~bom, return_distances=False, return_indices=True); v = c[cx][tuple(z)]
    d = pyoidn.denoise(np.ascontiguousarray(v, dtype='float32'), hdr=True, filter_type='RTLightmap') if min(v.shape[:2]) > 40 else ndi.gaussian_filter(v, (2, 2, 0)); out[cx][q] = d[q]
d = out[tuple(ndi.distance_transform_edt(~m, return_distances=False, return_indices=True))]
if not NOITE: y = d.mean(-1, keepdims=True); d = y + (d - y) * .5
e = np.sqrt(np.clip(d / 2.5, 0, 1)); e = srgb(e) * 255 + np.random.default_rng(0).random(e.shape) - .5; Image.fromarray(e.clip(0, 255).astype('uint8')).save(f'{D}/luz_portas{NOITE}.webp', lossless=True, quality=60, method=4); print('luz_portas', NOITE, n, 'ilhas, ocupação', round(m.mean(), 2), flush=True); os._exit(0)
