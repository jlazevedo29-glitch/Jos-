#!/usr/bin/env python3
"""Fração J (T1, piso 1) em 3D, a partir da planta DWG (site/assets/plantas/J.svg, coordenadas em cm).
Eixos: X = x da planta; Y = -y da planta (norte = +Y); Z = altura. Metros.
Módulo usado por render.py e cozer.py: chama construir(pasta_texturas)."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler, noise
import numpy as np
H = 2.40                                     # pé-direito indicado pelo cliente
MATS, TEX = {}, ''
random.seed(5); RN = np.random.default_rng(5)

# ---------------------------------------------------------------- materiais: nome -> (cor, textura, m por repetição, rugosidade, metal, normal)
DEF = {
 'parede':   ((.86,.81,.735), None, 1, .85, 0, None), 'teto': ((.88,.85,.80), None, 1, .9, 0, None),
 'greige':   ((.604,.558,.485), None, 1, .5, 0, None),      # lacado mate bege/greige: armários da cozinha e roupeiros (amostra do cliente)
 'lacado':   ((.86,.81,.735), None, 1, .38, 0, None), 'soalho': (None,'soalho',(1.84,3.66),.42,0,'soalho_n'),
 'carvalho': (None,'carvalho',(.9,1.4),.48,0,None), 'branco': ((.84,.83,.80),None,1,.42,0,None),
 'pedra':  (None,'pedra',(1.6,1.6),.62,0,None), 'estremoz': (None,'estremoz',(1.2,1.2),.45,0,None),
 'specks':   (None,'specks',(1.2,1.2),.45,0,None), 'flowstone': (None,'flowstone',(.9,.9),.5,0,None),
 'carrara': (None,'estremoz',(.9,.9),.22,0,None),            # base do candeeiro de pé
 'bronze':   ((.105,.075,.052),None,1,.38,.55,None), 'cromado': ((.86,.86,.86),None,1,.09,1,None),
 'inox':     ((.55,.54,.52),None,1,.28,1,None), 'preto': ((.012,.012,.013),None,1,.12,0,None),
 'ceramica': ((.88,.87,.85),None,1,.12,0,None), 'junta': ((.05,.045,.04),None,1,.8,0,None),
 'sofa':     ((.93,.86,.75),'boucle',(.42,.42),.95,0,'boucle_n'), 'linho': ((.86,.80,.70),'linho',(.34,.34),.92,0,'linho_n'),
 'lencol':   ((.93,.90,.85),'linho',(.30,.30),.9,0,'linho_n'), 'barro': ((.60,.30,.18),'linho',(.30,.30),.92,0,'linho_n'),
 'areia':    ((.66,.53,.40),'linho',(.30,.30),.92,0,'linho_n'), 'tapete': (None,'tapete',(.42,.42),1,0,'tapete_n'),
 'nogueira': ((.50,.40,.33),'carvalho',(.7,1.1),.45,0,None), 'latao': ((.60,.40,.17),None,1,.25,1,None), 'cera': ((.30,.11,.03),None,1,.1,0,None), 'manta': ((.55,.46,.37),'linho',(.3,.3),.95,0,'linho_n'), 'laranja': ((.80,.27,.03),None,1,.5,0,None), 'flor': ((.62,.27,.22),None,1,.8,0,None),
 'cortina': ((.80,.73,.62),'linho',(.2,.2),.95,0,None), 'veu': ((.92,.88,.80),'linho',(.12,.12),.95,0,None),
 'madeira':  ((1,.97,.93),'carvalho',(.7,1.1),.45,0,None), 'terracota': (None,'terracota',(.5,.5),.8,0,None),
 'folha':    ((.085,.135,.05),None,1,.5,0,None), 'terra': ((.05,.035,.025),None,1,1,0,None), 'ramo': ((.17,.115,.075),None,1,.85,0,None),
 'betao':    (None,'betao',(1.6,1.6),.85,0,None), 'disco': ((.80,.66,.52),'linho',(.3,.3),.9,0,None), 'cobre': ((.62,.33,.17),None,1,.32,1,None), 'aparelho': ((.86,.855,.84),None,1,.35,0,None), 'gravado': ((.42,.41,.39),None,1,.6,0,None), 'alveolo': ((.66,.655,.64),None,1,.45,0,None), 'quadro': (None,'quadro','uv',.8,0,None), 'papel': ((.88,.84,.76),None,1,.9,0,None),
 'livro1':   ((.42,.20,.13),None,1,.7,0,None), 'livro2': ((.72,.66,.56),None,1,.7,0,None), 'livro3': ((.16,.19,.17),None,1,.7,0,None),
 'estore':   ((.80,.74,.63),'linho',(.12,.12),.95,0,None),
 'relva': ((.10,.13,.05),None,1,1,0,None), 'asfalto': ((.13,.125,.12),None,1,.9,0,None), 'telha': ((.42,.17,.09),None,1,.9,0,None), 'cal': ((.80,.78,.74),None,1,.9,0,None), 'creme': ((.72,.62,.47),None,1,.9,0,None),
 'vidroe': ((.03,.04,.05),None,1,.1,0,None), 'arvore': ((.10,.15,.045),None,1,.7,0,None), 'colina0': ((.14,.19,.13),None,1,1,0,None), 'colina1': ((.27,.34,.37),None,1,1,0,None),
 'espelho':  ((.95,.95,.95),None,1,.0,1,None), 'vidro': ((1,1,1),None,1,0,0,None), 'luz': ((1,.93,.82),None,1,.5,0,None),
}
def mat(n):
    if n in MATS: return MATS[n]
    cor, tex, esc, rug, met, nor = DEF[n]; m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = met
    if cor: b.inputs['Base Color'].default_value = (*cor, 1)
    if tex:
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f'{TEX}/{tex}.jpg', check_existing=True)
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; nt.links.new(uv.outputs[0], im.inputs[0])
        if cor:
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
            nt.links.new(im.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*cor, 1); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        else: nt.links.new(im.outputs[0], b.inputs['Base Color'])
        if nor:
            i2 = nt.nodes.new('ShaderNodeTexImage'); i2.image = bpy.data.images.load(f'{TEX}/{nor}.jpg', check_existing=True); i2.image.colorspace_settings.name = 'Non-Color'
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; nm.inputs[0].default_value = .8
            nt.links.new(uv.outputs[0], i2.inputs[0]); nt.links.new(i2.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    if n == 'vidro':
        nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); gl = nt.nodes.new('ShaderNodeBsdfGlossy')
        gl.inputs['Roughness'].default_value = 0; fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.4; lp = nt.nodes.new('ShaderNodeLightPath'); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
        nt.links.new(fr.outputs[0], mu.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'], mu.inputs[1]); nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    if n == 'luz': b.inputs['Emission Color'].default_value = (1, .78, .52, 1); b.inputs['Emission Strength'].default_value = 5
    if n in ('papel', 'estore', 'cortina', 'veu'):                 # deixam passar luz
        tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (.9, .82, .68, 1); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .45
        o = nt.nodes['Material Output']; nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
        mx.inputs[0].default_value = {'cortina': .22, 'veu': .6}.get(n, .45)
        if n == 'veu': tp = nt.nodes.new('ShaderNodeBsdfTransparent'); m2 = nt.nodes.new('ShaderNodeMixShader'); m2.inputs[0].default_value = .30; nt.links.new(mx.outputs[0], m2.inputs[1]); nt.links.new(tp.outputs[0], m2.inputs[2]); nt.links.new(m2.outputs[0], o.inputs[0])
    MATS[n] = m; return m

# ---------------------------------------------------------------- utilitários de geometria
GRUPOS = {'casca': [], 'fixo': [], 'movel': [], 'fora': [], 'vidro': [], 'especial': []}
G = ['casca']
def novo(nome, bm, m, suave=False, uvs=None):
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o)
    me.materials.append(mat(m)); o['mat'] = m
    if suave:
        for p in me.polygons: p.use_smooth = True
    GRUPOS[G[0]].append(o); return o
def modif(o, tipo, **k):
    m = o.modifiers.new(tipo, tipo)
    for a, v in k.items(): setattr(m, a, v)
    return m
def aplicar(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o
def caixa(nome, x0, x1, y0, y1, z0, z1, m, bisel=0, seg=2, grupo=None):
    """x,y em cm da planta (y para sul); z em m"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    sx, sy, sz = (x1 - x0) / 100, (y1 - y0) / 100, z1 - z0
    for v in bm.verts: v.co = Vector((x0 / 100 + (v.co.x + .5) * sx, -y1 / 100 + (v.co.y + .5) * sy, z0 + (v.co.z + .5) * sz))
    if bisel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bisel, sx * .49, sy * .49, sz * .49), segments=seg, affect='EDGES', profile=.5)
    g = G[0]
    if grupo: G[0] = grupo
    o = novo(nome, bm, m, bool(bisel)); G[0] = g
    if bisel: o.data.set_sharp_from_angle(angle=math.radians(50)) if seg < 3 else None
    return o
def cil(nome, x, y, z0, z1, r, m, r2=None, seg=32, bisel=0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=z1 - z0)
    bmesh.ops.translate(bm, vec=(x / 100, -y / 100, (z0 + z1) / 2), verts=bm.verts)
    if bisel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-5], offset=bisel, segments=3, affect='EDGES', profile=.5)
    o = novo(nome, bm, m, True); o.data.set_sharp_from_angle(angle=math.radians(40)); return o
def torno(nome, x, y, perfil, m, seg=48, z=0):       # superfície de revolução: [(raio, z)]
    bm = bmesh.new(); an = [[bm.verts.new((x / 100 + r * math.cos(2 * math.pi * i / seg), -y / 100 + r * math.sin(2 * math.pi * i / seg), z + h)) for i in range(seg)] for r, h in perfil]
    for a, b in zip(an, an[1:]):
        for i in range(seg):
            try: bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return novo(nome, bm, m, True)
