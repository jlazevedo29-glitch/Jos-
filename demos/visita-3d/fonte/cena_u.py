#!/usr/bin/env python3
"""Fração U (T2 a norte, piso 3; igual à O e à AA nos pisos 2 e 4), a partir da planta 1:100 (paredes lidas dos vetores do PDF, em cm).
Usa os materiais, peças e regras de cena.py (J), cena_y.py (Y) e cena_a.py (A). x para nascente, y para sul; canto noroeste da cozinha em (100; 99,4)."""
import bpy, bmesh, math
import cena as J, cena_y as Y, cena_d as D, cena_a as A, pecas_y as P
from cena import caixa, cil, torno, tubo, novo, ramos, folhas, puxador, frentes, aplique_disco, maquina, uv_metros, _vira, GRUPOS, G, MATS, DEF, H
from cena_y import com, poe, T, base, meio, pecas, copia, tira, porta, area, I4, par, _c, _I, _E, _T, _t as _tom, PADV
from cena_d import janela, roupeiro
from cena_a import loc, pousado, mesa_caixa
from mathutils import Vector, Matrix
# sala segundo a imagem do cliente para esta fração: sofá claro, cortinado bege e dois quadros em tons de barro
DEF['sofa_u'] = ((.84, .765, .665), *DEF['sofa_y'][1:]); DEF['salva'] = ((.40, .43, .34), *DEF['manta'][1:]); DEF['ecra'] = ((.012, .012, .014), None, 1, .16, 0, None); DEF['cortina'] = ((.50, .405, .31), *DEF['cortina'][1:])
DEF['quadro_u1'] = (None, 'quadro_u1', 'uv', .85, 0, None); DEF['quadro_u2'] = (None, 'quadro_u2', 'uv', .85, 0, None)

# ---------------------------------------------------------------- paredes
YN, YP = 77.8, 89.7                                                  # faces exterior e interior do painel de betão da fachada norte
S1 = (887.6, 1164.5, 644.1, 802.2); S2 = (1192.9, 1456.6, 621.6, 802.2)       # instalações sanitárias: faces do revestimento
PAR = ((61, 100, 89.7, 347), (61, 160.1, 337.8, 407.2), (160.1, 370.1, 397.5, 407.2), (351, 370.1, 407.2, 808.5), (351, 381.5, 808.5, 891), (381.5, 389.6, 861, 891), (479.7, 666, 861, 891), (666, 886.1, 802.2, 891),
 (100, 135.1, 89.7, 99.4), (310, 370.1, 89.7, 124.4), (570.3, 674, 89.7, 114.3), (886.1, 986, 89.7, 124.4), (1177.8, 1278, 89.7, 116.4),
 (873.9, 886.1, 89.7, 496.9), (873.9, 886.1, 584.9, 802.2), (886.1, 1074.1, 485.9, 498.2), (1162.1, 1166, 485.9, 498.2), (1166, 1177.8, 89.7, 516), (1166, 1177.8, 604, 620.1),
 (886.1, 949.2, 582.5, 629.4), (886.1, 1025.4, 629.4, 642.6), (1113.4, 1166, 629.4, 642.6), (1177.8, 1258.2, 607.9, 620.1), (1346.2, 1458.1, 607.9, 620.1), (1166, 1191.4, 620.1, 803.7), (886.1, 1458.1, 803.7, 816), (1458.1, 1497, 89.7, 816))
LIO = ((886.1, 887.6, 642.6, 803.7), (1164.5, 1166, 642.6, 803.7), (887.6, 1025.4, 642.6, 644.1), (1113.4, 1164.5, 642.6, 644.1), (887.6, 1164.5, 802.2, 803.7),
 (1191.4, 1192.9, 620.1, 803.7), (1456.6, 1458.1, 620.1, 803.7), (1192.9, 1258.2, 620.1, 621.6), (1346.2, 1456.6, 620.1, 621.6), (1192.9, 1456.6, 802.2, 803.7))      # cerâmico Specks
# eixo, origem, vão, espessura, dobradiça, lado (ver cena_y): corredor, quarto, suite, SAN 11 e SAN 12
PORTAS = (('y', 873.9, 496.9, 88, 12.2, 'a', -1), ('x', 1074.1, 485.9, 88, 12.3, 'b', -1), ('y', 1166, 516, 88, 11.8, 'b', -1), ('x', 1025.4, 629.4, 88, 14.7, 'b', 1), ('x', 1258.2, 607.9, 88, 13.7, 'a', 1))
# fachada, início, largura, folha de abrir (lado nos eixos locais), largura da folha: VE 04 na sala, VE 03 no quarto e na suite; à parte, a VE 05 da cozinha: fixa, 1,75 x 1,20 m, peitoril a 1,00 m
VAOS = (('n', 370.1, 200, 1, 100), ('n', 674, 199.9, -1, 100), ('n', 986, 180, -1, 78), ('n', 1278, 180, 1, 78)); VC = (135.1, 174.9, 1.0)
def eixo_vao(f, a, l): return _vira('n', a + l, YP, 0)
def janela_fixa(L, z0):
    k = dict(m='bronze', bisel=.003, seg=1); y = (-10.5, -3); a = 5.5; zt = 2.2
    for r in ((0, a, z0, zt), (L - a, L, z0, zt), (a, L - a, z0, z0 + .055), (a, L - a, zt - .055, zt)): caixa('caix', *r[:2], *y, *r[2:], **k)
    caixa('soleira', 0, L, -3, 13.5, z0 - .02, z0 + .003, 'bronze'); caixa('peit', 0, L, -11.4, -3, z0 - .02, z0 + .002, 'pedra')
    g = G[0]; G[0] = 'vidro'; caixa('vidro', a, L - a, -7, -6, z0 + .055, zt - .055, 'vidro'); G[0] = g
