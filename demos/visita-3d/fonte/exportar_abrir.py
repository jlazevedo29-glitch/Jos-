#!/usr/bin/env python3
"""Exporta o laboratório da U: apartamento.json (casa, com as frentes soltas), interiores.json (armários por dentro, carregado depois) e abrir.json (como cada peça abre).
Uso: exportar_abrir.py <trabalho> <página>"""
import sys, os, json, base64, subprocess, bpy, numpy as np
W, D = sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=f'{W}/r/lab.blend'); FO = json.load(open(f'{W}/abrir.json'))
for f in FO:
    o = bpy.data.objects[f"F_{f['id']}"]; c = np.array([v.co[:] for v in o.data.vertices]); a, b = c.min(0), c.max(0); f['bb'] = [round(float(v), 4) for v in (a[0], a[2], -b[1], b[0], b[2], -a[1])]
json.dump(FO, open(f'{D}/abrir.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for m in bpy.data.materials:
    if ('@' in m.name or m.name == 'espelho') and m.node_tree: m.node_tree.nodes.clear()
for nome, pre in (('apartamento', ('G_', 'F_', 'espelho')), ('interiores', ('A_', 'I_'))):
    bpy.ops.object.select_all(action='DESELECT'); n = 0
    for o in bpy.data.objects:
        if o.name.startswith(pre): o.select_set(True); n += 1; o.data.uv_layers.active = o.data.uv_layers[0]; [o.data.attributes.remove(a) for a in list(o.data.attributes) if a.name in ('dono', 'peca')]
    bpy.ops.export_scene.gltf(filepath=f'{W}/r/{nome}.glb', use_selection=True, export_image_format='NONE', export_yup=True, export_apply=False, export_animations=False, export_tangents=False)
    subprocess.run(['npx', '-y', 'gltfpack@0.22', '-i', f'{W}/r/{nome}.glb', '-o', f'{W}/r/{nome}_p.glb', *'-vp 16 -vtf -vn 10 -km -kn -kv'.split()], check=True, stdout=subprocess.DEVNULL); g = open(f'{W}/r/{nome}_p.glb', 'rb').read(); json.dump({'glb': base64.b64encode(g).decode()}, open(f'{D}/{nome}.json', 'w')); print(nome, n, 'objetos', len(g) // 1000, 'kB')
p = json.load(open(f'{D}/materiais.json')); p['melamina'] = [[.80, .765, .70], None, .5, 0, None, {}]; json.dump(p, open(f'{D}/materiais.json', 'w')); falta = {m.name.split('@')[0] for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('A_', 'I_')) for m in o.data.materials} - set(p); print('sem material na página:', falta); sys.stdout.flush(); os._exit(0)
