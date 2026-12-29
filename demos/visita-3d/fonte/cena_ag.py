#!/usr/bin/env python3
"""Fração AG (2.15, piso 5, T2), a partir da planta 1:100 do projeto de execução (folha MCL-161, paredes lidas dos vetores do PDF, em cm).
A planta do site está desatualizada: falta-lhe o segundo quarto. Sala a sul, quartos a norte, terraço dos dois lados. x para nascente, y para sul.
Pontos de luz, interruptores e tomadas segundo o projeto de eletricidade (XR-ELE-400, 440, 500 e 600, piso 5), centrados com os objetos; tetos segundo a ARQ-147 (2,40 m)."""
import bpy, bmesh, math
import cena as J, cena_a as A, cena_y as Y, cena_u as U, cena_v as V, pecas_y as P
from cena import caixa, cil, torno, tubo, macio, novo, folhas, puxador, frentes, uv_metros, _vira, GRUPOS, G, MATS, DEF, H
from cena_y import com, poe, T, base, meio, pecas, copia, tira, porta, I4, par, _I, _E, _T, _t as _tom, PADV
from cena_d import janela, roupeiro
from cena_a import loc, pousado, mesa_caixa
from cena_u import forno
from mathutils import Vector, Matrix
# paleta própria desta fração: bouclé pedra, ardósia e camel
DEF['sofa_ag'] = ((.74, .67, .575), *DEF['sofa_y'][1:]); DEF['ardosia'] = ((.150, .190, .215), *DEF['manta'][1:]); DEF['camel'] = ((.46, .285, .150), *DEF['manta'][1:])
DEF['oliva'] = ((.20, .24, .13), None, 1, .55, 0, None); DEF['quadro_ag1'] = (None, 'quadro_ag1', 'uv', .85, 0, None); DEF['quadro_ag2'] = (None, 'quadro_ag2', 'uv', .85, 0, None)

# ---------------------------------------------------------------- paredes
N0, N1, N2 = 82.1, 94.1, 102.1; S0, S1, S2 = 976.5, 964.5, 956.5; HQ = 2.30          # fachadas norte e sul: face exterior, face interior do betão e face interior; altura do vão da porta de correr
PAR = ((104, 116.9, N1, 461.2), (116.9, 225.7, N1, 119.8), (405.7, 465.8, N1, 128.6), (465.8, 477.8, N1, 357.1), (465.8, 479.3, 357.1, 368.6), (465.8, 479.3, 456.6, 549.3), (477.8, 697.5, N1, 103.6), (656.8, 697.5, 103.6, 371.8),
 (479.3, 482.3, 358.6, 371.8), (570.3, 656.8, 358.6, 371.8), (615.4, 629.8, 371.8, 419.8), (570.3, 990, 507.8, 549.3), (567.3, 570.3, 536, 549.3), (876.1, 975.1, N1, 119.8), (975.1, 990, N1, 507.8), (976.3, 990, 549.3, S1),
 (116.9, 193, 447.9, 461.2), (279, 384.8, 447.9, 461.2), (104, 127.7, 461.2, 551.1), (104, 180.6, 551.1, 596.1), (104, 384.8, 596.1, 608.5), (372.8, 384.8, 461.2, 596.1), (384.8, 465.8, 505.5, 549.7),
 (148.6, 180.6, 608.5, 616.1), (148.6, 180.6, 706.1, 822.2), (30, 148.6, 810, 822.2), (30, 41.9, 822.2, S1), (41.9, 181.7, 928.8, S1), (470.6, 626.9, 928.8, S1), (914.5, 976.3, 930, S1))
LIO = ((127.7, 129.2, 461.2, 549.6), (127.7, 182.1, 549.6, 551.1), (180.6, 182.1, 551.1, 594.6), (180.6, 372.8, 594.6, 596.1), (371.3, 372.8, 461.2, 594.6), (129.2, 193, 461.2, 462.7), (279, 371.3, 461.2, 462.7),
 (477.8, 479.3, 103.6, 357.1), (479.3, 656.8, 103.6, 105.1), (655.3, 656.8, 105.1, 357.1), (570.3, 656.8, 357.1, 358.6), (479.3, 482.3, 357.1, 358.6))      # cerâmico Specks
# eixo, origem, vão, espessura, dobradiça, lado (ver cena_y): suite, instalação sanitária, sala e quarto; todas como na planta, a dos quartos a abrir para dentro
PORTAS = (('y', 465.8, 368.6, 88, 13.5, 'b', 1), ('x', 482.3, 357.1, 88, 14.7, 'a', -1), ('x', 479.3, 536, 88, 13.3, 'a', -1), ('y', 615.4, 419.8, 88, 14.4, 'b', -1))
# fachada, início, largura, lado da folha de abrir, largura da folha
VAOS = (('n', 225.7, 180, -1, 78), ('n', 697.5, 178.6, 1, 78), ('s', 181.7, 288.9, -1, 100), ('s', 626.9, 287.6, 1, 100))
def eixo_vao(f, a, l): return _vira('n', a + l, N1, 0) if f == 'n' else _vira('s', a, S1, 0)
def correr():
    """VI 04 da instalação sanitária da suite: folha lacada de correr pelo lado do quarto, do chão ao teto, com calha embutida e puxador entalhado. Aqui aberta, recolhida para nascente"""
    q = dict(m='lacado', bisel=.002, seg=1); a, b, y0, y1 = 193, 279, 447.9, 462.7
    for p in ((a - 6, a), (b, b + 6)): caixa('guarn', *p, y0 - 1.5, y0, 0, 2.398, **q); caixa('guarn', *p, y1, y1 + 1.5, 0, HQ - .002, **q)
    caixa('guarn', a, b, y0 - 1.5, y0, HQ, 2.398, **q)
    for p in ((a, a + 3), (b - 3, b)): caixa('aro', *p, y0, y1, 0, HQ, 'lacado')
    caixa('aro', a + 3, b - 3, y0, y1, HQ - .02, HQ, 'lacado'); caixa('calhap', a - 9, 368, y0 - 6, y0 - 3.3, 2.3965, 2.41, 'junta')
    x0, x1, z0, z1 = b - 1, b + 87, .008, 2.394; c, d, e, f = x0 + 7, x0 + 11, .95, 1.17; u, v = y0 - 6.8, y0 - 2.5; caixa('folha', x0, x1, u + 1.4, v, z0, z1, 'lacado')      # rasgo do puxador: 4 x 22 cm, 1,4 cm de fundo
    for p in ((x0, c, z0, z1), (d, x1, z0, z1), (c, d, z0, e), (c, d, f, z1)): caixa('folha', p[0], p[1], u, u + 1.4, p[2], p[3], 'lacado')
    caixa('puxent', c, d, u + 1.15, u + 1.4, e, f, 'inox')
