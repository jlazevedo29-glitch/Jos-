"""Fundo sem casas. fundo.py <pasta do trabalho> <verde|bruma> <saida.webp> [largura] [amostras]"""
import sys, os, math, random, numpy as np, bpy
from mathutils import Matrix, Vector
sys.path.insert(0, '/home/user/Jos-/demos/visita-3d/fonte')
import importlib; cena = importlib.import_module(os.environ['CENA'])
W, modo, saida = sys.argv[1:4]; res = int(sys.argv[4]) if len(sys.argv) > 4 else 2048; am = int(sys.argv[5]) if len(sys.argv) > 5 else 24
bpy.ops.wm.open_mainfile(filepath=f'{W}/r/cena.blend'); sc = bpy.context.scene
F = Vector(cena.FORA); b = lambda o: o.name.split('.')[0]; L = [o for o in bpy.data.objects if o.get('grupo') == 'longe']
arv = [o for o in L if b(o) == 'arv']; Z = min((o.matrix_world.translation.z for o in arv)); print('chao', Z, 'camara', F[:], {n: sum(b(o) == n for o in L) for n in {b(o) for o in L}})
for o in bpy.data.objects:
    if o.get('grupo', 'longe') != 'longe' or o.type == 'LIGHT' and o.data.type == 'AREA' or b(o) in ('casa', 'telhado', 'jan', 'janm', 'arv', 'rua', 'passeio'): o.hide_render = True
malhas = list({o.data.name: o.data for o in arv}.values())[:3]; r = random.Random(11); n = 0
# arvoredo em mancha: clareira junto ao edificio, copas cada vez mais juntas ao longe
for i in range(5200):
    d = 26 + 230 * r.random() ** .75; a = r.uniform(0, 2 * math.pi); x, y = F.x + d * math.cos(a), F.y + d * math.sin(a)
    m = math.sin(x * .045 + 1.3) + math.sin(y * .05 + .4) + .6 * math.sin((x + y) * .021)
    if m < (.5 if d < 60 else -.2): continue
    s = r.uniform(.75, 1.35) * (1 if d < 70 else 1.25); o = bpy.data.objects.new('mata', r.choice(malhas)); sc.collection.objects.link(o)
    o.location = (x, y, Z - .9 * s); o.scale = (s * r.uniform(1.0, 1.35),) * 2 + (s * r.uniform(.85, 1.1),); o.rotation_euler = (0, 0, r.uniform(0, 6.28)); n += 1
print('arvores', n)
cam = bpy.data.objects.new('pc', bpy.data.cameras.new('pc')); sc.collection.objects.link(cam); sc.camera = cam; cam.location = F; cam.rotation_euler = (math.pi / 2, 0, 0)
cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'; sc.render.engine = 'CYCLES'; sc.cycles.samples = am; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
vl = bpy.context.view_layer; vl.use_pass_z = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = res, res // 2, 100; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER' if False else 'OPEN_EXR'; sc.render.filepath = saida.replace('.webp', '.exr'); bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(sc.render.filepath); a = np.array(im.pixels[:]).reshape(res // 2, res, im.channels)[::-1, :, :3]; a = np.roll(a, -res // 4, axis=1); np.save(saida.replace('.webp', '.npy'), a.astype('float32')); print('med', np.median(a)); sys.stdout.flush(); os._exit(0)
