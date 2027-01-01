#!/usr/bin/env python3
"""Luz do interior dos armários e do avesso das frentes, com tudo aberto (laboratório da U).
Uso: [NOITE=1] cozer_abrir.py luz <trabalho> <amostras> <resolução> | ver <trabalho> <saída.png> <amostras> x,z,X,y,Z[,lente] [...]
Folhas que se cruzam quando abertas (campo 'ex') cozem-se em duas passagens: na segunda abrem as que ficaram fechadas."""
import sys, os, json, math, time; A_ = sys.argv[:]; W = A_[2]; os.environ['CENA'] = 'cena_u_lab'; sys.argv = [A_[0], 'nada', W, W]; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cozer.py')).read().split("if fase == 'preparar'")[0])
FO = json.load(open(f'{W}/abrir.json')); SEG = {'po4', 'no3', 's21'}
def pose(f, t=1):
    if f['tipo'] == 'gaveta': return Matrix.Translation(Vector((f['n'][0], -f['n'][1], 0)) * f['d'] * t)
    p = Vector((f['p'][0], -f['p'][2], f['p'][1])); e = Vector((0, 0, 1)) if f['tipo'] != 'tomba' else Vector((f['e'][0], -f['e'][2], 0)); return Matrix.Translation(p) @ Matrix.Rotation(f['a'] * t, 4, e) @ Matrix.Translation(-p)
def abre(passagem):
    for f in FO:
        ab = f['tipo'] != 'porta' and ((f['id'] not in SEG) if passagem == 1 else not (set(f['ex']) - SEG and f['id'] not in SEG))
        if passagem == 2 and f['id'] not in SEG and any(f['id'] in g['ex'] for g in FO if g['id'] in SEG): ab = False
        for k in 'FA':
            o = bpy.data.objects.get(f"{k}_{f['id']}")
            if o: o.matrix_world = pose(f) if ab else Matrix()
bpy.ops.wm.open_mainfile(filepath=f'{W}/r/lab.blend'); sc = bpy.context.scene; tapar()
if A_[1] == 'luz':
    am, res = int(A_[3]), int(A_[4]); ciclos(am); anoitecer(candeeiros=False) if NOITE else amanhecer(False); ob = [o for o in bpy.data.objects if o.name.startswith(('A_', 'I_', 'G_abre'))]; im = bpy.data.images.new('lm', res, res, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0)
    for m in {m for o in ob for m in o.data.materials}:
        nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; nt.nodes.active = n
        for b in nt.nodes:
            if b.type == 'BSDF_PRINCIPLED':
                b.inputs['Metallic'].default_value = 0
                for l in list(b.inputs['Normal'].links): nt.links.remove(l)
                if m.name.split('@')[0] in ('cromado', 'inox', 'preto', 'bronze', 'luz'): b.inputs['Base Color'].default_value = (.5, .5, .5, 1)
    seg = {'A_' + i for i in SEG} | {f['comp'] for f in FO if f['id'] in SEG and f['comp']}; t = time.time(); tot = None
    for k in (1, 2):
        L = [o for o in ob if (o.name in seg) == (k == 2)]; abre(k); bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT')
        for o in L: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['LM']
        bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True); a = np.array(im.pixels[:], dtype='float32').reshape(res, res, 4)[::-1]; tot = a if tot is None else np.where(a[..., 3:] > .5, a, tot); print('passagem', k, round(time.time() - t), flush=True)
    np.save(f'{W}/r/lm_abre{NOITE}.npy', tot)
else:
    ciclos(int(A_[4])); sc.cycles.use_denoising = True; anoitecer(candeeiros=False) if NOITE else amanhecer(False); abre(int(os.environ.get('PASS', 1)))
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .55; cam = bpy.data.objects.new('pc', bpy.data.cameras.new('pc')); sc.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 720, 540; cam.data.clip_start = .03
    for k, v in enumerate(A_[5:]):
        x, z, X, y, Z, *l = map(float, v.split(',')); cam.data.lens = l[0] if l else 22; cam.location = (x, -z, 1.55); cam.rotation_euler = (Vector((X, -Z, y)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = A_[3].replace('.png', f'{k}.png'); bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)