def arquitetura():
    G[0] = 'casca'; p = lambda *a, z0=-.01, z1=H + .01, m='parede': caixa('parede', *a, z0, z1, m)
    for r in PAR: p(*r)
    for r in LIO: p(*r, m='specks')
    for r in ((465.8, 479.3, 368.6, 456.6), (482.3, 570.3, 358.6, 371.8), (479.3, 567.3, 536, 549.3), (615.4, 629.8, 419.8, 507.8), (148.6, 180.6, 616.1, 706.1)): p(*r, z0=2.12)
    p(482.3, 570.3, 357.1, 358.6, z0=2.12, m='specks'); p(193, 279, 447.9, 461.2, z0=HQ); p(193, 279, 461.2, 462.7, z0=HQ, m='specks')
    for f, a, l, *_ in VAOS: p(a, a + l, *((N1, N2) if f == 'n' else (S2, S1)), z0=PADV)
    caixa('teto', 28, 992, 82, 977, H, H + .12, 'teto')
    for r in ((100, 373, 82, 455), (373, 472, 82, 520), (472, 622, 364, 543), (622, 992, 364, 520), (663, 992, 82, 364), (100, 373, 603, 977), (373, 472, 520, 977), (472, 736.3, 543, 977), (736.3, 855.7, 668.1, 977), (28, 100, 810, 977)): caixa('soalho', *r, -.1, 0, 'soalho')
    for r in ((100, 373, 455, 603), (472, 663, 82, 364)): caixa('flow', *r, -.1, 0, 'specks')
    for r in ((736.3, 992, 543, 668.1), (855.7, 992, 668.1, 977)): caixa('grescoz', *r, -.1, 0, 'flowstone')      # em L, 60 cm à frente dos armários, como na planta do piso 5
    G[0] = 'fixo'
    # rodapés 70 x 12 mm: (vira a, coordenada da face, início, fim)
    for v, c, a, b in (('e',116.9,119.8,447.9),('s',119.8,118.1,226.9),('e',225.7,102.1,119.8),('w',405.7,102.1,128.6),('n',447.9,118.1,187),('n',447.9,285,384.8),
                       ('e',479.3,462.6,536),('s',371.8,576.3,614.2),('w',615.4,371.8,413.8),('n',507.8,569.1,615.4),('w',570.3,507.8,536),
                       ('s',371.8,631,698.7),('e',629.8,371.8,413.8),('n',507.8,631,796.3),('e',697.5,102.1,371.8),('s',119.8,874.9,973.9),('w',975.1,119.8,448.9),('w',876.1,102.1,119.8),
                       ('s',608.5,180.6,384.8),('s',549.3,573.3,736.3),('e',180.6,712.1,822.2),('e',181.7,928.8,956.5),('w',470.6,928.8,956.5),('n',928.8,469.4,628.1),('e',626.9,928.8,956.5),('w',914.5,930,956.5)):
        t = 1.2; caixa('rodape', *{'e': (c, c + t, a, b), 'w': (c - t, c, a, b), 's': (a, b, c, c + t), 'n': (a, b, c - t, c)}[v], 0, .07, 'lacado', .002, 1)
    for e, x, y, l, es, d, s in PORTAS: com(T(x, y) if e == 'x' else Matrix.Translation(((x + es) / 100, -y / 100, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), porta, l, es, d, s)
    correr()
    for f, a, l, k, xm in VAOS: com(eixo_vao(f, a, l), janela, l, k, xm)
    com(_vira('e', 180.6, 706.1, 0), Y.entrada)                     # porta de entrada: dobradiça a norte, puxador a sul

# ---------------------------------------------------------------- cozinha e roupeiros
TT = 2.392; XC = (60, 140.7, 200.7, 260.7, 320.7, 380.6)
def bancada():
    """COZ 11, parede nascente; local: x de norte (y = 549,3) para sul: canto, lava-loiça, máquina de loiça, forno com placa, armário e coluna da bomba de calor"""
    G[0] = 'fixo'; g = 'greige'; L = 60; F = 61.5; k, ll, ml, fo, W, Z = XC; a, b, c, d = 80, 130, 10, 50; q = 59.8
    caixa('rodacoz', k - .4, Z, 0, 51.5, 0, .1, g)
    for r in ((.1, a - 1, 0, 56.5, .1, .868), (b + 1, W - .1, 0, 56.5, .1, .868), (a - 1, b + 1, 0, 56.5, .1, .66), (a - 1, b + 1, 0, c - 1, .66, .868), (a - 1, b + 1, d + 1, 56.5, .66, .868)): caixa('fundo', *r, 'junta')
    frentes(k, ll, L, .1, .868, [(k + ll) / 2], 'carvalho'); frentes(ll, ml, L, .1, .868, [], 'carvalho'); frentes(ml, fo, L, .1, .27, [], 'carvalho'); forno(ml, fo, .275, .86, L); frentes(fo, W, L, .1, .868, [], 'carvalho')
    for x in ((k + ll) / 2 - 6, (k + ll) / 2 + 6, (ll + ml) / 2, fo + 6): puxador(x, L, .80, 0, 1)
    for r in ((0, k, 0, q), (k, a, 0, F), (b, W, 0, F), (a, b, 0, c), (a, b, d, F)): caixa('tampo', *r, .868, .888, 'pedra')
    caixa('backsplash', 0, W, 0, 1.2, .888, 1.60, 'pedra'); caixa('backsplash', 0, 1.2, 1.2, q, .888, 1.60, 'pedra'); caixa('placa', ml + 1.5, fo - 1.5, 5, 55, .888, .8925, 'preto', .002, 2)
    for r in ((a, b, c, c + .4), (a, b, d - .4, d), (a, a + .4, c, d), (b - .4, b, c, d)): caixa('cuba', *r, .70, .886, 'inox')
    e = (a + b) / 2; caixa('cuba', a, b, c, d, .696, .702, 'inox'); torno('ralo', e, 30, [(.001, .7035), (.035, .7035), (.042, .7025)], 'cromado', 32)
    x, y = e / 100, -.055; cil('tor', e, 5.5, .888, .90, .026, 'cromado', bisel=.003); tubo('tor', [(x, y, .89), (x, y, 1.12), (x, y, 1.27), (x, y - .05, 1.315), (x, y - .13, 1.315), (x, y - .185, 1.27), (x, y - .19, 1.17)], .0115, 'cromado', res=16); tubo('tor', [(x + .02, y, .955), (x + .075, y, .985)], .007, 'cromado', suave=False)
    # armários superiores a fechar o canto em L, a pedido do cliente: painel à face das colunas altas, até à frente dos superiores
    u = 59.5; caixa('corpos', .1, u - 2, 0, 59.8, 1.60, TT, g); caixa('corpos', u - 2, W, 0, 32.8, 1.60, TT, g); caixa('frente', u - 1.9, u, 32.8, 59.8, 1.60, TT, g, .0015, 1); caixa('frente', u + .1, u + 2.9, 32.8, 34.8, 1.60, TT, g, .0015, 1)
    m = (u + 3 + ll) / 2; frentes(u + 3, W, 34.8, 1.60, TT, [m, ll, ml, fo], g)
    for x in (m - 6, m + 6, ml - 6, fo - 6, fo + 6): puxador(x, 34.8, 1.665, 0, 1)
    caixa('exaustor', ml + .4, fo - .4, 2.5, 37.3, 1.572, 1.60, 'inox', .002, 1); caixa('led', u + 8, W - 3, 27.5, 29, 1.594, 1.5995, 'luz')
    caixa('corpo', W, Z, 0, 57.7, .1, TT, g); frentes(W, Z, L, .1, .88, [], g); frentes(W, Z, L, .88, 2.02, [], g); frentes(W, Z, L, 2.02, TT, [], g)
    for z in (.80, .97): puxador(W + 6, L, z, 0, 1)
def colunas():
    """três colunas altas na parede norte; local: x de poente para nascente: despenseiro, frigorífico encastrado e micro-ondas (MIC na planta: este T2 tem-no)"""
    G[0] = 'fixo'; g = 'greige'; L = 59.5; W = 180; caixa('rodacoz', 2, W, 0, 50, 0, .1, g); caixa('corpo', .1, W, 0, 57.2, .1, TT, g); caixa('corpo', .1, 2, 0, 57.2, 0, .1, g)
    for p, q, x in ((0, 60, 54), (60, 120, 66)):
        frentes(p, q, L, .1, .88, [], g); frentes(p, q, L, .88, 2.02, [], g); frentes(p, q, L, 2.02, TT, [], g)
        for z in (.80, .97): puxador(x, L, z, 0, 1)
    frentes(120, W, L, .1, .88, [], g); frentes(120, W, L, 1.36, TT, [], g); forno(120, W, .885, 1.355, L); puxador(126, L, .80, 0, 1); puxador(126, L, 1.44, 0, 1)
def cozinha(): com(_vira('w', 976.3, 549.3, 0), bancada); com(_vira('s', 736.3, 549.3, 0), colunas)
def roupeiros():
    com(_vira('e', 41.9, 928.8, 0), roupeiro, 106.6, 138.7, [53.3], (48.3, 58.3), 2.392)                  # sala: o recanto do quadro elétrico fecha com duas portas lacadas à face da parede da televisão, a pedido do cliente
    com(_vira('w', 465.8, 128.7, 0), roupeiro, 239.9, 60, [60, 120, 180], (54, 66, 174, 186), 2.392)      # suite
    com(_vira('n', 465.8, 505.5, 0), roupeiro, 79.4, 46, [39.7], (34.7, 44.7), 2.392)                     # suite, junto à porta
    com(_vira('s', 384.8, 549.7, 0), roupeiro, 88.3, 56.3, [44.15], (39.15, 49.15), 2.392)                # entrada
    com(_vira('n', 975.1, 507.8, 0), roupeiro, 178.8, 58.9, [59.6, 119.2], (54.6, 64.6, 124.2), 2.392)    # quarto

# ---------------------------------------------------------------- instalações sanitárias (peças da J)
LAVS = (('n', 227, 594.6, -44.8, 45), ('w', 655.3, 306.6, -39.6, 40.4)); ESPELHOS = [(x, y, v) for v, x, y, *_ in LAVS]
WCS = (('e', 129.2, 506, 31), ('w', 655.3, 233.5, -30)); DUCHES = (('n', 326, 594.6), ('w', 655.3, 150))
TOALHEIROS = (('s', 160, 462.7), ('e', 479.3, 236))
def sanitarias():
    L = pecas(J.sanitaria); N = lambda *n: [o for o in L if base(o) in n]; s = .776
    lav = N('lav', 'valv', 'torlav', 'espelho', 'esparo', 'aplq', 'aplql', 'frasco', 'frascot', 'copo'); wc = N('sanita', 'tampo_s', 'placac', 'placab'); rolo = N('rolo', 'rolop'); du = N('ralol', 'braco', 'chuv', 'term', 'mang', 'mchuv')
    Ml = Matrix.Translation((-5.75, s, 0)); Mw = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-6.365, 2.424, 0)); Md = Matrix.Translation((-7.30, s, 0))
    for v, x, y, x0, x1 in LAVS: M = _vira(v, x, y, 0); poe(M @ Ml, copia(lav)); com(M, Y.movel_is, x0, x1, (x0 + x1) / 2)
    for v, x, y, dr in WCS: M = _vira(v, x, y, 0); poe(M @ Mw, copia(wc)); poe(M @ T(dr, 0) @ Mw, copia(rolo))
    for v, x, y in DUCHES: poe(_vira(v, x, y, 0) @ Md, copia(du))
    tira(L); com(_vira('w', 281, 462.7, 0), Y.resguardo, 131.9); com(_vira('s', 479.3, 195.8, 0), Y.resguardo, 176)
    for v, x, y in TOALHEIROS: com(_vira(v, x, y, 0), P.toalheiro, 1)