def arquitetura():
    G[0] = 'casca'; p = lambda *a, z0=-.01, z1=H + .01, m='parede': caixa('parede', *a, z0, z1, m)
    for r in PAR: p(*r)
    for r in LIO: p(*r, m='specks')
    for r in ((873.9, 886.1, 496.9, 584.9), (1074.1, 1162.1, 485.9, 498.2), (1166, 1177.8, 516, 604), (1025.4, 1113.4, 629.4, 642.6), (1258.2, 1346.2, 607.9, 620.1), (389.6, 479.7, 861, 891)): p(*r, z0=2.12)
    p(1025.4, 1113.4, 642.6, 644.1, z0=2.12, m='specks'); p(1258.2, 1346.2, 620.1, 621.6, z0=2.12, m='specks')
    for _, a, l, *_ in VAOS: p(a, a + l, YP, 99.4, z0=PADV)
    p(VC[0], 310, YP, 99.4, z0=PADV); p(VC[0], 310, YP, 99.4, z1=VC[2] - .02)
    caixa('teto', 61, 1497, 79, 891, H, H + .12, 'teto')
    for r in ((370.1, 880, 80, 805), (351, 370.1, 402, 891), (370.1, 880, 805, 891), (880, 1172, 80, 636), (1172, 1497, 80, 614)): caixa('soalho', *r, -.1, 0, 'soalho')
    for r in ((880, 1178.7, 636, 816), (1178.7, 1497, 614, 816)): caixa('flow', *r, -.1, 0, 'specks')
    caixa('grescoz', 61, 370.1, 80, 402, -.1, 0, 'flowstone')
    G[0] = 'fixo'
    # rodapés 70 x 12 mm: (vira a, coordenada da face, início, fim)
    for v, c, a, b in (('s',114.3,570.3,674),('w',570.3,101,114.3),('e',674,101,114.3),('w',873.9,99.4,490.9),('w',873.9,590.9,802.2),('n',802.2,667,873.9),('e',370.1,398,808.5),('n',808.5,370.1,381.5),('e',381.5,808.5,861),('n',861,485.7,513),
                       ('s',124.4,886.1,986),('e',986,101,124.4),('e',886.1,124.4,426),('w',1166,99.4,485.9),
                       ('s',498.2,886.1,1068.1),('w',1166,498.2,510),('w',1166,610,629.4),('n',629.4,949.2,1019.4),('n',629.4,1119.4,1166),('n',582.5,887,949.2),('e',949.2,582.5,629.4),
                       ('s',116.4,1177.8,1278),('e',1278,101,116.4),('e',1177.8,116.4,510),('n',607.9,1177.8,1252.2),('n',607.9,1352.2,1398),('w',1458.1,99.4,427.8)):
        t = 1.2; caixa('rodape', *{'e': (c, c + t, a, b), 'w': (c - t, c, a, b), 's': (a, b, c, c + t), 'n': (a, b, c - t, c)}[v], 0, .07, 'lacado', .002, 1)
    for e, x, y, l, es, d, s in PORTAS: com(T(x, y) if e == 'x' else Matrix.Translation(((x + es) / 100, -y / 100, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), porta, l, es, d, s)
    for f, a, l, k, xm in VAOS: com(eixo_vao(f, a, l), janela, l, k, xm)
    com(eixo_vao('n', VC[0], VC[1]), janela_fixa, VC[1], VC[2]); com(_vira('n', 479.7, 861, 0), Y.entrada)

# ---------------------------------------------------------------- cozinha em L e roupeiros
TT = 2.392
def forno(a, b, z0, z1, L):
    caixa('forno', a + .3, b - .3, L - 2.2, L + .2, z0, z1, 'preto', .002, 1); caixa('fornob', a + .3, b - .3, L + .2, L + .4, z1 - .1, z1 - .003, 'inox', .001, 1); zz = z1 - .135
    tubo('fornop', [((a + 7) / 100, -(L + 3.6) / 100, zz), ((b - 7) / 100, -(L + 3.6) / 100, zz)], .006, 'inox', suave=False)
    for x in (a + 9, b - 9): tubo('fornop', [(x / 100, -L / 100, zz), (x / 100, -(L + 3.6) / 100, zz)], .005, 'inox', suave=False)
    cil('botao', 0, 0, 0, .018, .014, 'inox', seg=24, bisel=.002).matrix_world = Matrix.Translation(((a + b) / 200, -(L + .4) / 100, z1 - .054)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
def coz_poente():
    """parede poente; local: x de sul (y = 337,8) para norte: gavetas, forno com placa e canto"""
    G[0] = 'fixo'; g = 'greige'; L = 59; W = 238.4
    caixa('rodacoz', 0, W, 0, 51, 0, .1, g); caixa('fundo', 0, W, 0, 55.5, .1, .868, 'junta')
    for z0, z1 in ((.1, .36), (.36, .62), (.62, .868)): frentes(0, 60.1, L, z0, z1, [], 'carvalho'); puxador(30, L, (z0 + z1) / 2, 0, 1)
    frentes(60.1, 120.2, L, .1, .27, [], 'carvalho'); forno(60.1, 120.2, .275, .86, L); frentes(120.2, 178.4, L, .1, .868, [], 'carvalho'); puxador(126, L, .80, 0, 1)
    caixa('tampo', 0, W, 0, 60.5, .868, .888, 'pedra'); caixa('backsplash', 0, W, 0, 1.2, .888, 1.60, 'pedra'); caixa('placa', 61, 119, 5, 55.5, .888, .8925, 'preto', .002, 2)
    caixa('corpos', 0, W, 0, 32.8, 1.60, TT, g); frentes(0, W, 34.8, 1.60, TT, [60.1, 120.2, 179.3], g)
    for x in (54, 66, 173, 185.5): puxador(x, 34.8, 1.665, 0, 1)
    caixa('exaustor', 60.6, 119.7, 2.5, 37.3, 1.572, 1.60, 'inox', .002, 1); caixa('led', 2, W - 2, 27.5, 29, 1.594, 1.5995, 'luz')
def coz_norte():
    """por baixo da janela; local: x de poente para nascente, 0 no canto: lava-loiça ao eixo da janela, máquina de loiça e coluna até ao teto à frente do pilar"""
    G[0] = 'fixo'; g = 'greige'; L = 59.5; X0, XP, X1 = 60.5, 210, 270.1; a, b, c, d = 98, 146, 9, 49
    caixa('rodacoz', 51, X1 - 2, 26, 51, 0, .1, g)
    for r in ((55.5, a - 1, 0, 55.5, .1, .868), (b + 1, XP, 0, 55.5, .1, .868), (a - 1, b + 1, 0, 55.5, .1, .66), (a - 1, b + 1, 0, c - 1, .66, .868), (a - 1, b + 1, d + 1, 55.5, .66, .868)): caixa('fundo', *r, 'junta')
    caixa('corpo', XP + .3, X1 - .05, 25.05, 57, .1, TT, g); frentes(XP + .3, X1 - .05, L, .1, 1.93, [], g); frentes(XP + .3, X1 - .05, L, 1.93, TT, [], g); puxador(216.5, L, 1.02, 0, 1)
    for p, q, x in ((60.1, 105.4, 99.5), (105.4, 150.6, 111.3), (150.6, 210.1, None)):
        frentes(p, q, L, .1, .868, [], 'carvalho'); puxador(x or (p + q) / 2, L, .80, 0, 1)
    for r in ((X0, a, 0, 61), (b, XP, 0, 61), (a, b, 0, c), (a, b, d, 61)): caixa('tampo', *r, .868, .888, 'pedra')
    caixa('backsplash', 1.2, 35.1, 0, 1.2, .888, 1.60, 'pedra'); caixa('backsplash', 35.1, XP - 1.2, 0, 1.2, .888, .98, 'pedra'); caixa('backsplash', XP - 1.2, XP - .02, 1.2, 25, .888, 1.60, 'pedra')
    for r in ((a, b, c, c + .4), (a, b, d - .4, d), (a, a + .4, c, d), (b - .4, b, c, d)): caixa('cuba', *r, .70, .886, 'inox')
    caixa('cuba', a, b, c, d, .696, .702, 'inox'); torno('ralo', 122, 29, [(.001, .7035), (.035, .7035), (.042, .7025)], 'cromado', 32)
    x, y = 1.22, -.05; cil('tor', 122, 5, .888, .90, .026, 'cromado', bisel=.003); tubo('tor', [(x, y, .89), (x, y, 1.12), (x, y, 1.27), (x, y - .05, 1.315), (x, y - .13, 1.315), (x, y - .185, 1.27), (x, y - .19, 1.17)], .0115, 'cromado', res=16); tubo('tor', [(x + .02, y, .955), (x + .075, y, .985)], .007, 'cromado', suave=False)
MICRO = True                                                         # T2 e T3: coluna com micro-ondas; nos T1 é despenseiro (mapa de quantidades: forno compacto com micro-ondas)
def coz_altos():
    """frente alta, de costas para as escadas; local: x de nascente para poente: despenseiro, micro-ondas, frigorífico encastrado e bomba de calor"""
    G[0] = 'fixo'; g = 'greige'; L = 58
    caixa('rodacoz', .1, 209.9, 0, 50, 0, .1, g); caixa('corpo', .1, 209.9, 0, 55.5, .1, TT, g)
    frentes(.1, 90, L, .1, .88, [30], g)
    if MICRO: frentes(.1, 30, L, .88, TT, [], g); forno(30, 90, .885, 1.355, L); frentes(30, 90, L, 1.36, TT, [], g)
    else: frentes(.1, 90, L, .88, 2.02, [30], g); frentes(.1, 90, L, 2.02, TT, [30], g)
    for x, z in ((24, .80), (24, .97), (36, .80), (36, 1.44 if MICRO else .97)): puxador(x, L, z, 0, 1)
    for a, b, x in ((90, 150, 96), (150, 209.9, 156)):
        frentes(a, b, L, .1, .88, [], g); frentes(a, b, L, .88, 2.02, [], g); frentes(a, b, L, 2.02, TT, [], g)
        for z in (.80, .97): puxador(x, L, z, 0, 1)
def cozinha():
    com(_vira('e', 100, 337.8, 0), coz_poente); com(_vira('s', 100, 99.4, 0), coz_norte); com(_vira('n', 370.1, 397.5, 0), coz_altos)
def roupeiros():
    com(_vira('n', 665.9, 861, 0), roupeiro, 152.7, 59.3, [50.9, 101.8], (45.9, 55.9, 106.8), 2.392)                  # entrada: quadro elétrico e máquina de lavar roupa
    for r in ((511.4, 513.2, 800.2, 804, 0, 2.398), (665.9, 667.7, 800.2, 804, 0, 2.398), (513.2, 665.9, 800.2, 804, 2.392, 2.3985)): caixa('aroroup', *r, 'carvalho')
    com(_vira('n', 1064.4, 485.9, 0), roupeiro, 178.2, 59.7, [59.4, 118.8], (54.4, 64.4, 123.8), 2.392)               # quarto
    com(_vira('s', 1278.1, 427.9, 0), roupeiro, 119.8, 60.2, [59.9], (54.9, 64.9), 2.392)                             # suite: closet em L, costas para a cama
    com(_vira('w', 1458, 489.8, 0), roupeiro, 118, 60, [59], (54, 64), 2.392); caixa('roup', 1398, 1458, 427.9, 489.8, 0, 2.392, 'greige')

# ---------------------------------------------------------------- instalações sanitárias (peças da J)
LAVS = (('n', 1053, 802.2, -111.4, 53.4), ('n', 1302, 802.2, -55.8, 109)); ESPELHOS = [(x, y, v) for v, x, y, *_ in LAVS]
WCS = (('w', 1164.5, 683, 34), ('e', 1192.9, 662, -34)); DUCHES = (('n', 932.8, 802.2), ('n', 1411.5, 802.2))
TOALHEIROS = (('w', 1164.5, 729), ('e', 1192.9, 714))
def sanitarias():
    L = pecas(J.sanitaria); N = lambda *n: [o for o in L if base(o) in n]; s = .776
    lav = N('lav', 'valv', 'torlav', 'espelho', 'esparo', 'aplq', 'aplql', 'frasco', 'frascot', 'copo'); wc = N('sanita', 'tampo_s', 'placac', 'placab'); rolo = N('rolo', 'rolop'); du = N('ralol', 'braco', 'chuv', 'term', 'mang', 'mchuv'); toa = N('toalha')
    Ml = Matrix.Translation((-5.75, s, 0)); Mw = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-6.365, 2.424, 0)); Md = Matrix.Translation((-7.30, s, 0))
    for (v, x, y, x0, x1), t in zip(LAVS, (-52, -6)): M = _vira(v, x, y, 0); poe(M @ Ml, copia(lav)); com(M, Y.movel_is, x0, x1, (x0 + x1) / 2); poe(M @ T(t, 0) @ Ml, copia(toa))
    for v, x, y, dr in WCS: M = _vira(v, x, y, 0); poe(M @ Mw, copia(wc)); poe(M @ T(dr, 0) @ Mw, copia(rolo))
    for v, x, y in DUCHES: poe(_vira(v, x, y, 0) @ Md, copia(du))
    tira(L); com(_vira('w', 978.2, 644.1, 0), Y.resguardo, 158.1); com(_vira('w', 1366, 621.6, 0), Y.resguardo, 180.6)
    for v, x, y in TOALHEIROS: com(_vira(v, x, y, 0), P.toalheiro, 1)

