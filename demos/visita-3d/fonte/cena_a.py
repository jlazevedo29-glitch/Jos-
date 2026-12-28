#!/usr/bin/env python3
"""Fração A (T2, topo poente da banda, piso 1), a partir da planta de tetos ARQ-143-0A (paredes, vãos e tetos lidos do DWG, em cm).
Usa os materiais, peças e regras de cena.py (J), cena_y.py (Y) e cena_d.py (D). x para nascente, y para sul."""
import bpy, bmesh, math, random
import cena as J, cena_y as Y, cena_d as D, pecas_y as P
from cena import caixa, cil, torno, tubo, macio, novo, ramos, folhas, perna, puxador, frentes, aplique_disco, maquina, uv_metros, _vira, GRUPOS, G, MATS, DEF, H
from cena_y import com, poe, T, base, meio, pecas, copia, tira, porta, area, I4, par, _c, _I, _E, _T, _t as _tom, PADV
from cena_d import janela, roupeiro
from mathutils import Vector, Matrix
from shapely.geometry import Polygon, LineString, box
HQ = 2.30                                                            # teto do hall dos quartos
DEF['pele'] = ((.60, .49, .36), None, 1, .5, 0, None)                # poltrona em pele clara, como na proposta aprovada
DEF['oliva'] = ((.20, .24, .13), None, 1, .55, 0, None)
DEF['sofa_y'] = ((.70, .565, .42), *DEF['sofa'][1:])                  # o tom do sofá do T3
OLIVEIRA = (456, 946)
def vira(v, x, y, z=0):                                              # como _vira, mas aceita também um ângulo em graus (parede curva)
    return _vira(v, x, y, z) if isinstance(v, str) else Matrix.Translation((x / 100, -y / 100, z)) @ Matrix.Rotation(math.radians(v), 4, 'Z')
def loc(v, x, y, u, d=0): p = vira(v, x, y) @ Vector((u / 100, -d / 100, 0)); return p.x * 100, -p.y * 100

# ---------------------------------------------------------------- parede curva e varanda: arcos concêntricos (centro e raios ajustados às linhas do DWG)
CC = (829.3, 427.5); RI, RM, RE = 679.6, 689.1, 701.1                # face interior, alvenaria e face exterior do betão
RG, RL = 799.3, 809.6                                                # guarda e bordo da laje
def arc(R, a, b, n=56): return [(CC[0] - R * math.cos(t), CC[1] + R * math.sin(t)) for t in [math.radians(a + (b - a) * i / n) for i in range(n + 1)]]
def ang_x(R, x): return math.degrees(math.acos((CC[0] - x) / R))
def curva(a, R=RI, fora=False): x, y = arc(R, a, a, 1)[0]; return x, y, a - 90 if fora else a + 90
A0, A1 = ang_x(RI, 406.2), ang_x(RI, 824.6)
INT = [(395.1, 854.7), (395.1, 913.4), (424.1, 939.0), *arc(RI, A0, A1), (824.6, 1068.8), (868.6, 1068.8)]        # face interior, da janela poente à porta da varanda sul
PE_CURVA = [(364.6, 854.7), *INT, (868.6, 1116.6), *arc(RM, 90, ang_x(RM, 364.6))]
PLANTA = [(364.6, 440.3), (840.6, 440.3), (840.6, 139.3), (1469.8, 139.3), (1469.8, 1116.6), *arc(RM, 90, ang_x(RM, 364.6))]
def prisma(nome, pts, z0, z1, m, ang=30):
    """polígono em planta (cm), extrudido; as curvas ficam suaves"""
    p = Polygon(pts); p = p if p.is_valid else p.buffer(0); q = list(p.exterior.coords)[:-1]; q = [a for i, a in enumerate(q) if math.dist(a, q[i - 1]) > .02]
    bm = bmesh.new(); A, B = ([bm.verts.new((x / 100, -y / 100, z)) for x, y in q] for z in (z0, z1)); n = len(q)
    for i in range(n): j = (i + 1) % n; bm.faces.new((A[i], A[j], B[j], B[i]))
    t = [bm.faces.new(A), bm.faces.new(B)]; [f.normal_update() for f in t]; bmesh.ops.triangulate(bm, faces=t); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); o = novo(nome, bm, m, True); o.data.set_sharp_from_angle(angle=math.radians(ang)); return o
def faixa(nome, L, t, z0, z1, m): return prisma(nome, list(LineString(L).buffer(t, cap_style='flat', join_style='mitre', single_sided=True).exterior.coords), z0, z1, m)

# ---------------------------------------------------------------- paredes
S1 = (1004.1, 1137.1, 148.8, 406.8); S2 = (1170.8, 1425.8, 596.1, 775.1)      # instalações sanitárias: faces do revestimento
PAR = ((840.6, 875.1, 139.3, 474.8), (364.6, 840.6, 440.3, 474.8), (364.6, 395.1, 474.8, 554.7), (1329.1, 1425.8, 139.3, 166.7),
 (990.1, 1002.6, 139.3, 418.8), (1002.6, 1138.6, 139.3, 147.3), (1138.6, 1149.1, 139.3, 418.8), (1002.6, 1047.6, 408.3, 418.8), (1135.6, 1138.6, 408.3, 418.8), (1025.1, 1037.1, 418.8, 582.1),
 (990.1, 1041.1, 582.1, 593.9), (1129.1, 1158.8, 582.1, 594.1), (1158.8, 1425.8, 582.1, 594.6), (990.1, 1002.1, 679.9, 1005.6), (1158.8, 1169.3, 594.6, 682.6), (1158.8, 1169.3, 770.6, 775.1),
 (1002.1, 1064, 775.1, 787.1), (1152, 1170.8, 775.1, 787.1), (1170.8, 1425.8, 776.6, 787.1), (990.1, 1062.1, 1005.6, 1017.6), (1050.1, 1062.1, 1017.6, 1116.6), (988.6, 1050.1, 1107.1, 1116.6),
 (1062.1, 1188.3, 1083.8, 1116.6), (1368.3, 1425.8, 1083.8, 1116.6), (1425.8, 1469.8, 139.3, 594.6), (1427.3, 1469.8, 594.6, 776.6), (1425.8, 1469.8, 776.6, 1116.6))
LIO = ((1002.6, 1004.1, 147.3, 408.3), (1137.1, 1138.6, 147.3, 408.3), (1004.1, 1137.1, 147.3, 148.8), (1004.1, 1047.6, 406.8, 408.3), (1135.6, 1137.1, 406.8, 408.3),
 (1169.3, 1427.3, 594.6, 596.1), (1425.8, 1427.3, 596.1, 775.1), (1169.3, 1427.3, 775.1, 776.6), (1169.3, 1170.8, 596.1, 682.6), (1169.3, 1170.8, 770.6, 775.1))      # cerâmico Specks