# ---------------------------------------------------------------- eletricidade e AVAC (projeto: MCL-161, fração 2.15)
COZ = ((846, 660), (846, 760), (846, 860))                  # focos da cozinha: proposta, como nas outras frações
FOCOS = ((254, 661, 20, H), (401, 661, 20, H), (547, 447, 20, H), (373, 171, 20, H), (373, 283, 20, H), (373, 394, 20, H), (686, 417, 20, H), (803, 417, 20, H), (919, 417, 20, H), *((x, y, 18, H) for x, y in COZ),
         (168, 523, 18, H), (243, 523, 18, H), (567, 237, 18, H), (567, 316, 18, H))
MESA = (742, 788); SOFA = (590, 773); MC = (396, 768); MOVEL = 768; QUADRO = 655; PAPEL = (0, 0); APT = (25, -100, -232)
SOBRE = 2.08; DISCOS = [(334, 608.5, 's', 1.75), (QUADRO, 549.3, 's', SOBRE), (548.75, 928.8, 'n', 1.62)]      # projeto: (221, 789), que calha na televisão e passa para a parede da entrada; (687, 549), por cima do quadro; (504, 929)
CAMAS = (('e', 116.9, 269.5), ('w', 975.1, 269.5))
PLP_EXT = ((174, N0, 'n'), (531, N0, 'n'), (924, N0, 'n'), (115, S0, 's'), (548.75, S0, 's'), (946, S0, 's')); PAVIM = None
UIS = (('s', 172, 119.8, 'UI 2.15.2'), ('s', 925, 119.8, 'UI 2.15.1'), ('n', 548.75, 928.8, 'UI 2.15.3')); UI_Z = J.UI_Z
_V = 'Comutador: luzes do terraço.'; _A = 'Comutador duplo: candeeiro da mesa e aplique.'; _B = 'Comutador duplo: apliques da sala.'
APARELHOS = [      # os do projeto na parede da televisão (191, 725 a 756) passam para a parede em frente à porta de entrada
    ('i1', 273.9, 608.5, 1.10, 's', _I, 'Comutador: focos da entrada.'), ('i2', 281, 608.5, 1.10, 's', _I, _B), ('e', 288.1, 608.5, 1.10, 's', _E, 'Comando local do estore da sala, vão da entrada.'), ('e', 295.2, 608.5, 1.10, 's', _E, 'Comando local do estore da sala, vão da mesa.'),
    *par(284.5, 608.5, .30, 's', 1, _tom, 'x'), *par(180.6, MOVEL, .62, 'e', 3, 'Conjunto de três tomadas Schuko, para a televisão.', 'y'),
    ('i1', 582, 549.3, 1.10, 's', _I, 'Comutador: focos da entrada.'), ('i2', 582, 549.3, 1.171, 's', _I, _A), *par(582, 549.3, .30, 's', 1, _tom, 'x'),
    ('i1', 482, 928.8, 1.10, 'n', _I, _V), *par(482, 928.8, .30, 'n', 1, _tom, 'x'), ('i2', 583, 928.8, 1.10, 'n', _I, _B), ('i2', 590.1, 928.8, 1.10, 'n', _I, _A),
    ('i1', 975.1, 718, 1.10, 'w', _I, 'Interruptor: luz da bancada.'), *par(975.1, 671, 1.10, 'w', 2, 'Conjunto de duas tomadas Schuko na bancada, IP21.', 'y'),
    ('i1', 615.4, 397, 1.10, 'w', _I, 'Comutador: foco do hall dos quartos.'), ('i2', 582, 371.8, 1.10, 's', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), ('i1', 588, 507.8, 1.10, 'n', _I, 'Comutador: foco do hall dos quartos.'), *par(588, 507.8, .30, 'n', 1, _tom, 'x'),
    ('i2', 376, 447.9, 1.10, 'n', _I, 'Comutador duplo: focos e apliques da suite.'), ('e', 376, 447.9, 1.171, 'n', _E, 'Comando local do estore da suite.'), *par(376, 447.9, .30, 'n', 1, _tom, 'x'), ('i2', 177, 447.9, 1.10, 'n', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), ('i1', 212, 119.8, 1.10, 's', _I, _V),
    ('i2', 629.8, 397, 1.10, 'e', _I, 'Comutador duplo: focos e apliques do quarto.'), ('e', 629.8, 397, 1.171, 'e', _E, 'Comando local do estore do quarto.'), *par(629.8, 397, .30, 'e', 1, _tom, 'y'), *par(697.5, 266, .30, 'e', 1, _tom, 'y'), ('i1', 697.5, 146, 1.10, 'e', _I, _V),
    *par(182.1, 572, 1.10, 'e', 1, 'Tomada Schuko junto ao lavatório.', 'y'), *par(632, 357.1, 1.10, 'n', 1, 'Tomada Schuko junto ao lavatório.', 'x')]
