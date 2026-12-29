#!/usr/bin/env python3
"""Fração V (T2 a sul, piso 3; igual à P e à AB nos pisos 2 e 4), a partir da planta 1:100 (paredes lidas dos vetores do PDF, em cm).
Usa os materiais, peças e regras da J, Y, A e U. x para nascente, y para sul; mesmo eixo x da U, que lhe fica nas costas; canto noroeste da cozinha em (295,2; 360,6)."""
import bpy, bmesh, math
import cena as J, cena_y as Y, cena_a as A, cena_u as U, pecas_y as P
from cena import caixa, cil, torno, tubo, novo, ramos, folhas, perna, puxador, frentes, uv_metros, _vira, GRUPOS, G, MATS, DEF, H
from cena_y import com, poe, T, base, meio, pecas, copia, tira, porta, area, I4, par, _c, _I, _E, _T, _t as _tom, PADV
from cena_d import janela, roupeiro
from cena_a import loc, pousado
from cena_u import forno
from mathutils import Vector, Matrix
# paleta própria desta fração: bouclé cru, verde-sálvia e ocre
DEF['ocre'] = ((.60, .40, .19), *DEF['manta'][1:]); DEF['salva'] = ((.40, .43, .34), *DEF['manta'][1:]); DEF['pele_ch'] = ((.020, .019, .018), None, 1, .42, 0, None); DEF['tapete_v'] = ((.93, .855, .74), 'boucle', (.42, .42), 1, 0, 'boucle_n'); DEF['quadro_v1'] = (None, 'quadro_v1', 'uv', .85, 0, None); DEF['quadro_v2'] = (None, 'quadro_v2', 'uv', .85, 0, None)

# ---------------------------------------------------------------- paredes
YP, YN, YI = 806.4, 818.7, 797.1                                       # painel de betão da fachada sul (faces interior e exterior) e forra
PAR = ((256, 295.2, 336, YP), (295.2, 499.6, 336, 360.6), (499.6, 519.5, 125, 178.2), (499.6, 519.5, 268.3, 360.6), (519.5, 530.5, 149.4, 170.1), (519.5, 530.5, 276.4, 360.6), (519.5, 722.7, 125, 149.4), (698, 722.7, 78, 125), (722.7, 886.1, 78, 89.7),
 (873.9, 886.1, 89.7, 264.1), (873.9, 886.1, 352.1, YP), (886.1, 1458.1, 78, 91.2), (886.1, 1017.6, 252.1, 265.4), (1105.6, 1166, 252.1, 265.4), (1166, 1191.4, 91.2, 274.9), (1166, 1177.8, 274.9, 287), (1166, 1177.8, 375, YP),
 (1177.8, 1258.2, 274.9, 288), (1346.2, 1458.1, 274.9, 288), (886.1, 1073.6, 384.8, 396.6), (1161.6, 1166, 384.8, 396.6), (1458.1, 1497, 78, YP),
 (295.2, 354.8, 772.1, YP), (553.8, 675.3, 781, YP), (886.1, 987.3, 770.8, YP), (1177.8, 1279, 781, YP))
LIO = ((886.1, 887.6, 91.2, 252.1), (1164.5, 1166, 91.2, 252.1), (887.6, 1164.5, 91.2, 92.7), (887.6, 1017.6, 250.6, 252.1), (1105.6, 1164.5, 250.6, 252.1),
 (1191.4, 1192.9, 91.2, 274.9), (1456.6, 1458.1, 91.2, 274.9), (1192.9, 1456.6, 91.2, 92.7), (1192.9, 1258.2, 273.4, 274.9), (1346.2, 1456.6, 273.4, 274.9))      # cerâmico Specks