# eixo, origem, vão, espessura, dobradiça, lado (ver cena_y): SAN 10, suite, SAN 13 e quarto
PORTAS = (('x', 1047.6, 406.8, 88, 12, 'b', -1), ('x', 1041.1, 582.1, 88, 12, 'a', -1), ('y', 1158.8, 682.6, 88, 12, 'b', -1), ('x', 1064, 775.1, 88, 12, 'a', 1))
# fachada, início, largura, folha de abrir (lado nos eixos locais), largura da folha: VE 19, VE 03, VE 10, VE 02 e VE 03
VAOS = (('n', 875.1, 115, 1, 0), ('n', 1149.1, 180, 1, 78), ('w', 554.7, 300, -1, 95), ('s', 868.6, 120, 1, 0), ('s', 1188.3, 180, 1, 78))
def eixo_vao(f, a, l): return {'n': _vira('n', a + l, 139.3, 0), 's': _vira('s', a, 1116.6, 0), 'w': _vira('w', 364.6, a, 0)}[f]
def correr():
    """VI 04: folha lacada de correr pelo lado da sala, do chão ao teto, com calha embutida e puxador entalhado; o vão vai até ao teto do hall (2,30 m). Aqui aberta"""
    q = dict(m='lacado', bisel=.002, seg=1)
    for a in ((587.9, 593.9), (679.9, 685.9)): caixa('guarn', 988.6, 990.1, *a, 0, 2.398, **q); caixa('guarn', 1002.1, 1003.6, a[0] - .2 * (a[0] > 600), a[1] + .2 * (a[0] < 600), 0, HQ - .002, **q)
    caixa('guarn', 988.6, 990.1, 593.9, 679.9, HQ, 2.398, **q)
    for a in ((593.9, 596.9), (676.9, 679.9)): caixa('aro', 990.1, 1002.1, *a, 0, HQ, 'lacado')
    caixa('aro', 990.1, 1002.1, 596.9, 676.9, HQ - .02, HQ, 'lacado')
    caixa('calhap', 984.1, 986.8, 505, 689, 2.3965, 2.41, 'junta'); y0, y1, z0, z1 = 507, 595, .008, 2.394      # folha com o rasgo do puxador: 4 x 22 cm, 1,4 cm de fundo
    a, b, c, d = 584, 588, .95, 1.17; x0, x1 = 983.3, 987.6; caixa('folha', x0 + 1.4, x1, y0, y1, z0, z1, 'lacado')
    for p in ((y0, a, z0, z1), (b, y1, z0, z1), (a, b, z0, c), (a, b, d, z1)): caixa('folha', x0, x0 + 1.4, *p, 'lacado')
    caixa('puxent', x0 + 1.15, x0 + 1.4, a, b, c, d, 'inox')