CAB = [(tp, *loc(*c, u + (k - .5) * 7.1, 3.6), .78, c[0], tt, tx) for c in CAMAS for u in (-93, 95) for k, tp, tt, tx in ((0, 'i2', _I, 'Comutador duplo: focos e aplique de cabeceira.'), (1, 't', _T, 'Tomada Schuko à cabeceira.'))]
def _u(): U.__dict__.update({k: globals()[k] for k in 'FOCOS DISCOS MESA CAMAS ESPELHOS TOALHEIROS PLP_EXT UIS UI_Z APARELHOS CAB PAPEL'.split()})      # as funções da U passam a ler os pontos desta fração
def eletrico():
    _u(); L = [q for q in U.eletrico() if q[4] != 'Candeeiro de chão']; dp = 'Posição do projeto de eletricidade, centrada com o objeto.'
    for q in L:
        q[5] = q[5].replace('da varanda', 'do terraço').replace('Proposta segundo a imagem do cliente: ponto de luz a acrescentar ao projeto de eletricidade.', dp + ' Modelo de luminária ilustrativo.'); q[4] = q[4].replace('da varanda', 'do terraço')
        if q[4] == 'Foco de teto' and any(abs(q[0] * 100 - x) < 1 and abs(q[2] * 100 - y) < 1 for x, y in COZ): q[5] = 'Foco encastrado no teto falso. Proposta: ponto de luz a acrescentar ao projeto de eletricidade.'
        if q[4] == 'Aplique' and SOBRE and abs(q[1] - SOBRE) < .01: q[5] = q[5].replace(dp, 'Ponto de luz previsto no projeto de eletricidade, centrado por cima do quadro.')
    return L
def eletricidade(): _u(); U.eletricidade()

# ---------------------------------------------------------------- mobiliário
def troca(L, d):
    for o in L:
        if o['mat'] in d: o['mat'] = d[o['mat']]; o.data.materials.clear(); o.data.materials.append(J.mat(o['mat']))