def tubo(nome, pts, r, m, fechado=False, res=8, suave=True):
    """pts em metros (X,Y,Z)"""
    cu = bpy.data.curves.new(nome, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True; cu.resolution_u = res
    s = cu.splines.new('NURBS' if suave else 'POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = fechado
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    if suave: s.order_u = 3; s.use_endpoint_u = not fechado
    tmp = bpy.data.objects.new('tmp', cu); bpy.context.collection.objects.link(tmp); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); bpy.data.objects.remove(tmp)
    bm = bmesh.new(); bm.from_mesh(me); return novo(nome, bm, m, True)
def almofada(nome, c, dim, m, rot=(0, 0, 0), exp=2.6, n=26, rugas=.012):
    """almofada: dois lados abaulados que se unem numa costura. dim=(largura, altura, espessura)"""
    bm = bmesh.new(); L, A, E_ = dim; sem = RN.uniform(0, 50); M = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4(); vs = {}
    for s in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = 2 * i / n - 1, 2 * j / n - 1; borda = i in (0, n) or j in (0, n)
                if borda and s == -1: vs[s, i, j] = vs[1, i, j]; continue
                e = max(0, (1 - abs(u)**exp) * (1 - abs(v)**exp))**.5
                pu, pv = u * (1 - .07 * (1 - abs(v)**3) * abs(u)**6 * 0 - .05 * v * v * 0), v
                puxa = 1 - .06 * (1 - v * v) * abs(u)**4, 1 - .06 * (1 - u * u) * abs(v)**4
                r = noise.noise(Vector((u * 2.2 + sem, v * 2.2, s))) * rugas * e * 1.6
                vs[s, i, j] = bm.verts.new(M @ Vector((pu * puxa[0] * L / 2, pv * puxa[1] * A / 2, s * (E_ / 2 * e + r) if not borda else 0)))
        for i in range(n):
            for j in range(n):
                f = [vs[s, i, j], vs[s, i + 1, j], vs[s, i + 1, j + 1], vs[s, i, j + 1]]; bm.faces.new(f if s == 1 else f[::-1])
    return novo(nome, bm, m, True)
def macio(nome, x0, x1, y0, y1, z0, z1, m, raio=.05, barriga=.015):
    """bloco estofado: arestas redondas e faces ligeiramente abauladas"""
    o = caixa(nome, x0, x1, y0, y1, z0, z1, m, raio, 4); c = Vector(((x0 + x1) / 200, -(y0 + y1) / 200, (z0 + z1) / 2)); d = Vector(((x1 - x0) / 200, (y1 - y0) / 200, (z1 - z0) / 2))
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .08], cuts=9, use_grid_fill=True); sem = RN.uniform(0, 50)
    for v in bm.verts:
        q = v.co - c; u = [max(-1, min(1, q[i] / d[i])) for i in range(3)]
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3; v.co[i] += u[i] * abs(u[i])**3 * (1 - u[j]**2) * (1 - u[k]**2) * barriga
        v.co += Vector((0, 0, noise.noise(v.co * 5 + Vector((sem, 0, 0))) * .004))
    bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    return o
def pano(nome, x0, x1, y0, y1, z, colisores, m, n=90, rot=0, quadros=45, rigidez=.4, solto=1.0):
    """tecido simulado (física de tecido) que cai sobre os colisores"""
    bm = bmesh.new(); nx = n; ny = max(8, int(n * (y1 - y0) / (x1 - x0))); g = [[None] * (ny + 1) for _ in range(nx + 1)]; cx, cy = (x0 + x1) / 200, -(y0 + y1) / 200; cr, sr = math.cos(rot), math.sin(rot)
    for i in range(nx + 1):
        for j in range(ny + 1):
            u, v = (x1 - x0) / 100 * (i / nx - .5), (y1 - y0) / 100 * (j / ny - .5)
            g[i][j] = bm.verts.new((cx + u * cr - v * sr, cy + u * sr + v * cr, z + .015 * noise.noise(Vector((u * 3, v * 3, 1.7))) * solto))
    for i in range(nx):
        for j in range(ny): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    o = novo(nome, bm, m, True); cols = []
    for c in colisores: c.modifiers.new('col', 'COLLISION'); c.collision.thickness_outer = .008; c.collision.cloth_friction = 12; cols.append(c)
    md = o.modifiers.new('pano', 'CLOTH'); s = md.settings; s.quality = 6; s.mass = .35; s.tension_stiffness = s.compression_stiffness = 18; s.shear_stiffness = 8; s.bending_stiffness = rigidez; s.air_damping = 2
    md.collision_settings.distance_min = .006; md.collision_settings.use_self_collision = False; md.point_cache.frame_end = quadros
    sc = bpy.context.scene
    for f in range(1, quadros + 1): sc.frame_set(f)
    aplicar(o)
    for c in cols: c.modifiers.remove(c.modifiers['col'])
    sc.frame_set(1); modif(o, 'SOLIDIFY', thickness=.012, offset=1); modif(o, 'SUBSURF', levels=1); aplicar(o)
    for p in o.data.polygons: p.use_smooth = True
    return o
def uv_metros(o):
    """UV à escala real, por eixo dominante, com o veio ao alto"""
    me = o.data; n = o['mat']; esc = DEF[n][2]; uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); me.uv_layers.active = uv
    if esc == 'uv': return
    ex, ey = (esc, esc) if not isinstance(esc, tuple) else esc; deit = o.get('veio', 0); des = o.get('desl', 0)
    for p in me.polygons:
        a = max(range(3), key=lambda i: abs(p.normal[i]))
        for l in p.loop_indices:
            c = me.vertices[me.loops[l].vertex_index].co; u, v = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[a]
            if deit: u, v = v, u
            uv.data[l].uv = ((u + des) / ex, (v + des * 1.7) / ey)