# eixo, origem, vão, espessura, dobradiça, lado (ver cena_y): corredor, quarto, suite (para dentro), SAN 11 e SAN 12
PORTAS = (('y', 873.9, 264.1, 88, 12.2, 'a', -1), ('x', 1073.6, 384.8, 88, 11.8, 'b', 1), ('y', 1166, 287, 88, 11.8, 'a', -1), ('x', 1017.6, 250.6, 88, 14.8, 'b', -1), ('x', 1258.2, 273.4, 88, 14.6, 'a', -1))
# fachada, início, largura, folha de abrir (lado nos eixos locais), largura da folha: VE 04 na sala, VE 03 no quarto e na suite; lados da planta de AVAC
VAOS = (('s', 354.8, 199, -1, 100), ('s', 675.3, 198.6, 1, 100), ('s', 987.3, 178.7, 1, 78), ('s', 1279, 179.1, 1, 78))
def eixo_vao(f, a, l): return _vira('s', a, YP, 0)
def arquitetura():
    G[0] = 'casca'; p = lambda *a, z0=-.01, z1=H + .01, m='parede': caixa('parede', *a, z0, z1, m)
    for r in PAR: p(*r)
    for r in LIO: p(*r, m='specks')
    for r in ((873.9, 886.1, 264.1, 352.1), (1073.6, 1161.6, 384.8, 396.6), (1166, 1177.8, 287, 375), (1017.6, 1105.6, 252.1, 265.4), (1258.2, 1346.2, 274.9, 288), (499.6, 519.5, 178.2, 268.3)): p(*r, z0=2.12)
    p(1017.6, 1105.6, 250.6, 252.1, z0=2.12, m='specks'); p(1258.2, 1346.2, 273.4, 274.9, z0=2.12, m='specks')
    for _, a, l, *_ in VAOS: p(a, a + l, YI, YP, z0=PADV)
    caixa('teto', 256, 1497, 78, 817, H, H + .12, 'teto')
    for r in ((499.6, 530.5, 78, 340), (530.5, 880, 78, 340), (415, 880, 340, 817), (880, 1172, 259, 817), (1172, 1497, 281, 817)): caixa('soalho', *r, -.1, 0, 'soalho')
    for r in ((880, 1178.7, 78, 259), (1178.7, 1497, 78, 281)): caixa('flow', *r, -.1, 0, 'specks')
    caixa('grescoz', 256, 415, 340, 817, -.1, 0, 'flowstone')      # faixa direita ao longo da bancada, até 60 cm à frente dos armários (estereotomia da planta do piso 3)
    G[0] = 'fixo'
    # rodapés 70 x 12 mm: (vira a, coordenada da face, início, fim)
    for v, c, a, b in (('e',530.5,149.4,170.1),('e',530.5,276.4,360.6),('s',149.4,530.5,721),('w',873.9,149.4,258.1),('w',873.9,358.1,799),('n',781,553.8,675.3),('w',553.8,781,799),('e',675.3,781,799),('e',354.8,772.1,799),
                       ('s',265.4,886.1,1011.6),('s',265.4,1111.6,1166),('n',384.8,886.1,1067.6),('e',886.1,358.1,384.8),
                       ('e',886.1,456.7,770.8),('n',770.8,886.1,987.3),('e',987.3,770.8,799),('w',1166,396.6,799),
                       ('e',1177.8,381,781),('n',781,1177.8,1279),('e',1279,781,799),('s',288,1177.8,1252.2),('s',288,1352.2,1398),('w',1458.1,467,799)):
        t = 1.2; caixa('rodape', *{'e': (c, c + t, a, b), 'w': (c - t, c, a, b), 's': (a, b, c, c + t), 'n': (a, b, c - t, c)}[v], 0, .07, 'lacado', .002, 1)
    for e, x, y, l, es, d, s in PORTAS: com(T(x, y) if e == 'x' else Matrix.Translation(((x + es) / 100, -y / 100, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), porta, l, es, d, s)
    for f, a, l, k, xm in VAOS: com(eixo_vao(f, a, l), janela, l, k, xm)
    com(_vira('e', 519.5, 268.3, 0), Y.entrada)

# ---------------------------------------------------------------- cozinha em L e roupeiros
TT = 2.392; XC = (60.1, 120.2, 179.9, 232, 292.1, 351.3)
def coz_poente():
    """parede poente; local: x de sul (y = 772,1) para norte: coluna do micro-ondas, gavetas, forno com placa, máquina de loiça, lava-loiça, armário e canto"""
    G[0] = 'fixo'; g = 'greige'; L = 59; W = 411.5; m, ga, fo, ml, ll, cc = XC; a, b, c, d = 238, 286, 9, 49
    caixa('corpo', .05, m - .1, 0, 56.5, .1, TT, g); caixa('rodacoz', 0, W, 0, 51, 0, .1, g)
    frentes(0, m, L, .1, .88, [], g); frentes(0, m, L, 1.36, TT, [], g); forno(0, m, .885, 1.355, L); puxador(6, L, .80, 0, 1); puxador(6, L, 1.44, 0, 1)
    for r in ((m, a - 1, 0, 55.5, .1, .868), (b + 1, W, 0, 55.5, .1, .868), (a - 1, b + 1, 0, 55.5, .1, .66), (a - 1, b + 1, 0, c - 1, .66, .868), (a - 1, b + 1, d + 1, 55.5, .66, .868)): caixa('fundo', *r, 'junta')
    for z0, z1 in ((.1, .36), (.36, .62), (.62, .868)): frentes(m, ga, L, z0, z1, [], 'carvalho'); puxador((m + ga) / 2, L, (z0 + z1) / 2, 0, 1)
    frentes(ga, fo, L, .1, .27, [], 'carvalho'); forno(ga, fo, .275, .86, L)
    for p, q, x in ((fo, ml, (fo + ml) / 2), (ml, ll, ml + 6), (ll, cc, ll + 6)): frentes(p, q, L, .1, .868, [], 'carvalho'); puxador(x, L, .80, 0, 1)
    caixa('fecho', cc + .05, cc + 3.5, 56.2, 59.5, .1, .868, 'carvalho')['veio'] = 1      # remate do canto, sem junta escura
    for r in ((m, a, 0, 60.5), (b, cc, 0, 60.5), (cc, W, 0, 59.6), (a, b, 0, c), (a, b, d, 60.5)): caixa('tampo', *r, .868, .888, 'pedra')
    caixa('backsplash', m, W, 0, 1.2, .888, 1.60, 'pedra'); caixa('backsplash', W - 1.2, W, 1.2, 59.6, .888, 1.60, 'pedra'); caixa('placa', ga + .8, fo - .8, 5, 55.5, .888, .8925, 'preto', .002, 2)
    for r in ((a, b, c, c + .4), (a, b, d - .4, d), (a, a + .4, c, d), (b - .4, b, c, d)): caixa('cuba', *r, .70, .886, 'inox')
    e = (a + b) / 2; caixa('cuba', a, b, c, d, .696, .702, 'inox'); torno('ralo', e, 29, [(.001, .7035), (.035, .7035), (.042, .7025)], 'cromado', 32)
    x, y = e / 100, -.05; cil('tor', e, 5, .888, .90, .026, 'cromado', bisel=.003); tubo('tor', [(x, y, .89), (x, y, 1.12), (x, y, 1.27), (x, y - .05, 1.315), (x, y - .13, 1.315), (x, y - .185, 1.27), (x, y - .19, 1.17)], .0115, 'cromado', res=16); tubo('tor', [(x + .02, y, .955), (x + .075, y, .985)], .007, 'cromado', suave=False)
    caixa('corpos', m, W, 0, 32.8, 1.60, TT, g); frentes(m, W, 34.8, 1.60, TT, [ga, fo, ml, ll, cc], g)
    for x in (ga - 6, ga + 6, fo + 6, ml + 6, ll + 6, cc + 6): puxador(x, 34.8, 1.665, 0, 1)
    caixa('exaustor', ga + .4, fo - .4, 2.5, 37.3, 1.572, 1.60, 'inox', .002, 1); caixa('led', m + 2, W - 2, 27.5, 29, 1.594, 1.5995, 'luz')
def coz_norte():
    """três colunas altas à face da parede da entrada; local: x de poente para nascente: bomba de calor, frigorífico encastrado e despenseiro"""
    G[0] = 'fixo'; g = 'greige'; L = 59.5; W = 175.6; caixa('rodacoz', .1, W, 0, 50, 0, .1, g); caixa('corpo', .1, W, 0, 57, .1, TT, g)
    for a, b, x in ((0, 60.1, 54), (60.1, 121, 115), (121, W, 127)):
        frentes(a, b, L, .1, .88, [], g); frentes(a, b, L, .88, 2.02, [], g); frentes(a, b, L, 2.02, TT, [], g)
        for z in (.80, .97): puxador(x, L, z, 0, 1)
def cozinha(): com(_vira('e', 295.2, 772.1, 0), coz_poente); com(_vira('s', 354.8, 360.6, 0), coz_norte)
def roupeiros():
    com(_vira('s', 721.2, 89.7, 0), roupeiro, 152.7, 59.3, [50.9, 101.8], (45.9, 55.9, 106.8), 2.392)                  # entrada: quadro elétrico e máquina de lavar roupa
    for r in ((719.6, 721.4, 146.6, 150.4, 0, 2.398), (872.1, 873.9, 146.6, 150.4, 0, 2.398), (721.4, 872.1, 146.6, 150.4, 2.392, 2.3985)): caixa('aroroup', *r, 'carvalho')
    com(_vira('s', 886.2, 396.6, 0), roupeiro, 178.2, 60, [59.4, 118.8], (54.4, 64.4, 123.8), 2.392)                  # quarto
    com(_vira('n', 1397.9, 467, 0), roupeiro, 119.8, 60.2, [59.9], (54.9, 64.9), 2.392)                              # suite: closet em L, costas para a cama
    com(_vira('w', 1458, 288, 0), roupeiro, 118.8, 60, [59.4], (54.4, 64.4), 2.392); caixa('roup', 1398, 1458, 406.8, 467, 0, 2.392, 'greige')

# ---------------------------------------------------------------- instalações sanitárias (peças da J)
LAVS = (('s', 1053, 92.7, -53.4, 111.4), ('s', 1302, 92.7, -109, 55.8)); ESPELHOS = [(x, y, v) for v, x, y, *_ in LAVS]
WCS = (('w', 1164.5, 211.8, 70), ('e', 1192.9, 234, 14)); DUCHES = (('s', 932.8, 92.7), ('s', 1411.5, 92.7))
TOALHEIROS = (('w', 1164.5, 166), ('e', 1192.9, 182))
def sanitarias():
    L = pecas(J.sanitaria); N = lambda *n: [o for o in L if base(o) in n]; s = .776
    lav = N('lav', 'valv', 'torlav', 'espelho', 'esparo', 'aplq', 'aplql', 'frasco', 'frascot', 'copo'); wc = N('sanita', 'tampo_s', 'placac', 'placab'); rolo = N('rolo', 'rolop'); du = N('ralol', 'braco', 'chuv', 'term', 'mang', 'mchuv'); toa = N('toalha')
    Ml = Matrix.Translation((-5.75, s, 0)); Mw = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-6.365, 2.424, 0)); Md = Matrix.Translation((-7.30, s, 0))
    for (v, x, y, x0, x1), t in zip(LAVS, (0, -52)): M = _vira(v, x, y, 0); poe(M @ Ml, copia(lav)); com(M, Y.movel_is, x0, x1, (x0 + x1) / 2); poe(M @ T(t, 0) @ Ml, copia(toa))
    for v, x, y, dr in WCS: M = _vira(v, x, y, 0); poe(M @ Mw, copia(wc)); poe(M @ T(dr, 0) @ Mw, copia(rolo))
    for v, x, y in DUCHES: poe(_vira(v, x, y, 0) @ Md, copia(du))
    tira(L); com(_vira('w', 978.2, 92.7, 0), Y.resguardo, 157.9); com(_vira('w', 1366, 92.7, 0), Y.resguardo, 180.7)
    for v, x, y in TOALHEIROS: com(_vira(v, x, y, 0), P.toalheiro, 1)