def novas(f, *a, **k): n0 = len(GRUPOS[G[0]]); f(*a, **k); return GRUPOS[G[0]][n0:]
def mesa6():
    """mesa de refeições 160 x 90 ao comprido, na origem, para seis lugares, dois nas pontas, com candeeiro de papel"""
    caixa('mj', -80, 80, -45, 45, .715, .75, 'madeira', .008, 3)['veio'] = 1
    for s in (-1, 1): caixa('mjp', s * 50 - 5, s * 50 + 5, -30, 30, 0, .715, 'madeira', .012, 3)
    for q in (-1, 1):
        for dx in (-33, 33): Y.cadeira_m(dx, q * 55, 0 if q > 0 else math.pi)
        Y.cadeira_m(q * 91, 0, q * math.pi / 2)
    caixa('caminho', -48, 48, -17, 17, .7503, .7525, 'linho', .001, 1)
    torno('jarra', -8, 0, [(.001, .753), (.06, .753), (.082, .80), (.082, .87), (.055, .935), (.036, .96), (.040, .985), (.034, .985), (.03, .96), (.001, .94)], 'ardosia', 56); folhas('ramagem', (-.08, 0, 1.12), 400, .25, .36, .05)
    torno('prato', 26, 2, [(.001, .753), (.10, .753), (.14, .775), (.142, .781), (.10, .762), (.001, .76)], 'nogueira', 56)
    for a, d, h in ((.3, .042, 0), (2.4, .042, 0), (4.5, .042, 0), (1.2, .005, .055)): torno('fruta', 26 + 100 * d * math.cos(a), 2 + 100 * d * math.sin(a), [(.001, 0), (.02, .003), (.034, .018), (.038, .036), (.034, .055), (.02, .068), (.001, .071)], 'laranja', 28, .762 + h)
    p = []
    for i in range(73): t = math.pi * (i / 72 - .5) * .97; p.append((.33 * math.cos(t)**.72 + .045 - .0025 * (i % 2), 1.72 + .125 * math.sin(t)))
    torno('cand', 0, 0, p, 'papel', 80); tubo('cabo', [(0, 0, 1.53), (0, 0, 1.98)], .006, 'preto', suave=False); tubo('cabo', [(0, 0, 1.98), (0, 0, H)], .0028, 'preto', suave=False); cil('floreta', 0, 0, H - .03, H, .055, 'preto', bisel=.004); torno('lamp', 0, 0, [(.001, 1.67), (.03, 1.68), (.045, 1.72), (.03, 1.76), (.001, 1.77)], 'luz', 24)
def mobiliario():
    L = pecas(J.mobiliario); G[0] = 'movel'
    cl = [o for o in L if meio(o)[0] > 500 and meio(o)[1] > 490 and base(o) not in ('cortina', 'calha', 'painel', 'painelt', 'ap', 'apa', 'apf', 'apt', 'apo')]
    for c, t, m in zip(CAMAS, ({'terracota': 'ardosia', 'manta': 'areia'}, {'terracota': 'camel', 'manta': 'areia'}), ((P.mesa_latao, P.mesa_latao), (mesa_caixa, mesa_caixa))): Y.cama(cl, *c, t, m)
    # zona de estar: sofá de três lugares no troço opaco da fachada, de frente para a televisão; mesa de centro alinhada com os dois
    s = novas(V.sofa, 0, 0); poe(T(*SOFA) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Diagonal((1, .95, 1, 1)), s)      # 209 cm: deixa 63 cm entre o sofá e o armário da entrada
    troca(s, {'sofa': 'sofa_ag', 'salva': 'ardosia', 'areia': 'camel'})
    caixa('tapete', 292, 540, SOFA[1] - 122, SOFA[1] + 122, 0, .024, 'tapete_v', .011, 4); troca(novas(V.mesa_japandi, *MC, 28, 56), {'salva': 'ardosia'})
    # móvel suspenso e televisão, na parede entre a entrada e o armário
    a0, a1 = MOVEL - 53, MOVEL + 53; w = 180.6; o = caixa('mbaixo', w + .2, w + 35.9, a0, a1, .20, .50, 'madeira', .002, 1); o['veio'] = 1
    for i in range(2): o = caixa('mbaixof', w + 35.9, w + 37.9, a0 + 53 * i + .15, a0 + 53 * i + 52.85, .202, .498, 'madeira', .0015, 1); o['veio'] = 1; o['desl'] = i * .8
    caixa('tv', w + .3, w + 4.3, MOVEL - 30, MOVEL + 30, .85, 1.25, 'preto'); caixa('tv', w + 4.1, w + 6.5, MOVEL - 52, MOVEL + 52, .74, 1.33, 'preto', .002, 1); caixa('tve', w + 6.4, w + 6.7, MOVEL - 51.4, MOVEL + 51.4, .748, 1.322, 'ecra')
    caixa('liv', w + 8, w + 28, a0 + 8, a0 + 36, .501, .52, 'livro2', .002, 1); caixa('liv', w + 9, w + 26, a0 + 10, a0 + 34, .52, .536, 'papel', .002, 1); torno('taca', w + 18, a0 + 22, [(.001, .537), (.03, .537), (.058, .566), (.062, .588), (.058, .588), (.05, .57), (.001, .545)], 'ardosia', 40)
    poe(T(*MESA) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), novas(mesa6))
    # quadro alto pousado no chão, entre a porta dos quartos e a cozinha; no quarto, quadro suspenso em frente à cama
    troca(novas(pousado, _vira('s', QUADRO, 550.5, 0) @ Matrix.Diagonal((.84, 1, .84, 1))), {'quadro2': 'quadro_ag1'}); com(_vira('e', 697.5, CAMAS[1][2], 0), U.quadro, 'quadro_ag2')
    # cozinha: apontamentos da J, ao longo da bancada
    K = _vira('w', 976.3, 549.3, 0); c = [o for o in L if meio(o)[1] < 110 and meio(o)[0] < 480 and meio(o)[2] > .8]
    for o in copia(c): q = meio(o)[0]; poe(K @ (T(APT[0], -76.5) if q < 170 else T(APT[1], -76.5) if q > 370 else T(APT[2], -76.5)), [o])
    tira(L); G[0] = 'movel'
    # véus de teto a chão; na sala, com cortinado em linho nas pontas
    for M, F, C in ((_vira('n', 470.6, 928.8, 0), ((22, 112), (194, 258)), ((-8, 20), (260, 284))), (_vira('n', 914.5, 928.8, 0), ((24, 112), (196, 268)), ((1, 22), (270, 296))), (_vira('s', 225.7, 119.8, 0), ((1, 98), (160, 179)), ()), (_vira('s', 697.5, 119.8, 0), ((2, 19), (82, 177.5)), ())):
        for p, q in C: troca(novas(com, M, Y.veus, p, q, 8), {'veu': 'cortina'})
        for p, q in F: com(M, Y.veus, p, q, 8)
        com(M, lambda: caixa('calha', min(p for p, _ in (*F, *C)) - .9, max(q for _, q in (*F, *C)) + .9, 5.5, 10.5, 2.385, 2.40, 'branco'))