# ---------------------------------------------------------------- arquitetura
# frente segundo o projeto de execução: planta 103, floreiras 207/209, vãos 401/402/406/410 (VE 07 e VE 03), tapa-vistas 1001/1011
VAOS = ((217, 447, 317), (541, 721, 621))   # x0, x1, montante entre a folha de abrir (à esquerda) e a fixa
EXT = 802; PADV = 2.16                      # face exterior do painel de betão de 12 cm; teto do vão
def arquitetura():
    G[0] = 'casca'; P = 'parede'
    def parede(x0, x1, y0, y1, z0=-.01, z1=H + .01, m=P): return caixa('parede', x0, x1, y0, y1, z0, z1, m)
    parede(45, 806, 46, 76.5)                                        # norte
    parede(45, 75.7, 76.5, 166); parede(45, 75.7, 271, 790); parede(45, 75.7, 166, 271, 2.12)   # poente + vão da entrada
    parede(776, 806, 76.5, 790)                                      # nascente
    parede(471.3, 484, 76.5, 216); parede(471.3, 484, 307.5, 790)    # sala / quarto
    parede(484, 489, 202, 218); parede(580, 598, 202, 218); parede(489, 580, 202, 218, 2.12)    # porta IS
    parede(584.4, 598, 218, 307.5); parede(598, 776, 243.5, 261)
    parede(484, 489, 307.5, 320); parede(580, 598, 307.5, 320); parede(489, 580, 307.5, 320, 2.12)
    for a, b in ((75.7, 217), (484, 541), (721, 776)): parede(a, b, 754, 790)                   # fachada
    parede(447, 471.3, 776, 790); parede(447, 471.3, 754, 776, PADV); parede(217, 447, 754, 790, PADV); parede(541, 721, 754, 790, PADV)
    caixa('teto', 45, 806, 46, 790, H, H + .12, 'teto')
    caixa('soalho', 45, 477, 46, 790, -.1, 0, 'soalho'); caixa('soalho', 477, 598, 202, 313, -.1, 0, 'soalho'); caixa('soalho', 477, 806, 313, 790, -.1, 0, 'soalho'); caixa('flow', 484, 806, 46, 202, -.1, 0, 'specks'); caixa('flow', 598, 776, 202, 243.5, -.1, 0, 'specks')
    # revestimento cerâmico da IS (Specks), 1 cm à frente da parede
    for a in ((485, 776, 76.5, 77.6), (484, 485.1, 77.6, 202), (774.9, 776, 77.6, 243.5), (598, 774.9, 242.4, 243.5), (598, 599.1, 202, 242.4), (583, 598, 200.9, 202), (485.1, 486, 200.9, 202)): caixa('specks', *a, -.01, H + .01, 'specks')
    caixa('specks', 486, 583, 200.9, 202, 2.15, H + .01, 'specks')
    # rodapés 70 x 12 mm à cor da parede
    G[0] = 'fixo'
    for a in ((75.7, 76.9, 424, 754), (75.7, 217, 752.8, 754), (217, 218.2, 754, 776), (470.1, 471.3, 307.5, 776), (470.1, 471.3, 137, 216), (75.7, 76.9, 137, 158), (447, 470, 774.8, 776),
              (484, 485.2, 320, 754), (484, 541, 752.8, 754), (721, 776, 752.8, 754), (774.8, 776, 440, 754), (583.2, 584.4, 226, 300), (586, 597, 320, 321.2)): caixa('rodape', *a, 0, .07, 'lacado', .002, 1)
    # guarnições e portas (folha 0,80 x 2,10 lacada à cor da parede)
    def guarn(x0, x1, y0, y1, z1, eixo):
        e = 1.5; l = 6
        if eixo == 'x':
            for y in ((y0 - e, y0), (y1, y1 + e)):
                caixa('guarn', x0 - l, x0, *y, 0, z1 + .06, 'lacado', .002, 1); caixa('guarn', x1, x1 + l, *y, 0, z1 + .06, 'lacado', .002, 1); caixa('guarn', x0, x1, *y, z1, z1 + .06, 'lacado', .002, 1)
            caixa('aro', x0, x0 + 3, y0, y1, 0, z1, 'lacado'); caixa('aro', x1 - 3, x1, y0, y1, 0, z1, 'lacado'); caixa('aro', x0 + 3, x1 - 3, y0, y1, z1 - .03, z1, 'lacado')
    guarn(489, 580, 202, 218, 2.12, 'x'); guarn(489, 580, 307.5, 320, 2.12, 'x')
    def macaneta(x, y, z, sx, sy, dx, dy):               # roseta + manípulo inox; (sx,sy) sai da folha, (dx,dy) ao longo dela
        c = Vector((x / 100, -y / 100, z)); n = Vector((sx, -sy, 0)); t = Vector((dx, -dy, 0))
        tubo('mac', [c, c + n * .006], .025, 'inox', suave=False); tubo('mac', [c, c + n * .035, c + n * .052 + t * .015, c + n * .052 + t * .06, c + n * .052 + t * .125], .0095, 'inox')
    caixa('folha', 492.5, 496.5, 120, 200, .008, 2.085, 'lacado', .002, 1); macaneta(496.5, 126, 1.05, 1, 0, 0, 1)          # IS, aberta para dentro
    caixa('folha', 492.5, 496.5, 322, 402, .008, 2.085, 'lacado', .002, 1); macaneta(496.5, 396, 1.05, 1, 0, 0, -1)         # quarto, aberta
    # porta de entrada (fechada)
    caixa('pentrada', 68, 74.5, 171, 266, .006, 2.095, 'lacado', .003, 1)
    tubo('bola', [(.745, -2.59, 1.05), (.751, -2.59, 1.05)], .026, 'inox', suave=False); tubo('bola', [(.75, -2.59, 1.05), (.79, -2.59, 1.05)], .009, 'inox')
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=.026, matrix=Matrix.Translation((.805, -2.59, 1.05))); novo('bola', bm, 'inox', True)
    caixa('junta', 60, 67, 166, 271, 0, 2.12, 'junta')
    for a in ((69, 77.2, 160, 169.5), (69, 77.2, 267.5, 277)): caixa('guarn', *a, 0, 2.18, 'lacado', .002, 1)
    caixa('guarn', 69, 77.2, 169.5, 267.5, 2.10, 2.18, 'lacado', .002, 1); cil('oculo', 0, 0, 0, .01, .008, 'inox', seg=16).matrix_world = Matrix.Translation((.7455, -2.185, 1.52)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    # caixilharia: PVC W76 à cor bronze, 1 folha fixa + 1 porta de batente
    def vao(x0, x1, xm):
        y0, y1, zt = 779.5, 787, 2.20; a = 5.5
        def q(xa, xb, za, zb, y, l, n='caix'):
            caixa(n, xa, xa + l, *y, za, zb, 'bronze', .003, 1); caixa(n, xb - l, xb, *y, za, zb, 'bronze', .003, 1); caixa(n, xa + l, xb - l, *y, za, za + l / 100, 'bronze', .003, 1); caixa(n, xa + l, xb - l, *y, zb - l / 100, zb, 'bronze', .003, 1)
        q(x0, x1, 0, zt, (y0, y1), a); caixa('caix', xm - 3, xm + 3, y0, y1, .055, zt - .055, 'bronze', .003, 1); caixa('soleira', x0 + 7, x1 - 7, 787, EXT + 2, -.03, .004, 'bronze')
        q(x0 + 3.5, xm - 1.5, .035, zt - .035, (y0 - 2, y1 - 2), 7.5)
        G[0] = 'vidro'; caixa('vidro', xm + 3, x1 - a, 783, 784, .055, zt - .055, 'vidro'); caixa('vidro', x0 + 11, xm - 9, 781, 782, .11, zt - .11, 'vidro'); G[0] = 'fixo'
        c = Vector(((xm - 5.2) / 100, -7.775, 1.03)); n = Vector((0, 1, 0))
        caixa('esc', xm - 6.7, xm - 3.7, 776.7, 777.6, .965, 1.095, 'inox', .003, 2); tubo('puxj', [c, c + n * .04, c + n * .05 + Vector((-.02, 0, 0)), c + n * .05 + Vector((-.13, 0, 0))], .009, 'inox')
    for v in VAOS: vao(*v)
    eletricidade()

# ---------------------------------------------------------------- eletricidade (projeto 1697, peças ELE-401, 441, 501 e 601 do piso 1, fração 2.1 = J)
# x, y em cm lidos do PDF à escala 1:100; alturas não cotadas no projeto: 1,10 m comandos, 0,30 m tomadas, 1,75 m apliques
FOCOS = ((543, 381, 28), (660, 381, 28), (536, 161, 20), (636, 161, 20))                # L1 quarto (g), L2 IS (f): x, y, W
PLP = ((584.4, 262, 'w'),)                                                              # aplique a, na passagem
# os apliques da sala, a (471.3, 382, 'w') e c (187.8, 754, 'n'), ficam por equipar: decisão do cliente
PLP_EXT = (496, 752)                                                                    # apliques i, na fachada da varanda
# o ponto de teto d, na zona de estar (305.4, 611.9), fica por equipar: é só previsão para os proprietários e não faz parte do conceito (decisão do cliente)
_c = 'Efapel, série Siza (desenho de Álvaro Siza Vieira) com mecanismo Quadro 45, branco mate. Posição do projeto de eletricidade; altura ilustrativa.'
_I, _E, _T = 'Interruptor', 'Comando de estore', 'Tomada'
# (tipo, x, y, z, vira a, título, texto)
APARELHOS = (
    ('i2', 75.7, 147, 1.10, 'e', _I, 'Comutador de escada duplo: candeeiro da mesa e aplique da passagem.'),
    ('i2', 75.7, 451, 1.10, 'e', _I, 'Comutador de escada duplo: candeeiro da mesa e aplique da passagem.'), ('i2', 75.7, 458.1, 1.10, 'e', _I, 'Comutador de escada duplo: pontos de luz de parede e de teto da zona de estar, deixados por equipar.'),
    ('t', 75.7, 465, .30, 'e', _T, 'Tomada Schuko com alvéolos protegidos.'),
    ('i2', 471.3, 460.6, 1.10, 'w', _I, 'Comutador de escada duplo: pontos de luz de parede e de teto da zona de estar, deixados por equipar.'), ('i1', 471.3, 765, 1.10, 'w', _I, 'Comutador de escada: luzes da varanda.'),
    ('e', 471.3, 388.5, 1.10, 'w', _E, 'Comando local do estore da sala.'),
    *(('t', 471.3, 608 + k * 7.1, .30, 'w', _T, 'Conjunto de três tomadas Schuko, para a televisão.') for k in (-1, 0, 1)),
    ('i1', 147, 77.7, 1.10, 's', _I, 'Interruptor simples: luz da bancada.'), *(('t', 165 + k * 7.1, 77.7, 1.10, 's', _T, 'Conjunto de duas tomadas Schuko na bancada, IP21.') for k in (-.5, .5)),
    ('i2', 477, 216, 1.10, 's', _I, 'Comutador de lustre: aplique do espelho e focos da instalação sanitária.'), ('t', 584.4, 262, .30, 'w', _T, 'Tomada Schuko com alvéolos protegidos.'),
    ('t', 485.1, 100, 1.10, 'e', _T, 'Tomada Schuko junto ao lavatório.'), ('t', 485.1, 187, .30, 'e', _T, 'Alimentação do toalheiro elétrico.'),
    ('i2', 591.4, 320, 1.10, 's', _I, 'Comutador de escada duplo: focos e apliques do quarto.'), ('e', 591.4, 320, 1.171, 's', _E, 'Comando local do estore do quarto.'), ('t', 591.4, 320, .30, 's', _T, 'Tomada Schuko com alvéolos protegidos.'),
    *(('t', 484, 636 + k * 7.1, .30, 'e', _T, 'Conjunto de duas tomadas Schuko, para a televisão.') for k in (-.5, .5)),
    ('i1', 772.4, 507, .78, 'w', _I, 'Inversor: focos do quarto.'), ('i1', 772.4, 514.1, .78, 'w', _I, 'Inversor: apliques do quarto.'), ('t', 772.4, 521.2, .78, 'w', _T, 'Tomada Schuko à cabeceira.'),
    ('i2', 772.4, 701, .78, 'w', _I, 'Comutador de escada duplo: focos e apliques do quarto.'), ('t', 772.4, 708.1, .78, 'w', _T, 'Tomada Schuko à cabeceira.'),
    ('i1', 721, 765, 1.10, 'w', _I, 'Comutador de escada: luzes da varanda.'),
    *(('t', 686 + k * 7.1, 479, .745, 'c', _T, 'Conjunto de duas tomadas montado na secretária.') for k in (-.5, .5)))
# unidades interiores murais (projeto 1697, peças MCL-161 e MVE-131 do piso 1): x, y do eixo na parede, vira a, nome
UIS = ((141.3, 754, 'n', 'UI 2.1.2'), (484, 691.5, 'e', 'UI 2.1.1')); UI_L, UI_H, UI_P, UI_Z = 81.2, 29.9, 19.9, 1.95     # Midea CB1-09HRFN8-I; topo a 15 cm do teto (altura não cotada)
def eletrico():
    """pontos tocáveis da página: [x, y, z (m, eixos da página), raio, título, texto]"""
    L = [[x / 100, z, y / 100, .055, t, f'{d} {_c}'] for _, x, y, z, _, t, d in APARELHOS]; l = lambda x, y, z, r, t, d: L.append([x / 100, z, y / 100, r, t, f'{d} Posição do projeto de eletricidade. Modelo de luminária ilustrativo.'])
    for x, y, _ in FOCOS: l(x, y, 2.40, .075, 'Foco de teto', 'Foco encastrado no teto falso.')
    for x, y, v in PLP: l(x - 4 * (v == 'w'), y - 4 * (v == 'n'), 1.75, .18, 'Aplique', 'Ponto de luz de parede, com disco em tecido e esfera em latão.')
    for x in PLP_EXT: l(x, EXT + 4, 2.0, .15, 'Aplique da varanda', 'Ponto de luz de parede exterior.')
    l(358, 377, 1.80, .40, 'Candeeiro da mesa', 'Ponto de luz de teto sobre a mesa de refeições.')
    for y in (530, 712): l(760, y, 1.40, .20, 'Aplique de cabeceira', 'Ponto de luz de parede.')
    l(575, 82, 2.10, .32, 'Aplique do espelho', 'Ponto de luz de parede sobre o espelho.')
    for x, y, v, n in UIS:
        for k in (-27, 0, 27): L.append([(x + (k if v == 'n' else 12)) / 100, UI_Z + .15, (y + (k if v == 'e' else -12)) / 100, .23, 'Ar condicionado', f'Unidade interior mural Midea CB1-09HRFN8-I ({n}), 81 × 30 × 20 cm. Posição do projeto de AVAC. Altura ilustrativa.'])
    return L
def _vira(v, x, y, z):
    R = Matrix.Rotation(-math.pi / 2, 4, 'X') if v == 'c' else Matrix.Rotation({'s': 0, 'e': math.pi / 2, 'n': math.pi, 'w': -math.pi / 2}[v], 4, 'Z'); return Matrix.Translation((x / 100, -y / 100, z)) @ R
def aparelho(t, x, y, z, v):
    """módulo de 71 mm com espelho branco; origem na parede, a sair para sul"""
    g = GRUPOS[G[0]]; n0 = len(g); b = 3.52
    caixa('ap', -b, b, 0, .75, -b / 100, b / 100, 'aparelho', .0012, 1)
    if t == 't':
        def disco(n, r, y0, y1, m, seg=24, dx=0, dz=0): o = cil(n, 0, 0, y0 / 100, y1 / 100, r / 100, m, seg=seg); o.data.transform(Matrix.Translation((dx / 100, 0, dz / 100)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        disco('apa', 2.12, .5, .84, 'aparelho'); disco('apa', 1.93, .5, .86, 'alveolo')
        for k in (-.95, .95): disco('apf', .26, .5, .885, 'preto', 10, k)
        for k in (-1.72, 1.72): caixa('apt', -.22, .22, .5, .92, k / 100 - .0016, k / 100 + .0016, 'inox')
    else:
        d = 2.72
        for a, c in ((-d, d),) if t == 'i1' else ((-d, -.05), (.05, d)): caixa('apt', a, c, .6, 1.02, -d / 100, d / 100, 'aparelho', .0009, 1)
        if t == 'e':
            for k, q in ((-1.38, 1), (1.38, -1)):
                bm = bmesh.new(); bm.faces.new([bm.verts.new((p / 100, -.01035, h * q / 100)) for p, h in ((k - .5, -.35), (k + .5, -.35), (k, .5))][::q]); novo('apf', bm, 'preto')
    M = _vira(v, x, y, z)
    for o in g[n0:]: o.data.transform(M)
def maquina(x, y, v):
    """unidade interior mural: corpo branco de cantos macios, lâmina de saída de ar em baixo e grelha de retorno em cima"""
    g = GRUPOS[G[0]]; n0 = len(g); z0 = UI_Z
    def extr(n, pts, l, m, suave=True):
        bm = bmesh.new(); A = [[bm.verts.new((sx * l / 200, -d / 100, z0 + z / 100)) for d, z in pts] for sx in (-1, 1)]
        for i in range(len(pts)): j = (i + 1) % len(pts); bm.faces.new((A[0][i], A[0][j], A[1][j], A[1][i]))
        bm.faces.new(A[0][::-1]); bm.faces.new(A[1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = novo(n, bm, m, suave)
        if suave: o.data.set_sharp_from_angle(angle=math.radians(38))
    curva = [(8.5, 0), (12.2, .7), (15.2, 2.4), (17.4, 5), (18.9, 8.4), (19.6, 12)]
    extr('ac', [(0, 0), *curva, (UI_P, 16), (UI_P, 26.8), (19.5, 28.6), (18.4, 29.6), (17, UI_H), (0, UI_H)], UI_L, 'aparelho')
    def lam(i0, i1, e): c = curva[i0:i1]; return c + [(d + e * .8, z - e * .6) for d, z in c[::-1]]
    extr('acf', lam(0, 5, .12), UI_L - 5, 'preto'); extr('acl', lam(0, 5, .42), UI_L - 6, 'aparelho')
    for k in range(7): caixa('acg', -UI_L / 2 + 4, UI_L / 2 - 4, 3 + k * 2, 3.9 + k * 2, z0 + .2991, z0 + .2996, 'junta')
    M = _vira(v, x, y, 0)
    for o in g[n0:]: o.data.transform(M)
def eletricidade():
    from pecas_y import aparelhagem                        # Efapel, série Siza com mecanismos Quadro 45
    solto = lambda a: a[1] == 772.4 or a[4] == 'c'         # na cabeceira e na secretária
    G[0] = 'fixo'; aparelhagem([a for a in APARELHOS if not solto(a)])
    G[0] = 'movel'; aparelhagem([a for a in APARELHOS if solto(a)])
    G[0] = 'fixo'
    for x, y, _ in FOCOS:
        torno('foco', x, y, [(.001, H - .012), (.034, H - .012), (.036, H - .002), (.046, H - .003), (.048, H + .001)], 'branco', 32); torno('focol', x, y, [(.001, H - .0125), (.032, H - .0125)], 'luz', 24)
    def caixilho(n, x, y, z, v, l, p, h, m):               # aplique de caixa, aberto em cima e em baixo
        g = GRUPOS[G[0]]; n0 = len(g); caixa(n, -l, l, 0, p, -h, h, m, .003, 2)
        for s in (-1, 1): caixa(n + 'l', -l + 1, l - 1, 1, p - 1, s * h - .0006, s * h + .0006, 'luz')
        M = _vira(v, x, y, z)
        for o in g[n0:]: o.data.transform(M)
    for x, y, v in PLP: aplique_disco(x, y, 1.75, v)
    for x, y, v, _ in UIS: maquina(x, y, v)
    G[0] = 'fora'
    for x in PLP_EXT: caixilho('plp', x, EXT, 2.0, 's', 5, 8, .08, 'bronze')
    G[0] = 'fixo'

# ---------------------------------------------------------------- cozinha, roupeiros, instalação sanitária
def puxador(x, y, z, sx, sy, m='madeira', r=.021):
    """puxador circular Ø42 mm"""
    o = cil('pux', 0, 0, 0, .024, r * .72, m, r2=r, seg=28, bisel=.003); d = Vector((sx, -sy, 0)); o.matrix_world = Matrix.Translation((x / 100, -y / 100, z)) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
def frentes(x0, x1, y, z0, z1, cortes, m, veio=0, esp=2.1, folga=.15, lado='s'):
    """frente de armário virada a sul, dividida em x por 'cortes'"""
    xs = [x0, *cortes, x1]; os_ = []
    for a, b in zip(xs, xs[1:]):
        o = caixa('frente', a + folga, b - folga, y - esp, y, z0 + folga / 100, z1 - folga / 100, m, .0015, 1); o['desl'] = random.random() * 3; o['veio'] = veio; os_.append(o)
    return os_
def cozinha():
    G[0] = 'fixo'
    # corpos
    caixa('corpo', 75.7, 134.8, 76.5, 133.4, .1, 2.392, 'greige'); caixa('corpo', 411.7, 471.3, 76.5, 133.4, .1, 2.392, 'greige'); caixa('corpo', 135, 411.5, 76.5, 132.5, .1, .868, 'junta')
    caixa('rodacoz', 75.7, 471.3, 76.5, 128, 0, .1, 'greige')
    # colunas brancas (frigorífico à esquerda, despensa à direita)
    for a, b, px in ((75.7, 135, 129), (411.5, 471.3, 417.5)):
        frentes(a, b, 135.4, .1, .88, [], 'greige'); frentes(a, b, 135.4, .88, 2.392, [], 'greige')
        for z in (.80, .97): puxador(px, 135.4, z, 0, 1)
    # módulos inferiores em carvalho: 45 (máq. loiça), 60 (forno), 60, 60, resto
    cort = [186, 246, 306, 366]; xs = [135, *cort, 411.5]
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        if i == 1:                                         # forno compacto
            frentes(a, b, 135.4, .1, .27, [], 'carvalho'); caixa('forno', a + .3, b - .3, 133.2, 135.6, .275, .86, 'preto', .002, 1); caixa('fornob', a + .3, b - .3, 135.6, 135.8, .755, .858, 'inox', .001, 1)
            tubo('fornop', [((a + 7) / 100, -1.39, .725), ((b - 7) / 100, -1.39, .725)], .006, 'inox', suave=False)
            for x in (a + 9, b - 9): tubo('fornop', [(x / 100, -1.355, .725), (x / 100, -1.39, .725)], .005, 'inox', suave=False)
            cil('botao', 0, 0, 0, .018, .014, 'inox', seg=24, bisel=.002).matrix_world = Matrix.Translation(((a + b) / 200, -1.358, .806)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
        elif i == 2:
            for z0, z1 in ((.1, .36), (.36, .62), (.62, .868)): frentes(a, b, 135.4, z0, z1, [], 'carvalho'); puxador((a + b) / 2, 135.4, (z0 + z1) / 2, 0, 1)
        else: frentes(a, b, 135.4, .1, .868, [], 'carvalho'); puxador((a + b) / 2 if i == 0 else b - 6 if i == 3 else a + 6, 135.4, .80, 0, 1)
    # tampo com recorte do lava-loiça + frente de parede Neolith
    lx0, lx1, ly0, ly1 = 313, 361, 86, 126
    for a in ((135, lx0, 76.5, 137), (lx1, 411.5, 76.5, 137), (lx0, lx1, 76.5, ly0), (lx0, lx1, ly1, 137)): caixa('tampo', *a, .868, .888, 'pedra')
    caixa('backsplash', 135, 411.5, 76.5, 77.7, .888, 1.60, 'pedra')
    for a in ((lx0, lx1, ly0, ly0 + .4), (lx0, lx1, ly1 - .4, ly1), (lx0, lx0 + .4, ly0, ly1), (lx1 - .4, lx1, ly0, ly1)): caixa('cuba', *a, .70, .886, 'inox')
    caixa('cuba', lx0, lx1, ly0, ly1, .696, .702, 'inox'); torno('ralo', 337, 106, [(.001, .7035), (.035, .7035), (.042, .7025)], 'cromado', 32)
    # misturadora de bica alta
    x, y = 3.37, -.815; cil('tor', 337, 81.5, .888, .90, .026, 'cromado', bisel=.003); tubo('tor', [(x, y, .89), (x, y, 1.12), (x, y, 1.27), (x, y - .05, 1.315), (x, y - .13, 1.315), (x, y - .185, 1.27), (x, y - .19, 1.17)], .0115, 'cromado', res=16); tubo('tor', [(x + .02, y, .955), (x + .075, y, .985)], .007, 'cromado', suave=False)
    caixa('placa', 187, 245, 81, 132, .888, .8925, 'preto', .002, 2)
    # módulos superiores brancos, com exaustor telescópico sobre a placa
    caixa('corpos', 135, 411.5, 76.5, 109.5, 1.60, 2.392, 'greige'); frentes(135, 411.5, 111.5, 1.60, 2.392, cort, 'greige')
    for x in (180, 252, 360, 372): puxador(x, 111.5, 1.665, 0, 1)
    caixa('exaustor', 186.5, 245.5, 79, 114, 1.572, 1.60, 'inox', .002, 1)
    caixa('led', 137, 409, 104, 105.5, 1.594, 1.5995, 'luz')
def roupeiros():
    G[0] = 'fixo'
    # entrada/sala (planta: x 75,7–135; y 271–424)
    caixa('roup', 75.7, 133.1, 277.7, 423.8, 0, 2.392, 'greige')
    for a, b in ((277.5, 322), (322, 373), (373, 424)):
        caixa('frente', 133, 135, a + .15, b - .15, .07, 2.390, 'greige', .0015, 1)
    for y in (317, 368, 378): puxador(135, y, 1.05, 1, 0, 'inox')
    
    # quarto: roupeiro norte + roupeiro nascente (em L)
    caixa('roup', 598, 776, 261, 318, 0, 2.392, 'greige'); frentes(598, 716.6, 320, .07, 2.390, [657], 'greige'); puxador(652, 320, 1.05, 0, 1, 'inox'); puxador(662, 320, 1.05, 0, 1, 'inox')
    caixa('roup', 718.5, 776, 318, 438.8, 0, 2.392, 'greige')
    for a, b in ((320, 379.5), (379.5, 439)): caixa('frente', 716.6, 718.6, a + .15, b - .15, .07, 2.390, 'greige', .0015, 1)
    for y in (374.5, 384.5): puxador(716.6, y, 1.05, -1, 0, 'inox')
    
def sanitaria():
    G[0] = 'fixo'
    # móvel suspenso carvalho 1,65 x 0,45 com tampo Estremoz; planta x 485–650
    x0, x1 = 500, 650; caixa('movel', x0, x1, 77.6, 120, .30, .80, 'carvalho')['veio'] = 1
    for a_, b_, z0, z1 in ((500, 599, .30, .545), (500, 599, .555, .785), (600, 650, .30, .785)): o = caixa('frente', a_ + .2, b_ - .2, 120.2, 122, z0, z1, 'carvalho', .0015, 1); o['veio'] = 1; o['desl'] = z0 * 2 + a_
    caixa('tampois', x0, x1, 77.6, 123, .80, .82, 'estremoz', .0015, 1)
    torno('lav', 575, 101, [(.001, .838), (.165, .84), (.181, .85), (.183, .955), (.187, .960), (.190, .955), (.190, .832), (.184, .822), (.001, .821)], 'ceramica', 72)
    torno('valv', 575, 101, [(.001, .846), (.028, .846), (.031, .838)], 'cromado', 28)
    x, y = 5.75, -.835; tubo('torlav', [(x, y, .82), (x, y, 1.05), (x, y, 1.10), (x, y - .04, 1.115), (x, y - .15, 1.105)], .012, 'cromado', res=14); tubo('torlav', [(x, y, 1.12), (x, y + .0, 1.145), (x, y - .05, 1.15)], .006, 'cromado')
    G[0] = 'especial'; bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=96, radius=.392); o = novo('espelho', bm, 'espelho'); o.matrix_world = Matrix.Translation((5.75, -.8175, 1.55)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); G[0] = 'fixo'
    o = cil('esparo', 0, 0, 0, .038, .40, 'bronze', seg=96, bisel=.003); o.matrix_world = Matrix.Translation((5.75, -.777, 1.55)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    caixa('aplq', 545, 605, 81, 83, 2.09, 2.115, 'latao', .003, 2); caixa('aplq', 569, 581, 77.6, 81.5, 2.06, 2.14, 'latao', .003, 2); caixa('aplql', 546, 604, 81.2, 82.8, 2.084, 2.0898, 'luz')
    # sanita suspensa (planta x 618–655, y 188–243) + placa
    bm = bmesh.new(); sec = []; N = 40
    for z, L, W, r in ((.10, .30, .18, 0), (.14, .40, .25, 0), (.22, .47, .31, 0), (.32, .52, .355, 0), (.395, .535, .365, 0), (.40, .53, .36, 0)):
        an = []
        for i in range(N):
            t = 2 * math.pi * i / N; cx, sy_ = math.cos(t), math.sin(t); yy = (sy_ if sy_ > 0 else -abs(sy_)**.45) ; xx = math.copysign(abs(cx)**(1 if sy_ > 0 else .45), cx)
            an.append(bm.verts.new((6.365 + xx * W / 2, -2.424 + L * .5 + yy * L * .5, z)))
        sec.append(an)
    for a, b in zip(sec, sec[1:]):
        for i in range(N): bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i]))
    bm.faces.new(sec[0][::-1]); bm.faces.new(sec[-1]); novo('sanita', bm, 'ceramica', True).data.set_sharp_from_angle(angle=math.radians(50))
    bm = bmesh.new(); an = []
    for z in (.403, .438):
        r = []
        for i in range(N):
            t = 2 * math.pi * i / N; cx, sy_ = math.cos(t), math.sin(t); yy = (sy_ if sy_ > 0 else -abs(sy_)**.45); xx = math.copysign(abs(cx)**(1 if sy_ > 0 else .45), cx); r.append(bm.verts.new((6.365 + xx * .185, -2.395 + .265 + yy * .262, z)))
        an.append(r)
    for i in range(N): bm.faces.new((an[0][i], an[0][(i + 1) % N], an[1][(i + 1) % N], an[1][i]))
    f = bm.faces.new(an[1]); bm.faces.new(an[0][::-1]); bmesh.ops.bevel(bm, geom=list(f.edges), offset=.012, segments=4, affect='EDGES', profile=.5); novo('tampo_s', bm, 'ceramica', True).data.set_sharp_from_angle(angle=math.radians(60))
    caixa('placac', 624, 649, 241.4, 242.4, .95, 1.11, 'cromado', .002, 2); caixa('placab', 627, 641, 241, 241.4, .97, 1.09, 'cromado', .001, 1); caixa('placab', 642, 646, 241, 241.4, .97, 1.09, 'cromado', .001, 1)
    # duche: planta x 684–776
    G[0] = 'vidro'; caixa('vduche', 683.6, 684.4, 78, 118, .02, 2.10, 'vidro'); caixa('vduche', 683.6, 684.4, 118.4, 188, .02, 2.10, 'vidro'); caixa('vduche', 683.6, 684.4, 188.4, 242, .02, 2.10, 'vidro'); G[0] = 'fixo'
    for a in ((683, 685, 77.6, 79, .0, 2.11), (683, 685, 241, 242.4, 0, 2.11), (683, 685, 79, 241, 2.095, 2.11), (683, 685, 79, 118, .004, .02), (683, 685, 188, 241, .004, .02)): caixa('perfil', *a, 'cromado')
    tubo('puxd', [(6.80, -1.28, .95), (6.77, -1.28, .95), (6.77, -1.28, 1.25), (6.80, -1.28, 1.25)], .007, 'cromado', suave=False)
    caixa('ralol', 688, 772, 84, 88, .0006, .003, 'inox'); y = -.776; x = 7.30
    tubo('braco', [(x, y, 2.10), (x, y - .30, 2.10), (x, y - .33, 2.09), (x, y - .33, 2.06)], .010, 'cromado'); cil('chuv', 730, 77.6 + 33, 2.045, 2.06, .115, 'cromado', seg=64, bisel=.003)
    for z, r in ((1.12, .045), (1.24, .045)):
        o = cil('term', 0, 0, 0, .012, r, 'cromado', seg=48, bisel=.002); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); o = cil('term', 0, 0, .012, .045, .02, 'cromado', seg=32, bisel=.003); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    x += .17; tubo('mang', [(x, y, 1.05), (x, y - .06, 1.0), (x + .02, y - .10, .7), (x + .06, y - .09, .72), (x + .05, y - .06, 1.3), (x + .02, y - .05, 1.62)], .006, 'cromado', res=16); tubo('mchuv', [(x + .02, y - .045, 1.60), (x + .02, y - .06, 1.78)], .013, 'cromado', suave=False)
    # toalha
    G[0] = 'movel'; caixa('porta_t', 486, 488, 0, .1, 0, .01, 'inox').hide_render = True; bpy.data.objects.remove(GRUPOS['movel'].pop())
    torno('frasco', 604, 96, [(.001, .82), (.030, .82), (.032, .83), (.032, .93), (.026, .945), (.012, .95), (.012, .975), (.001, .975)], 'papel', 32); tubo('frascot', [(6.04, -.96, .97), (6.04, -.96, 1.0), (6.04, -1.0, 1.002)], .005, 'bronze', suave=False)
    torno('copo', 614, 100, [(.001, .825), (.03, .825), (.032, .90), (.035, .90), (.034, .82), (.001, .82)], 'papel', 32); torno('vela', 639, 96, [(.001, .87), (.034, .87), (.034, .91), (.037, .91), (.037, .82), (.001, .82)], 'cera', 36)
    macio('toalha', 594, 612, 119.6, 124.4, .60, .831, 'lencol', .012, .003); macio('toalha', 594, 612, 104, 124, .820, .834, 'lencol', .006, .002)
    tubo('rolo', [(6.72, -2.424, .72), (6.72, -2.36, .72), (6.84, -2.36, .72)], .006, 'cromado', suave=False); o = cil('rolop', 0, 0, -.05, .05, .055, 'papel', seg=40, bisel=.004); o.matrix_world = Matrix.Translation((6.78, -2.36, .72)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    torno('cesto', 604, 226, [(.001, .0), (.10, .0), (.115, .10), (.12, .24), (.112, .24), (.107, .10), (.095, .012), (.001, .012)], 'areia', 36)

# ---------------------------------------------------------------- mobiliário (posições da planta)
def perna(p0, p1, r0, r1, m='madeira'):
    bm = bmesh.new(); d = Vector(p1) - Vector(p0); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r0, radius2=r1, depth=d.length); M = Matrix.Translation((Vector(p0) + Vector(p1)) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    o = novo('perna', bm, m, True); o.data.set_sharp_from_angle(angle=math.radians(50)); return o
def cadeira(x, y, ang):
    """cadeira em nogueira com assento e costas ovais estofadas em bouclé"""
    n0 = len(GRUPOS['movel']); N_ = 'nogueira'
    for s in (1, -1):
        perna((s * .185, .185, .43), (s * .205, .215, 0), .017, .011, N_); tubo('montante', [(s * .225, -.265, 0), (s * .19, -.20, .42), (s * .175, -.225, .62), (s * .165, -.275, .80)], .0145, N_, res=5)
        perna((s * .197, .20, .22), (s * .208, -.235, .20), .009, .009, N_); perna((s * .183, .18, .415), (s * .187, -.195, .415), .013, .013, N_)
    perna((-.198, -.02, .21), (.198, -.02, .21), .009, .009, N_); perna((-.18, .18, .415), (.18, .18, .415), .013, .013, N_); perna((-.18, -.195, .415), (.18, -.195, .415), .013, .013, N_)
    def bolacha(c0, a, b, e, rot, curva=0):
        bm = bmesh.new(); M = Matrix.Translation(c0) @ Euler(rot).to_matrix().to_4x4(); A = []
        for i in range(13):
            t = math.pi * i / 12 - math.pi / 2; f = max(math.cos(t), 0)**.45; z = math.sin(t) * e / 2; an = []
            for k in range(40):
                w = 2 * math.pi * k / 40; cx, sy = math.cos(w), math.sin(w); q = (abs(cx)**2.6 + abs(sy)**2.6)**(-1 / 2.6); px, py = cx * q * a * (.86 + .14 * f), sy * q * b * (.86 + .14 * f); an.append(bm.verts.new(M @ Vector((px, py, z + curva * px * px))))
            A.append(an)
        for p, q in zip(A, A[1:]):
            for k in range(40): bm.faces.new((p[k], p[(k + 1) % 40], q[(k + 1) % 40], q[k]))
        bm.faces.new(A[0][::-1]); bm.faces.new(A[-1]); return novo('estofo', bm, 'sofa', True)
    bolacha((0, .005, .455), .235, .225, .075, (0, 0, 0)); bolacha((0, -.235, .755), .225, .145, .06, (math.radians(100), 0, 0), .55)
    M = Matrix.Translation((x / 100, -y / 100, 0)) @ Matrix.Rotation(ang, 4, 'Z')
    for o in GRUPOS['movel'][n0:]: o.data.transform(M)
def cortina(x0, x1, y, m, onda, amp, z0=.015, z1=2.385):
    """pano pregueado de teto a chão"""
    bm = bmesh.new(); L = (x1 - x0) / 100; n = max(24, int(L / onda * 12)); nz = 14; g = []; s = RN.uniform(0, 40)
    for i in range(n + 1):
        u = L * i / n; f = 2 * math.pi * u / onda; col = []
        for j in range(nz + 1):
            v = j / nz; q = noise.noise(Vector((u * 2.3, v * 1.4 + s, 0))); k = amp * (1.12 - .35 * v); col.append(bm.verts.new((x0 / 100 + u + .012 * q * (1 - v) + k * .22 * math.sin(2 * f), -y / 100 + k * math.sin(f + q * 1.1 * (1 - v)) + .02 * q * (1 - v), z0 + (z1 - z0) * v)))
        g.append(col)
    for i in range(n):
        for j in range(nz): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    return novo('cortina', bm, m, True)
def aplique_disco(x, y, z, v):
    """aplique de parede da passagem, segundo a imagem do cliente: disco de tecido com aro acobreado, anel de luz e esfera de latão; medidas estimadas pela fotografia"""
    M = _vira(v, x, y, z) @ Matrix.Rotation(math.pi / 2, 4, 'X')      # o eixo do torno passa a apontar para fora da parede
    esf = [(max(.001, .026 * math.sin(a)), .080 - .026 * math.cos(a)) for a in (math.pi * i / 14 for i in range(15))]
    for n, p, m, sg in (('dbase', [(.001, .001), (.055, .001), (.055, .027), (.001, .027)], 'latao', 40), ('disco', [(.016, .034), (.09, .035), (.14, .039), (.1695, .045), (.1695, .040), (.14, .034), (.09, .030), (.016, .028)], 'disco', 72),
                        ('daro', [(.1685, .037), (.175, .037), (.175, .049), (.1685, .049), (.1685, .037)], 'cobre', 72), ('danel', [(.017, .033), (.017, .060)], 'luz', 32), ('desf', esf, 'latao', 36)): torno(n, 0, 0, p, m, sg).data.transform(M)
def aplique(y, z):
    """aplique de parede em latão, cone virado para baixo"""
    X = 7.752; Y = -y / 100; o = cil('apl', 0, 0, 0, .018, .042, 'latao', seg=40, bisel=.003); o.matrix_world = Matrix.Translation((X + .008, Y, z)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y')
    tubo('apl', [(X - .01, Y, z), (X - .07, Y, z), (X - .15, Y, z + .03), (X - .19, Y, z + .10)], .0065, 'latao'); torno('aplc', 0, 0, [(.018, .05), (.026, .045), (.032, .0), (.066, -.12), (.064, -.12), (.03, 0), (.018, .043)], 'latao', 48).data.transform(Matrix.Translation((X - .20, Y, z + .08)) @ Matrix.Rotation(math.radians(14), 4, 'Y')); torno('lamp', 0, 0, [(.001, -.085), (.02, -.075), (.026, -.05), (.012, -.01)], 'luz', 20).data.transform(Matrix.Translation((X - .20, Y, z + .08)) @ Matrix.Rotation(math.radians(14), 4, 'Y'))
def ramos(x, y, z, n, h, ab, m, tam):
    bm = bmesh.new()
    for k in range(n):
        a = k * 2.4; p = [Vector((x, y, z)), Vector((x + ab * .25 * math.cos(a), y + ab * .25 * math.sin(a), z + h * .5)), Vector((x + ab * math.cos(a) * RN.uniform(.6, 1), y + ab * math.sin(a) * RN.uniform(.6, 1), z + h * RN.uniform(.75, 1)))]; tubo('haste', p, .0019, 'ramo', res=4)
        for i in range(26):
            t = RN.uniform(.45, 1); q = (1 - t)**2 * p[0] + 2 * t * (1 - t) * p[1] + t * t * p[2] + Vector(RN.normal(0, .012, 3)); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=tam * RN.uniform(.6, 1.2), matrix=Matrix.Translation(q))
    novo('botoes', bm, m, True)
def folhas(nome, base, n, raio, alt, tam, m='folha', copa=None):
    """copa de folhas: cada folha é um losango dobrado"""
    bm = bmesh.new(); r = RN
    ramos = []
    for k in range(9):
        a = r.uniform(0, 2 * math.pi); inc = r.uniform(.25, 1.0); L = raio * r.uniform(.7, 1.1); p0 = Vector(base) + Vector((0, 0, r.uniform(-.25, .05))); p1 = p0 + Vector((math.cos(a) * L * inc, math.sin(a) * L * inc, alt * r.uniform(.45, 1.0)))
        pm = (p0 + p1) / 2 + Vector((math.cos(a), math.sin(a), .4)) * .05; ramos.append((p0, pm, p1)); tubo('ramo', [p0, pm, p1], .005, 'ramo')
    for i in range(n):
        p0, pm, p1 = ramos[i % len(ramos)]; t = r.uniform(.25, 1.05); p = (1 - t)**2 * p0 + 2 * t * (1 - t) * pm + t * t * p1; p += Vector(r.normal(0, .022, 3))
        d = Vector((r.normal(), r.normal(), r.uniform(-.2, .9))).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); nn = s.cross(d); L = tam * r.uniform(.7, 1.25); w = L * .24
        pts = [p, p + d * L * .35 + s * w + nn * w * .3, p + d * L * .72 + s * w * .75 + nn * w * .25, p + d * L - nn * L * .10, p + d * L * .72 - s * w * .75 + nn * w * .25, p + d * L * .35 - s * w + nn * w * .3]; c1, c2 = p + d * L * .35, p + d * L * .72 - nn * L * .02
        v = [bm.verts.new(q) for q in pts]; a, b = bm.verts.new(c1), bm.verts.new(c2)
        for f in ((v[0], v[1], a), (v[1], v[2], b, a), (v[2], v[3], b), (v[3], v[4], b), (v[4], v[5], a, b), (v[5], v[0], a)): bm.faces.new(f)
    return novo(nome, bm, m, True)
def arco(b, alvo, alt=2.32, alc=1.80):
    """candeeiro de pé tipo Arco (Flos): base em mármore branco 55 x 24 cm, haste telescópica em aço, refletor em alumínio; na altura mínima (2,32 m) para o pé-direito de 2,40"""
    u = (Vector(alvo) - Vector(b)).normalized(); p = lambda s, z: Vector((b[0] + u.x * s, b[1] + u.y * s, z)); M = Matrix.Translation((*b, 0)) @ Matrix.Rotation(math.atan2(u.y, u.x), 4, 'Z')
    o = caixa('arcob', -9, 9, -12, 12, 0, .55, 'carrara', .012, 3); f = cil('arcof', 0, 0, -.2, .2, .0125, 'preto', seg=24); GRUPOS['movel'].remove(f); f.data.transform(Matrix.Translation((.035, 0, .40)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    modif(o, 'BOOLEAN', object=f, operation='DIFFERENCE', solver='EXACT'); aplicar(o); bpy.data.objects.remove(f); o.data.transform(M)
    z0, c = 1.26, 1.02; b_ = alt - .012 - z0; fim = math.pi - math.acos((alc - c) / c); arc = [p(c - c * math.cos(t), z0 + b_ * math.sin(t)) for t in np.linspace(0, fim, 49)]
    tubo('arcoh', [p(0, .53), p(0, .9), p(0, z0)] + arc[1:17], .0155, 'cromado', suave=False); tubo('arcoh', arc[16:34], .0125, 'cromado', suave=False); tubo('arcoh', arc[33:], .0095, 'cromado', suave=False)
    cil('arcoc', b[0] * 100, -b[1] * 100, .55, .575, .024, 'cromado', seg=32, bisel=.003); e = arc[-1]; x, y, z = e.x * 100, -e.y * 100, e.z
    dome = lambda k, dz: [(.012 + (.160 - .012) * math.sin(t) * k if t else .001, z - .022 - dz - .185 * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 20)]
    torno('arcor', x, y, dome(1, 0), 'cromado', 64); torno('arcoi', x, y, dome(.985, .003), 'papel', 64); cil('arcoc', x, y, z - .03, z + .006, .018, 'cromado', seg=28, bisel=.003)
    for r in (.045, .06, .075):                              # furos da calote
        t = math.asin((r - .012) / .148); h = z - .022 - .185 * (1 - math.cos(t))
        for k in range(16): a = 2 * math.pi * (k + (r == .06) * .5) / 16; cil('arcop', x + 100 * r * math.cos(a), y + 100 * r * math.sin(a), h - .001, h + .0012, .0035, 'preto', seg=8)
    torno('arcol', x, y, [(.001, z - .155), (.026, z - .148), (.034, z - .12), (.026, z - .092), (.001, z - .085)], 'luz', 28); print('arco: refletor em', round(x), round(y), 'aro a', round(z - .207, 2), 'topo', round(max(q.z for q in arc) + .0125, 3))
def mobiliario():
    G[0] = 'movel'
    caixa('tapete', 118, 338, 500, 738, .0, .018, 'tapete', .008, 3)
    # sofá em bouclé, dois assentos largos (lugar e dimensão da planta), virado a nascente
    macio('sofab', 79, 170, 526, 738, .10, .30, 'sofa', .07, .010); macio('sofae', 78, 100, 526, 738, .22, .74, 'sofa', .09, .016)
    macio('sofabr', 78, 168, 522, 546, .12, .60, 'sofa', .10, .018); macio('sofabr', 78, 168, 718, 742, .12, .60, 'sofa', .10, .018)
    for a, b in ((546, 631.5), (632.5, 718)): macio('sofaas', 98, 173, a, b, .27, .46, 'sofa', .075, .026); almofada('sofaen', Vector((1.12, -(a + b) / 200, .62)), (.46, .84, .25), 'sofa', (0, math.radians(77), 0), 6, 30, .012)
    for x, y in ((88, 534), (88, 730), (162, 534), (162, 730)): cil('sofap', x, y, 0, .11, .022, 'nogueira', r2=.026)
    for y, x, d, m, rz, inc in ((566, 136, .46, 'linho', -14, 66), (591, 148, .38, 'areia', -5, 62), (698, 136, .48, 'areia', 13, 66), (672, 149, .40, 'manta', 6, 61)): almofada('alm', Vector((x / 100, -y / 100, .455 + d * .43)), (d, d, .17), m, (0, math.radians(inc), math.radians(rz)), 2.5)
    # mesa de centro oval em carvalho + mesa baixa em pedra
    bm = bmesh.new(); A = []
    for f, z in ((.985, .318), (1, .326), (1, .352), (.985, .36)): A.append([bm.verts.new((2.40 + .33 * f * math.cos(t) * (abs(math.cos(t))**3 + abs(math.sin(t))**3)**(-1/3), -6.20 + .58 * f * math.sin(t) * (abs(math.cos(t))**3 + abs(math.sin(t))**3)**(-1/3), z)) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)])
    for p, q in zip(A, A[1:]):
        for k in range(72): bm.faces.new((p[k], p[(k + 1) % 72], q[(k + 1) % 72], q[k]))
    bm.faces.new(A[0][::-1]); bm.faces.new(A[-1]); o = novo('mc', bm, 'madeira', True); o.data.set_sharp_from_angle(angle=math.radians(50))
    for y in (588, 652): cil('mcp', 240, y, .018, .318, .105, 'madeira', seg=48)
    torno('tabuleiro', 238, 598, [(.001, .368), (.125, .368), (.128, .385), (.136, .385), (.136, .362), (.13, .36), (.001, .36)], 'nogueira', 56); torno('vasinho', 240, 595, [(.001, .37), (.035, .37), (.052, .40), (.046, .45), (.024, .475), (.027, .49), (.022, .49), (.001, .47)], 'terracota', 36); ramos(2.40, -5.95, .47, 6, .24, .10, 'areia', .006)
    torno('taca', 230, 603, [(.001, .378), (.022, .378), (.036, .40), (.038, .42), (.035, .42), (.02, .385), (.001, .385)], 'papel', 32)
    caixa('liv', 226, 249, 636, 666, .36, .378, 'livro2', .002, 1); caixa('liv', 228, 248, 638, 664, .378, .394, 'papel', .002, 1); torno('taca', 238, 651, [(.001, .394), (.03, .394), (.062, .425), (.066, .45), (.062, .45), (.055, .428), (.001, .402)], 'areia', 40)
    # tela encostada à parede nascente, pousada no chão
    n0 = len(GRUPOS['movel']); caixa('moldura', -3.4, 0, -58, 58, 0, 2.04, 'madeira', .002, 1); bm = bmesh.new(); f = bm.faces.new([bm.verts.new(v) for v in ((-.0345, -.565, .015), (-.0345, .565, .015), (-.0345, .565, 2.025), (-.0345, -.565, 2.025))][::-1]); uvl = bm.loops.layers.uv.new('UVMap')
    for l in f.loops: l[uvl].uv = (.5 - l.vert.co.y / 1.13, (l.vert.co.z - .015) / 2.01)
    novo('tela', bm, 'quadro'); M = Matrix.Translation((4.60, -5.34, .004)) @ Matrix.Rotation(math.radians(2.7), 4, 'Y')
    for o in GRUPOS['movel'][n0:]: o.data.transform(M)
    # mesa redonda de 1 m com pé cónico + 4 cadeiras (lugares da planta)
    x, y = 358, 377; torno('mj', x, y, [(.001, .712), (.45, .712), (.492, .724), (.50, .736), (.498, .746), (.49, .75), (.001, .75)], 'madeira', 96); torno('mjp', x, y, [(.001, 0), (.225, 0), (.23, .01), (.20, .30), (.155, .712)], 'madeira', 72)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): cadeira(x + sx * 47, y + sy * 47, math.atan2(sy, -sx) - math.pi / 2)
    torno('prato', x - 12, y + 8, [(.001, .753), (.10, .753), (.135, .77), (.137, .776), (.10, .762), (.001, .76)], 'nogueira', 56)
    for a, d, h in ((.3, .042, 0), (2.4, .042, 0), (4.5, .042, 0), (1.2, .005, .055)): torno('fruta', x - 12 + 100 * d * math.cos(a), y + 8 + 100 * d * math.sin(a), [(.001, 0), (.02, .003), (.034, .018), (.038, .036), (.034, .055), (.02, .068), (.001, .071)], 'laranja', 28, .762 + h)
    torno('jarra', x + 12, y - 8, [(.001, .75), (.045, .75), (.062, .80), (.062, .87), (.045, .925), (.028, .945), (.031, .965), (.026, .965), (.022, .945), (.001, .93)], 'papel', 48); ramos(x / 100 + .12, -y / 100 + .08, .95, 8, .36, .22, 'flor', .0065)
    # candeeiro de papel, canelado
    p = []
    for i in range(61):
        t = math.pi * (i / 60 - .5) * .97; p.append((.30 * math.cos(t)**.8 + .05 - .0022 * (i % 2), 1.80 + .115 * math.sin(t)))
    torno('cand', x, y, p, 'papel', 72); torno('candi', x, y, [(q[0] - .004, q[1]) for q in p[::-1]], 'papel', 48) if False else None
    tubo('cabo', [(x / 100, -y / 100, 1.63), (x / 100, -y / 100, H)], .003, 'preto', suave=False); cil('floreta', x, y, H - .03, H, .06, 'preto', bisel=.004); torno('lamp', x, y, [(.001, 1.75), (.03, 1.76), (.045, 1.80), (.03, 1.84), (.001, 1.85)], 'luz', 24)
    arco((1.03, -4.80), (2.40, -6.20))
    # cozinha: apontamentos
    caixa('tabua', 263, 287, 78.4, 80.4, .89, 1.22, 'nogueira', .03, 4); caixa('tabuac', 272.5, 277.5, 78.4, 80.4, 1.21, 1.33, 'nogueira', .01, 3); o = cil('tabuar', 0, 0, 0, .014, .125, 'papel', seg=56, bisel=.003); o.matrix_world = Matrix.Translation((2.53, -.83, 1.013)) @ Matrix.Rotation(math.radians(82), 4, 'X')
    torno('pote', 296, 90, [(.001, .888), (.045, .888), (.05, .90), (.05, .985), (.046, 1.0), (.001, 1.0)], 'papel', 40)
    for x_, h in ((398, .20), (405, .15)): torno('moinho', x_, 88, [(.001, .888), (.025, .888), (.026, .91), (.017, .94), (.022, .888 + h * .7), (.014, .888 + h * .8), (.021, .888 + h * .9), (.012, .888 + h), (.001, .89 + h)], 'nogueira', 32)
    torno('potep', 382, 90, [(.001, .888), (.052, .888), (.062, .92), (.060, .985), (.052, .985), (.05, .97), (.001, .968)], 'papel', 40); folhas('erva', (3.82, -.90, 1.02), 260, .11, .17, .04)
    for k in range(3): torno('pratos', 148, 100, [(.001, .888), (.06, .888), (.10, .899), (.10, .902), (.001, .895)], 'papel', 48, .008 * k)
    # cortinas: véu e linho opaco
    cortina(262, 372, 748, 'veu', .085, .030); cortina(203, 260, 747, 'cortina', .075, .036); cortina(556, 640, 748, 'veu', .085, .030); cortina(498, 556, 747, 'cortina', .075, .036); cortina(690, 733, 747, 'cortina', .07, .036)
    for a, b in ((201, 440), (487, 774)): caixa('calha', a, b, 745, 750, 2.385, 2.40, 'branco')
    # quarto: cama com painel de cabeceira em carvalho a toda a largura
    for a, b in ((440.5, 517), (517.4, 621), (621.4, 725), (725.4, 743)): o = caixa('painel', 772.4, 775.8, a, b, .07, 1.06, 'carvalho', .001, 1); o['veio'] = 1; o['desl'] = a * .017
    caixa('painelt', 771.6, 775.8, 440.5, 743, 1.06, 1.075, 'carvalho')['veio'] = 1
    macio('estrado', 588, 771, 549, 693, .06, .28, 'sofa', .03, .004); col = macio('colchao', 592, 768, 552, 690, .27, .50, 'lencol', .06, .006); col2 = GRUPOS['movel'][-2]
    for y in (586, 656): almofada('trav', Vector((7.47, -y / 100, .72)), (.46, .66, .20), 'linho', (0, math.radians(68), 0), 3, 26, .018); almofada('trav', Vector((7.27, -y / 100, .665)), (.42, .62, .19), 'lencol', (0, math.radians(56), math.radians(3 if y < 600 else -4)), 3, 26, .018)
    chao = caixa('chaocol', 540, 776, 500, 745, -.05, .02, 'terra')
    ed = pano('edredao', 580, 712, 522, 720, .58, [col, chao, col2], 'lencol', 100, quadros=38, rigidez=.8, solto=2.2); bpy.data.objects.remove(GRUPOS['movel'].pop(GRUPOS['movel'].index(chao)))
    macio('dobra', 690, 714, 546, 696, .505, .575, 'linho', .03, .008); pano('manta', 618, 664, 516, 726, .68, [ed], 'manta', 60, quadros=34, rigidez=.5, solto=3)
    almofada('almq', Vector((7.06, -6.21, .635)), (.30, .50, .14), 'linho', (0, math.radians(50), 0), 2.4)
    for y0, y1 in ((494, 536), (703, 741)):
        yy = (y0 + y1) / 2; caixa('mesac', 728, 771, y0, y1, .46, .485, 'madeira', .003, 2)['veio'] = 1; caixa('mesaa', 731, 768, y0 + 3, y1 - 3, .41, .46, 'madeira')
        for sx in (731.5, 767.5):
            for sy in (y0 + 3, y1 - 3): perna((sx / 100, -sy / 100, .46), (sx / 100, -sy / 100, 0), .014, .011)
    caixa('liv', 741, 758, 503, 526, .485, .503, 'livro2', .0015, 1); torno('taca', 749, 514, [(.001, .503), (.03, .503), (.055, .53), (.058, .55), (.054, .55), (.045, .53), (.001, .51)], 'areia', 40)
    torno('jarraq', 755, 722, [(.001, .485), (.04, .485), (.068, .53), (.07, .585), (.045, .635), (.026, .65), (.03, .67), (.024, .67), (.02, .65), (.001, .63)], 'terracota', 48); ramos(7.55, -7.22, .66, 9, .38, .17, 'areia', .005)
    aplique(530, 1.36); aplique(712, 1.36)
    caixa('tapeteq', 520, 716, 506, 736, 0, .016, 'tapete', .007, 3)
    # secretária (planta x 596–716; y 438–488) + cadeira
    caixa('secr', 598, 715, 440, 488, .715, .745, 'madeira', .004, 2)['veio'] = 1
    for sx in (603, 710):
        for sy in (445, 483): perna((sx / 100, -sy / 100, .715), (sx / 100, -sy / 100, 0), .017, .012)
    cadeira(656, 420, math.pi)
    caixa('port', 640, 672, 452, 474, .746, .757, 'inox', .003, 2); torno('lapis', 700, 450, [(.001, .745), (.036, .745), (.038, .75), (.038, .84), (.034, .84), (.034, .755), (.001, .755)], 'papel', 32)
    for k, c_ in enumerate(('livro2', 'papel', 'livro1')): caixa('liv', 602, 622, 446, 474 - k * 2, .745 + k * .022, .766 + k * .022, c_, .0015, 1)

# ---------------------------------------------------------------- varanda e envolvente
def tapavista(x, y0=EXT + 1.5, y1=856, z0=.015, z1=2.535):
    """TP 03 (folha 1011): aro em barra 70 x 10 mm com topo em quarto de círculo, cheio com cantoneiras 50 x 50 x 3 encaixadas a cada 36 mm, cor bronze"""
    a, b = -y0 / 100, -y1 / 100; r = a - b
    def contorno(d):                                                        # d: recuo para dentro; pontos (y, z)
        T = math.acos(d / (r - d)); return [(a - d, z0 + d), (b + d, z0 + d), *[(a - (r - d) * math.cos(t), z1 - r + (r - d) * math.sin(t)) for t in [T * i / 24 for i in range(25)]]]
    P, Q = contorno(0), contorno(.01); n = len(P); bm = bmesh.new()
    V = [[[bm.verts.new((x / 100 + s * .035, *p)) for p in L] for s in (-1, 1)] for L in (P, Q)]
    for i in range(n):
        j = (i + 1) % n
        for f in ((V[0][0][i], V[0][0][j], V[1][0][j], V[1][0][i]), (V[0][1][i], V[1][1][i], V[1][1][j], V[0][1][j]), (V[0][0][i], V[0][1][i], V[0][1][j], V[0][0][j]), (V[1][0][i], V[1][0][j], V[1][1][j], V[1][1][i])): bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); novo('tapavista', bm, 'bronze')
    bm = bmesh.new(); h = .034; e = .0042; y = a - .012 - h                 # cantoneiras em V, vistas em planta
    while y > b + .012:
        L = [(-h, y + h), (0, y), (h, y + h), (h, y + h + e), (0, y + e), (-h, y + h + e)]; topo = lambda q: z1 - r - .006 + math.sqrt(max(0, (r - .01)**2 - (a - q)**2))
        B, C = ([bm.verts.new((x / 100 + u, q, z0 + .01 if k else min(topo(q), topo(y)))) for u, q in L] for k in (1, 0))
        for i in range(6): j = (i + 1) % 6; bm.faces.new((B[i], B[j], C[j], C[i]))
        for K in (B, C): bm.faces.new((K[0], K[1], K[4], K[5])); bm.faces.new((K[1], K[2], K[3], K[4]))
        y -= .036
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); novo('tapachapa', bm, 'bronze')