# ---------------------------------------------------------------- eletricidade e AVAC (projeto 1697, fração 2.7 do piso 2 (tipo): ELE-401, 441, 501 e 601; UI: MCL-161 do piso 3, fração 2.10)
# pontos centrados com os objetos, a pedido do cliente
FOCOS = ((917, 502, 20, H), (1018, 502, 20, H), (1118, 502, 20, H), (1234, 347, 20, H), (1338, 347, 20, H),
         (408, 500, 18, H), (408, 600, 18, H), (408, 700, 18, H), (1053, 171, 18, H), (1130, 171, 18, H), (1218, 182, 18, H), (1302, 182, 18, H))
MESA = (674, 322); SOFA = (538, 652); MC = (706, 652); POLTRONA = (806, 496, 147); MOVEL = 625; QUADRO = 627
DISCOS = [(530.5, 318, 'e', 1.75), (873.9, 410, 'w', 1.75), (614.5, 781, 'n', 1.62), (977, 384.8, 'n', 1.75)]
CAMAS = (('w', 1458.1, 600.6), ('e', 886.1, 647)); ESPELHO = 496
PLP_EXT = ((614.5, YN, 's'), (936.7, YN, 's'), (1228, YN, 's')); PAVIM = None
UIS = (('n', 1228, 781, 'UI 2.10.1'), ('n', 936.7, 770.8, 'UI 2.10.2'), ('n', 614.5, 781, 'UI 2.10.3')); UI_Z = J.UI_Z
_V = 'Comutador: luzes da varanda.'; _A = 'Comutador duplo: apliques e candeeiro da mesa.'; _B = 'Comutador duplo: aplique e ponto de teto da zona de estar, este deixado por equipar.'
APARELHOS = [
    ('i1', 296.4, 465, 1.10, 'e', _I, 'Comutador: luz da bancada.'), *par(296.4, 682, 1.10, 'e', 2, 'Conjunto de duas tomadas Schuko na bancada, IP21, ao lado da placa: no projeto calham por cima dela.', 'y'),
    ('i2', 530.5, 286, 1.10, 'e', _I, _A), ('e', 530.5, 293.1, 1.10, 'e', _E, 'Comando local de estore da sala.'), ('e', 530.5, 300.2, 1.10, 'e', _E, 'Comando local de estore da sala.'), *par(530.5, 293, .30, 'e', 1, _tom, 'y'),
    ('i2', 873.9, 470, 1.10, 'w', _I, _A), ('i2', 873.9, 477.1, 1.10, 'w', _I, _B), *par(873.9, 404, .30, 'w', 2, 'Conjunto de duas tomadas Schuko.', 'y'), *par(873.9, MOVEL, .62, 'w', 3, 'Conjunto de três tomadas Schuko, para a televisão.', 'y'),
    ('i1', 564, 781, 1.10, 'n', _I, _V), ('i2', 571.1, 781, 1.10, 'n', _I, _B), *par(614.5, 781, .30, 'n', 1, _tom, 'x'),
    ('i1', 886.1, 371, 1.10, 'e', _I, 'Comutador: aplique do corredor.'), ('i1', 1136, 265.4, 1.10, 's', _I, 'Comutador: aplique do corredor.'), ('i2', 1002, 265.4, 1.10, 's', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), *par(977, 384.8, .30, 'n', 1, _tom, 'x'),
    ('i1', 1064.5, 430, 1.10, 'e', _I, 'Comutador: apliques de cabeceira do quarto.'), ('i1', 1064.5, 437.1, 1.10, 'e', _I, 'Interruptor: focos do quarto.'), ('e', 1064.5, 430, 1.171, 'e', _E, 'Comando local do estore do quarto.'), *par(1064.5, 433.5, .30, 'e', 1, _tom, 'y'), ('i1', 976, 770.8, 1.10, 'n', _I, _V),
    *par(1166, 647, .30, 'w', 2, 'Conjunto de duas tomadas Schuko, para a televisão.', 'y'),
    ('i2', 1177.8, 394, 1.10, 'e', _I, 'Comutador duplo: focos e apliques da suite.'), ('e', 1177.8, 401.1, 1.10, 'e', _E, 'Comando local do estore da suite.'), *par(1177.8, 397.5, .30, 'e', 1, _tom, 'y'), ('i2', 1243, 288, 1.10, 's', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'),
    *par(1177.8, 597, .30, 'e', 2, 'Conjunto de duas tomadas Schuko, para a televisão.', 'y'), *par(1177.8, 757, .90, 'e', 2, 'Conjunto de duas tomadas Schuko à secretária.', 'y'), ('i1', 1458.1, 778, 1.10, 'w', _I, _V),
    *par(1164.5, 116, 1.10, 'w', 1, 'Tomada Schuko junto ao lavatório.', 'y'), *par(1164.5, 166, .30, 'w', 1, 'Alimentação do toalheiro elétrico.', 'y'), *par(1192.9, 116, 1.10, 'e', 1, 'Tomada Schuko junto ao lavatório.', 'y'), *par(1192.9, 182, .30, 'e', 1, 'Alimentação do toalheiro elétrico.', 'y')]
CAB = [(tp, *loc(*c, u + (k - .5) * 7.1, 3.6), .78, c[0], tt, tx) for c in CAMAS for u in (-93, 95) for k, tp, tt, tx in ((0, 'i2', _I, 'Comutador duplo: focos e aplique de cabeceira.'), (1, 't', _T, 'Tomada Schuko à cabeceira.'))]
def _u(): U.__dict__.update({k: globals()[k] for k in 'FOCOS DISCOS MESA CAMAS ESPELHOS TOALHEIROS PLP_EXT UIS UI_Z APARELHOS CAB'.split()})      # as funções da U passam a ler os pontos desta fração
def eletrico():
    _u(); L = [q for q in U.eletrico() if q[4] != 'Candeeiro de chão']
    for q in L:
        if q[4] == 'Foco de teto' and q[0] < 5: q[5] = 'Foco encastrado no teto falso. Proposta: ponto de luz a acrescentar ao projeto de eletricidade.'
    return L
def eletricidade(): _u(); U.eletricidade()

# ---------------------------------------------------------------- mobiliário
def sofa(x, y):
    """sofá direito de três lugares em bouclé cru, 215 x 98 cm, encosto a poente em x; y: eixo"""
    b = Y.bloco; b('sofab', x + 6, x + 92, y - 104, y + 104, .035, .25, raio=.05, barriga=.006)
    for s in (-1, 1): b('sofabr', x + 2, x + 96, *sorted((y + s * 107.5, y + s * 85.5)), .04, .60, raio=.10, barriga=.02)
    for i in range(3): p = y - 85.2 + 56.8 * i; b('sofae', x, x + 30, p + .3, p + 56.5, .20, .76, raio=.10, barriga=.022); b('sofaas', x + 26, x + 98, p + .3, p + 56.5, .22, .45, raio=.085, barriga=.028)
    for yy, xx, d, m, rz, inc in ((-62, 47, .50, 'salva', 10, 68), (-40, 60, .42, 'papel', -9, 62), (60, 47, .50, 'areia', -12, 68), (35, 58, .46, 'salva', 8, 64)): J.almofada('alm', Vector(((x + xx) / 100, -(y + yy) / 100, .44 + d * .44)), (d, d, .17), m, (0, math.radians(inc), math.radians(rz)), 2.5)
def concha_ch(x, y, ang):
    """poltrona tipo CH07 / Shell Chair (92 x 83, altura 74, assento a 35 cm), imagem do cliente: conchas em nogueira com aresta clara, almofadas em pele preta, três pés laminados. local: y para a frente"""
    n0 = len(GRUPOS['movel']); X = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); V = Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Scale(-1, 4, (1, 0, 0)); sm = lambda t: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, t)))
    def fecha(nome, bm, M, m):
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); uv = bm.loops.layers.uv.new('UVMap'); e = DEF[m][2]; ex, ey = e if isinstance(e, tuple) else (e, e)
        for f in bm.faces:
            for l in f.loops: l[uv].uv = (l.vert.co.x / ex + .3, l.vert.co.y / ey + .2)
        bm.transform(M); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = novo(nome, bm, m, True); o['uvp'] = 1; o.data.set_sharp_from_angle(angle=math.radians(50)); return o
    def concha(M, w, h, larg, z, exp, e, m, alm=0, n=44, nh=36):
        """placa curva; alm > 0: almofada abaulada assente a 'e' da placa"""
        F = []
        for lado in (0, 1):
            L = []
            for i in range(n + 1):
                for j in range(nh + 1):
                    u, v = (math.sin((2 * k / q - 1) * math.pi / 2) for k, q in ((i, n), (j, nh))); k = max(abs(u), abs(v)); q = k / ((abs(u)**exp + abs(v)**exp)**(1 / exp)) if k > 1e-6 else 1
                    a, b = u * q, v * q; px, py = a * w / 2 * larg(b), b * h / 2; L.append((px, py, z(px, py) + (e + lado * alm * (.80 + .20 * (1 - k * k)) * max(0, 1 - k**10)**.45 if alm else lado * e)))
            F.append(L)
        q = nh + 1; B = [i * q for i in range(n + 1)] + [n * q + j for j in range(1, q)] + [i * q + nh for i in range(n - 1, -1, -1)] + [j for j in range(nh - 1, 0, -1)]
        bm = bmesh.new()
        for l, L in enumerate(F):
            W = [bm.verts.new(c) for c in L]
            for i in range(n):
                for j in range(nh): c = (W[i * q + j], W[(i + 1) * q + j], W[(i + 1) * q + j + 1], W[i * q + j + 1]); bm.faces.new(c if l else c[::-1])
        if alm: fecha('chalm', bm, M, m); return
        bb = bmesh.new(); P, Q = ([bb.verts.new(F[l][k]) for k in B] for l in (0, 1))                       # aresta do contraplacado, mais clara
        for k in range(len(B)): t = (k + 1) % len(B); bb.faces.new((P[k], P[t], Q[t], Q[k]))
        # duas faces num só objeto: as normais ficam para fora porque a aresta fecha a peça
        for k in range(len(B)): t = (k + 1) % len(B); bm.verts.ensure_lookup_table(); bm.faces.new((bm.verts[B[k]], bm.verts[B[t]], bm.verts[len(F[0]) + B[t]], bm.verts[len(F[0]) + B[k]]))
        fecha('chconcha', bm, M, m); c = [sum(v.co[i] for v in bb.verts) / len(bb.verts) for i in range(2)]
        for v in bb.verts: d = Vector((v.co.x - c[0], v.co.y - c[1], 0)); v.co += d.normalized() * .0012
        fecha('charesta', bb, M, 'madeira')
    A = Matrix.Translation((0, .070, .350)) @ X(9); C = Matrix.Translation((0, -.345, .522)) @ X(90 + 32) @ V
    za = lambda x, y: .92 * abs(x)**2.05 - .25 * max(0, y - .10)**2 * 4; la = lambda b: 1 - .05 * b
    concha(A, .92, .50, la, za, 2.25, .012, 'nogueira2'); concha(A, .50, .42, lambda b: .90 + .10 * b, za, 2.6, .0125, 'pele_ch', .030)
    zc = lambda x, y: .75 * x * x + .22 * y * y; lc = lambda b: .90 + .10 * sm((b + 1) / .55) - .24 * sm((b + .45) / 1.45)
    concha(C, .52, .53, lc, zc, 3.3, .012, 'nogueira2'); concha(C, .475, .475, lc, zc, 3.3, .0125, 'pele_ch', .028)
    def pe(pts, larg, esp, eixo):
        """fita laminada curva, larga em cima e estreita no chão; 'eixo' é a direção da largura"""
        E = Vector(eixo); P = [Vector(q) for q in pts]; R = []
        for k in range(len(P) - 1):
            a, b, c, d = P[max(0, k - 1)], P[k], P[k + 1], P[min(len(P) - 1, k + 2)]
            for t in (i / 8 for i in range(8)): R.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
        R.append(P[-1]); bm = bmesh.new(); an = []; n = len(R) - 1; r = .0045
        for k, q in enumerate(R):
            t = (R[min(n, k + 1)] - R[max(0, k - 1)]).normalized(); e = (E - t * E.dot(t)).normalized(); f = t.cross(e); w = (larg[0] + (larg[1] - larg[0]) * sm(k / n * 1.7)) / 2; h = (esp[0] + (esp[1] - esp[0]) * sm(k / n * 1.5)) / 2
            an.append([bm.verts.new(q + e * a + f * b) for a, b in ((-w + r, -h), (w - r, -h), (w, -h + r), (w, h - r), (w - r, h), (-w + r, h), (-w, h - r), (-w, -h + r))])
        for a, b in zip(an, an[1:]):
            for i in range(8): bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
        bm.faces.new(an[0]); bm.faces.new(an[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = novo('chpe', bm, 'nogueira2', True); o.data.set_sharp_from_angle(angle=math.radians(35))
    for s in (-1, 1): pe([(s * .355, .285, .001), (s * .318, .235, .15), (s * .283, .188, .285), (s * .235, .160, .338), (s * .150, .135, .334), (0, .11, .327)], (.030, .085), (.026, .022), (0, 1, 0))
    pe([(0, -.455, .001), (0, -.385, .13), (0, -.315, .245), (0, -.245, .285), (0, -.12, .300), (0, .06, .322)], (.032, .095), (.026, .022), (1, 0, 0))
    for o in GRUPOS['movel'][n0:]: o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4); o.data.transform(Matrix.Translation((x / 100, -y / 100, 0)) @ Matrix.Rotation(math.radians(ang), 4, 'Z'))
def mesa_japandi(x, y, a=30, b=58):
    """mesa de centro japandi em carvalho, 60 x 116 x 34 cm: tampo de cantos muito redondos, aresta em quilha, pés torneados e prateleira de ripas"""
    def ov(d, n=112):
        P = []
        for i in range(n): t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); P.append((x + (a - d) * math.copysign(abs(c) ** (2 / 3.2), c), y + (b - d) * math.copysign(abs(s) ** (2 / 3.2), s)))
        return P
    bm = bmesh.new(); an = [[bm.verts.new((u / 100, -v / 100, z)) for u, v in ov(d)] for d, z in ((3.2, .306), (1.2, .320), (.25, .331), (0, .336), (.25, .341), (.8, .344))]; n = len(an[0])
    for p, q in zip(an, an[1:]):
        for i in range(n): bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
    t = [bm.faces.new(an[0]), bm.faces.new(an[-1])]; bmesh.ops.triangulate(bm, faces=t); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); o = novo('mc', bm, 'madeira', True); o.data.set_sharp_from_angle(angle=math.radians(35))
    for s in (-1, 1):
        for q in (-1, 1): torno('mcp', x + s * 19, y + q * 42, [(.001, .024), (.013, .024), (.015, .028), (.021, .30), (.021, .310), (.001, .310)], 'madeira', 32)
        caixa('mct', x + s * 19 - 1.3, x + s * 19 + 1.3, y - 41, y + 41, .118, .142, 'madeira', .004, 2)
    for i in range(9): v = y - 34 + i * 8.5; caixa('mcr', x - 21, x + 21, v - 1.6, v + 1.6, .142, .154, 'madeira', .003, 2)
    torno('tabuleiro', x, y - 24, [(.001, .3445), (.150, .3445), (.158, .350), (.163, .372), (.157, .372), (.150, .354), (.001, .354)], 'nogueira', 72)
    torno('jarro', x - 4, y - 27, [(.001, .355), (.036, .355), (.056, .385), (.058, .42), (.040, .462), (.022, .478), (.024, .500), (.019, .500), (.001, .47)], 'salva', 48); ramos((x - 4) / 100, -(y - 27) / 100, .485, 6, .26, .10, 'areia', .006)
    torno('copo', x + 6, y - 18, [(.001, .355), (.028, .355), (.034, .366), (.035, .415), (.031, .415), (.029, .370), (.001, .366)], 'papel', 36)
    caixa('liv', x - 12, x + 10, y + 12, y + 41, .3445, .366, 'livro2', .002, 1); caixa('liv', x - 10, x + 8, y + 14, y + 39, .366, .383, 'papel', .002, 1)