# ---------------------------------------------------------------- terraço e envolvente
def sofa_ext(x, y, ang):
    """sofá baixo de exterior, dois lugares, 154 cm, da família da poltrona da A: estrutura à cor bronze e almofadas em tecido claro; local: frente para sul"""
    n0 = len(GRUPOS[G[0]]); t = lambda *p: tubo('pext', p, .011, 'bronze', suave=False); a = .77
    for s in (-1, 1): t((s * a, -.34, 0), (s * a, -.34, .56), (s * a, .32, .56), (s * a, .32, 0)); t((s * a, -.34, .22), (s * a, .32, .22))
    for yy in (-.34, .32): t((-a, yy, .22), (a, yy, .22))
    t((-a, .32, .56), (-a + .02, .37, .72), (a - .02, .37, .72), (a, .32, .56))
    for p, q in ((-74, -.5), (.5, 74)): macio('aext', p, q, -26, 33, .235, .40, 'linho', .04, .012); macio('aext', p, q, -33, -20, .40, .76, 'linho', .045, .014)
    poe(T(x, y) @ Matrix.Rotation(math.radians(ang), 4, 'Z'), GRUPOS[G[0]][n0:])
def mesa_ext(x, y, r, h):
    torno('mext', x, y, [(.001, h - .02), (r - .005, h - .02), (r, h - .015), (r, h - .004), (r - .005, h), (.001, h)], 'estremoz', 64); torno('mextp', x, y, [(.001, 0), (r * .6, 0), (r * .6, .02), (.03, .04), (.03, h - .02)], 'bronze', 40)
def mobiliario_exterior():
    """zona de estar no terraço sul, em frente ao troço opaco da fachada, e recanto de leitura no terraço norte, entre os quartos"""
    n0 = len(GRUPOS['fora']); sofa_ext(549, 1036, 0); A.poltrona_ext(418, 1138, math.radians(72)); A.poltrona_ext(680, 1138, math.radians(-72)); mesa_ext(549, 1132, .36, .34); mesa_ext(604, 1168, .22, .44)
    torno('taca', 540, 1128, [(.001, .341), (.05, .341), (.095, .372), (.10, .40), (.094, .40), (.085, .376), (.001, .352)], 'ardosia', 40)
    n1 = len(GRUPOS['fora']); A.oliveira(170, 1190)
    A.poltrona_ext(508, 10, math.radians(160)); A.poltrona_ext(612, 10, math.radians(-160)); mesa_ext(560, 14, .22, .44)
    for o in GRUPOS['fora'][n0:]: o.data.transform(Matrix.Translation((0, 0, -.02)) @ o.matrix_world); o.matrix_world = I4.copy()