# ---------------------------------------------------------------- eletricidade e AVAC (projeto 1697, fração 2.5 do piso 2 (tipo): ELE-401, 441, 501 e 601; UI: MCL-161 do piso 3, fração 2.8)
# pontos centrados com os objetos, a pedido do cliente
FOCOS = ((917, 392, 20, H), (1018, 392, 20, H), (1118, 392, 20, H), (1234, 398, 20, H), (1338, 398, 20, H), (1234, 547, 20, H), (1338, 547, 20, H),
         (212, 172, 18, H), (212, 278, 18, H), (1053, 722, 18, H), (1130, 722, 18, H), (1218, 711, 18, H), (1302, 711, 18, H))
MESA = (661, 662); SOFA = (482, 165); MC = (710, 399); MP = (662, 327); PAPEL = (394, 148); OLIVEIRA = (728, 160); MOVEL = 330; QUADROS = (530, 646)
DISCOS = [(622.2, 114.3, 's', 1.62), (690, 802.2, 'n', 1.75), (850, 802.2, 'n', 1.75), (1017, 498.2, 's', 1.75)]
CAMAS = (('w', 1458.1, 300.6), ('e', 886.1, 250)); ESPELHO = 414
PLP_EXT = ((622.2, YN, 'n'), (936, YN, 'n'), (1228, YN, 'n')); PAVIM = None
UIS = (('s', 1228, 116.4, 'UI 2.8.1'), ('s', 936, 124.4, 'UI 2.8.2'), ('s', 622.2, 114.3, 'UI 2.8.3')); UI_Z = J.UI_Z
APARELHOS = [
    ('i1', 101.2, 192, 1.10, 'e', _I, 'Comutador: luz da bancada.'), *par(101.2, 312, 1.10, 'e', 2, 'Conjunto de duas tomadas Schuko na bancada, IP21, ao lado da placa: no projeto calham por cima dela.', 'y'),
    ('i1', 370.1, 416, 1.10, 'e', _I, 'Comutador: luz da bancada.'), ('i2', 370.1, 423.1, 1.10, 'e', _I, 'Comutador duplo: apliques e ponto de teto da zona de estar, este deixado por equipar.'), *par(370.1, 630, .30, 'e', 1, _tom, 'y'),
    ('i2', 873.9, 446, 1.10, 'w', _I, 'Comutador duplo: apliques e ponto de teto da zona de estar, este deixado por equipar.'), ('i2', 873.9, 453.1, 1.10, 'w', _I, 'Comutador duplo: apliques e candeeiro da mesa.'), ('i1', 873.9, 131, 1.10, 'w', _I, 'Comutador: luzes da varanda.'),
    ('i2', 513.2, 826, 1.10, 'w', _I, 'Comutador duplo: apliques e candeeiro da mesa.'), ('e', 513.2, 833.1, 1.10, 'w', _E, 'Comando local de estore da sala.'), ('e', 513.2, 840.2, 1.10, 'w', _E, 'Comando local de estore da sala.'),
    *par(622.2, 114.3, .30, 's', 1, _tom, 'x'), *par(873.9, MOVEL, .62, 'w', 3, 'Conjunto de três tomadas Schuko, para a televisão.', 'y'), *par(873.9, 612, .30, 'w', 1, _tom, 'y'), *par(681, 802.2, .30, 'n', 2, 'Conjunto de duas tomadas Schuko, junto ao roupeiro: no projeto calham atrás dele.', 'x'),
    ('i1', 993, 498.2, 1.10, 's', _I, 'Comutador: aplique do corredor.'), ('i1', 1143, 629.4, 1.10, 'n', _I, 'Comutador: aplique do corredor.'), ('i2', 1008, 629.4, 1.10, 'n', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), *par(980, 629.4, .30, 'n', 1, _tom, 'x'),
    ('i1', 1064.4, 446, 1.10, 'e', _I, 'Comutador: apliques de cabeceira do quarto.'), ('i1', 1064.4, 453.1, 1.10, 'e', _I, 'Interruptor: focos do quarto.'), ('e', 1064.4, 446, 1.171, 'e', _E, 'Comando local do estore do quarto.'), ('i1', 973, 124.4, 1.10, 's', _I, 'Comutador: luzes da varanda.'),
    *par(1166, 250, .30, 'w', 2, 'Conjunto de duas tomadas Schuko, para a televisão.', 'y'), *par(1166, 380, .30, 'w', 1, _tom, 'y'),
    ('i2', 1177.8, 485, 1.10, 'e', _I, 'Comutador duplo: focos e apliques da suite.'), ('i1', 1177.8, 492.1, 1.10, 'e', _I, 'Interruptor: focos do closet.'), ('e', 1177.8, 499.2, 1.10, 'e', _E, 'Comando local do estore da suite.'), *par(1177.8, 488.5, .30, 'e', 1, _tom, 'y'),
    *par(1177.8, 143, .90, 'e', 2, 'Conjunto de duas tomadas Schuko à secretária.', 'y'), *par(1177.8, 314, .30, 'e', 2, 'Conjunto de duas tomadas Schuko, para a televisão.', 'y'), ('i1', 1458.1, 150, 1.10, 'w', _I, 'Comutador: luzes da varanda.'), ('i2', 1372, 607.9, 1.10, 'n', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'),
    *par(1164.5, 780, 1.10, 'w', 1, 'Tomada Schuko junto ao lavatório.', 'y'), *par(1164.5, 729, .30, 'w', 1, 'Alimentação do toalheiro elétrico.', 'y'), *par(1192.9, 780, 1.10, 'e', 1, 'Tomada Schuko junto ao lavatório.', 'y'), *par(1192.9, 714, .30, 'e', 1, 'Alimentação do toalheiro elétrico.', 'y')]
CAB = [(tp, *loc(*c, u + (k - .5) * 7.1, 3.6), .78, c[0], tt, tx) for c in CAMAS for u in (-93, 95) for k, tp, tt, tx in ((0, 'i2', _I, 'Comutador duplo: focos e aplique de cabeceira.'), (1, 't', _T, 'Tomada Schuko à cabeceira.'))]
def eletrico():
    L = [[x / 100, z, y / 100, .055, t, f'{d} {_c}'] for _, x, y, z, _, t, d in [*APARELHOS, *CAB]]; l = lambda x, y, z, r, t, d: L.append([x / 100, z, y / 100, r, t, f'{d} Posição do projeto de eletricidade, centrada com o objeto. Modelo de luminária ilustrativo.'])
    for v, x, y in TOALHEIROS: a, b = loc(v, x, y, 0, 8); L.append([a / 100, 1.37, b / 100, .26, 'Toalheiro elétrico', 'Toalheiro elétrico cromado, 50 x 90 cm. Alimentação prevista no projeto de eletricidade; modelo, altura e posição ilustrativos.'])
    L.append([PAPEL[0] / 100, .52, PAPEL[1] / 100, .3, 'Candeeiro de chão', 'Candeeiro de chão em papel. Proposta de decoração, ligado a tomada.'])
    for x, y, _, z in FOCOS:
        if x < 300: L.append([x / 100, z, y / 100, .075, 'Foco de teto', 'Foco encastrado no teto falso. Proposta segundo a imagem do cliente: ponto de luz a acrescentar ao projeto de eletricidade.'])
        else: l(x, y, z, .075, 'Foco de teto', 'Foco encastrado no teto falso.')
    for x, y, v, z in DISCOS: l(*loc(v, x, y, 0, 4), z, .18, 'Aplique', 'Ponto de luz de parede, com disco em tecido e esfera em latão.')
    l(*MESA, 1.72, .42, 'Candeeiro da mesa', 'Candeeiro de papel sobre a mesa de refeições.')
    for v, x, y in CAMAS:
        for u in (-93, 93): l(*loc(v, x, y, u, 15), 1.40, .2, 'Aplique de cabeceira', 'Ponto de luz de parede.')
    for x, y, v in ESPELHOS: l(*loc(v, x, y, 0, 4), 2.10, .32, 'Aplique do espelho', 'Ponto de luz de parede sobre o espelho.')
    for x, y, v in PLP_EXT: l(*loc(v, x, y, 0, 4), 2.0, .15, 'Aplique da varanda', 'Ponto de luz de parede exterior.')
    for v, x, y, n in UIS:
        for k in (-27, 0, 27): a, b = loc(v, x, y, k, 12); L.append([a / 100, UI_Z + .15, b / 100, .23, 'Ar condicionado', f'Unidade interior mural Midea ({n}). Posição do projeto de AVAC. Altura e dimensões ilustrativas.'])
    return L
def eletricidade():
    G[0] = 'fixo'; P.aparelhagem(APARELHOS); G[0] = 'movel'; P.aparelhagem(CAB); G[0] = 'fixo'
    for x, y, _, z in FOCOS:
        torno('foco', x, y, [(.001, z - .012), (.034, z - .012), (.036, z - .002), (.046, z - .003), (.048, z + .001)], 'branco', 32); torno('focol', x, y, [(.001, z - .0125), (.032, z - .0125)], 'luz', 24)
    for x, y, v, z in DISCOS: com(_vira(v, x, y, 0), aplique_disco, 0, 0, z, 's')
    for v, x, y, *_ in UIS: maquina(x, y, v)
    G[0] = 'fora'
    for x, y, v in PLP_EXT: com(_vira(v, x, y, 2.0), Y.caixilho, 5, 8, .08, 'bronze')
    G[0] = 'fixo'

# ---------------------------------------------------------------- mobiliário
def quadro(m, a=.50, h=1.45, z=.80):
    """quadro pendurado, 100 x 145 cm, com moldura fina em carvalho"""
    e = 1.6; A2 = a * 100
    for r in ((-A2 - e, -A2, z - e / 100, z + h + e / 100), (A2, A2 + e, z - e / 100, z + h + e / 100), (-A2, A2, z - e / 100, z), (-A2, A2, z + h, z + h + e / 100)): caixa('moldura', r[0], r[1], .3, 4.2, r[2], r[3], 'madeira', .001, 1)
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((u, -.032, w)) for u, w in ((-a, z), (a, z), (a, z + h), (-a, z + h))]); k = bm.loops.layers.uv.new('UVMap')
    for l, w in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[k].uv = w
    bm.normal_update(); novo('tela', bm, m)
