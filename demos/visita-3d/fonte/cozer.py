#!/usr/bin/env python3
"""Prepara a visita interativa: limpa geometria, coze a luz (Cycles) e exporta.
Uso: cozer.py preparar|luz|pano <pasta de trabalho> <pasta de saída> [grupo|vista] [amostras] [resolução]"""
import sys, os, math, json, time, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np; from mathutils import Vector, Matrix; from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw
fase, W, S = sys.argv[1:4]; sc = None; K = 6.0          # K: irradiância máxima guardada (sRGB 8 bits)
import importlib; cena = importlib.import_module(os.environ.get('CENA', 'cena')); Y = hasattr(cena, 'DIA')      # CENA=cena_y: fração Y; sem nada: fração J
NAV = dict(x0=-.4, y0=.3, passo=.025, nx=0, ny=0)
SONDAS = {'sala': (2.75, -4.7, 1.35), 'quarto': (5.25, -4.75, 1.35), 'is': (6.15, -1.75, 1.35)}
if Y: SONDAS = cena.SONDAS
def por_grupo():
    g = {}
    for o in bpy.data.objects:
        if 'grupo' in o: g.setdefault(o['grupo'], []).append(o)
    return g
def tri(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def grava_webp(a, nome, q=90): Image.fromarray((np.clip(a, 0, 1) * 255 + np.random.default_rng(0).random(a.shape) - .5).clip(0, 255).astype('uint8')).save(f'{S}/{nome}.webp', quality=q, method=6)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a**(1 / 2.4) - .055)
def ciclos(am):
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = am; c.max_bounces = 10; c.diffuse_bounces = 7; c.sample_clamp_indirect = 10; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; sc.render.threads_mode = 'AUTO'

