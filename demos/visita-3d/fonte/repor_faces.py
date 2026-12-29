"""Repõe faces apagadas por engano em 'cozer.py preparar' (só visíveis por frestas): procura-as com muitos mais pontos de vista e junta-as ao modelo com a luz da superfície igual mais próxima.
Os mapas de luz não mudam, por isso não é preciso voltar a calcular. Uso: repor_faces.py <trabalho> <circulacao.json>   (grava r/bruto.glb e r/pronta2.blend)"""
import sys, os, json, math, random, numpy as np, bpy, bmesh; from PIL import Image; from mathutils import Vector; from mathutils.bvhtree import BVHTree
W, J = sys.argv[1:3]; nav = json.load(open(J)); p = nav['passo']; r = random.Random(7); livres = [(nav['x0'] + (i + .5) * p, nav['y0'] + (j + .5) * p) for j, l in enumerate(nav['linhas']) for i, v in enumerate(l) if v == '1']
bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend'); K = ('casca', 'fixo'); chave = lambda c, n: (*(round(v * 500) for v in c), *(round(v * 5) for v in n)); vivas = set()
for k in K:
    for f in bpy.data.objects['G_' + k].data.polygons:
        for d in np.ndindex(3, 3, 3): vivas.add(tuple(a + b - 1 for a, b in zip(chave(f.center, f.normal)[:3], d)) + chave(f.center, f.normal)[3:])
import importlib; cena = importlib.import_module(os.environ['CENA'])
bpy.ops.wm.open_mainfile(filepath=f'{W}/r/cena.blend'); vs, fs, mortas = [], [], []
for o in bpy.data.objects:
    if o.type != 'MESH' or o.get('grupo') not in ('casca', 'fixo', 'movel') or o['mat'] in ('folha', 'vidro', 'veu'): continue
    b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[b + i for i in f.vertices] for f in o.data.polygons]
    if o['grupo'] in K:
        c = sum((Vector(q) for q in o.bound_box), Vector()) / 8; uv = o.data.uv_layers.get('UVMap')
        mortas += [(o['grupo'], f"{o['mat']}@{cena.interior(c.x * 100, -c.y * 100)}", [o.data.vertices[i].co.copy() for i in f.vertices], f.normal.copy(), [uv.data[i].uv[:] for i in f.loop_indices], o.name) for f in o.data.polygons if f.area > .0015 and len(f.vertices) == 4 and chave(f.center, f.normal) not in vivas]
bvh = BVHTree.FromPolygons(vs, fs); print('apagadas', len(mortas)); R = []
for g, m, q, n, uv, nome in mortas:
    A, B, C, D = q; k = 0
    if g == 'casca' or nome.startswith(('corpo', 'rodacoz')): R.append((g, m, q, n, uv)); continue          # paredes e corpos dos armários: todas, sem depender da amostragem
    for _ in range(900):
        u, w = r.random(), r.random(); P = (A * (1 - u) + B * u) * (1 - w) + (D * (1 - u) + C * u) * w; x, y = r.choice(livres); v = Vector((x, y, 1.58)) - P; L = v.length; v /= L
        if v.dot(n) > .004 and bvh.ray_cast(P + n * .0012 + v * .0008, v, L)[0] is None: k += 1
    if k: R.append((g, m, q, n, uv))
if os.environ.get('SO_REMATES'): R = []      # visita já entregue: junta só os remates, sem mexer no resto
PL = {}
for g, m, n, q, *pl in getattr(cena, 'REMATES', ()):     # remates finos por cima de folgas entre peças: grupo, material@divisão, normal, quatro cantos em metros e, se preciso, o ponto do mesmo grupo de onde copiar a luz
    q = [Vector(v) for v in q]; n = Vector(n); q = q if (q[1] - q[0]).cross(q[2] - q[0]).dot(n) > 0 else q[::-1]; R.append((g, m, q, n, [(v.y if abs(n.x) > .5 else v.x, v.z) for v in q])); PL[len(R) - 1] = pl[0] if pl else None