def tapa_liso(x, y0, y1, z0=-.02, z1=1.78, r=.70):
    """tapa-vistas de separação entre terraços, a pedido do cliente: chapa lisa à cor dos caixilhos, com 1,80 m acima das lajetas e a ponta do lado da guarda em quarto de círculo, como a dos outros tapa-vistas. y0: parede; y1: ponta. Aro em barra 50 x 10 mm, como na TP 03"""
    s = 1 if y1 > y0 else -1; a, b = y0 / 100, y1 / 100
    def cont(d): R = r - d; return [(a + s * d, z0 + d), (b - s * d, z0 + d), *[(b - s * r + s * R * math.cos(t), z1 - r + R * math.sin(t)) for t in [math.pi / 2 * i / 28 for i in range(29)]], (a + s * d, z1 - d)]
    P, Q = cont(0), cont(.01); n = len(P); bm = bmesh.new(); X = x / 100
    V = [[[bm.verts.new((X + k * .025, -p, z)) for p, z in L] for k in (-1, 1)] for L in (P, Q)]
    for i in range(n):
        j = (i + 1) % n
        for A, B in ((V[0][0], V[0][1]), (V[1][1], V[1][0]), (V[0][1], V[1][1]), (V[1][0], V[0][0])): bm.faces.new((A[i], A[j], B[j], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = novo('tapa_aro', bm, 'bronze', True); o.data.set_sharp_from_angle(angle=math.radians(35))
    bm = bmesh.new()
    for k in (-1, 1): bm.faces.new([bm.verts.new((X + k * .002, -p, z)) for p, z in (Q[::-1] if k * s > 0 else Q)])
    novo('tapa_chapa', bm, 'bronze')
def caixa_ac(L, vaos, portas, faces=(0, 1), prof=62):
    """caixa de ocultação das unidades exteriores (folhas 1015 e 1019, PO 01 e PO 04): tubo 30 x 30, lâminas em Z a cada 30 mm, topo e lados em chapa lisa, 1,10 m, à cor bronze. Local: comprimento em x, frente a sul (y = 0), fundo em y = -prof"""
    b = 'bronze'; Z0, Z1 = .03, 1.08; e = 3; c = [L * i / vaos for i in range(vaos + 1)]; X = [min(max(0, q - e / 2), L - e) for q in c]
    for x in X:
        for y in (-prof, -e): caixa('ac_tubo', x, x + e, y, y + e, Z0, Z1 - .03, b, .002, 1)
        for y in (-prof + 1.5, -1.5): cil('ac_pe', x + e / 2, y, -.02, Z0, .012, b)
    caixa('ac_topo', -.2, L + .2, -prof - .2, .2, Z1 - .03, Z1, b, .002, 1)
    for x in (.3, L - .5): caixa('ac_lado', x, x + .2, -prof + e, -e, Z0, Z1 - .03, b)
    for f in (0, 1):
        y0 = -e if f == 0 else -prof; s = 1 if f == 0 else -1; yf = 0 if f == 0 else -prof
        if f not in faces: caixa('ac_lado', e, L - e, *sorted((yf - s * .5, yf - s * .7)), Z0, Z1 - .03, b); continue
        for p, q in zip(X, X[1:]):
            p, q = p + e + .3, q - .3; bm = bmesh.new(); z = Z0 + .03
            for zz in (Z0 + .015, Z1 - .045): caixa('ac_barra', p, q, *sorted((yf - s * .2, yf - s * 2.6)), zz - .015, zz + .015, b)
            while z < Z1 - .075:                                        # lâmina: aba de cima, plano inclinado, aba de baixo
                R = [(-.4, z + .027), (-.4, z + .020), (-2.4, z + .003), (-2.4, z - .004)][::-1]; V = [[bm.verts.new((u / 100, -(yf + s * y) / 100, w)) for y, w in R] for u in (p, q)]
                for i in range(3): bm.faces.new((V[0][i], V[1][i], V[1][i + 1], V[0][i + 1]))
                z += .03
            bm.normal_update()
            if sum(-f_.normal.y * s for f_ in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
            novo('ac_lamina', bm, b)
            caixa('ac_fundo', p, q, *sorted((yf - s * 3.0, yf - s * 3.2)), Z0, Z1 - .03, b)
        for x in portas.get(f, ()): caixa('ac_fecho', x - 2.5, x + 2.5, *sorted((yf - s * .4, yf + s * .1)), .52, .564, b, .001, 1); caixa('ac_chave', x - .3, x + .3, *sorted((yf + s * .1, yf + s * .15)), .535, .549, 'preto')
def separacoes(dx=0):
    """PO 04 entre a AG e a fração do lado, PO 01 da AF e os quatro tapa-vistas lisos; dx: passagem para as coordenadas da AF"""
    com(_vira('w', 963.7 + dx, -216.3, 0), caixa_ac, 288.4, 4, {0: (135,), 1: (153,)}); com(_vira('n', -250.8 + dx, -6, 0), caixa_ac, 130, 2, {}, (0,), 76.8)
    tapa_liso(994.7 + dx, 82, -216, 1.085, 1.78, .69)                       # por cima da caixa dupla: 70 cm de chapa, 1,80 m no total
    tapa_liso(994.7 + dx, 976.6, 1260); tapa_liso(-45 + dx, 36.9, -218); tapa_liso(-82 + dx, 1010.1, 1260)      # sul, entre a AG e a do lado; norte e sul, entre a AF e a AG, a partir do corpo das escadas
PALA = (-751, 2743, -16, 1074)          # contorno da cobertura (C01, alinhado pelos eixos com o P05): a pala avança 98 cm da fachada norte, 97,5 cm da sul e 52 cm do topo; a altura do bordo (39 cm, de 2,61 a 3,00 m) é a dos cortes A a C (folhas 114 a 116)
def exterior():
    """piso recuado: terraço a norte e a sul com lajetas 50 x 50, guarda de 1,10 m no limite das lajetas, faixa de godo até ao bordo da cobertura de baixo e unidades exteriores a norte. O desenho da guarda é ilustrativo"""
    G[0] = 'fora'; X0, X1 = -995, 2500; GN, GS = -224, 1266; XE = -699          # XE: topo poente do edifício; X0: limite das lajetas desse lado
    caixa('lajes', *PALA, 2.61, 3.00, 'betao'); caixa('lajes', -1155, X1, -377, 1380, -.36, -.075, 'betao')          # laje da cobertura com a pala a toda a volta; em baixo, a cobertura do piso 4
    caixa('fach', XE, XE + 12, N0, S0, -.075, 2.61, 'betao')
    caixa('murete', X0 - 6, X0 + 6, GN, GS, -.075, .04, 'betao'); caixa('godo', -1141, X0 - 6, -363, 1366, -.075, -.03, 'creme'); caixa('corrimao', X0 - 2.5, X0 + 2.5, GN, GS, 1.06, 1.08, 'bronze', .002, 1); caixa('corrimao', X0 - 1, X0 + 1, GN, GS, .07, .09, 'bronze'); caixa('murete', -1155, -1141, -377, 1380, -.075, .10, 'betao'); k = GN + 5
    while k < GS: caixa('balaustres', X0 - .75, X0 + .75, k - .75, k + .75, .09, 1.06, 'bronze'); k += 11
    for a, b in ((GN + 7, N0), (S0, GS - 7)):
        bm = bmesh.new(); nx, ny = 80, 6; w, h = (X1 - X0) / nx, (b - a) / ny
        for i in range(nx):
            for j in range(ny): x, y = (X0 + i * w + .25) / 100, -(a + j * h + .25) / 100; bm.faces.new([bm.verts.new(p) for p in ((x, y, -.02), (x, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y, -.02))])
        novo('lajetas', bm, 'betao')
    for y, a, b in ((GN, -363, GN - 6), (GS, GS + 6, 1366)):
        caixa('murete', X0, X1, y - 6, y + 6, -.075, .04, 'betao'); caixa('godo', X0, X1, a, b, -.075, -.03, 'creme'); caixa('corrimao', X0, X1, y - 2.5, y + 2.5, 1.06, 1.08, 'bronze', .002, 1); caixa('corrimao', X0, X1, y - 1, y + 1, .07, .09, 'bronze'); k = X0 + 5
        while k < X1: caixa('balaustres', k - .75, k + .75, y - .75, y + .75, .09, 1.06, 'bronze'); k += 11
    for y0, y1 in ((-377, -363), (1366, 1380)): caixa('murete', X0, X1, y0, y1, -.075, .10, 'betao')
    for f, c, r in (('n', (N0, N1), (XE, X1)), ('s', (S1, S0), (XE, X1))):
        b = [r[0]]
        for g, a, l, *_ in VAOS:
            if g == f: b += [a + 5, a + l - 5]; caixa('fach', a + 5, a + l - 5, *c, 2.13, 2.61, 'betao')
        for p, q in zip(b[::2], [*b[1::2], r[1]]): caixa('fach', p, q, *c, -.075, 2.61, 'betao')
    caixa('fach', -194, 104, 37, N0, -.075, 2.61, 'betao'); caixa('fach', -194, 29, S0, 1010, -.075, 2.61, 'betao')      # corpo das escadas
    separacoes()
    mobiliario_exterior()
def envolvente():
    """a envolvente da V, dos dois lados e dois pisos mais abaixo: ilustrativo"""
    V.envolvente(); L = GRUPOS['longe']; bpy.context.view_layer.update()
    N = [(o, o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)) for o in L if base(o) in ('casa', 'telhado', 'jan', 'janm') or base(o).startswith('arv')]; N = [(o, c) for o, c in N if c.y > 6 and abs(c.x - 9) < 45]
    for d in (-90, 90):
        for o, c in N: q = o.copy(); bpy.context.collection.objects.link(q); L.append(q); q.matrix_world = Matrix.Translation((d, 0, 0)) @ o.matrix_world
    for o in L: o.matrix_world = Matrix.Translation((-3.5, 0, -5.9)) @ o.matrix_world
def construir(tex):
    J.TEX = tex; Y.eixo_vao = eixo_vao; bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
    for k in GRUPOS: GRUPOS[k].clear()
    GRUPOS['longe'] = []; arquitetura(); cozinha(); roupeiros(); sanitarias(); eletricidade(); mobiliario(); exterior(); envolvente()
    bpy.context.view_layer.update()
    for n, g in GRUPOS.items():
        for o in g:
            o['grupo'] = n
            if n == 'longe': continue
            if o.matrix_world != I4: o.data.transform(o.matrix_world); o.matrix_world = I4.copy()
            if not o.get('uvp'): uv_metros(o)
    return GRUPOS

# ---------------------------------------------------------------- luz
def luz(sc, sol=(24, 212)): _u(); V.VAOS = VAOS; V.eixo_vao = eixo_vao; V.luz(sc, sol)       # sol de início de tarde pela sala; os quartos, a norte, com luz de céu
DIA = dict(sol=2.4, ceu=2.2, tom=(1.10, .98, .85))          # mais contido e menos quente do que na V: sem varanda por cima, o sol entra em cheio pelos dois vãos da sala
def reforcos(): return [(eixo_vao(f, a, l) @ Matrix.Translation((l / 200, .50, 1.2)) @ Matrix.Rotation(math.radians(90), 4, 'X'), l / 100, e) for (f, a, l, *_), e in zip(VAOS, (24, 24, 10, 10))]
IS_LUZ = ((235, 520), (567, 270))
SONDAS = {'sala': (4.6, -7.0, 1.35), 'cozinha': (8.6, -7.1, 1.35), 'hall': (5.45, -4.4, 1.35), 'suite': (3.6, -3.9, 1.35), 'quarto': (7.4, -4.1, 1.35), 'is1': (2.35, -5.1, 1.35), 'is2': (5.6, -2.7, 1.35)}
NAV = (0.2, -9.8, 9.9, 9.2); INI = (3.0, -6.6); FORA = (5.5, -7.6, 1.5)
CHEGADAS = {'Sala': (4.6, -6.3), 'Cozinha': (8.7, -7.2), 'Entrada': (3.0, -6.6), 'Hall': (5.45, -4.4), 'Suite': (3.6, -3.9), 'Quarto': (7.4, -4.1), 'IS suite': (2.3, -5.2), 'IS': (5.6, -2.6)}
def tapar():
    """envolvente opaca só para o cálculo: caixa exterior menos os vãos, e o miolo dos caixilhos"""
    bm = bmesh.new()
    def cx(x0, x1, y0, y1, z0, z1, M=I4):
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = M @ Vector(((x0 + (v.co.x + .5) * (x1 - x0)) / 100, -(y0 + (v.co.y + .5) * (y1 - y0)) / 100, z0 + (v.co.z + .5) * (z1 - z0)))
    A, B = 28, 991; Z = (-.3, 2.6); cx(A, B, 82, 977, 2.425, 2.6); cx(A, B, 82, 977, -.3, -.02); cx(100, 112, 82, 560, *Z); cx(100, 140, 550, 822, *Z); cx(A, 146, 808, 818, *Z); cx(A, 38, 808, 977, *Z); cx(980, B, 82, 977, *Z)
    for f, y in (('n', (84.1, 93)), ('s', (965.6, 974.5))):
        p = A
        for a, l in (*((a + 5, l - 10) for g, a, l, *_ in VAOS if g == f), (B, 0)):
            cx(p, a, *y, *Z)
            if l: cx(a, a + l, *y, 2.14, 2.6); cx(a, a + l, *y, -.3, -.03)
            p = a + l
    for f, a, l, k, xm in VAOS:
        M = eixo_vao(f, a, l); X = (lambda p, q: (p, q)) if k <= 0 else (lambda p, q: (l - q, l - p)); y = (5.5, 7.5); F = xm - 1.5
        for p, q, z0, z1 in ((0, 5.2, -.02, 2.19), (l - 5.2, l, -.02, 2.19), (0, l, 2.148, 2.19), (0, l, -.02, .052), (0, 10.7, -.02, 2.19), (F - 7.2, F + 4.2, -.02, 2.19), (0, F, 2.093, 2.19), (0, F, -.02, .107)): cx(*X(p, q), *y, z0, z1, M)
    me = bpy.data.meshes.new('tapa'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('tapa', me); bpy.context.scene.collection.objects.link(o)
def amanhecer(sc, fora=False): U.DIA, U.IS_LUZ, U.reforcos = DIA, IS_LUZ, reforcos; U.amanhecer(sc, fora)
def noturno(nova):
    """focos, apliques, candeeiros e fita da bancada, com as intensidades da J, da Y e da U"""
    R = lambda v, x, y, d, z, u=0: tuple(_vira(v, x, y, z) @ Vector((u / 100, -d / 100, 0)))
    for x, y, e, z in FOCOS: nova('SPOT', e, (x / 100, -y / 100, z - .03), spot_size=math.radians(105), spot_blend=.75, shadow_soft_size=.035)
    nova('AREA', 10, R('w', 976.3, 549.3, 28.2, 1.592, 192), shape='RECTANGLE', size=.02, size_y=2.50)
    for x, y, v, z in DISCOS:
        nova('POINT', .28, R(v, x, y, 5, z), (1, .80, .58), shadow_soft_size=.012); q = nova('AREA', 6, R(v, x, y, 5.6, z), shape='DISK', size=.33); q.matrix_world = _vira(v, x, y, z) @ T(0, 5.6) @ Matrix.Rotation(math.radians(-90), 4, 'X'); q.visible_camera = False
    for x, y, v in PLP_EXT:
        for s, e in ((1, 8), (-1, 22)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    nova('POINT', 58, (MESA[0] / 100, -MESA[1] / 100, 1.72), (1, .85, .68), shadow_soft_size=.15);
    for v, x, y in CAMAS:
        for u in (-93, 93): nova('SPOT', 15, R(v, x, y, 23.5, 1.33, u), (1, .85, .68), spot_size=math.radians(150), spot_blend=.35, shadow_soft_size=.03)
    for x, y, v in ESPELHOS: nova('POINT', 7, R(v, x, y, 9, 2.06), (1, .85, .68), shadow_soft_size=.05)
def interior(x, y):                                                   # divisão de um ponto (cm), para sondas e luz de dia
    if y < 455 and x < 472 or 373 < x < 472 and y < 520: return 'suite'
    if x < 373 and y < 603: return 'is1'
    if x < 663 and y < 364: return 'is2'
    if x < 622 and y < 543: return 'hall'
    if y < 520: return 'quarto'
    return 'cozinha' if x > 856 or x > 733 and y < 612 else 'sala'