def candeeiro_papel(x, y):
    """candeeiro de chão em papel, canelado, 95 cm de altura"""
    p = [(.001, .03)]
    for i in range(97): t = i / 96; p.append((.088 + .082 * math.sin(math.pi * t**.85)**.9 - .0022 * (i % 2), .03 + .92 * t))
    torno('cand', x, y, p, 'papel', 64); torno('candb', x, y, [(.001, 0), (.10, 0), (.10, .022), (.001, .03)], 'madeira', 48); torno('lamp', x, y, [(.001, .44), (.03, .45), (.045, .50), (.03, .55), (.001, .56)], 'luz', 24)
def manta(x0, x1, ya, yb):
    """manta pousada na chaise e caída para o lado das mesas, com pregas"""
    zt, r, zb = .462, .085, .13; L = [(ya + (yb - 8.5 - ya) * i / 14, zt) for i in range(15)] + [(yb - 8.5 + 9.5 * math.sin(t), zt - r + r * math.cos(t)) for t in [math.pi / 2 * i / 8 for i in range(1, 9)]] + [(yb + 1 + .5 * i / 12, zt - r - (zt - r - zb) * i / 12) for i in range(1, 13)]
    bm = bmesh.new(); g = []; nx = 40; no = lambda *v: J.noise.noise(Vector(v))
    for i in range(nx + 1):
        u = i / nx; col = []
        for j, (y, z) in enumerate(L):
            s = j / (len(L) - 1); f = .006 * math.sin(u * 27 + 3 * no(u * 2, s * 2, 1)) + .008 * no(u * 6, s * 3, 5) + .010; q = min(1, max(0, (j - 14) / 8)); xx = x0 + (x1 - x0) * u + (4 * no(s * 3, 0, 9) + 5 * (s - .5)) ; col.append(bm.verts.new((xx / 100, -y / 100 - f * q, z + f * (1 - q) + .012 * no(u * 3, 7, 2) * (j == len(L) - 1))))
        g.append(col)
    for i in range(nx):
        for j in range(len(L) - 1): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    o = novo('manta', bm, 'manta', True); J.modif(o, 'SOLIDIFY', thickness=.008, offset=1); J.aplicar(o)