def arquitetura():
    G[0] = 'casca'; p = lambda *a, z0=-.01, z1=H + .01, m='parede': caixa('parede', *a, z0, z1, m)
    for r in PAR: p(*r)
    for r in LIO: p(*r, m='specks')
    prisma('parede', PE_CURVA, -.01, H + .01, 'parede')
    for r in ((1047.6, 1135.6, 408.3, 418.8), (1041.1, 1129.1, 582.1, 594.1), (1158.8, 1169.3, 682.6, 770.6), (1064, 1152, 775.1, 787.1)): p(*r, z0=2.12)
    p(990.1, 1002.1, 593.9, 679.9, z0=HQ)
    p(1047.6, 1135.6, 406.8, 408.3, z0=2.12, m='specks'); p(1169.3, 1170.8, 682.6, 770.6, z0=2.12, m='specks')
    for r in ((875.1, 990.1, 139.3, 167.3), (1149.1, 1329.1, 139.3, 166.7), (364.6, 395.1, 554.7, 854.7), (868.6, 988.6, 1068.8, 1116.6), (1188.3, 1368.3, 1083.8, 1116.6)): p(*r, z0=PADV)
    prisma('teto', PLANTA, H, H + .12, 'teto'); caixa('teto', 1002.1, 1158.8, 594.1, 775.1, HQ, H + .02, 'teto')
    s = Polygon(PLANTA).intersection(box(300, 100, 996.1, 1120)); prisma('soalho', list(s.exterior.coords), -.1, 0, 'soalho')
    for r in ((1143.9, 1469.8, 139.3, 588.3), (996.1, 1143.9, 412.8, 588.3), (996.1, 1164.8, 588.3, 781.1), (996.1, 1469.8, 781.1, 1116.6)): caixa('soalho', *r, -.1, 0, 'soalho')
    for r in ((996.1, 1143.9, 139.3, 412.8), (1164.8, 1469.8, 588.3, 781.1)): caixa('flow', *r, -.1, 0, 'specks')
    G[0] = 'fixo'
    # rodapés 70 x 12 mm: (vira a, coordenada da face, início, fim)
    for v, c, a, b in (('e',875.1,150.5,474.8),('w',990.1,150.5,418.8),('e',395.1,535,554.7),('s',554.7,376,395.1),('n',854.7,376,395.1),('w',990.1,686,1017.6),('e',868.6,1068.8,1105),
                       ('e',1149.1,150.5,418.8),('w',1329.1,150.5,166.7),('s',166.7,1329.1,1425.8),('w',1425.8,166.7,521),('n',582.1,1135.2,1157.7),('e',1037.1,418.8,580),
                       ('e',1002.1,686,775.1),('n',775.1,1002.1,1057.9),('w',1158.8,594.1,676.5),('s',594.1,1003.7,1035),('s',594.1,1135.2,1158.8),
                       ('s',787.1,1158.1,1425.8),('w',1425.8,787.1,1083.8),('n',1083.8,1368.3,1425.8),('n',1083.8,1062.1,1188.3),('e',1062.1,1006,1083.8),('e',1188.3,1083.8,1105),('w',1368.3,1083.8,1105)):
        t = 1.2; caixa('rodape', *{'e': (c, c + t, a, b), 'w': (c - t, c, a, b), 's': (a, b, c, c + t), 'n': (a, b, c - t, c)}[v], 0, .07, 'lacado', .002, 1)
    faixa('rodape', INT, -1.2, 0, .07, 'lacado')
    for e, x, y, l, es, d, s in PORTAS: com(T(x, y) if e == 'x' else Matrix.Translation(((x + es) / 100, -y / 100, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), porta, l, es, d, s)
    tira([o for o in GRUPOS['fixo'] if base(o) == 'guarn' and (787 < meio(o)[1] < 789 and meio(o)[0] < 1064 or meio(o)[0] > 1136 and 405 < meio(o)[1] < 407)])      # onde a porta encosta ao roupeiro e à parede não há guarnição
    correr()
    for f, a, l, k, xm in VAOS: com(eixo_vao(f, a, l), janela, l, k, xm)

# ---------------------------------------------------------------- cozinha e roupeiros
def cozinha():
    """parede norte; local: x de poente para nascente, 0 no início da coluna do micro-ondas (x = 395,1)"""
    G[0] = 'fixo'; g = 'greige'; L = 59.5; TT = 2.392; a0, b0 = 60, 360
    def forno(a, b, z0, z1):
        caixa('forno', a + .3, b - .3, L - 2.2, L + .2, z0, z1, 'preto', .002, 1); caixa('fornob', a + .3, b - .3, L + .2, L + .4, z1 - .1, z1 - .003, 'inox', .001, 1); zz = z1 - .135
        tubo('fornop', [((a + 7) / 100, -(L + 3.6) / 100, zz), ((b - 7) / 100, -(L + 3.6) / 100, zz)], .006, 'inox', suave=False)
        for x in (a + 9, b - 9): tubo('fornop', [(x / 100, -L / 100, zz), (x / 100, -(L + 3.6) / 100, zz)], .005, 'inox', suave=False)
        cil('botao', 0, 0, 0, .018, .014, 'inox', seg=24, bisel=.002).matrix_world = Matrix.Translation(((a + b) / 200, -(L + .4) / 100, z1 - .054)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    caixa('corpo', .1, a0, 0, 57, .1, TT, g); frentes(.1, a0, L, .1, .88, [], g); forno(0.1, a0, .885, 1.355); frentes(.1, a0, L, 1.36, TT, [], g); puxador(53.5, L, .80, 0, 1); puxador(53.5, L, 1.44, 0, 1)      # micro-ondas
    for a, b, x in ((b0, 420, 366.5), (420.1, 479.9, 473.4)):              # frigorífico encastrado e bomba de calor
        caixa('corpo', a, b, 0, 57, .1, TT, g); frentes(a, b, L, .1, .88, [], g); frentes(a, b, L, .88, 2.02, [], g); frentes(a, b, L, 2.02, TT, [], g)
        for z in (.80, .97): puxador(x, L, z, 0, 1)
    lx0, lx1, ly0, ly1 = 246, 294, 9, 49; caixa('rodacoz', .1, 479.9, 0, 51, 0, .1, g)
    for a in ((a0, lx0 - 1, 0, 55.5, .1, .868), (lx1 + 1, b0, 0, 55.5, .1, .868), (lx0 - 1, lx1 + 1, 0, 55.5, .1, .66), (lx0 - 1, lx1 + 1, 0, ly0 - 1, .66, .868), (lx0 - 1, lx1 + 1, ly1 + 1, 55.5, .66, .868)): caixa('fundo', *a, 'junta')
    frentes(60, 120, L, .1, .868, [], 'carvalho'); puxador(114, L, .80, 0, 1); frentes(120, 180, L, .1, .27, [], 'carvalho'); forno(120, 180, .275, .86)
    for z0, z1 in ((.1, .36), (.36, .62), (.62, .868)): frentes(180, 240, L, z0, z1, [], 'carvalho'); puxador(210, L, (z0 + z1) / 2, 0, 1)
    for a, b, x in ((240, 300, 246), (300, 360, 330)): frentes(a, b, L, .1, .868, [], 'carvalho'); puxador(x, L, .80, 0, 1)      # lava-loiça e máquina de loiça
    for a in ((a0, lx0, 0, 61), (lx1, b0, 0, 61), (lx0, lx1, 0, ly0), (lx0, lx1, ly1, 61)): caixa('tampo', *a, .868, .888, 'pedra')
    caixa('backsplash', a0, b0, 0, 1.2, .888, 1.60, 'pedra')
    for a in ((lx0, lx1, ly0, ly0 + .4), (lx0, lx1, ly1 - .4, ly1), (lx0, lx0 + .4, ly0, ly1), (lx1 - .4, lx1, ly0, ly1)): caixa('cuba', *a, .70, .886, 'inox')
    caixa('cuba', lx0, lx1, ly0, ly1, .696, .702, 'inox'); torno('ralo', 270, 29, [(.001, .7035), (.035, .7035), (.042, .7025)], 'cromado', 32)
    x, y = 2.70, -.05; cil('tor', 270, 5, .888, .90, .026, 'cromado', bisel=.003); tubo('tor', [(x, y, .89), (x, y, 1.12), (x, y, 1.27), (x, y - .05, 1.315), (x, y - .13, 1.315), (x, y - .185, 1.27), (x, y - .19, 1.17)], .0115, 'cromado', res=16); tubo('tor', [(x + .02, y, .955), (x + .075, y, .985)], .007, 'cromado', suave=False)
    caixa('placa', 121, 179, 5, 55.5, .888, .8925, 'preto', .002, 2)
    caixa('corpos', a0, b0, 0, 33, 1.60, TT, g); frentes(a0, b0, 35, 1.60, TT, [120, 180, 240, 300], g)
    for x in (114, 126, 234, 246, 354): puxador(x, 35, 1.665, 0, 1)
    caixa('exaustor', 120.5, 179.5, 2.5, 37.5, 1.572, 1.60, 'inox', .002, 1); caixa('led', a0 + 2, b0 - 2, 27.5, 29, 1.594, 1.5995, 'luz')
def roupeiros():
    com(_vira('w', 1025.1, 418.9, 0), roupeiro, 163.1, 35, [40.8, 81.55, 122.3], (35.8, 45.8), 2.392)              # ARM 12: entrada e quadro elétrico (meia frente fica por trás da porta de correr aberta)
    com(_vira('n', 1425.7, 582.1, 0), roupeiro, 267.8, 60, [66.95, 133.9, 200.85], (61.9, 71.9, 195.8, 205.8), 2.392)       # ARM 06: suite
    com(_vira('e', 1002.1, 1005.5, 0), roupeiro, 218.3, 59.8, [54.6, 109.2, 163.7], (49.6, 59.6, 158.7, 168.7), 2.392)   # ARM 04: quarto
    com(_vira('w', 1050.1, 1017.7, 0), roupeiro, 89.3, 60, [44.65], (39.6, 49.6), 2.392)                              # ARM 09: máquina de lavar roupa

# ---------------------------------------------------------------- instalações sanitárias (peças da J)
LAVS = (('e', 1004.1, 355.5, -40, 40.5), ('s', 1221.7, 596.1, -40.1, 40.3)); ESPELHOS = [(x, y, v) for v, x, y, *_ in LAVS]
WCS = (('e', 1004.1, 277, 67.5), ('s', 1295.6, 596.1, 67)); DUCHES = (('e', 1004.1, 194.4), ('s', 1379.8, 596.1))
TOALHEIROS = (('w', 1137.1, 284), ('n', 1292, 775.1))
def sanitarias():
    L = pecas(J.sanitaria); N = lambda *n: [o for o in L if base(o) in n]; s = .776
    lav = N('lav', 'valv', 'torlav', 'espelho', 'esparo', 'aplq', 'aplql', 'frasco', 'frascot', 'copo'); wc = N('sanita', 'tampo_s', 'placac', 'placab'); rolo = N('rolo', 'rolop'); du = N('ralol', 'braco', 'chuv', 'term', 'mang', 'mchuv'); toa = N('toalha')
    Ml = Matrix.Translation((-5.75, s, 0)); Mw = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-6.365, 2.424, 0)); Md = Matrix.Translation((-7.30, s, 0))
    for v, x, y, x0, x1 in LAVS: M = _vira(v, x, y, 0); poe(M @ Ml, copia(lav)); com(M, Y.movel_is, x0, x1, (x0 + x1) / 2); poe(M @ T(-6, 0) @ Ml, copia(toa))
    for v, x, y, dr in WCS: M = _vira(v, x, y, 0); poe(M @ Mw, copia(wc)); poe(M @ T(dr, 0) @ Mw, copia(rolo))
    for v, x, y in DUCHES: poe(_vira(v, x, y, 0) @ Md, copia(du))
    tira(L); com(T(1004.1, 240), Y.resguardo, 133); com(_vira('e', 1333.7, 775.1, 0), Y.resguardo, 179)
    for v, x, y in TOALHEIROS: com(_vira(v, x, y, 0), P.toalheiro, 1)

# ---------------------------------------------------------------- eletricidade e AVAC (projeto 1697, piso 1, fração 8 dos projetos de especialidade: ELE-401, 441, 501 e 601, MVE-131)
# pontos centrados com os objetos, a pedido do cliente
FOCOS = ((932.6, 209, 20, H), (932.6, 336, 20, H), (932.6, 463, 20, H), (1093, 490, 18, H), (1225, 490, 20, H), (1359, 490, 20, H), (1107, 830, 20, H), (1107, 932, 20, H), (1107, 1034, 20, H),
         (1070.6, 277, 18, H), (1070.6, 355.5, 18, H), (1221.7, 684, 18, H), (1295.6, 684, 18, H))