def tapar():
    """envolvente opaca, só para o cálculo: as faces invisíveis foram apagadas e sem isto entrava luz do céu pelas juntas"""
    if Y: return cena.tapar()
    bm = bmesh.new()
    caix = []                                                              # miolo dos perfis: sem ele o sol passava nas frestas entre aro e folha
    for a, b, m in ((2.17, 4.47, 3.17), (5.41, 7.21, 6.21)): caix += [(p, q, 7.815, 7.835, r, s) for p, q, r, s in ((a, a + .107, -.02, 2.19), (m - .087, m + .027, -.02, 2.19), (b - .052, b, -.02, 2.19), (a, m, 2.093, 2.19), (a, m, -.02, .107), (m, b, 2.148, 2.19), (m, b, -.02, .052))]
    caix += [(p, q, 7.905, 8.015, r, 2.6) for p, q, r in ((.30, 2.235, -.25), (4.405, 5.475, -.25), (7.145, 8.2, -.25), (2.235, 7.145, 2.135))] + [(1.985, 2.15, 8.03, 9.10, -.25, 2.6)]   # painel de fachada e parede lateral
    for x0, x1, y0, y1, z0, z1 in (*caix, (.30, 8.2, .30, 7.89, 2.42, 2.6), (.30, 8.2, .30, 7.89, -.25, -.02), (.30, 8.2, .30, .445, -.25, 2.6), (.30, .445, .30, 7.89, -.25, 2.6), (8.065, 8.2, .30, 7.89, -.25, 2.6),
                                   (.30, 2.165, 7.80, 7.89, -.25, 2.6), (4.475, 5.405, 7.80, 7.89, -.25, 2.6), (7.215, 8.2, 7.80, 7.89, -.25, 2.6), (2.165, 7.215, 7.80, 7.89, 2.19, 2.6)):   # fachada, menos os vãos
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = Vector((x0 + (v.co.x + .5) * (x1 - x0), -y1 + (v.co.y + .5) * (y1 - y0), z0 + (v.co.z + .5) * (z1 - z0)))
    me = bpy.data.meshes.new('tapa'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('tapa', me); bpy.context.scene.collection.objects.link(o)

NOITE = '_n' if os.environ.get('NOITE') else ''
def espelhar_sol():
    """SOL_ESPELHO=1: frações espelhadas (espelho.py). A cena continua a ser a da fração de origem, com o sol e o céu trocados de lado (nascente por poente);
    depois de espelhado o modelo, o sol fica na posição real"""
    if not os.environ.get('SOL_ESPELHO'): return
    k = 0
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': d = o.matrix_world.to_3x3() @ Vector((0, 0, 1)); d.x = -d.x; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); k += 1; print('sol espelhado, azimute', round(math.degrees(math.atan2(d.x, d.y)) % 360, 1))
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == 'TEX_SKY': n.sun_rotation = -n.sun_rotation; k += 1
    assert k == 2, k
FOCOS = cena.FOCOS                       # focos do projeto de eletricidade
def normais():
    """normais pesadas pela área: as faces planas ficam mesmo planas e só os bisels arredondam (reflexos e luz corretos)"""
    for k in ('casca', 'fixo', 'movel', 'fora'):
        o = bpy.data.objects['G_' + k]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        m = o.modifiers.new('n', 'WEIGHTED_NORMAL'); m.mode = 'FACE_AREA'; m.weight = 100; m.keep_sharp = True; bpy.ops.object.modifier_apply(modifier='n')
def amanhecer(fora=False):
    """dia só com luz natural (sol e céu), exposto para o interior; só a instalação sanitária, sem janela, fica com a luz acesa"""
    sc = bpy.context.scene; sc.cycles.sample_clamp_indirect = 4
    if Y: return cena.amanhecer(sc, fora)
    for o in bpy.data.objects:
        if o.type != 'LIGHT' or o.name.startswith('portal'): continue
        if o.data.type == 'SUN': o.data.energy *= 1 if fora else 2.6
        elif not (o.location.x > 4.9 and o.location.y > -2.4): o.hide_render = True
    if not fora:
        # reforço da luz das janelas (refletor de fotógrafo, invisível): o fundo da sala lê-se sem acender candeeiros
        for x, larg, e in ((3.2, 2.6, 78), (6.2, 1.7, 20)):
            l = bpy.data.lights.new('reforco', 'AREA'); l.shape = 'RECTANGLE'; l.size = larg; l.size_y = 1.9; l.energy = e; l.color = (1, .95, .87); o = bpy.data.objects.new('reforco', l); sc.collection.objects.link(o); o.location = (x, -7.42, 1.2); o.rotation_euler = (math.radians(90), 0, 0); o.visible_camera = o.visible_glossy = False
        nt = sc.world.node_tree; n = nt.nodes['Background']; n.inputs[1].default_value *= 7; de = n.inputs[0].links[0].from_socket; mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = (1.16, .97, .76)   # balanço de brancos de interior
        nt.links.new(de, mx.inputs[0]); nt.links.new(mx.outputs[0], n.inputs[0])
    for m in bpy.data.materials:
        if m.name.split('@')[0] == 'luz' and m.name != 'luz@is' and m.use_nodes:
            for b in m.node_tree.nodes:
                if b.type == 'BSDF_PRINCIPLED': b.inputs['Emission Strength'].default_value = 0
def anoitecer(rua=False, candeeiros=True):
    """céu noturno, sol apagado, focos de teto, candeeiro, apliques e fita LED acesos; candeeiros de rua e janelas das casas em frente"""
    sc = bpy.context.scene; w = bpy.data.worlds.new('noite'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .15, .30, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .05; sc.world = w
    for o in bpy.data.objects:
        if o.type != 'LIGHT': continue
        if o.data.type == 'SUN' or o.name.startswith(('teto', 'portal')): o.hide_render = True
        elif o.name.startswith('ponto'): o.data.color = (1, .85, .68); z = o.location.z; o.data.energy, o.data.shadow_soft_size = (15, .03) if z < 1.5 else (46, .15) if z < 2 else (7, .05)
    for o in [o for o in bpy.data.objects if o.name.startswith('ponto') and o.location.z < 1.5]:           # cabeceira: o cone é aberto em cima, por isso a luz só sai para baixo
        o.data.type = 'SPOT'; l = bpy.data.lights[o.data.name]; l.spot_size, l.spot_blend = math.radians(150), .35; o.rotation_euler = (0, math.radians(14), 0); print('cabeceira para baixo', o.name)
    def nova(t, e, p, cor=(1, .86, .70), **k):
        l = bpy.data.lights.new('noite', t); l.energy = e; l.color = cor; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new('noite', l); sc.collection.objects.link(o); o.location = p; return o
    if Y and not rua: cena.noturno(nova)
    elif not rua:
        for x, y, e in FOCOS: nova('SPOT', e, (x / 100, -y / 100, 2.40 - .03), spot_size=math.radians(105), spot_blend=.75, shadow_soft_size=.035)
    if not rua and not Y: nova('AREA', 9, (2.73, -1.0475, 1.592), shape='RECTANGLE', size=2.7, size_y=.02)          # fita de luz sob os móveis altos
    if not rua and not Y:                                                                                  # apliques do projeto
        for x, y, v in cena.PLP:
            f = lambda d: (x / 100 - d * (v == 'w'), -y / 100 + d * (v == 'n'), 1.75)
            nova('POINT', .28, f(.050), (1, .80, .58), shadow_soft_size=.012)                               # brilho no disco, à volta da esfera
            q = nova('AREA', 4.5, f(.056), shape='DISK', size=.33); q.rotation_euler = (0, math.pi / 2, 0) if v == 'w' else (math.pi / 2, 0, 0); q.visible_camera = False      # luz do disco para a passagem
        for x in cena.PLP_EXT:
            for s, e in ((1, 8), (-1, 22)): q = nova('SPOT', e, (x / 100, -cena.EXT / 100 - .045, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    if not rua and not Y: nova('POINT', 70, (2.29, -6.086, 1.875), shadow_soft_size=.03)                             # candeeiro de pé, dentro do refletor
    sc.cycles.sample_clamp_indirect = 2
    for x in (-24, -8, 11, 27) if candeeiros else (): nova('POINT', 260, (x, -18.6, 5.2 - 5.75 * Y), (1, .66, .36), shadow_soft_size=.12)
    for m in bpy.data.materials:
        if m.name.split('@')[0] == 'luz' and m.use_nodes:
            for b in m.node_tree.nodes:
                if b.type == 'BSDF_PRINCIPLED': b.inputs['Emission Strength'].default_value = 3
            # as cúpulas veem-se acesas mas não iluminam nem tapam: a luz vem das fontes acima (sem grão no cálculo)
            nt = m.node_tree; o = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); a = o.inputs['Surface'].links[0].from_socket; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader')
            nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(a, mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs['Surface']); m.cycles.emission_sampling = 'NONE'
    if rua:
        import random; r = random.Random(4); m = bpy.data.materials.new('acesa'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .62, .30, 1); b.inputs['Emission Strength'].default_value = 1.1
        for o in bpy.data.objects:
            if o.name.split('.')[0] == 'jan' and r.random() < .3: o.data.materials.clear(); o.data.materials.append(m)

if fase == 'preparar':
    bpy.ops.wm.open_mainfile(filepath=f'{W}/r/cena.blend'); sc = bpy.context.scene; g = por_grupo(); os.makedirs(S, exist_ok=True)
    # 1. mapa de circulação: projeção da geometria entre 0,16 e 1,75 m
    p = NAV['passo']; ox, oy, lx, ly = cena.NAV if Y else (-2.6, -9.3, 10.9, 9.0); nx, ny = int(lx / p), int(ly / p); im = Image.new('L', (nx, ny), 0); d = ImageDraw.Draw(im)
    for k in ('casca', 'fixo', 'movel', 'fora', 'vidro'):
        for o in g[k]:
            if o.name.startswith(('tapete', 'caix')) and o.bound_box[6][2] < .2: continue
            me = o.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
            for f in me.polygons:
                q = co[f.vertices]; 
                if q[:, 2].max() < .16 or q[:, 2].min() > 1.75: continue
                pts = [((x - ox) / p, (y - oy) / p) for x, y, _ in q]; d.polygon(pts, fill=1, outline=1)
    from scipy import ndimage as ndi
    ocu = np.array(im); livre = ndi.distance_transform_edt(ocu == 0) * p > .17; xi, yi = cena.INI if Y else (3.7, -5.4); ini = (int((xi - ox) / p), int((yi - oy) / p)); lab, _ = ndi.label(livre); Image.fromarray((livre[::-1] * 200 + ocu[::-1] * 55).astype('uint8')).save(f'{W}/nav.png'); assert livre[ini[1], ini[0]]; livre = np.isin(lab, [lab[ini[1], ini[0]], *(lab[int((y - oy) / p), int((x - ox) / p)] for x, y in getattr(cena, 'ILHAS', ()))])      # ILHAS: zonas sem passagem para as outras, como um terraço
    for n, (x, y) in (cena.CHEGADAS if Y else {'sala': (3.7, -5.4), 'cozinha': (2.7, -2.0), 'is': (6.0, -1.7), 'quarto': (5.2, -5.0)}).items(): print(n, bool(livre[int((y - oy) / p), int((x - ox) / p)]))
    json.dump(dict(x0=ox, y0=oy, passo=p, nx=nx, ny=ny, linhas=[''.join('1' if v else '0' for v in l) for l in livre], ele=cena.eletrico()), open(f'{S}/circulacao.json', 'w')); Image.fromarray((livre[::-1] * 200 + ocu[::-1] * 55).astype('uint8')).save(f'{W}/nav.png')
    # 2. simplificar malhas densas
    for k in ('fixo', 'movel', 'fora'):
        for o in g[k]:
            t = tri(o); lim = {'edredao': 9000, 'manta': 5000, 'cand': 6500, 'cortina': 5000, 'botoes': 4000}.get(o.name.split('.')[0], 2600 if k == 'movel' else 2200)
            if o['mat'] in ('folha', 'graminea', 'espiga', 'prata', 'alfazema') or o.name.startswith('balaustres') or t <= lim: continue
            m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = lim / t; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply({'object': o}, modifier='dec') if False else None
            dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    # 3. apagar faces que nunca se veem de uma posição possível
    vs, fs = [], []
    for k in ('casca', 'fixo', 'movel', 'fora'):
        for o in g[k]:
            if o['mat'] in ('folha', 'vidro', 'veu', 'graminea', 'espiga', 'prata', 'alfazema'): continue
            b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[b + i for i in f.vertices] for f in o.data.polygons]
    bvh = BVHTree.FromPolygons(vs, fs); r = random.Random(1); yy, xx = np.nonzero(livre); cams = []
    for i in r.sample(range(len(yy)), 420 if Y else 260): cams.append(Vector((ox + xx[i] * p, oy + yy[i] * p, r.uniform(1.35, 1.75))))
    cams += [Vector(c) for c in getattr(cena, 'CAMS_EXTRA', ())]                      # o que só se vê refletido nos espelhos grandes
    def ve(q, n):
        for c in cams:
            v = c - q; L = v.length; v /= L
            if v.dot(n) > .01 and bvh.ray_cast(q + n * .0015 + v * .001, v, L - .003)[0] is None: return True
        return False
    tot = ap = 0
    for k in ('casca', 'fixo', 'movel', 'fora'):
        for o in g[k]:
            if o['mat'] in ('folha', 'veu', 'cortina', 'graminea', 'espiga', 'prata', 'alfazema') or o.name.startswith(('arco', 'edredao', 'manta', 'fundo')): continue      # inteiros: o refletor não pode deixar passar luz e as dobras não podem abrir buracos
            bm = bmesh.new(); bm.from_mesh(o.data); mortas = []
            for f in bm.faces:
                a = f.calc_area(); tot += 1
                if a < .0004: continue
                e = f.verts; c = f.calc_center_median(); pts = [c]; n = 2 if a < .02 else 4 if a < .5 else 9
                if len(e) == 4:
                    A, B, C, D = (v.co for v in e); pts = [(A * (1 - u) + B * u) * (1 - w) + (D * (1 - u) + C * u) * w for u in np.linspace(.03, .97, n) for w in np.linspace(.03, .97, n)]
                else: pts += [c.lerp(v.co, .85) for v in e]
                if not any(ve(q, f.normal) for q in pts): mortas.append(f)
            ap += len(mortas); bmesh.ops.delete(bm, geom=mortas, context='FACES'); bm.to_mesh(o.data); bm.free()
    print('faces', tot, 'apagadas', ap)
    # 4. juntar por grupo; material@sonda; UV de luz
    for k in ('casca', 'fixo', 'movel', 'fora', 'vidro'):
        L = [o for o in g[k] if len(o.data.polygons)]
        for o in g[k]:
            if o not in L: bpy.data.objects.remove(o)
        for o in L:
            c = sum((Vector(b) for b in o.bound_box), Vector()) / 8; s = 'fora' if k == 'fora' else cena.interior(c.x * 100, -c.y * 100) if Y else 'is' if c.x > 4.8 and c.y > -2.12 else 'quarto' if c.x > 4.8 and c.y < -3.1 else 'sala'; m = o['mat']; n = f'{m}@{s}'
            mt = bpy.data.materials.get(n)
            if not mt: mt = bpy.data.materials[m].copy(); mt.name = n
            o.data = o.data.copy() if o.data.users > 1 else o.data
            if k == 'movel':
                l = o.data.uv_layers.new(name='LM')
                if o.name.startswith('cortina'):          # pano desdobrado: comprimento de arco x altura
                    v = [q.co for q in o.data.vertices]; nc = len(v) // 15; s_ = [0]
                    for i in range(1, nc): s_.append(s_[-1] + (v[i * 15 + 7] - v[i * 15 - 8]).length)
                    for q in o.data.loops: l.data[q.index].uv = (s_[q.vertex_index // 15], (q.vertex_index % 15) * .1693)
            o.data.materials.clear(); o.data.materials.append(mt)
        fol = [o for o in L if o['mat'] in ('folha', 'graminea', 'espiga', 'prata', 'alfazema')] if k == 'fora' and 'graminea' in cena.DEF else []; L = [o for o in L if o not in fol]
        bpy.ops.object.select_all(action='DESELECT')
        for o in L: o.select_set(True)
        bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = L[0]; o.name = 'G_' + k; o['grupo'] = k; me = o.data
        if k != 'vidro':
            lm = me.uv_layers.get('LM') or me.uv_layers.new(name='LM'); me.uv_layers.active = lm; pan = {i for i, m in enumerate(me.materials) if m.name.split('@')[0] in ('cortina', 'veu')}
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
            for f in me.polygons: f.select = f.material_index not in pan
            bpy.context.tool_settings.mesh_select_mode = (False, False, True); bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False)
            bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=(.0022 if k != 'movel' else .0016), margin_method='FRACTION', shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
            if fol:                                            # plantas da floreira: as folhas do mesmo cubo de 6 cm e com a mesma orientação partilham uma célula do mapa
                for q in fol: q.data.uv_layers.new(name='LM')
                bpy.ops.object.select_all(action='DESELECT')
                for q in (*fol, o): q.select_set(True)
                bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); me = o.data; lm = me.uv_layers['LM']; C = {}; F = []; fi = {i for i, m in enumerate(me.materials) if m.name.split('@')[0] in ('folha', 'graminea', 'espiga', 'prata', 'alfazema')}
                for f in me.polygons:
                    if f.material_index in fi: c, n = f.center, f.normal; q = (int(c.x // .06), int(c.y // .06), int(c.z // .06), int(np.argmax(np.abs(n))), n[int(np.argmax(np.abs(n)))] > 0); F.append((f, C.setdefault(q, len(C))))
                    else:
                        for i in f.loop_indices: lm.data[i].uv.y *= .58
                nx = int(math.ceil((len(C) / .40)**.5)); d = 1 / nx; print('ocupação das plantas: células', len(C), 'px @3072', round(3072 * d, 1)); assert .595 + math.ceil(len(C) / nx) * d <= 1
                for f, i in F:
                    x, y = (i % nx) * d, .595 + (i // nx) * d
                    for j, l in enumerate(f.loop_indices): a, b = ((.2, .2), (.8, .2), (.8, .8), (.2, .8))[j]; lm.data[l].uv = (x + a * d, y + b * d)
            me = o.data; lm = me.uv_layers['LM']; u = np.empty(len(me.loops) * 2); lm.data.foreach_get('uv', u); u = u.reshape(-1, 2); a3 = sum(f.area for f in me.polygons); a2 = 0
            for f in me.polygons: q = u[list(f.loop_indices)]; x, y = q.T; a2 += abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) / 2
            print(k, 'uv', u.min(0), u.max(0), 'tri', tri(o), 'area m2', round(a3), 'ocupação', round(a2, 2), 'px/m @2048', round(2048 * (a2 / a3)**.5))
    normais(); bpy.ops.wm.save_as_mainfile(filepath=f'{W}/r/pronta.blend')
    ex = {'folha': {'side': 2}, **{k: {'side': 2} for k in ('graminea', 'espiga', 'prata', 'alfazema')}, 'lencol': {'side': 2}, 'manta': {'side': 2}, 'papel': {'side': 2}, 'cortina': {'side': 2}, 'veu': {'side': 2, 'transparent': True, 'opacity': .74, 'depthWrite': False}, 'estore': {'side': 2}, 'luz': {'emissive': [5, 4.2, 3.2]}, 'vidro': {'transparent': True, 'opacity': .07, 'depthWrite': False}}
    usados = {m.name.split('@')[0] for m in bpy.data.materials if '@' in m.name}; json.dump({n: [d[0], d[1], d[3], d[4], d[5], ex.get(n, {})] for n, d in cena.DEF.items() if n in usados}, open(f'{S}/materiais.json', 'w'))
    from pathlib import Path; Path(f'{S}/tex').mkdir(exist_ok=True)
    for n in {t for u in usados for t in (cena.DEF[u][1], cena.DEF[u][5]) if t}: Image.open(f'{W}/tex/{n}.jpg').save(f'{S}/tex/{n}.webp', quality=82 if n.endswith('_n') else 86, method=6)
    # 5. GLB só com geometria (materiais e texturas são ligados na página)
    for m in bpy.data.materials: m.node_tree.nodes.clear() if '@' in m.name or m.name in ('espelho',) else None
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.name.startswith('G_') or o.name.startswith('espelho'): o.select_set(True); [o.data.uv_layers.__setattr__('active', o.data.uv_layers[0])]
    bpy.ops.export_scene.gltf(filepath=f'{W}/r/bruto.glb', use_selection=True, export_image_format='NONE', export_yup=True, export_apply=False, export_animations=False, export_tangents=False)
elif fase == 'luz':
    k, am, res = sys.argv[4], int(sys.argv[5]), int(sys.argv[6]); bpy.ops.wm.open_mainfile(filepath=f'{W}/r/pronta.blend'); sc = bpy.context.scene; espelhar_sol(); ciclos(am); tapar(); anoitecer(candeeiros=k == 'fora') if NOITE else amanhecer(k == 'fora'); o = bpy.data.objects['G_' + k]
    im = bpy.data.images.new('lm', res, res, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0)
    for m in o.data.materials:
        nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; nt.nodes.active = n
        for b in nt.nodes:
            if b.type == 'BSDF_PRINCIPLED':
                b.inputs['Metallic'].default_value = 0
                for l in list(b.inputs['Normal'].links): nt.links.remove(l)
                if m.name.split('@')[0] in ('cromado', 'inox', 'preto', 'bronze', 'luz'): b.inputs['Base Color'].default_value = (.5, .5, .5, 1)
    o.data.uv_layers.active = o.data.uv_layers['LM']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    t = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True); print(k, 'cozido', round(time.time() - t))
    a = np.array(im.pixels[:], dtype='float32').reshape(res, res, 4)[::-1]; np.save(f'{W}/r/lm_{k}{NOITE}.npy', a)
elif fase == 'pano':
    v, am, res = sys.argv[4], int(sys.argv[5]), int(sys.argv[6]); bpy.ops.wm.open_mainfile(filepath=f'{W}/r/' + ('cena' if v == 'fora' else 'pronta') + '.blend'); sc = bpy.context.scene; espelhar_sol(); ciclos(am); sc.cycles.use_denoising = True; anoitecer(v == 'fora') if NOITE else amanhecer(v == 'fora')
    if v == 'fora':
        for o in bpy.data.objects:
            if o.get('grupo', 'longe') != 'longe' or o.type == 'LIGHT' and o.data.type == 'AREA': o.hide_render = True
    else: tapar()
    cam = bpy.data.objects.new('pc', bpy.data.cameras.new('pc')); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (cena.FORA if Y else (3.5, -8.4, 1.5)) if v == 'fora' else SONDAS[v]; cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'; cam.data.clip_start = .02
    sc.render.resolution_x, sc.render.resolution_y = res, res // 2; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = f'{W}/r/pano_{v}.exr'; t = time.time(); bpy.ops.render.render(write_still=True); print(v, round(time.time() - t))
    im = bpy.data.images.load(f'{W}/r/pano_{v}.exr'); a = np.array(im.pixels[:]).reshape(res // 2, res, im.channels)[::-1, :, :3]; print(v, 'mediana', np.median(a), 'p99', np.percentile(a, 99)); a = np.roll(a, -res // 4, axis=1); grava_webp(srgb(a / K), 'pano_' + v + NOITE, 86)
sys.stdout.flush(); os._exit(0)