def mobiliario():
    L = pecas(J.mobiliario); N = lambda *n: [o for o in L if base(o) in n]; G[0] = 'movel'
    cl = [o for o in L if meio(o)[0] > 500 and meio(o)[1] > 490 and base(o) not in ('cortina', 'calha', 'painel', 'painelt', 'ap', 'apa', 'apf', 'apt', 'apo')]
    for (v, x, y), t, m in zip(CAMAS, ({'manta': 'areia'}, {'terracota': 'salva', 'manta': 'papel'}), ((mesa_caixa, mesa_caixa), (P.mesa_toro, P.mesa_latao))): Y.cama(cl, v, x, y, t, m)
    # sofá em L do T3, de costas para a cozinha, com a chaise do lado da janela, manta e mesas de carvalho e pedra
    n0 = len(GRUPOS['movel']); Y.sofa_l(); dx, dy = SOFA[0] - 456, SOFA[1] - 1184
    for o in GRUPOS['movel'][n0:]:
        o.data.transform(T(dx, dy) @ o.matrix_world); o.matrix_world = I4.copy()
        if o['mat'] == 'sofa': o['mat'] = 'sofa_u'; o.data.materials.clear(); o.data.materials.append(J.mat('sofa_u'))
    manta(596, 640, 212, 290.5); caixa('tapete', 548, 826, 172, 500, 0, .024, 'tapete', .011, 4)
    x, y = MC; torno('mc', x, y, [(.001, .345), (.53, .345), (.545, .35), (.55, .362), (.548, .378), (.54, .385), (.001, .385)], 'madeira', 96); torno('mcp', x, y, [(.001, .02), (.262, .02), (.27, .03), (.27, .345)], 'madeira', 72)
    torno('mp', *MP, [(.001, .29), (.295, .29), (.31, .298), (.31, .322), (.30, .33), (.001, .33)], 'estremoz', 88); torno('mpp', *MP, [(.001, .02), (.195, .02), (.20, .03), (.165, .29)], 'estremoz', 64)
    torno('tabuleiro', x - 8, y - 6, [(.001, .393), (.175, .393), (.178, .418), (.188, .418), (.188, .387), (.18, .385), (.001, .385)], 'nogueira', 64)
    torno('vasinho', x - 13, y - 1, [(.001, .394), (.045, .394), (.058, .43), (.052, .48), (.030, .52), (.033, .535), (.028, .535), (.001, .51)], 'papel', 40); ramos((x - 13) / 100, -(y - 1) / 100, .52, 9, .20, .13, 'areia', .006)
    torno('jarro', x - 3, y - 14, [(.001, .394), (.044, .394), (.05, .41), (.048, .475), (.040, .488), (.001, .49)], 'papel', 40)
    caixa('liv', x + 13, x + 35, y + 6, y + 22, .3855, .406, 'livro2', .002, 1); caixa('liv', x + 14, x + 33, y + 7, y + 21, .406, .424, 'papel', .002, 1); torno('taca', x + 23, y + 14, [(.001, .425), (.03, .425), (.058, .452), (.062, .472), (.058, .472), (.05, .455), (.001, .433)], 'areia', 40)
    candeeiro_papel(*PAPEL); A.oliveira(*OLIVEIRA)
    for y, m in zip(QUADROS, ('quadro_u2', 'quadro_u1')): com(_vira('e', 370.1, y, 0), quadro, m)
    # móvel suspenso e televisão, na parede das três tomadas
    a0 = MOVEL - 90; o = caixa('mbaixo', 836, 873.7, a0, a0 + 180, .20, .50, 'madeira', .002, 1); o['veio'] = 1
    for i in range(3): o = caixa('mbaixof', 834, 836, a0 + 60 * i + .15, a0 + 60 * i + 59.85, .202, .498, 'madeira', .0015, 1); o['veio'] = 1; o['desl'] = i * .8
    caixa('tv', 869.6, 873.6, MOVEL - 40, MOVEL + 40, .85, 1.35, 'preto'); caixa('tv', 867.4, 869.8, MOVEL - 72.5, MOVEL + 72.5, .72, 1.535, 'preto', .002, 1); caixa('tve', 867.2, 867.5, MOVEL - 71.8, MOVEL + 71.8, .73, 1.528, 'ecra')
    caixa('liv', 844, 866, a0 + 138, a0 + 168, .501, .52, 'livro2', .002, 1); caixa('liv', 845, 864, a0 + 140, a0 + 166, .52, .536, 'papel', .002, 1); torno('taca', 855, a0 + 153, [(.001, .537), (.03, .537), (.058, .566), (.062, .588), (.058, .588), (.05, .57), (.001, .545)], 'areia', 40)
    # mesa de refeições 220 x 95, oito cadeiras e candeeiro de papel, como no T3
    x, y = MESA; caixa('mj', x - 110, x + 110, y - 47.5, y + 47.5, .715, .75, 'madeira', .008, 3)['veio'] = 1
    for s in (-1, 1): caixa('mjp', x + s * 78 - 5, x + s * 78 + 5, y - 32, y + 32, 0, .715, 'madeira', .012, 3)
    for dx in (-66, 0, 66): Y.cadeira_m(x + dx, y - 57, math.pi); Y.cadeira_m(x + dx, y + 57, 0)
    for q in (-1, 1): Y.cadeira_m(x + q * 121, y, q * math.pi / 2)
    caixa('caminho', x - 62, x + 62, y - 17, y + 17, .7503, .7525, 'linho', .001, 1)
    torno('jarra', x - 6, y, [(.001, .753), (.06, .753), (.082, .80), (.082, .87), (.055, .935), (.036, .96), (.040, .985), (.034, .985), (.03, .96), (.001, .94)], 'papel', 56); folhas('ramagem', ((x - 6) / 100, -y / 100, 1.12), 420, .26, .36, .05)
    torno('jarraq', x + 26, y + 2, [(.001, .753), (.055, .753), (.095, .80), (.103, .86), (.085, .92), (.045, .945), (.05, .96), (.044, .96), (.038, .945), (.001, .93)], 'areia', 56)
    for px, py in ((-66, -30), (66, -30), (-66, 30), (66, 30)): torno('prato', x + px, y + py, [(.001, .7515), (.085, .7515), (.13, .765), (.132, .77), (.085, .759), (.001, .758)], 'papel', 56); torno('copo', x + px + 20, y + py * .72, [(.001, .7515), (.034, .7515), (.038, .76), (.038, .835), (.034, .835), (.033, .765), (.001, .76)], 'areia', 36)
    p = []
    for i in range(73): t = math.pi * (i / 72 - .5) * .97; p.append((.33 * math.cos(t)**.72 + .045 - .0025 * (i % 2), 1.72 + .125 * math.sin(t)))
    torno('cand', x, y, p, 'papel', 80); tubo('cabo', [(x / 100, -y / 100, 1.53), (x / 100, -y / 100, 1.98)], .006, 'preto', suave=False); tubo('cabo', [(x / 100, -y / 100, 1.98), (x / 100, -y / 100, H)], .0028, 'preto', suave=False); cil('floreta', x, y, H - .03, H, .055, 'preto', bisel=.004); torno('lamp', x, y, [(.001, 1.67), (.03, 1.68), (.045, 1.72), (.03, 1.76), (.001, 1.77)], 'luz', 24)
    # espelho pousado no chão, na suite
    pousado(_vira('e', 1179, ESPELHO, 0), True)
    # suite: secretária junto à janela
    caixa('secr', 1178.4, 1298, 118.5, 168, .715, .745, 'madeira', .004, 2)['veio'] = 1
    for sx in (1183, 1293):
        for sy in (123, 163): J.perna((sx / 100, -sy / 100, .715), (sx / 100, -sy / 100, 0), .017, .012)
    J.cadeira(1238, 188, 0); sec = [o for o in N('port', 'lapis') + [o for o in N('liv') if meio(o)[1] < 480 and meio(o)[0] > 590]]
    poe(T(1238, 143) @ Matrix.Rotation(math.pi, 4, 'Z') @ T(-656, -440), copia(sec))
    # cozinha: apontamentos da J
    K = _vira('e', 100, 337.8, 0); c = [o for o in L if meio(o)[1] < 110 and meio(o)[0] < 480 and meio(o)[2] > .8]
    for o in copia(c): q = meio(o)[0]; poe(K @ (T(80, -76.5) if q < 170 else T(-215, -76.5) if q > 370 else T(-62, -76.5)), [o])
    tira(L); G[0] = 'movel'
    # véus de teto a chão; na sala, quase fechados e com cortinado bege nas pontas, sem tapar o ar condicionado
    for y, a, F, C in ((114.3, 370.1, ((26, 98), (112, 172)), ((2, 24), (174, 207))), (114.3, 674, ((31, 98), (110, 176)), ((-7, 29), (178, 198))), (124.4, 986, ((-6, 98), (158, 178)), ()), (116.4, 1278, ((-6, 14), (86, 178)), ())):
        M = _vira('s', a, y, 0); n0 = len(GRUPOS['movel'])
        for p, q in C: com(M, Y.veus, p, q, 8)
        for o in GRUPOS['movel'][n0:]: o['mat'] = 'cortina'; o.data.materials.clear(); o.data.materials.append(J.mat('cortina'))
        for p, q in F: com(M, Y.veus, p, q, 8)
        com(M, lambda: caixa('calha', min(F[0][0], *(c[0] for c in C), 99) - 1 if C else F[0][0] - 1, (C[-1][1] if C else F[-1][1]) + 1, 5.5, 10.5, 2.385, 2.40, 'branco'))