def mobiliario():
    L = pecas(J.mobiliario); N = lambda *n: [o for o in L if base(o) in n]; G[0] = 'movel'
    cl = [o for o in L if meio(o)[0] > 500 and meio(o)[1] > 490 and base(o) not in ('cortina', 'calha', 'painel', 'painelt', 'ap', 'apa', 'apf', 'apt', 'apo')]
    for (v, x, y), t, m in zip(CAMAS, ({'terracota': 'salva', 'manta': 'areia'}, {'terracota': 'ocre', 'manta': 'salva'}), ((P.mesa_pedra, P.mesa_pedra), (P.mesa_latao, P.mesa_toro))): Y.cama(cl, v, x, y, t, m)
    # zona de estar: sofá no alinhamento do troço opaco da fachada, de frente para a televisão, com mesa de centro japandi
    sofa(*SOFA); caixa('tapete', 548, 814, 526, 770, 0, .024, 'tapete_v', .011, 4); mesa_japandi(*MC); concha_ch(*POLTRONA)
    # móvel suspenso e televisão, na parede das três tomadas
    a0 = MOVEL - 82.5; o = caixa('mbaixo', 836, 873.7, a0, a0 + 165, .20, .50, 'madeira', .002, 1); o['veio'] = 1
    for i in range(3): o = caixa('mbaixof', 834, 836, a0 + 55 * i + .15, a0 + 55 * i + 54.85, .202, .498, 'madeira', .0015, 1); o['veio'] = 1; o['desl'] = i * .8
    caixa('tv', 869.6, 873.6, MOVEL - 40, MOVEL + 40, .85, 1.35, 'preto'); caixa('tv', 867.4, 869.8, MOVEL - 72.5, MOVEL + 72.5, .72, 1.535, 'preto', .002, 1); caixa('tve', 867.2, 867.5, MOVEL - 71.8, MOVEL + 71.8, .73, 1.528, 'ecra')
    caixa('liv', 844, 866, a0 + 10, a0 + 40, .501, .52, 'livro2', .002, 1); caixa('liv', 845, 864, a0 + 12, a0 + 38, .52, .536, 'papel', .002, 1); torno('taca', 855, a0 + 25, [(.001, .537), (.03, .537), (.058, .566), (.062, .588), (.058, .588), (.05, .57), (.001, .545)], 'areia', 40)
    # mesa de refeições 160 x 90 atravessada na sala, seis lugares: dois nas pontas (esquema do cliente)
    x, y = MESA; caixa('mj', x - 80, x + 80, y - 45, y + 45, .715, .75, 'madeira', .008, 3)['veio'] = 1
    for s in (-1, 1): caixa('mjp', x + s * 50 - 5, x + s * 50 + 5, y - 30, y + 30, 0, .715, 'madeira', .012, 3)
    for q in (-1, 1):
        for dx in (-33, 33): Y.cadeira_m(x + dx, y + q * 55, 0 if q > 0 else math.pi)
        Y.cadeira_m(x + q * 91, y, q * math.pi / 2)
    caixa('caminho', x - 48, x + 48, y - 17, y + 17, .7503, .7525, 'linho', .001, 1)
    torno('jarra', x - 6, y, [(.001, .753), (.06, .753), (.082, .80), (.082, .87), (.055, .935), (.036, .96), (.040, .985), (.034, .985), (.03, .96), (.001, .94)], 'papel', 56); folhas('ramagem', ((x - 6) / 100, -y / 100, 1.12), 420, .26, .36, .05)
    torno('prato', x + 28, y + 2, [(.001, .753), (.10, .753), (.14, .775), (.142, .781), (.10, .762), (.001, .76)], 'nogueira', 56)
    for a, d, h in ((.3, .042, 0), (2.4, .042, 0), (4.5, .042, 0), (1.2, .005, .055)): torno('fruta', x + 28 + 100 * d * math.cos(a), y + 2 + 100 * d * math.sin(a), [(.001, 0), (.02, .003), (.034, .018), (.038, .036), (.034, .055), (.02, .068), (.001, .071)], 'laranja', 28, .762 + h)
    p = []
    for i in range(73): t = math.pi * (i / 72 - .5) * .97; p.append((.33 * math.cos(t)**.72 + .045 - .0025 * (i % 2), 1.72 + .125 * math.sin(t)))
    torno('cand', x, y, p, 'papel', 80); tubo('cabo', [(x / 100, -y / 100, 1.53), (x / 100, -y / 100, 1.98)], .006, 'preto', suave=False); tubo('cabo', [(x / 100, -y / 100, 1.98), (x / 100, -y / 100, H)], .0028, 'preto', suave=False); cil('floreta', x, y, H - .03, H, .055, 'preto', bisel=.004); torno('lamp', x, y, [(.001, 1.67), (.03, 1.68), (.045, 1.72), (.03, 1.76), (.001, 1.77)], 'luz', 24)
    # quadro alto pousado no chão, na parede do fundo
    n0 = len(GRUPOS['movel']); pousado(_vira('s', QUADRO, 149.4, 0))
    for o in GRUPOS['movel'][n0:]:
        if o['mat'] == 'quadro2': o['mat'] = 'quadro_v1'; o.data.materials.clear(); o.data.materials.append(J.mat('quadro_v1'))
    # espelho pousado no chão, na suite, e secretária junto à janela
    pousado(_vira('e', 1179, ESPELHO, 0), True); caixa('secr', 1178.4, 1298, 730, 779.6, .715, .745, 'madeira', .004, 2)['veio'] = 1
    for sx in (1183, 1293):
        for sy in (735, 775): J.perna((sx / 100, -sy / 100, .715), (sx / 100, -sy / 100, 0), .017, .012)
    J.cadeira(1238, 710, math.pi); sec = [o for o in N('port', 'lapis') + [o for o in N('liv') if meio(o)[1] < 480 and meio(o)[0] > 590]]; poe(T(1238, 755) @ T(-656, -440), copia(sec))
    # cozinha: apontamentos da J
    K = _vira('e', 295.2, 772.1, 0); c = [o for o in L if meio(o)[1] < 110 and meio(o)[0] < 480 and meio(o)[2] > .8]
    for o in copia(c): q = meio(o)[0]; poe(K @ (T(178, -76.5) if q < 170 else T(-184, -76.5) if q > 370 else T(-4, -76.5)), [o])
    tira(L); G[0] = 'movel'
    # véus de teto a chão, a correr de nascente para poente
    for y, a, F, C in ((781, 553.8, ((22, 98), (112, 172)), ((-9, 20), (174, 196))), (781, 873.9, ((28, 40), (100, 176)), ((3, 26), (178, 206))), (770.8, 1166, ((2, 20), (82, 186)), ()), (781, 1458.1, ((2, 16), (86, 186)), ())):
        M = _vira('n', a, y, 0); n0 = len(GRUPOS['movel'])
        for p, q in C: com(M, Y.veus, p, q, 8)                         # cortinado em linho nas pontas, só na sala
        for o in GRUPOS['movel'][n0:]: o['mat'] = 'cortina'; o.data.materials.clear(); o.data.materials.append(J.mat('cortina'))
        for p, q in F: com(M, Y.veus, p, q, 8)
        com(M, lambda: caixa('calha', min(p for p, _ in (*F, *C)) - 1, max(q for _, q in (*F, *C)) + 1, 5.5, 10.5, 2.385, 2.40, 'branco'))