MESA = (538, 800); PE = (797, 1064); SOFA = (690, 1042); CENTRO = (874, 870); ARCO = (706, 766); UI3 = 922                        # a máquina da sala fica centrada com o móvel (no projeto está 18 cm a norte)
DISCOS = [(*curva(59)[:2], curva(59)[2], 1.75), (*curva(79)[:2], curva(79)[2], 1.75), (990.1, 749, 'w', 1.75), (1002.1, 729, 'e', 1.75)]
CAMAS = (('w', 1425.8, 307.6), ('w', 1425.8, 935)); QUADRO = 336; ESPELHO = 307.6
PLP_EXT = ((352.6, 518.8, 'w'), curva(49.4, RE, True), (1021.4, 1128.6, 's'), (1399, 1128.6, 's')); LE_N = ((848, 127.3, 'n'),)
UIS = (('s', 1377, 166.7, 'UI 8.1'), ('n', 1128, 1083.8, 'UI 8.2'), ('w', 990.1, UI3, 'UI 8.3')); UI_Z = J.UI_Z; PAVIM = (684, 742)
APARELHOS = [
    ('i1', 990.1, 175, 1.10, 'w', _I, 'Comutador: focos da entrada.'), ('i1', 875.1, 421, 1.10, 'e', _I, 'Comutador: focos da entrada.'), ('i2', 875.1, 428.1, 1.10, 'e', _I, 'Comutador duplo: aplique e ponto de teto da zona de estar, este deixado por equipar.'), ('i2', 875.1, 435.2, 1.10, 'e', _I, 'Comutador duplo: apliques da parede curva e candeeiro da mesa.'), ('e', 875.1, 442.3, 1.10, 'e', _E, 'Comando do estore da sala, junto aos interruptores: no projeto fica por trás da porta de correr.'),
    ('i1', 739.9, 476, 1.10, 's', _I, 'Interruptor: luz da bancada.'), *par(505, 476, 1.10, 's', 2, 'Conjunto de duas tomadas Schuko na bancada, IP21.', 'x'), ('i1', 395.1, 545, 1.10, 'e', _I, 'Comutador: luzes da varanda.'),
    ('i2', 395.1, 890, 1.10, 'e', _I, 'Comutador duplo: apliques da parede curva e candeeiro da mesa.'), ('i2', 846.6, 1068.8, 1.10, 'n', _I, 'Comutador duplo: aplique e ponto de teto da zona de estar, este deixado por equipar.'),
    *par(990.1, 712, .30, 'w', 2, 'Conjunto de duas tomadas Schuko.', 'y'), *par(990.1, UI3, .62, 'w', 3, 'Conjunto de três tomadas Schuko, para a televisão.', 'y'),
    ('i1', 1158.8, 618, 1.10, 'w', _I, 'Comutador: aplique do hall dos quartos.'), ('i2', 1158.8, 661, 1.10, 'w', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), ('i1', 1158.8, 653.9, 1.10, 'w', _I, 'Comutador: aplique do hall dos quartos.'), ('i1', 1002.1, 729, 1.10, 'e', _I, 'Comutador: aplique do hall dos quartos.'), *par(1002.1, 729, .30, 'e', 1, _tom, 'y'),
    ('i2', 1037.1, 436, 1.10, 'e', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), ('i2', 1146, 582.1, 1.10, 'n', _I, 'Comutador duplo: focos e apliques da suite.'), ('e', 1146, 582.1, 1.171, 'n', _E, 'Comando local do estore da suite.'), *par(1149.1, 386, .30, 'e', 2, 'Conjunto de duas tomadas Schuko, para a televisão.', 'y'),
    *par(1004.1, 305, 1.10, 'e', 1, 'Tomada Schuko junto ao lavatório.', 'y'), *par(1137.1, 284, .30, 'w', 1, 'Alimentação do toalheiro elétrico.', 'y'), *par(1269, 596.1, 1.10, 's', 1, 'Tomada Schuko junto ao lavatório.', 'x'), *par(1292, 775.1, .30, 'n', 1, 'Alimentação do toalheiro elétrico.', 'x'),
    ('i2', 1169, 787.1, 1.10, 's', _I, 'Comutador duplo: focos e apliques do quarto.'), ('e', 1169, 787.1, 1.171, 's', _E, 'Comando local do estore do quarto.'), *par(1325, 787.1, .30, 's', 1, _tom, 'x'), *par(1145, 1083.8, .30, 'n', 2, 'Conjunto de duas tomadas Schuko.', 'x'), ('i1', 1152, 1083.8, 1.10, 'n', _I, 'Comutador: luzes da varanda.')]
CAB = [(tp, *loc(*c, u + (k - .5) * 7.1, 3.6), .78, c[0], tt, tx) for c in CAMAS for u in (-93, 95) for k, tp, tt, tx in ((0, 'i2', _I, 'Comutador duplo: focos e aplique de cabeceira.'), (1, 't', _T, 'Tomada Schuko à cabeceira.'))]
def eletrico():
    L = [[x / 100, z, y / 100, .055, t, f'{d} {_c}'] for _, x, y, z, _, t, d in [*APARELHOS, *CAB]]; l = lambda x, y, z, r, t, d: L.append([x / 100, z, y / 100, r, t, f'{d} Posição do projeto de eletricidade, centrada com o objeto. Modelo de luminária ilustrativo.'])
    L.append([PAVIM[0] / 100, .02, PAVIM[1] / 100, .09, _T, 'Caixa de pavimento com duas tomadas Schuko, na posição do projeto de eletricidade. Modelo ilustrativo.'])
    for v, x, y in TOALHEIROS: a, b = loc(v, x, y, 0, 8); L.append([a / 100, 1.37, b / 100, .26, 'Toalheiro elétrico', 'Toalheiro elétrico cromado, 50 x 90 cm. Alimentação prevista no projeto de eletricidade; modelo, altura e posição ilustrativos.'])
    L.append([PE[0] / 100, 1.42, PE[1] / 100, .2, 'Candeeiro de pé', 'Candeeiro de pé em latão com abajur em linho. Proposta de decoração, ligado a tomada.'])
    L.append([8.59, 1.85, 8.61, .22, 'Candeeiro de pé', 'Candeeiro de pé em arco, base em pedra branca. Proposta de decoração, ligado à caixa de pavimento.'])
    for x, y, _, z in FOCOS: l(x, y, z, .075, 'Foco de teto', 'Foco encastrado no teto falso.')
    for x, y, v, z in DISCOS: l(*loc(v, x, y, 0, 4), z, .18, 'Aplique', 'Ponto de luz de parede, com disco em tecido e esfera em latão.')
    l(*MESA, 1.80, .40, 'Candeeiro da mesa', 'Candeeiro de papel sobre a mesa de refeições.')
    for v, x, y in CAMAS:
        for u in (-93, 93): l(*loc(v, x, y, u, 15), 1.40, .2, 'Aplique de cabeceira', 'Ponto de luz de parede.')
    for x, y, v in ESPELHOS: l(*loc(v, x, y, 0, 4), 2.10, .32, 'Aplique do espelho', 'Ponto de luz de parede sobre o espelho.')
    for x, y, v in (*PLP_EXT, *LE_N): l(*loc(v, x, y, 0, 4), 2.0, .15, 'Aplique exterior', 'Ponto de luz de parede exterior.')
    for v, x, y, n in UIS:
        for k in (-27, 0, 27): a, b = loc(v, x, y, k, 12); L.append([a / 100, UI_Z + .15, b / 100, .23, 'Ar condicionado', f'Unidade interior mural Midea ({n}). Posição do projeto de AVAC. Altura e dimensões ilustrativas.'])
    return L
