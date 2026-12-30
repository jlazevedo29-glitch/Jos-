#!/usr/bin/env python3
"""Topo dos móveis altos, encostado ao teto: a limpeza de ruído deixava os últimos centímetros roídos (manchas claras e escuras).
Nas faces verticais que chegam ao teto, substitui essa faixa pela luz logo abaixo, alisada ao comprido, com um ligeiro escurecer para cima.
Uso: topo_liso.py <modelo.blend> <G_objeto> <mapa.webp> [...]   ou com VER=1 só mede. Correr uma vez, depois de codificar.py e antes de montar_mapas.py."""
import bpy, sys, os, numpy as np; from PIL import Image; from scipy import ndimage as ndi
f, ob, maps = sys.argv[1], sys.argv[2], sys.argv[3:]; bpy.ops.wm.open_mainfile(filepath=f); me = bpy.data.objects[ob].data; uv = me.uv_layers['LM'].data; FA = .035
for q in maps:
    I = np.asarray(Image.open(q).convert('RGB')).astype('f').copy(); H = I.shape[0]; n = 0
    for p in me.polygons:
        if abs(p.normal.z) > .1 or p.area < .15: continue
        V = [me.vertices[me.loops[i].vertex_index].co for i in p.loop_indices]; z1 = max(v.z for v in V); z0 = min(v.z for v in V)
        if z1 < 2.37 or z1 > 2.42 or 'greige' not in me.materials[p.material_index].name: continue
        U = np.array([uv[i].uv[:] for i in p.loop_indices]) * H; U[:, 1] = H - U[:, 1]; t = np.cross((0, 0, 1), p.normal[:]); A = np.array([[np.dot(t, v), v.z, 1] for v in V]); M, *_ = np.linalg.lstsq(A, U, rcond=None)
        s = A[:, 0]; k = np.linalg.norm(M[0]); m = np.linalg.norm(M[1]); ns, nz = int((s.max() - s.min()) * k), int(np.ceil(FA * m)) + 1
        if ns < 12: continue
        ss = np.linspace(s.min(), s.max(), ns * 2); zz = np.linspace(z1 - FA, z1 + 1.5 / m, nz * 2); ler = lambda z: np.stack([ndi.map_coordinates(I[..., c], [(ss * M[0, 1] + z * M[1, 1] + M[2, 1]) - .5, (ss * M[0, 0] + z * M[1, 0] + M[2, 0]) - .5], order=1, mode='nearest') for c in range(3)], -1)
        b = np.mean([ler(z1 - FA - d) for d in (.01, .02, .03)], 0); b = ndi.gaussian_filter1d(b, 8, axis=0, mode='nearest'); T = np.stack([ler(z1 - d).mean(-1) for d in (.004, .008, .014, .02)]); mau = np.abs(T - ndi.gaussian_filter1d(T, 25, axis=1, mode='nearest'))[:, 6:-6].max(); des = (ler(z1 - .008) - b).mean(-1).std()
        if mau < float(os.environ.get('MIN', 6)): continue      # só o que está mesmo roído; variação suave é sombra verdadeira
        n += 1; print(os.path.basename(q), p.index, me.materials[p.material_index].name, [round(c, 2) for c in p.center], 'dente', mau.round(2), 'desvio', des.round(1))
        if os.environ.get('VER'): continue
        for z in zz:
            g = max(0, (z - (z1 - FA)) / FA); w = min(1, g * 4); c = (1 - w) * ler(z) + w * b * (1 - .10 * g * g); x = (ss * M[0, 0] + z * M[1, 0] + M[2, 0]).astype(int).clip(0, H - 1); y = (ss * M[0, 1] + z * M[1, 1] + M[2, 1]).astype(int).clip(0, H - 1); I[y, x] = c
    print(q, n, 'faces'); 
    if n and not os.environ.get('VER'): Image.fromarray(I.clip(0, 255).astype('uint8')).save(q, lossless=True, quality=60, method=4)
sys.stdout.flush(); os._exit(0)