# ---------------------------------------------------------------- varanda e envolvente
def exterior():
    """varanda corrida a sul, com cerca de 1 m: lajetas 50 x 50, guarda de 1,10 m e pilares em aço à cor bronze, tapa-vistas nas duas pontas e máquina exterior a poente"""
    G[0] = 'fora'; X0, X1, Y1 = -700, 2300, 920
    caixa('lajes', X0, X1, 0, Y1 + 6, 2.61, 2.86, 'betao'); caixa('lajes', X0, X1, 0, Y1 + 6, -.36, -.075, 'betao')
    bm = bmesh.new(); nx, ny = 60, 2; w, h = (X1 - X0) / nx, (Y1 - YN) / ny
    for i in range(nx):
        for j in range(ny): x, y = (X0 + i * w + .25) / 100, -(YN + j * h + .25) / 100; bm.faces.new([bm.verts.new(p) for p in ((x, y, -.02), (x, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y, -.02))])
    novo('lajetas', bm, 'betao'); b = [X0]; c = (YP, YN)
    for _, a, l, *_ in VAOS: b += [a + 5, a + l - 5]; caixa('fach', a + 5, a + l - 5, *c, 2.13, 2.61, 'betao')
    for p, q in zip(b[::2], [*b[1::2], X1]): caixa('fach', p, q, *c, -.075, 2.61, 'betao')
    caixa('fach', X0, 256, 0, YP, -.075, 2.61, 'betao'); caixa('fach', 1497, X1, 0, YP, -.075, 2.61, 'betao')
    for x in (-525, -230, 66, 365, 661, 955, 1250, 1544, 1840, 2135): caixa('pilar', x - 6, x + 6, 893, 905, -.02, 2.61, 'bronze', .003, 1)
    y = 912; caixa('corrimao', X0, X1, y - 2.5, y + 2.5, 1.06, 1.08, 'bronze', .002, 1); caixa('corrimao', X0, X1, y - 1, y + 1, .06, .08, 'bronze'); k = X0 + 5
    while k < X1: caixa('balaustres', k - .75, k + .75, y - .75, y + .75, .08, 1.06, 'bronze'); k += 11
    for x in (191.5, 1478): n0 = len(GRUPOS['fora']); J.tapavista(0, 1.5, 88); poe(_vira('s', x, YN, 0), GRUPOS['fora'][n0:])
    # unidade exterior UE 2.10
    caixa('ue', 212, 308, 832, 866, .06, .78, 'branco', .012, 3); caixa('uep', 218, 224, 835, 863, -.02, .06, 'junta'); caixa('uep', 296, 302, 835, 863, -.02, .06, 'junta')
    com(_vira('s', 252, 866, 0), lambda: [tubo('ueg', [(r * math.cos(t * math.pi / 16), -.006, .42 + r * math.sin(t * math.pi / 16)) for t in range(33)], .003, 'junta', suave=False) for r in (.06, .12, .18, .24, .29)])