def eletricidade():
    G[0] = 'fixo'; P.aparelhagem(APARELHOS); G[0] = 'movel'; P.aparelhagem(CAB); G[0] = 'fixo'
    a, b = PAVIM; caixa('cxpav', a - 6.4, a + 6.4, b - 8, b + 8, 0, .0035, 'inox', .0012, 2); caixa('cxpavt', a - 5.4, a + 5.4, b - 7, b + 7, .003, .0050, 'inox', .0008, 1); caixa('cxpavr', a - 2.2, a + 2.2, b + 5.0, b + 6.2, .0049, .0053, 'preto')
    for x, y, _, z in FOCOS:
        torno('foco', x, y, [(.001, z - .012), (.034, z - .012), (.036, z - .002), (.046, z - .003), (.048, z + .001)], 'branco', 32); torno('focol', x, y, [(.001, z - .0125), (.032, z - .0125)], 'luz', 24)
    for x, y, v, z in DISCOS: com(vira(v, x, y), aplique_disco, 0, 0, z, 's')
    for v, x, y, *_ in UIS: maquina(x, y, v)
    G[0] = 'fora'
    for x, y, v in (*PLP_EXT, *LE_N): com(vira(v, x, y, 2.0), Y.caixilho, 5, 8, .08, 'bronze')
    G[0] = 'fixo'

# ---------------------------------------------------------------- mobiliário
def mesa_caixa(u, d):
    """mesa de cabeceira em carvalho, gaveta e nicho aberto"""
    for a in ((u - 22, u - 20.2, .10, .48), (u + 20.2, u + 22, .10, .48)): caixa('mesaq', a[0], a[1], d - 19, d + 18, a[2], a[3], 'madeira', .0015, 1)
    for z in ((.10, .118), (.30, .318), (.462, .48)): caixa('mesaq', u - 20.2, u + 20.2, d - 19, d + 18, *z, 'madeira', .0015, 1)['veio'] = 1
    caixa('mesaq', u - 20.2, u + 20.2, d - 19, d - 18, .118, .30, 'madeira'); caixa('mesaq', u - 20, u + 20, d - 18, d + 17.4, .321, .459, 'madeira', .0015, 1)['veio'] = 1
    com(T(u, d + 17.4), puxador, 0, 0, .39, 0, 1, 'latao', .014)
    for sx in (-19, 19):
        for sy in (-16, 15): cil('mesaqp', u + sx, d + sy, 0, .10, .011, 'latao2', seg=20)
    caixa('liv', u - 13, u + 9, d - 13, d + 4, .118, .138, 'livro2', .0015, 1); caixa('liv', u - 12, u + 8, d - 12, d + 3, .138, .154, 'papel', .0015, 1)
def oliveira(x, y):
    X, Z = x / 100, -y / 100; torno('potol', x, y, [(.001, 0), (.135, 0), (.15, .01), (.205, .30), (.215, .40), (.205, .415), (.190, .41), (.185, .36), (.001, .36)], 'areia', 64); torno('terra', x, y, [(.001, .368), (.187, .362)], 'terra', 40)
    for q, r in (([(X, Z, .35), (X + .03, Z + .01, .62), (X - .03, Z + .03, .90), (X + .01, Z + .02, 1.25)], .021), ([(X - .02, Z + .02, .82), (X + .11, Z + .06, 1.05), (X + .20, Z + .10, 1.28)], .013), ([(X - .02, Z + .02, .88), (X - .10, Z + .03, 1.08), (X - .15, Z + .06, 1.32)], .012), ([(X, Z + .02, 1.0), (X + .03, Z + .12, 1.2), (X + .04, Z + .20, 1.40)], .010)): tubo('tronco', q, r, 'ramo', res=6)
    for dx, dy, z in ((.01, .02, 1.30), (.19, .10, 1.28), (-.14, .06, 1.34), (.04, .20, 1.40), (.03, .07, 1.58)): folhas('ramagem', (X + dx, Z + dy, z), 420, .30, .38, .050, 'oliva')
def pousado(M, espelho=False):
    """quadro ou espelho de 120 x 210 cm, com moldura fina em carvalho, encostado à parede"""
    n0 = len(GRUPOS['movel']); a, h = .60, 2.07; caixa('moldura', -a * 100 - 1.6, a * 100 + 1.6, .2, 3.4, 0, h + .032, 'madeira', .002, 1); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((u, -.0346, z)) for u, z in ((-a, .016), (a, .016), (a, h + .016), (-a, h + .016))]); k = bm.loops.layers.uv.new('UVMap')
    for l, w in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[k].uv = w
    bm.normal_update(); L = GRUPOS['movel'][n0:]; G[0] = 'especial' if espelho else 'movel'; L.append(novo('espelhoq' if espelho else 'tela', bm, 'espelho' if espelho else 'quadro2')); G[0] = 'movel'; t = math.radians(2.7)
    for o in L: o.data.transform(M @ Matrix.Translation((0, -.004 - (h + .032) * math.sin(t), .002)) @ Matrix.Rotation(-t, 4, 'X'))