# ---------------------------------------------------------------- varanda e envolvente
def exterior():
    """varanda corrida a norte: lajetas 50 x 50, guarda de 1,10 m e pilares em aço à cor bronze, tapa-vistas nas duas pontas e máquina exterior em frente à cozinha"""
    G[0] = 'fora'; X0, X1, Y0 = -900, 2100, -56
    caixa('lajes', X0, X1, Y0 - 6, 900, 2.61, 2.86, 'betao'); caixa('lajes', X0, X1, Y0 - 6, 900, -.36, -.075, 'betao')
    bm = bmesh.new(); nx, ny = 60, 3; w, h = (X1 - X0) / nx, (YN - Y0) / ny
    for i in range(nx):
        for j in range(ny): x, y = (X0 + i * w + .25) / 100, -(Y0 + j * h + .25) / 100; bm.faces.new([bm.verts.new(p) for p in ((x, y, -.02), (x, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y, -.02))])
    novo('lajetas', bm, 'betao'); b = [X0]; c = (YN, YP)
    for a, l, z in ((VC[0], VC[1], VC[2]), *((a, l, 0) for _, a, l, *_ in VAOS)):
        b += [a + 5, a + l - 5]; caixa('fach', a + 5, a + l - 5, *c, 2.13, 2.61, 'betao')
        if z: caixa('fach', a + 5, a + l - 5, *c, -.075, z - .02, 'betao')
    for p, q in zip(b[::2], [*b[1::2], X1]): caixa('fach', p, q, *c, -.075, 2.61, 'betao')
    caixa('fach', X0, 61, YP, 900, -.075, 2.61, 'betao'); caixa('fach', 1497, X1, YP, 900, -.075, 2.61, 'betao')
    for x in (-525, -230, 66, 365, 661, 955, 1250, 1544, 1840): caixa('pilar', x - 6, x + 6, -50.8, -38.8, -.02, 2.61, 'bronze', .003, 1)
    y = Y0 + 3; caixa('corrimao', X0, X1, y - 2.5, y + 2.5, 1.06, 1.08, 'bronze', .002, 1); caixa('corrimao', X0, X1, y - 1, y + 1, .06, .08, 'bronze'); k = X0 + 5
    while k < X1: caixa('balaustres', k - .75, k + .75, y - .75, y + .75, .08, 1.06, 'bronze'); k += 11
    for x in (66, 1544): n0 = len(GRUPOS['fora']); J.tapavista(0, 1.5, 112); poe(_vira('n', x, YN, 0), GRUPOS['fora'][n0:])
    # unidade exterior UE 2.8
    caixa('ue', 176, 272, 27, 61, .06, .78, 'branco', .012, 3); caixa('uep', 182, 188, 30, 58, -.02, .06, 'junta'); caixa('uep', 260, 266, 30, 58, -.02, .06, 'junta')
    com(_vira('n', 215, 27, 0), lambda: [tubo('ueg', [(r * math.cos(t * math.pi / 16), .006, .42 + r * math.sin(t * math.pi / 16)) for t in range(33)], .003, 'cinza' if 'cinza' in DEF else 'junta', suave=False) for r in (.06, .12, .18, .24, .29)])