def envolvente():
    """a envolvente da Y centrada nesta fachada, com casas e árvores também a poente e a nascente: ilustrativo"""
    Y.envolvente(); L = GRUPOS['longe']; bpy.context.view_layer.update()
    for o in L: o.matrix_world = Matrix.Translation((3.8, 0, 0)) @ o.matrix_world
    bpy.context.view_layer.update(); N = [(o, o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)) for o in L if base(o) in ('casa', 'telhado', 'jan', 'janm') or base(o).startswith('arv')]; N = [(o, c) for o, c in N if c.y < -16 and abs(c.x - 9) < 45]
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
            if not o.get('uvp'): uv_metros(o)
    return GRUPOS

# ---------------------------------------------------------------- luz
def luz(sc, sol=(24, 212)):
    """fachada a sul: sol baixo de início de tarde a entrar pela sala e pelos quartos"""
    n = J.mat('veu').node_tree.nodes; [setattr(q.inputs[0], 'default_value', (.62, .53, .41, 1)) for q in n if q.type == 'BSDF_TRANSLUCENT']; [setattr(q.inputs[0], 'default_value', .46) for q in n if q.type == 'MIX_SHADER' and any(k.from_node.type == 'BSDF_TRANSPARENT' for i in q.inputs for k in i.links)]
    V = J.VAOS; J.VAOS = (); J.luz(sc, sol); J.VAOS = V
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type != 'SUN']: bpy.data.objects.remove(o)
    bpy.data.lights['sol'].color = (1, .78, .54)
    for f, a, l, *_ in VAOS:
        p = bpy.data.lights.new('portal', 'AREA'); p.shape = 'RECTANGLE'; p.size = l / 100 - .1; p.size_y = 2.12; p.cycles.is_portal = True; o = bpy.data.objects.new('portal', p); sc.collection.objects.link(o); o.matrix_world = eixo_vao(f, a, l) @ Matrix.Translation((l / 200, -.14, 1.07)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
DIA = dict(sol=3.2, ceu=2.8, tom=(1.18, .97, .74))
def reforcos(): return [(eixo_vao(f, a, l) @ Matrix.Translation((l / 200, .50, 1.2)) @ Matrix.Rotation(math.radians(90), 4, 'X'), l / 100, e) for (f, a, l, *_), e in zip(VAOS, (26, 26, 14, 16))]
IS_LUZ = ((1060, 171), (1290, 182))
SONDAS = {'sala': (6.6, -5.4, 1.35), 'entrada': (6.9, -2.5, 1.35), 'cozinha': (4.1, -5.6, 1.35), 'corredor': (10.3, -3.25, 1.35), 'suite': (12.4, -5.4, 1.35), 'quarto': (11.2, -5.4, 1.35), 'is1': (10.6, -1.8, 1.35), 'is2': (13.0, -1.9, 1.35)}
NAV = (2.4, -9.4, 13.0, 9.0); INI = (5.95, -1.95); FORA = (8.0, -6.0, 1.5)
CAMS_EXTRA = [(11.94, -ESPELHO / 100 + u, z) for u in (-.55, 0, .55) for z in (.12, .7, 1.3, 1.95)]      # pontos junto ao espelho da suite
CHEGADAS = {'Sala': (6.7, -4.75), 'Cozinha': (4.05, -4.8), 'Entrada': (5.95, -1.95), 'Corredor': (9.4, -3.25), 'Suite': (12.35, -3.9), 'Quarto': (11.2, -5.0), 'IS suite': (13.15, -2.1), 'IS': (10.4, -1.9)}
def tapar():
    """envolvente opaca só para o cálculo: caixa exterior menos os vãos, e o miolo dos caixilhos"""
    bm = bmesh.new()
    def cx(x0, x1, y0, y1, z0, z1, M=I4):
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = M @ Vector(((x0 + (v.co.x + .5) * (x1 - x0)) / 100, -(y0 + (v.co.y + .5) * (y1 - y0)) / 100, z0 + (v.co.z + .5) * (z1 - z0)))
    cx(255, 1498, 76, 818, 2.425, 2.6); cx(255, 1498, 76, 818, -.3, -.02); cx(256, 290, 330, 807, -.3, 2.6); cx(256, 505, 70, 345, -.3, 2.6); cx(1470, 1498, 76, 807, -.3, 2.6); cx(500, 710, 70, 135, -.3, 2.6); cx(500, 1498, 68, 80, -.3, 2.6); p = 255
    for a, l in (*((a + 5, l - 10) for _, a, l, *_ in VAOS), (1498, 0)):
        cx(p, a, 807, 818, -.3, 2.6)
        if l: cx(a, a + l, 807, 818, 2.14, 2.6); cx(a, a + l, 807, 818, -.3, -.03)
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
    nova('AREA', 14, R('e', 295.2, 772.1, 28.2, 1.592, 236), shape='RECTANGLE', size=.02, size_y=3.46)
    for x, y, v, z in DISCOS:
        nova('POINT', .28, R(v, x, y, 5, z), (1, .80, .58), shadow_soft_size=.012); q = nova('AREA', 6, R(v, x, y, 5.6, z), shape='DISK', size=.33); q.matrix_world = _vira(v, x, y, z) @ T(0, 5.6) @ Matrix.Rotation(math.radians(-90), 4, 'X'); q.visible_camera = False
    for x, y, v in PLP_EXT:
        for s, e in ((1, 8), (-1, 22)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    nova('POINT', 62, (MESA[0] / 100, -MESA[1] / 100, 1.72), (1, .85, .68), shadow_soft_size=.15)
    for v, x, y in CAMAS:
        for u in (-93, 93): nova('SPOT', 15, R(v, x, y, 23.5, 1.33, u), (1, .85, .68), spot_size=math.radians(150), spot_blend=.35, shadow_soft_size=.03)
    for x, y, v in ESPELHOS: nova('POINT', 7, R(v, x, y, 9, 2.06), (1, .85, .68), shadow_soft_size=.05)
def interior(x, y):                                                   # divisão de um ponto (cm), para sondas e luz de dia
    if x < 880: return 'cozinha' if y > 340 and x < 415 else 'entrada' if y < 345 else 'sala'
    if x < 1172: return 'quarto' if y > 391 else 'corredor' if y > 258 else 'is1'
    return 'suite' if y > 281 else 'is2' if x > 1178 else 'is1'
LUZ_IGUAL = {2: 5, 1: 4}      # repor_faces.py: paredes junto ao aro da porta de entrada