def mobiliario():
    L = pecas(J.mobiliario); N = lambda *n: [o for o in L if base(o) in n]; G[0] = 'movel'
    cl = [o for o in L if meio(o)[0] > 500 and meio(o)[1] > 490 and base(o) not in ('cortina', 'calha', 'painel', 'painelt', 'ap', 'apa', 'apf', 'apt', 'apo')]
    for (v, x, y), t, m in zip(CAMAS, ({}, {'manta': 'areia'}), ((P.mesa_pedra, P.mesa_pedra), (mesa_caixa, mesa_caixa))): Y.cama(cl, v, x, y, t, m)
    # sofá em L da Y (T3), a 85 % do comprimento para caber aqui, com a chaise do lado da varanda sul; mesa de centro oval e tapete até por baixo da poltrona
    n0 = len(GRUPOS['movel']); Y.sofa_l(); sf = GRUPOS['movel'][n0:]; M = Matrix.Translation((SOFA[0] / 100, -SOFA[1] / 100, 0)) @ Matrix.Diagonal((.90, -.85, 1, 1)) @ Matrix.Translation((-4.56, 11.84, 0))
    for o in sf:
        o.data.transform(M @ o.matrix_world); o.matrix_world = I4.copy(); o.data.flip_normals()
        if o['mat'] == 'sofa': o['mat'] = 'sofa_y'; o.data.materials.clear(); o.data.materials.append(J.mat('sofa_y'))
    mc = [o for o in L if base(o) in ('mc', 'mcp', 'tabuleiro', 'vasinho', 'taca', 'liv', 'haste', 'botoes', 'ramo') and 180 < meio(o)[0] < 300 and 540 < meio(o)[1] < 700]
    poe(T(*CENTRO) @ Matrix.Diagonal((.85, .85, 1, 1)) @ T(-240, -620), copia(mc)); caixa('tapete', 728, 942, 626, 1040, 0, .018, 'tapete', .008, 3)
    J.arco((ARCO[0] / 100, -ARCO[1] / 100), (CENTRO[0] / 100, -CENTRO[1] / 100))
    # móvel baixo suspenso, por baixo da máquina
    a0 = UI3 - 90; o = caixa('mbaixo', 952.2, 989.9, a0, a0 + 180, .20, .50, 'madeira', .002, 1); o['veio'] = 1
    for i in range(3): o = caixa('mbaixof', 950.2, 952.2, a0 + 60 * i + .15, a0 + 60 * i + 59.85, .202, .498, 'madeira', .0015, 1); o['veio'] = 1; o['desl'] = i * .8
    caixa('liv', 960, 982, a0 + 128, a0 + 158, .501, .52, 'livro2', .002, 1); caixa('liv', 961, 980, a0 + 130, a0 + 156, .52, .536, 'papel', .002, 1); torno('taca', 971, a0 + 143, [(.001, .537), (.03, .537), (.058, .566), (.062, .588), (.058, .588), (.05, .57), (.001, .545)], 'areia', 40)
    x, y = 971, a0 + 26; torno('jarraq', x, y, [(.001, .501), (.05, .501), (.082, .56), (.085, .63), (.055, .70), (.032, .72), (.037, .745), (.031, .745), (.026, .72), (.001, .70)], 'terracota', 48); ramos(x / 100, -y / 100, .73, 9, .42, .17, 'areia', .005)
    n0 = len(GRUPOS['movel']); P.eames(796, 693, math.atan2(-.75, .66) - math.pi / 2)
    for o in GRUPOS['movel'][n0:]: o.data.transform(Matrix.Translation((0, 0, -.014)))
    P.candeeiro_pe(*PE); oliveira(*OLIVEIRA)
    # mesa de refeições 2,20 x 1,00 m, oito cadeiras e candeeiro de papel
    x, y = MESA; caixa('mj', x - 50, x + 50, y - 110, y + 110, .715, .75, 'madeira', .008, 3)
    for s in (-1, 1): caixa('mjp', x - 33, x + 33, y + s * 78 - 5, y + s * 78 + 5, 0, .715, 'madeira', .012, 3)
    for dy in (-66, 0, 66): J.cadeira(x + 53, y + dy, math.pi / 2); J.cadeira(x - 53, y + dy, -math.pi / 2)
    J.cadeira(x, y + 114, 0); J.cadeira(x, y - 114, math.pi)
    mj = [o for o in L if base(o) in ('prato', 'fruta', 'jarra', 'haste', 'botoes', 'ramo', 'cand', 'cabo', 'floreta', 'lamp') and math.dist(meio(o)[:2], (358, 377)) < 60]; M = T(x, y) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ T(-358, -377); poe(M, copia(mj))
    # pousados no chão, com o mesmo formato: quadro no corredor da entrada, centrado com o foco do meio, e espelho na suite, em frente à cama
    pousado(_vira('e', 876.4, QUADRO, 0)); pousado(_vira('e', 1150.3, ESPELHO, 0), True)
    # cozinha: apontamentos da J
    K = _vira('s', 395.1, 474.8, 0); c = [o for o in L if meio(o)[1] < 110 and meio(o)[0] < 480 and meio(o)[2] > .8]
    for o in copia(c): q = meio(o)[0]; poe(K @ T(-64 if q < 170 else -70 if q > 370 else -62, -76.5), [o])
    tira(L); G[0] = 'movel'
    # véus de teto a chão: suite, janela poente e quarto; as portas ficam livres
    for M, L_ in ((_vira('s', 1149.1, 166.7, 0), ((3, 60), (112, 183))), (_vira('e', 395.1, 854.7, 0), ((2, 96), (262, 297))), (_vira('n', 1368.3, 1083.8, 0), ((-6, 84), (100, 186)))):
        for p, q in L_: com(M, Y.veus, p, q, 8)
        com(M, lambda: caixa('calha', L_[0][0] - 1, L_[-1][1] + 1, 5.5, 10.5, 2.385, 2.40, 'branco'))

# ---------------------------------------------------------------- galerias, varanda e envolvente
def poltrona_ext(x, y, ang):
    """poltrona baixa de exterior, estrutura à cor bronze e almofadas em tecido claro; local: frente para sul"""
    n0 = len(GRUPOS[G[0]]); t = lambda *p: tubo('pext', p, .011, 'bronze', suave=False)
    for s in (-1, 1): t((s * .35, -.34, 0), (s * .35, -.34, .56), (s * .35, .32, .56), (s * .35, .32, 0)); t((s * .35, -.34, .22), (s * .35, .32, .22))
    for yy in (-.34, .32): t((-.35, yy, .22), (.35, yy, .22))
    t((-.35, .32, .56), (-.33, .37, .72), (.33, .37, .72), (.35, .32, .56)); macio('aext', -32, 32, -26, 33, .235, .40, 'linho', .04, .012); macio('aext', -32, 32, -33, -20, .40, .76, 'linho', .045, .014)
    poe(T(x, y) @ Matrix.Rotation(ang, 4, 'Z'), GRUPOS[G[0]][n0:])