def exterior():
    """piso 1, Rua da Igreja: faixa pavimentada de 55 cm, floreira FL 03 diante de J e K (simétricas), muro junto às máquinas de AVAC e tapa-vistas TP 03 ao meio"""
    G[0] = 'fora'; x0, x1 = -250, 1500; e0, eixo = 215.5, 795.3; Y0, Y1, T = 857, 911, 1.131; esp = lambda a, b: (2 * eixo - b, 2 * eixo - a)
    caixa('lajes', x0, x1, 790, 913, 2.61, 2.86, 'betao')                   # laje do piso 2
    bordo = [x0]
    for a, b, _ in VAOS: bordo += [a + 7, b - 7]; caixa('fach', a + 7, b - 7, 790, EXT, 2.13, 2.61, 'betao')
    for a, b in zip(bordo[::2], [*bordo[1::2], x1]): caixa('fach', a, b, 790, EXT, -.03, 2.61, 'betao')
    for lado in (lambda a, b: (a, b), esp):
        caixa('muro', *lado(e0 - 17.5, e0), EXT, Y1, -.3, 2.61, 'betao')
        for a, b, f in ((e0, 414, 0), (415, 613.5, 1)):                     # duas peças 3a, junta de 10 mm
            caixa('muro', *lado(a, b), Y1 - 12, Y1, .03, T, 'betao', .004, 1); caixa('muro', *lado(a, b), Y0, Y0 + 12, .03, T, 'betao', .004, 1); caixa('muro', *lado(*((b - 12, b) if f else (a, a + 12))), Y0 + 12, Y1 - 12, .03, T, 'betao', .004, 1)
        caixa('funda', *lado(e0, 613.5), Y0, Y1, -.3, .02, 'betao'); caixa('solo', *lado(e0 + 12, 601.5), Y0 + 12, Y1 - 12, .5, .891, 'relva')
        caixa('muro', *lado(613.5, eixo - .5), Y1 - 12, Y1, -.3, T, 'betao', .004, 1)                                   # peça 3b
        caixa('avac', *lado(653.8, 783.8), 834, 889, .05, .945, 'bronze', .006, 1)                                     # caixa de ocultação
    caixa('pav', e0, 2 * eixo - e0, EXT, Y1 - 12, -.15, -.002, 'betao')
    for x, z in ((500.4, .88), (795.3, -.01), (2 * eixo - 500.4, .88)): caixa('pilar', x - 7.5, x + 7.5, 875.4, 890.4, z, 2.61, 'bronze', .003, 1)
    tapavista(eixo)
    r = random.Random(8); bm = bmesh.new()                                  # relva da floreira
    for i in range(5200):
        x, y, h, g, w = r.uniform(2.30, 5.99), -r.uniform(8.71, 8.97), r.uniform(.035, .085), r.uniform(0, 6.28), r.uniform(.0025, .004); d = Vector((r.gauss(0, .02), r.gauss(0, .02), h)); u = Vector((math.cos(g) * w, math.sin(g) * w, 0)); p = Vector((x, y, .888))
        bm.faces.new([bm.verts.new(q) for q in (p - u, p + u, p + d)])
    novo('relvado', bm, 'folha')