def recuar(me, n1, d=.02):
    """faces escondidas dentro das paredes que acabam mesmo à superfície: vistas de frente, a ponta aparecia como um tracejado escuro na junta. Recua essa ponta 2 cm para dentro da parede, com a luz e a textura a acompanhar. n1: primeira face reposta; nas que já lá estavam o recuo pára antes da parede à vista que faz canto com elas, senão abria uma fenda"""
    V = [f for f in me.polygons if abs(f.normal.z) < .1 and len(f.vertices) == 4 and max(abs(f.normal.x), abs(f.normal.y)) > .999]; D = {}; uvs = [l.data for l in me.uv_layers]; muda = {}
    for f in V: c = [me.vertices[i].co for i in f.vertices]; e = 0 if abs(f.normal.x) > .5 else 1; D[f.index] = (e, f.normal[e], c[0][e], min(q[1 - e] for q in c), max(q[1 - e] for q in c), min(q.z for q in c), max(q.z for q in c))
    for f in V:
        e, nf, p, a, b, z0, z1 = D[f.index]
        if b - a < .05: continue
        for pt, dentro in ((a, 1), (b, -1)):             # ponta da face e sentido em que ela se estende
            K = [dentro * (q[2] - pt) for i, q in D.items() if i < n1 and q[0] == 1 - e and q[1] * dentro > 0 and 5e-4 < dentro * (q[2] - pt) < d + .004 and q[5] < z1 - .05 and q[6] > z0 + .05 and q[3] < p + 5e-4 and q[4] > p - 5e-4] if f.index < n1 else []; r = min([d] + [k - .002 for k in K])
            if r < .002: continue
            L = [q for q in D.values() if q[0] == 1 - e and abs(q[2] - pt) < 5e-4 and q[1] * dentro < 0 and q[5] < z0 + .01 and q[6] > z1 - .01]
            if any(q[3] < p - .001 and q[4] > p - 5e-4 for q in L) and any(q[4] > p + .001 and q[3] < p + 5e-4 for q in L): muda.setdefault(f.index, []).append((1 - e, pt, a, b, dentro, r))
    if not muda: return 0
    novo = {}
    for i, L in muda.items():
        f = me.polygons[i]; ax = L[0][0]; a, b = L[0][2:4]; na = a + max([q[5] for q in L if q[4] == 1], default=0); nb = b - max([q[5] for q in L if q[4] == -1], default=0); c = {v: me.vertices[v].co.copy() for v in f.vertices}; M = np.array([[*c[v], 1] for v in f.vertices])
        U = [np.linalg.lstsq(M, np.array([u[j].uv[:] for j in f.loop_indices]), rcond=1e-6)[0] for u in uvs]; T = []
        for v in f.vertices: q = c[v]; q[ax] = na if abs(q[ax] - a) < 1e-4 else nb; T.append(q)
        for j, q in zip(f.loop_indices, T):
            for u, m in zip(uvs, U): u[j].uv = np.r_[q[:], 1] @ m
        novo[i] = T
    n0 = len(me.vertices); me.vertices.add(4 * len(novo)); k = n0
    for i, T in novo.items():
        for j, q in zip(me.polygons[i].loop_indices, T): me.vertices[k].co = q; me.loops[j].vertex_index = k; k += 1
    me.update(calc_edges=True); return len(novo)
def emprestar(me, n1, I, lm):
    """topos de parede escuros que afloram numa junta (por cima de portas, tiras de 1 a 2 cm nos cantos): ficam com a luz da parede à vista mais próxima, senão a junta aparecia tracejada"""
    T = len(I); D = {}; alvo = {}; amostra = lambda u: I[int(np.clip((1 - u[1]) * T, 0, T - 1)), int(np.clip(u[0] * T, 0, T - 1))]
    for f in me.polygons:
        if abs(f.normal.z) > .1 or len(f.vertices) != 4 or max(abs(f.normal.x), abs(f.normal.y)) < .999: continue
        c = [me.vertices[i].co for i in f.vertices]; e = 0 if abs(f.normal.x) > .5 else 1; D[f.index] = (e, f.normal[e], c[0][e], min(q[1 - e] for q in c), max(q[1 - e] for q in c), min(q.z for q in c), max(q.z for q in c))
    P = lambda e, p, u, z: Vector((p, u, z)) if e == 0 else Vector((u, p, z))
    for i, (e, _, p, a, b, z0, z1) in D.items():
        L = np.array([lm[j].uv[:] for j in me.polygons[i].loop_indices]); m = L.mean(0)
        if np.median([amostra(m + (q - m) * h) for q in L for h in (0, .3, .6, .9)]) > 90: continue
        if b - a < .03: alvo[i] = P(e, p, (a + b) / 2, 1.2); continue
        for pt, dentro in ((a, 1), (b, -1)):
            L = [q for q in D.values() if q[0] == 1 - e and abs(q[2] - pt) < 5e-4 and q[1] * dentro < 0 and min(q[6], z1) - max(q[5], z0) > .05]
            if b - a < .45 and any(q[3] < p - .001 and q[4] > p - 5e-4 for q in L) and any(q[4] > p + .001 and q[3] < p + 5e-4 for q in L): alvo[i] = P(e, p, pt, 2.25)
    for i, c in alvo.items():
        op = []
        for g, (e, _, p, a, b, z0, z1) in D.items():
            if g >= n1 or g in alvo or b - a < .12 or z1 - z0 < .12: continue
            q = P(e, p, min(max(c[1 - e], a + .04), b - .04), min(max(c.z, z0 + .04), z1 - .04)); op.append(((q - c).length, g, q))
        for d, g, q in sorted(op, key=lambda o: o[0])[:12]:
            fc = me.polygons[g]; v = np.array([me.vertices[j].co[:] for j in fc.vertices]); u = np.array([lm[j].uv[:] for j in fc.loop_indices]); m = np.r_[np.array(q[:]) - v[0], 1] @ np.linalg.lstsq(np.c_[v - v[0], np.ones(4)], u, rcond=1e-5)[0]
            if d < .6 and amostra(m) > 110:
                for j in me.polygons[i].loop_indices: lm[j].uv = m
                break
    return len(alvo)
bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend')
for k in K:
    o = bpy.data.objects['G_' + k]; me = o.data; mats = [m.name for m in me.materials]; lm = me.uv_layers['LM'].data; novas = []; I = np.asarray(Image.open(f'{W}/m_dia/luz_{k}.webp').convert('L')); T = len(I); uvm = {f.index: np.mean([lm[i].uv[:] for i in f.loop_indices], 0) for f in me.polygons if f.area > .0004}
    claro = {i for i, u in uvm.items() if I[min(T - 1, int((1 - u[1]) * T)), min(T - 1, int(u[0] * T))] > 70}      # só copia luz de superfícies à vista
    for iR, (g, m, q, n, uv) in enumerate(R):
        if g != k: continue
        if PL.get(iR):
            pt = Vector(PL[iR]); ok, p, _, fi = o.closest_point_on_mesh(pt); fc = me.polygons[fi]; v = np.array([me.vertices[i].co[:] for i in fc.vertices]); u = np.array([lm[i].uv[:] for i in fc.loop_indices])
            t = np.r_[np.array(p[:]) - v[0], 1] @ np.linalg.lstsq(np.c_[v - v[0], np.ones(len(v))], u, rcond=1e-5)[0]; novas.append((q, uv, next(i for i, x in enumerate(mats) if x == m), t)); continue
        c = sum(q, Vector()) / 4; ok = [f for f in me.polygons if mats[f.material_index].split('@')[0] == m.split('@')[0] and f.area > .02 and f.index in claro] or [f for f in me.polygons if mats[f.material_index].split('@')[0] == m.split('@')[0]]
        f = min(ok, key=lambda f: (f.center - c).length + (0 if mats[f.material_index] == m else 2) + (0 if f.normal.dot(n) > .9 else .6)); novas.append((q, uv, f.material_index, np.mean([lm[i].uv[:] for i in f.loop_indices], 0)))
    for a_, b_ in getattr(cena, 'LUZ_IGUAL', {}).items() if k == 'casca' else ():          # tiras estreitas quase tapadas: luz uniforme, igual à do meio da face vizinha
        l = np.mean([lm[i].uv[:] for i in me.polygons[b_].loop_indices], 0); [lm[i].uv.__setitem__(slice(0, 2), l) for i in me.polygons[a_].loop_indices]; print('luz igual', a_, b_, I[int((1 - l[1]) * T), int(l[0] * T)])
    n1 = len(me.polygons); bm = bmesh.new(); bm.from_mesh(me); a, b = bm.loops.layers.uv['UVMap'], bm.loops.layers.uv['LM']
    for q, uv, mi, l in novas:
        F = bm.faces.new([bm.verts.new(v) for v in q]); F.material_index = mi
        for lp, t in zip(F.loops, uv): lp[a].uv = t; lp[b].uv = l
    bm.to_mesh(me); bm.free(); print(k, 'repostas', len(novas))
    if k == 'casca': print('faces recuadas', recuar(me, n1)); print('luz igual à do lado', emprestar(me, n1, I, me.uv_layers['LM'].data))
me = bpy.data.objects['G_movel'].data      # telas dos quadros: 2 mm à frente da moldura, senão as duas superfícies misturam-se quando vistas de lado
for f in me.polygons:
    if me.materials[f.material_index].name.startswith(('quadro_x', 'quadro_w', 'quadro_a')) and f.area > 1:
        n = f.normal.copy()
        for i in f.vertices: me.vertices[i].co += n * .002
bpy.ops.wm.save_as_mainfile(filepath=f'{W}/r/pronta2.blend', copy=True)
for m in bpy.data.materials:
    if ('@' in m.name or m.name == 'espelho') and m.node_tree: m.node_tree.nodes.clear()
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith(('G_', 'espelho')): o.select_set(True); o.data.uv_layers.active = o.data.uv_layers[0]
bpy.ops.export_scene.gltf(filepath=f'{W}/r/bruto.glb', use_selection=True, export_image_format='NONE', export_yup=True, export_apply=False, export_animations=False, export_tangents=False); sys.stdout.flush(); os._exit(0)