X1 = 2200
LAJE = [(149.6, 428.3), *arc(RL, 0, 90, 90), (X1, CC[1] + RL), (X1, -20.8), (828.6, -20.8), (828.6, 428.3)]
CASA = [(149.6, 428.3), (828.6, 428.3), (828.6, 127.3), (X1 + 9, 127.3), (X1 + 9, 1128.6), *arc(RE, 90, ang_x(RE, 352.6)), (352.6, 477.3), (149.6, 477.3)]
def exterior():
    """galerias norte e sul e varanda curva a poente: lajetas de betão 50 x 50, pilares 15 x 15, guarda GUA 01 e tapa-vistas TP 04"""
    G[0] = 'fora'; prisma('lajes', LAJE, 2.61, 2.86, 'betao'); prisma('lajes', LAJE, -.36, -.075, 'betao')
    piso = Polygon([(149.6, 430), *arc(RG - 3, 0, 90, 90), (X1, CC[1] + RG - 3), (X1, -10), (832, -10), (832, 428.3)]).difference(Polygon(CASA).buffer(0)); bm = bmesh.new()      # lajetas com junta aberta
    for i in range(X1 // 50 + 1):
        for j in range(-1, 26):
            q = box(i * 50 + .25, j * 50 + .25, i * 50 + 49.75, j * 50 + 49.75).intersection(piso)
            for r in getattr(q, 'geoms', [q]):
                if r.geom_type == 'Polygon' and r.area > 4: c = list(r.exterior.coords)[:-1]; f = bm.faces.new([bm.verts.new((x / 100, -y / 100, -.02)) for x, y in c])
    bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; novo('lajetas', bm, 'betao')
    z = (-.075, 2.61, 'betao')
    for f, c, x0 in (('n', (127.3, 139.3), 828.6), ('s', (1116.6, 1128.6), 829.3)):
        b = [x0]
        for a, w in sorted((a, w) for g, a, w, *_ in VAOS if g == f): b += [a + 5, a + w - 5]; caixa('fach', a + 5, a + w - 5, *c, 2.13, 2.61, 'betao')
        for p, q in zip(b[::2], [*b[1::2], X1]): caixa('fach', p, q, *c, *z)
    caixa('fach', 828.6, 840.6, 139.3, 428.3, *z); caixa('fach', 364.6, 840.6, 428.3, 440.3, *z); caixa('fach', 149.6, 364.6, 428.3, 477.3, *z); caixa('fach', 352.6, 364.6, 477.3, 559.7, *z); caixa('fach', 352.6, 364.6, 559.7, 849.7, 2.13, 2.61, 'betao')
    prisma('fach', [(352.6, 849.7), *arc(RE, ang_x(RE, 352.6), 90), *arc(RM, 90, ang_x(RM, 364.6)), (364.6, 849.7)], *z)
    for x, y, a in ((48.2, 455.8, 0), (164, 838.5, 32.3), (317.2, 1018.4, 48), (541, 1154.6, 67.5), (831.4, 1209.6, 0), (1139.6, 1209.6, 0), (1447.7, 1209.6, 0), (1756, 1209.6, 0), (856.2, 6.7, 0), (1157.3, 6.7, 0), (1447.8, 6.7, 0), (1756, 6.7, 0)):
        o = caixa('pilar', -7.5, 7.5, -7.5, 7.5, -.02, 2.61, 'bronze', .003, 1); o.data.transform(T(x, y) @ Matrix.Rotation(math.radians(a), 4, 'Z'))
    for g in ([(149, 438.5), *arc(RG, .8, 90, 90), (X1, CC[1] + RG)], [(838, 126), (838, -11), (X1, -11)]):          # guarda
        R = LineString(g)
        for w, z0, z1 in ((2.5, 1.06, 1.08), (1, .06, .08)): prisma('corrimao', list(R.buffer(w, cap_style='flat', join_style='mitre').exterior.coords), z0, z1, 'bronze')
        k = 5; bm = bmesh.new()
        while k < R.length:
            p, q = R.interpolate(k), R.interpolate(min(R.length, k + 1)); M = Matrix.Translation((p.x / 100, -p.y / 100, .57)) @ Matrix.Rotation(math.atan2(p.y - q.y, q.x - p.x), 4, 'Z') @ Matrix.Diagonal((.015, .015, .98, 1)); bmesh.ops.create_cube(bm, size=1, matrix=M); k += 11
        novo('balaustres', bm, 'bronze')
    J.tapavista(1447.7, 1130.1, 1202)
    # varanda poente: duas poltronas, mesa de apoio e vaso
    poltrona_ext(222, 592, math.radians(-62)); poltrona_ext(222, 712, math.radians(-118)); torno('mext', 200, 652, [(.001, .40), (.215, .40), (.22, .405), (.22, .418), (.215, .422), (.001, .422)], 'estremoz', 64); torno('mextp', 200, 652, [(.001, -.02), (.13, -.02), (.13, 0), (.03, .02), (.03, .40)], 'bronze', 40)
    torno('taca', 203, 649, [(.001, .423), (.03, .423), (.058, .452), (.062, .474), (.058, .474), (.05, .455), (.001, .431)], 'terracota', 40)
    torno('vasoe', 311, 812, [(.001, -.02), (.14, -.02), (.16, 0), (.20, .30), (.205, .38), (.19, .38), (.18, .33), (.001, .33)], 'betao', 56); folhas('arbusto', (3.11, -8.12, .55), 620, .36, .62, .11)
def envolvente():
    """a envolvente da D, deslocada para este topo, mais casas e árvores a poente: ilustrativo"""
    n = {k: len(v) for k, v in GRUPOS.items()}; D.envolvente(); bpy.context.view_layer.update(); r = random.Random(21); L = GRUPOS['longe']
    for k in ('longe', 'fora'):
        for o in GRUPOS[k][n.get(k, 0):]: o.matrix_world = Matrix.Translation((3.2, -.52, 0)) @ o.matrix_world
    G[0] = 'longe'; R = Matrix.Rotation(-math.pi / 2, 4, 'Z')
    for o in [q for q in L if base(q) in ('casa', 'telhado', 'jan', 'janm')]:
        c = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8); q = R @ c
        if -75 < c.y < -30 and abs(c.x) < 75 and not -27 < q.y < -8: w = o.copy(); bpy.context.collection.objects.link(w); L.append(w); w.matrix_world = R @ o.matrix_world
    caixa('talude2', -3100, 4700, -800, -575, -1.6, -.32, 'relva')          # aterro por baixo da sebe e do muro, onde o terreno desce para poente
    arv = [o for o in L if base(o) == 'arv'][:3]
    for i in range(46):
        p = i < 9; x = -9 - i * .9 + r.uniform(-1, 1) if p else r.uniform(-60, -16); y = (-9 + i * 1.8 + r.uniform(-.6, .6)) if p else r.choice((r.uniform(-7, 30), r.uniform(-60, -26))); s = r.uniform(.50, .72) if p else r.uniform(.7, 1.2)
        o = arv[i % 3].copy(); bpy.context.collection.objects.link(o); L.append(o); o.matrix_world = Matrix.Translation((x, y, -1.0)) @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z') @ Matrix.Diagonal((s, s, s * r.uniform(.9, 1.15), 1))
def construir(tex):
    J.TEX = tex; Y.eixo_vao = eixo_vao; bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
    for k in GRUPOS: GRUPOS[k].clear()
    GRUPOS['longe'] = []; arquitetura(); com(_vira('s', 395.1, 474.8, 0), cozinha); roupeiros(); sanitarias(); eletricidade(); mobiliario(); exterior(); envolvente()
    bpy.context.view_layer.update()
    for n, g in GRUPOS.items():
        for o in g:
            o['grupo'] = n
            if n == 'longe': continue
            if o.matrix_world != I4: o.data.transform(o.matrix_world); o.matrix_world = I4.copy()
            uv_metros(o)
    return GRUPOS

