import sys, bpy, math, time; sys.path.insert(0, '.'); import cena, os; from mathutils import Vector
tex, out, am, esc = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]); vistas = sys.argv[5:]
blend = f'{out}/cena.blend'
if os.path.exists(blend) and os.path.getmtime(blend) > os.path.getmtime('cena.py'): bpy.ops.wm.open_mainfile(filepath=blend); sc = bpy.context.scene
else: cena.construir(tex); sc = bpy.context.scene; cena.luz(sc); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=blend)
V = {'sala': ((4.35, -3.0, 1.5), (1.6, -7.4, .95), 20), 'cozinha': ((3.1, -7.2, 1.5), (2.9, -.8, 1.15), 22), 'quarto': ((4.95, -5.95, 1.35), (7.6, -5.95, 1.0), 17), 'is': ((6.35, -2.05, 1.45), (5.95, -.8, 1.2), 15), 'varanda': ((3.6, -8.4, 1.6), (2.0, -30, -.5), 22), 'sala2': ((1.2, -4.75, 1.5), (4.3, -7.6, 1.0), 20), 'jantar': ((1.6, -5.0, 1.45), (4.6, -2.6, .95), 21)}
sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = am; c.use_denoising = True; c.max_bounces = 10; c.diffuse_bounces = 6; c.sample_clamp_indirect = 8; sc.render.resolution_x, sc.render.resolution_y = int(1600 * esc), int(1000 * esc)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 1.0
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
for v in vistas or V:
    p, a, f = V[v]; cam.location = p; cam.rotation_euler = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.filepath = f'{out}/{v}.png'; t = time.time(); bpy.ops.render.render(write_still=True); print(v, round(time.time() - t))
os._exit(0)