def envolvente():
    """casas, árvores e colinas ilustrativas a sul: servem de vista e devolvem luz para dentro"""
    G[0] = 'longe'; r = random.Random(3); Z = -.15
    def bloco(n, x, y, z0, l, p, a, m, ang=0):
        o = caixa(n, -l * 50, l * 50, -p * 50, p * 50, z0, z0 + a, m); o.data.transform(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(ang, 4, 'Z')); return o
    bloco('chao', 0, -200, Z - .5, 700, 500, .5, 'relva'); bloco('rua', 0, -15, Z - .1, 400, 6.6, .12, 'asfalto')
    for y, p in ((-10.35, 2.66), (-19.2, 1.8)): bloco('passeio', 0, y, Z - .1, 400, p, .22, 'betao')
    def casa(x, y, l, p, a, ang, m):
        T = Matrix.Translation((x, y, Z)) @ Matrix.Rotation(ang, 4, 'Z'); bloco('casa', x, y, Z, l, p, a, m, ang)
        bm = bmesh.new(); b = .4; h = p * .21; v = [bm.verts.new(T @ Vector(q)) for q in ((-l/2-b,-p/2-b,a),(l/2+b,-p/2-b,a),(l/2+b,p/2+b,a),(-l/2-b,p/2+b,a),(-l/2+p*.3,0,a+h),(l/2-p*.3,0,a+h))]
        for f in ((0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4),(3,2,1,0)): bm.faces.new([v[i] for i in f])
        novo('telhado', bm, 'telha')
        for k in range(int(a // 2.8)):
            for i in range(int(l // 2.4)):
                xx = -l / 2 + 1.3 + i * 2.4
                for s in (1, -1):
                    o = caixa('jan', xx * 100 - 55, xx * 100 + 55, 0, 6, .95 + k * 2.85, 2.25 + k * 2.85, 'vidroe'); o.data.transform(T @ Matrix.Translation((0, s * (p / 2 + .02), 0)))
                    o = caixa('janm', xx * 100 - 65, xx * 100 + 65, 0, 3, .85 + k * 2.85, 2.35 + k * 2.85, 'branco'); o.data.transform(T @ Matrix.Translation((0, s * (p / 2 + .015), 0)))
    for i in range(120):
        fila = i // 15; y = -33 - fila * 15 - r.uniform(0, 5); x = (i % 15 - 7) * (13.5 + fila * 2) + r.uniform(-3, 3)
        casa(x, y, r.uniform(8, 12), r.uniform(7.5, 9.5), r.choice((3.1, 5.9, 5.9)), r.uniform(-.12, .12), r.choice(('cal', 'cal', 'creme', 'betao')))
    def arvore(s):
        q = np.random.default_rng(s); bm = bmesh.new(); C = [(Vector(q.normal(0, 1, 3) * np.array([.9, .9, .7])) + Vector((0, 0, 4.4)), q.uniform(.8, 1.35)) for _ in range(11)]
        for i in range(20000):
            c, R_ = C[i % 11]; d = Vector(q.normal(0, 1, 3)).normalized(); p = c + d * R_ * q.uniform(.75, 1.05); t = Vector(q.normal(0, 1, 3)).normalized(); u = t.cross(d).normalized(); L = q.uniform(.045, .09)
            bm.faces.new([bm.verts.new(p + w) for w in (t * L, u * L * .6, -t * L, -u * L * .6)])
        bmesh.ops.create_cone(bm, segments=8, radius1=.16, radius2=.08, depth=3.6, matrix=Matrix.Translation((0, 0, 1.8))); return novo('arv', bm, 'arvore')
    base = [arvore(s) for s in range(3)]
    for i in range(110):
        o = base[i] if i < 3 else base[i % 3].copy()
        if i >= 3: bpy.context.collection.objects.link(o); GRUPOS['longe'].append(o)
        y = -19.2 if i < 12 else -27.5 - (i - 12) * 1.25 - r.uniform(0, 4); x = (i - 6) * 8.5 + r.uniform(-1.5, 1.5) if i < 12 else r.uniform(-90, 90); s = r.uniform(.55, .8) if i < 12 else r.uniform(.8, 1.5)
        o.location = (x, y, Z); o.scale = (s, s, s * r.uniform(.9, 1.15)); o.rotation_euler = (0, 0, r.uniform(0, 6))
    for k, (y, h) in enumerate(((-260, 13), (-380, 24))):
        bm = bmesh.new(); a = []
        for i in range(161):
            x = (i - 80) * 9; z = Z + h * (.55 + .45 * noise.noise(Vector((x * .006, k * 7.3, 0)))) + 1.2 * noise.noise(Vector((x * .06, k, 3))); a.append((bm.verts.new((x, y, Z - 1)), bm.verts.new((x, y - 25, z))))
        for p, q in zip(a, a[1:]): bm.faces.new((p[0], q[0], q[1], p[1]))
        novo('colina', bm, 'colina' + str(k), True)

def construir(tex):
    global TEX; TEX = tex
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
    for k in GRUPOS: GRUPOS[k].clear()
    GRUPOS['longe'] = []; arquitetura(); cozinha(); roupeiros(); sanitaria(); mobiliario(); exterior(); envolvente()
    bpy.context.view_layer.update()
    for n, g in GRUPOS.items():
        for o in g:
            o['grupo'] = n
            if n == 'longe': continue
            if o.matrix_world != Matrix.Identity(4): o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
            uv_metros(o)
    return GRUPOS

def luz(cena, sol=(23, 232), fundo=None):
    """céu físico + sol (elevação, azimute em graus a partir de norte, sentido horário: 180 = sul)"""
    w = bpy.data.worlds.new('ceu'); cena.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; s = nt.nodes.new('ShaderNodeTexSky')
    s.sky_type = [i.identifier for i in s.bl_rna.properties['sky_type'].enum_items if 'SCATTERING' in i.identifier or i.identifier == 'NISHITA'][-1]
    s.sun_disc = False; s.sun_elevation = math.radians(sol[0]); s.sun_rotation = math.radians(sol[1]); nt.links.new(s.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .42
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = 9.0; l.angle = math.radians(.9); l.color = (1, .86, .69); o = bpy.data.objects.new('sol', l); cena.collection.objects.link(o)
    a, e = math.radians(sol[1]), math.radians(sol[0]); d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    for x0, x1, _ in VAOS:
        p = bpy.data.lights.new('portal', 'AREA'); p.shape = 'RECTANGLE'; p.size = (x1 - x0) / 100 - .14; p.size_y = 2.12; p.cycles.is_portal = True; q = bpy.data.objects.new('portal', p); cena.collection.objects.link(q); q.location = ((x0 + x1) / 200, -EXT / 100 - .02, 1.07); q.rotation_euler = (math.radians(-90), 0, 0)
    # luz da IS e reforço quente da cozinha (sem janela)
    for x, y, en, t in ((5.75, -1.45, 11, 1.1), (7.2, -1.6, 4, .5), (5.35, -2.62, 4, .3), (2.7, -1.75, 16, 1.4), (6.0, -4.0, 10, .6), (2.6, -4.4, 14, 1.6), (5.9, -5.9, 10, 1.4)):
        p = bpy.data.lights.new('teto', 'AREA'); p.energy = en; p.size = t; p.color = (1, .92, .83); q = bpy.data.objects.new('teto', p); cena.collection.objects.link(q); q.location = (x, y, H - .02)
    for p0, en, r_ in (((7.52, -5.30, 1.33), 3.0, .03), ((7.52, -7.12, 1.33), 3.0, .03), ((3.58, -3.77, 1.8), 16, .05), ((5.75, -.86, 2.06), 4, .05)):
        p = bpy.data.lights.new('ponto', 'POINT'); p.energy = en; p.shadow_soft_size = r_; p.color = (1, .80, .57); q = bpy.data.objects.new('ponto', p); cena.collection.objects.link(q); q.location = p0