# ---------------------------------------------------------------- luz
def luz(sc, sol=(17, 232)):
    """sol baixo de sudoeste: entra pela janela poente e pela porta da varanda"""
    n = J.mat('veu').node_tree.nodes; [setattr(q.inputs[0], 'default_value', (.62, .53, .41, 1)) for q in n if q.type == 'BSDF_TRANSLUCENT']; [setattr(q.inputs[0], 'default_value', .46) for q in n if q.type == 'MIX_SHADER' and any(k.from_node.type == 'BSDF_TRANSPARENT' for i in q.inputs for k in i.links)]
    V = J.VAOS; J.VAOS = (); J.luz(sc, sol); J.VAOS = V
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type != 'SUN']: bpy.data.objects.remove(o)
    bpy.data.lights['sol'].color = (1, .74, .47)
    for f, a, l, *_ in VAOS: p = bpy.data.lights.new('portal', 'AREA'); p.shape = 'RECTANGLE'; p.size = l / 100 - .1; p.size_y = 2.12; p.cycles.is_portal = True; o = bpy.data.objects.new('portal', p); sc.collection.objects.link(o); o.matrix_world = eixo_vao(f, a, l) @ Matrix.Translation((l / 200, -.14, 1.07)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
DIA = dict(sol=3.6, ceu=2.4, tom=(1.17, .97, .76))          # um pouco menos quente do que na D: esta sala recebe sol direto por dois lados
def reforcos():
    return [(eixo_vao(f, a, l) @ Matrix.Translation((l / 200, .50, 1.2)) @ Matrix.Rotation(math.radians(90), 4, 'X'), l / 100, e) for (f, a, l, *_), e in zip(VAOS, (11, 15, 24, 10, 13))]
IS_LUZ = ((1070, 300), (1262, 685))
SONDAS = {'sala': (7.0, -7.6, 1.35), 'cozinha': (6.6, -6.1, 1.35), 'hall': (9.3, -3.0, 1.35), 'hallq': (10.8, -6.9, 1.35), 'suite': (11.9, -3.6, 1.35), 'quarto': (11.6, -9.3, 1.35), 'is1': (10.8, -3.0, 1.35), 'is2': (12.5, -7.0, 1.35)}
NAV = (0.0, -12.6, 15.0, 12.8); INI = (9.3, -6.0); FORA = (6.9, -7.6, 1.5)
CAMS_EXTRA = [(11.56, -ESPELHO / 100 + u, z) for u in (-.55, 0, .55) for z in (.12, .7, 1.3, 1.95)]      # pontos junto ao espelho da suite
CHEGADAS = {'Sala': (9.3, -6.6), 'Cozinha': (7.0, -6.2), 'Entrada': (9.3, -2.6), 'Hall dos quartos': (10.8, -6.9), 'Suite': (11.9, -4.6), 'Quarto': (11.4, -9.3), 'IS suite': (10.9, -3.4), 'IS': (12.6, -7.1)}
def tapar():
    """envolvente opaca só para o cálculo: caixa exterior menos os vãos, e o miolo dos caixilhos"""
    bm = bmesh.new()
    def cx(x0, x1, y0, y1, z0, z1, M=I4):
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = M @ Vector(((x0 + (v.co.x + .5) * (x1 - x0)) / 100, -(y0 + (v.co.y + .5) * (y1 - y0)) / 100, z0 + (v.co.z + .5) * (z1 - z0)))
    def pr(pts, z0, z1):
        A, B = ([bm.verts.new((x / 100, -y / 100, z)) for x, y in pts] for z in (z0, z1)); n = len(pts); [bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for i in range(n)]; t = [bm.faces.new(A), bm.faces.new(B)]; [f.normal_update() for f in t]; bmesh.ops.triangulate(bm, faces=t)
    m = [(366, 442), (842, 442), (842, 141), (1468, 141), (1468, 1115), *arc(RM - 1, 90, ang_x(RM - 1, 366), 30)]; pr(m, 2.53, 2.6); pr(m, -.3, -.11)
    cx(842, 862, 141, 460, -.3, 2.6); cx(366, 862, 442, 460, -.3, 2.6); cx(1448, 1467, 141, 1115, -.3, 2.6); pr([(366, 858), *[(x - 4, y) for x, y in INT[:3]], *arc(RI + 4, A0, A1, 30), (827, 1115), *arc(RM - 1, 89.8, ang_x(RM - 1, 366), 30)], -.3, 2.6)
    for f, eixo, ini, fim in (('n', (128.3, 138.8), 842, 1468), ('s', (1117.1, 1127.8), 826, 1468), ('w', (353.4, 364.1), 430, 940)):
        c = (lambda p, q, z0, z1: cx(*eixo, p, q, z0, z1)) if f == 'w' else (lambda p, q, z0, z1: cx(p, q, *eixo, z0, z1)); p = ini
        for a, l in [*sorted((a + 5, l - 10) for g, a, l, *_ in VAOS if g == f), (fim, 0)]:
            c(p, a, -.3, 2.6)
            if l: c(a, a + l, 2.14, 2.6); c(a, a + l, -.3, -.03)
            p = a + l
    for f, a, l, k, xm in VAOS:
        M = eixo_vao(f, a, l); X = (lambda p, q: (p, q)) if k <= 0 else (lambda p, q: (l - q, l - p)); y = (-7.5, -5.5); F = xm - 1.5 if xm else l - 3.5
        for p, q, z0, z1 in ((0, 5.2, -.02, 2.19), (l - 5.2, l, -.02, 2.19), (0, l, 2.148, 2.19), (0, l, -.02, .052), (0, 10.7, -.02, 2.19), (F - 7.2, F + 4.2, -.02, 2.19), (0, F, 2.093, 2.19), (0, F, -.02, .107)): cx(*X(p, q), *y, z0, z1, M)
    me = bpy.data.meshes.new('tapa'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('tapa', me); bpy.context.scene.collection.objects.link(o)
def amanhecer(sc, fora=False):
    """dia só com luz natural; as instalações sanitárias, sem janela, ficam com a luz acesa"""
    if fora: return
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy *= DIA['sol']
    for M, l, e in reforcos(): o = area(sc, 'reforco', 'AREA', e, (1, .95, .87), shape='RECTANGLE', size=l, size_y=1.9); o.matrix_world = M; o.visible_camera = o.visible_glossy = False
    for x, y in IS_LUZ: o = area(sc, 'is', 'AREA', 13, (1, .92, .83), size=.9); o.location = (x / 100, -y / 100, 2.37); o.visible_camera = o.visible_glossy = False
    nt = sc.world.node_tree; n = nt.nodes['Background']; n.inputs[1].default_value *= DIA['ceu']; de = n.inputs[0].links[0].from_socket; mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = DIA['tom']; nt.links.new(de, mx.inputs[0]); nt.links.new(mx.outputs[0], n.inputs[0])
    for m in bpy.data.materials:
        if m.name.split('@')[0] == 'luz' and m.name not in ('luz@is1', 'luz@is2') and m.use_nodes:
            for b in m.node_tree.nodes:
                if b.type == 'BSDF_PRINCIPLED': b.inputs['Emission Strength'].default_value = 0
def noturno(nova):
    """focos, apliques, candeeiros e fita da bancada, com as intensidades da J, da Y e da D"""
    R = lambda v, x, y, d, z, u=0: tuple(vira(v, x, y, z) @ Vector((u / 100, -d / 100, 0)))
    for x, y, e, z in FOCOS: nova('SPOT', e, (x / 100, -y / 100, z - .03), spot_size=math.radians(105), spot_blend=.75, shadow_soft_size=.035)
    nova('AREA', 10, R('s', 395.1, 474.8, 28.2, 1.592, 210), shape='RECTANGLE', size=2.92, size_y=.02)
    for x, y, v, z in DISCOS:
        nova('POINT', .28, R(v, x, y, 5, z), (1, .80, .58), shadow_soft_size=.012); q = nova('AREA', 6, R(v, x, y, 5.6, z), shape='DISK', size=.33); q.matrix_world = vira(v, x, y, z) @ T(0, 5.6) @ Matrix.Rotation(math.radians(-90), 4, 'X'); q.visible_camera = False
    for x, y, v in (*PLP_EXT, *LE_N):
        for s, e in ((1, 8), (-1, 22)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    nova('POINT', 60, (MESA[0] / 100, -MESA[1] / 100, 1.80), (1, .85, .68), shadow_soft_size=.15); nova('POINT', 36, (PE[0] / 100, -PE[1] / 100, 1.45), (1, .82, .62), shadow_soft_size=.03)
    a, b = (Vector((p[0] / 100, -p[1] / 100)) for p in (ARCO, CENTRO)); p = a + (b - a).normalized() * 1.80; nova('POINT', 70, (p.x, p.y, 1.875), shadow_soft_size=.03)      # arco, dentro do refletor
    for v, x, y in CAMAS:
        for u in (-93, 93): nova('SPOT', 15, R(v, x, y, 23.5, 1.33, u), (1, .85, .68), spot_size=math.radians(150), spot_blend=.35, shadow_soft_size=.03)
    for x, y, v in ESPELHOS: nova('POINT', 7, R(v, x, y, 9, 2.06), (1, .85, .68), shadow_soft_size=.05)
def interior(x, y):                                                   # divisão de um ponto (cm), para sondas e luz de dia
    if x < 996 or x < 1056 and y > 1011: return 'hall' if y < 474 and x > 860 else 'cozinha' if y < 600 else 'sala'
    if x < 1036 and 418 < y < 584: return 'hall'
    if y < 588: return 'is1' if x < 1143 and y < 412 else 'suite'
    if y < 781: return 'hallq' if x < 1164 else 'is2'
    return 'quarto'
