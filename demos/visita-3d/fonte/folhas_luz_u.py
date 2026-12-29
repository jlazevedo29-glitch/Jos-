"""Fração U, noite: ramos da mesa mesmo por baixo do candeeiro; a luz fica comprimida, por folha, para o verde não queimar.
Uso: folhas_luz_u.py <trabalho>   (depois de alisar_luz.py movel papel e antes de codificar.py movel, com NOITE=1)"""
import sys, os, numpy as np, bpy; W = sys.argv[1]; R = 3072; bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend'); me = bpy.data.objects['G_movel'].data; uv = me.uv_layers['LM'].data
a = np.nan_to_num(np.load(f'{W}/r/lm_movel_n.npy')); z = np.load(f'{W}/r/liso_movel_n.npy'); n = 0
for f in me.polygons:
    if me.materials[f.material_index].name not in ('folha@sala', 'ramo@sala') or not (6.2 < f.center.x < 7.1 and -7.1 < f.center.y < -6.2 and f.center.z > .9): continue
    u = np.array([uv[k].uv[:] for k in f.loop_indices]) * R; u[:, 1] = R - u[:, 1]; (x0, y0), (x1, y1) = np.floor(u.min(0)).astype(int), np.ceil(u.max(0)).astype(int) + 1; r = np.s_[max(y0 - 1, 0):y1 + 1, max(x0 - 1, 0):x1 + 1]; q = a[r]; m = q[..., 3] > .5
    if not m.any(): continue
    c = np.median(q[m][:, :3], 0); c = c / (1 + c.mean() / .28); z[r] = [*c, 1]; n += 1
np.save(f'{W}/r/liso_movel_n.npy', z); print('faces', n); sys.stdout.flush(); os._exit(0)