def envolvente():
    """a envolvente da Y centrada nesta fachada, com casas e árvores também a poente e a nascente: ilustrativo"""
    Y.envolvente(); L = GRUPOS['longe']; bpy.context.view_layer.update()
    for o in L: o.matrix_world = Matrix.Translation((2.6, 0, 0)) @ o.matrix_world
    bpy.context.view_layer.update(); N = [(o, o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)) for o in L if base(o) in ('casa', 'telhado', 'jan', 'janm') or base(o).startswith('arv')]; N = [(o, c) for o, c in N if c.y > 6 and abs(c.x - 8) < 45]
    for d in (-90, 90):
        for o, c in N: q = o.copy(); bpy.context.collection.objects.link(q); L.append(q); q.matrix_world = Matrix.Translation((d, 0, 0)) @ o.matrix_world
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
            uv_metros(o)
    return GRUPOS

# ---------------------------------------------------------------- luz
def luz(sc, sol=(24, 232)):
    """fachada a norte: o sol ilumina a paisagem e não entra em casa"""
    n = J.mat('veu').node_tree.nodes; [setattr(q.inputs[0], 'default_value', (.62, .53, .41, 1)) for q in n if q.type == 'BSDF_TRANSLUCENT']; [setattr(q.inputs[0], 'default_value', .46) for q in n if q.type == 'MIX_SHADER' and any(k.from_node.type == 'BSDF_TRANSPARENT' for i in q.inputs for k in i.links)]
    V = J.VAOS; J.VAOS = (); J.luz(sc, sol); J.VAOS = V
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type != 'SUN']: bpy.data.objects.remove(o)
    bpy.data.lights['sol'].color = (1, .80, .58)
    for a, l, z in ((VC[0], VC[1], VC[2]), *((a, l, 0) for _, a, l, *_ in VAOS)):
        p = bpy.data.lights.new('portal', 'AREA'); p.shape = 'RECTANGLE'; p.size = l / 100 - .1; p.size_y = 2.12 - z; p.cycles.is_portal = True; o = bpy.data.objects.new('portal', p); sc.collection.objects.link(o); o.matrix_world = eixo_vao('n', a, l) @ Matrix.Translation((l / 200, -.14, (2.14 + z) / 2)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
DIA = dict(sol=3.2, ceu=4.0, tom=(1.17, .97, .77))
def reforcos():
    r = [(eixo_vao(f, a, l) @ Matrix.Translation((l / 200, .50, 1.2)) @ Matrix.Rotation(math.radians(90), 4, 'X'), l / 100, e) for (f, a, l, *_), e in zip(VAOS, (40, 40, 21, 23))]
    return [*r, (eixo_vao('n', *VC[:2]) @ Matrix.Translation((VC[1] / 200, .50, 1.6)) @ Matrix.Rotation(math.radians(90), 4, 'X'), VC[1] / 100, 18)]
IS_LUZ = ((1060, 725), (1290, 712))
SONDAS = {'sala': (6.9, -4.9, 1.35), 'cozinha': (2.6, -2.4, 1.35), 'corredor': (10.4, -5.6, 1.35), 'suite': (12.4, -3.6, 1.35), 'quarto': (11.2, -3.6, 1.35), 'is1': (10.6, -7.2, 1.35), 'is2': (13.0, -7.1, 1.35)}
NAV = (0.2, -9.2, 15.0, 10.0); INI = (4.5, -7.6); FORA = (8.0, -2.6, 1.5)
CAMS_EXTRA = [(11.94, -ESPELHO / 100 + u, z) for u in (-.55, 0, .55) for z in (.12, .7, 1.3, 1.95)]      # pontos junto ao espelho da suite
REMATES = (('fixo', 'carvalho@cozinha', (1, 0, 0), [(1.586, -1.580, .10), (1.586, -1.645, .10), (1.586, -1.645, .868), (1.586, -1.580, .868)]),)      # canto dos móveis baixos
CHEGADAS = {'Sala': (6.2, -4.9), 'Cozinha': (2.6, -2.5), 'Entrada': (4.5, -7.6), 'Corredor': (10.2, -5.6), 'Suite': (12.2, -4.3), 'Quarto': (11.3, -3.7), 'IS suite': (13.1, -7.0), 'IS': (10.4, -7.0)}
def tapar():
    """envolvente opaca só para o cálculo: caixa exterior menos os vãos, e o miolo dos caixilhos"""
    bm = bmesh.new()
    def cx(x0, x1, y0, y1, z0, z1, M=I4):
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = M @ Vector(((x0 + (v.co.x + .5) * (x1 - x0)) / 100, -(y0 + (v.co.y + .5) * (y1 - y0)) / 100, z0 + (v.co.z + .5) * (z1 - z0)))
    cx(60, 1498, 78.5, 896, 2.425, 2.6); cx(60, 1498, 78.5, 896, -.3, -.02); cx(60, 90, 80, 896, -.3, 2.6); cx(1470, 1498, 80, 896, -.3, 2.6); cx(60, 1498, 892, 899, -.3, 2.6); p = 60
    for a, l, z in ((VC[0] + 5, VC[1] - 10, VC[2]), *((a + 5, l - 10, 0) for _, a, l, *_ in VAOS), (1498, 0, 0)):
        cx(p, a, 78.8, 89.2, -.3, 2.6)
        if l: cx(a, a + l, 78.8, 89.2, 2.14, 2.6); cx(a, a + l, 78.8, 89.2, -.3, z - .03)
        p = a + l
    for f, a, l, k, xm in VAOS:
        M = eixo_vao(f, a, l); X = (lambda p, q: (p, q)) if k <= 0 else (lambda p, q: (l - q, l - p)); y = (-7.5, -5.5); F = xm - 1.5
        for p, q, z0, z1 in ((0, 5.2, -.02, 2.19), (l - 5.2, l, -.02, 2.19), (0, l, 2.148, 2.19), (0, l, -.02, .052), (0, 10.7, -.02, 2.19), (F - 7.2, F + 4.2, -.02, 2.19), (0, F, 2.093, 2.19), (0, F, -.02, .107)): cx(*X(p, q), *y, z0, z1, M)
    M = eixo_vao('n', *VC[:2]); l, z = VC[1:]
    for p, q, z0, z1 in ((0, 5.2, z, 2.19), (l - 5.2, l, z, 2.19), (0, l, 2.148, 2.19), (0, l, z - .015, z + .052)): cx(p, q, -7.5, -5.5, z0, z1, M)
    me = bpy.data.meshes.new('tapa'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('tapa', me); bpy.context.scene.collection.objects.link(o)
def amanhecer(sc, fora=False):
    """dia só com luz natural; as instalações sanitárias, sem janela, ficam com a luz acesa"""
    if fora: return
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy *= DIA['sol']
    for M, l, e in reforcos(): o = area(sc, 'reforco', 'AREA', e, (1, .95, .87), shape='RECTANGLE', size=l, size_y=1.9 if e != 18 else 1.1); o.matrix_world = M; o.visible_camera = o.visible_glossy = False
    for x, y in IS_LUZ: o = area(sc, 'is', 'AREA', 13, (1, .92, .83), size=.9); o.location = (x / 100, -y / 100, 2.37); o.visible_camera = o.visible_glossy = False
    nt = sc.world.node_tree; n = nt.nodes['Background']; n.inputs[1].default_value *= DIA['ceu']; de = n.inputs[0].links[0].from_socket; mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = DIA['tom']; nt.links.new(de, mx.inputs[0]); nt.links.new(mx.outputs[0], n.inputs[0])
    for m in bpy.data.materials:
        if m.name.split('@')[0] == 'luz' and m.name not in ('luz@is1', 'luz@is2') and m.use_nodes:
            for b in m.node_tree.nodes:
                if b.type == 'BSDF_PRINCIPLED': b.inputs['Emission Strength'].default_value = 0
def noturno(nova):
    """focos, apliques, candeeiros e fita da bancada, com as intensidades da J, da Y e da A"""
    R = lambda v, x, y, d, z, u=0: tuple(_vira(v, x, y, z) @ Vector((u / 100, -d / 100, 0)))
    for x, y, e, z in FOCOS: nova('SPOT', e, (x / 100, -y / 100, z - .03), spot_size=math.radians(105), spot_blend=.75, shadow_soft_size=.035)
    nova('AREA', 10, R('e', 100, 337.8, 28.2, 1.592, 119), shape='RECTANGLE', size=.02, size_y=2.30)
    for x, y, v, z in DISCOS:
        nova('POINT', .28, R(v, x, y, 5, z), (1, .80, .58), shadow_soft_size=.012); q = nova('AREA', 6, R(v, x, y, 5.6, z), shape='DISK', size=.33); q.matrix_world = _vira(v, x, y, z) @ T(0, 5.6) @ Matrix.Rotation(math.radians(-90), 4, 'X'); q.visible_camera = False
    for x, y, v in PLP_EXT:
        for s, e in ((1, 8), (-1, 22)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    nova('POINT', 62, (MESA[0] / 100, -MESA[1] / 100, 1.72), (1, .85, .68), shadow_soft_size=.15)
    nova('POINT', 30, (PAPEL[0] / 100, -PAPEL[1] / 100, .50), (1, .80, .60), shadow_soft_size=.06)
    for v, x, y in CAMAS:
        for u in (-93, 93): nova('SPOT', 15, R(v, x, y, 23.5, 1.33, u), (1, .85, .68), spot_size=math.radians(150), spot_blend=.35, shadow_soft_size=.03)
    for x, y, v in ESPELHOS: nova('POINT', 7, R(v, x, y, 9, 2.06), (1, .85, .68), shadow_soft_size=.05)
def interior(x, y):                                                   # divisão de um ponto (cm), para sondas e luz de dia
    if x < 880: return 'cozinha' if x < 370 and y < 402 else 'sala'
    if x < 1172: return 'quarto' if y < 492 else 'corredor' if y < 636 else 'is1'
    return 'suite' if y < 614 else 'is2' if x > 1178 else 'is1'
