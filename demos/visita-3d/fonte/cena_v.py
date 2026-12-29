#!/usr/bin/env python3
"""Fração V (T2 a sul, piso 3; igual à P e à AB nos pisos 2 e 4), a partir da planta 1:100 (paredes lidas dos vetores do PDF, em cm).
Usa os materiais, peças e regras da J, Y, A e U. x para nascente, y para sul; mesmo eixo x da U, que lhe fica nas costas; canto noroeste da cozinha em (295,2; 360,6)."""
import bpy, bmesh, math
import cena as J, cena_y as Y, cena_a as A, cena_u as U, pecas_y as P
from cena import caixa, cil, torno, tubo, novo, ramos, folhas, puxador, frentes, uv_metros, _vira, GRUPOS, G, MATS, DEF, H
from cena_y import com, poe, T, base, meio, pecas, copia, tira, porta, area, I4, par, _c, _I, _E, _T, _t as _tom, PADV
from cena_d import janela, roupeiro
from cena_a import loc, pousado
from cena_u import forno
from mathutils import Vector, Matrix
# paleta própria desta fração: bouclé cru, verde-sálvia e ocre
DEF['ocre'] = ((.60, .40, .19), *DEF['manta'][1:]); DEF['salva'] = ((.40, .43, .34), *DEF['manta'][1:]); DEF['quadro_v1'] = (None, 'quadro_v1', 'uv', .85, 0, None); DEF['quadro_v2'] = (None, 'quadro_v2', 'uv', .85, 0, None)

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
    for r in ((499.6, 530.5, 78, 340), (530.5, 880, 78, 480.9), (415, 880, 480.9, 817), (880, 1172, 259, 817), (1172, 1497, 281, 817)): caixa('soalho', *r, -.1, 0, 'soalho')
    for r in ((880, 1178.7, 78, 259), (1178.7, 1497, 78, 281)): caixa('flow', *r, -.1, 0, 'specks')
    for r in ((256, 415, 340, 817), (415, 530.5, 340, 480.9)): caixa('grescoz', *r, -.1, 0, 'flowstone')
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
MESA = (702, 392); SOFA = (448, 546); MC = (646, 606); MP = (714, 648); ARCO = ((470, 526), (646, 606)); OLIVEIRA = (700, 750); MOVEL = 615; QUADRO = 627
DISCOS = [(530.5, 318, 'e', 1.75), (873.9, 392, 'w', 1.75), (614.5, 781, 'n', 1.62), (977, 384.8, 'n', 1.75)]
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
    _u(); U.PAPEL = MC; L = [q for q in U.eletrico() if q[4] != 'Candeeiro de chão']; b = ARCO[0]
    for q in L:
        if q[4] == 'Foco de teto' and q[0] < 5: q[5] = 'Foco encastrado no teto falso. Proposta: ponto de luz a acrescentar ao projeto de eletricidade.'
    for x, z, y, r in ((MC[0] - 12, 1.95, MC[1] - 8, .3), (b[0], .8, b[1], .22)): L.append([x / 100, z, y / 100, r, 'Candeeiro de pé', 'Candeeiro de pé em arco com base em mármore branco. Proposta de decoração, ligado a tomada.'])
    return L
def eletricidade(): _u(); U.eletricidade()

# ---------------------------------------------------------------- mobiliário
def sofa(x, y):
    """sofá em L em bouclé cru, 194 x 232 cm, de frente para a televisão, com a chaise do lado da janela; x, y: canto noroeste"""
    b = Y.bloco; b('sofab', x + 6, x + 92, y + 6, y + 226, .035, .25, raio=.05, barriga=.006); b('sofab', x + 84, x + 188, y + 140, y + 226, .035, .25, raio=.05, barriga=.006)
    b('sofabr', x + 2, x + 98, y, y + 24, .04, .60, raio=.10, barriga=.02)
    for p, q in ((24, 81), (81.6, 138), (138.6, 229)): b('sofae', x, x + 30, y + p, y + q, .20, .76, raio=.10, barriga=.022)
    for p, q, e in ((24.5, 80.8, 100), (81.4, 137.6, 100), (138.4, 230, 194)): b('sofaas', x + 26, x + e, y + p, y + q, .22, .45, raio=.085, barriga=.028)
    for yy, xx, d, m, rz, inc in ((48, 47, .50, 'salva', 10, 68), (70, 59, .42, 'papel', -9, 62), (206, 47, .54, 'areia', -10, 68), (180, 58, .48, 'salva', 7, 64), (154, 50, .42, 'ocre', 14, 66)): J.almofada('alm', Vector(((x + xx) / 100, -(y + yy) / 100, .44 + d * .44)), (d, d, .17), m, (0, math.radians(inc), math.radians(rz)), 2.5)
def mobiliario():
    L = pecas(J.mobiliario); N = lambda *n: [o for o in L if base(o) in n]; G[0] = 'movel'
    cl = [o for o in L if meio(o)[0] > 500 and meio(o)[1] > 490 and base(o) not in ('cortina', 'calha', 'painel', 'painelt', 'ap', 'apa', 'apf', 'apt', 'apo')]
    for (v, x, y), t, m in zip(CAMAS, ({'terracota': 'salva', 'manta': 'areia'}, {'terracota': 'ocre', 'manta': 'salva'}), ((P.mesa_pedra, P.mesa_pedra), (P.mesa_latao, P.mesa_toro))): Y.cama(cl, v, x, y, t, m)
    # zona de estar: sofá de costas para a cozinha, de frente para a televisão, com o candeeiro em arco por cima da mesa de centro
    sofa(*SOFA); caixa('tapete', 500, 806, 556, 772, 0, .024, 'tapete', .011, 4); J.arco(*((p[0] / 100, -p[1] / 100) for p in ARCO))
    x, y = MC; torno('mc', x, y, [(.001, .345), (.41, .345), (.425, .35), (.43, .362), (.428, .378), (.42, .385), (.001, .385)], 'madeira', 96); torno('mcp', x, y, [(.001, .02), (.212, .02), (.22, .03), (.22, .345)], 'madeira', 72)
    torno('mp', *MP, [(.001, .29), (.235, .29), (.25, .298), (.25, .322), (.24, .33), (.001, .33)], 'estremoz', 88); torno('mpp', *MP, [(.001, .02), (.155, .02), (.16, .03), (.13, .29)], 'estremoz', 64)
    torno('tabuleiro', x - 8, y - 8, [(.001, .393), (.165, .393), (.168, .418), (.178, .418), (.178, .387), (.17, .385), (.001, .385)], 'nogueira', 64)
    torno('vasinho', x - 13, y - 5, [(.001, .394), (.045, .394), (.058, .43), (.052, .48), (.030, .52), (.033, .535), (.028, .535), (.001, .51)], 'papel', 40); ramos((x - 13) / 100, -(y - 5) / 100, .52, 9, .20, .13, 'areia', .006); torno('jarro', x - 2, y - 14, [(.001, .394), (.04, .394), (.045, .41), (.043, .46), (.036, .472), (.001, .474)], 'salva', 40)
    caixa('liv', x + 4, x + 27, y + 4, y + 21, .3855, .406, 'livro2', .002, 1); caixa('liv', x + 5, x + 25, y + 5, y + 20, .406, .424, 'papel', .002, 1); torno('taca', *MP, [(.001, .331), (.04, .331), (.085, .36), (.092, .385), (.087, .385), (.075, .362), (.001, .34)], 'areia', 48)
    A.oliveira(*OLIVEIRA)
    # móvel suspenso e televisão, na parede das três tomadas
    a0 = MOVEL - 82.5; o = caixa('mbaixo', 836, 873.7, a0, a0 + 165, .20, .50, 'madeira', .002, 1); o['veio'] = 1
    for i in range(3): o = caixa('mbaixof', 834, 836, a0 + 55 * i + .15, a0 + 55 * i + 54.85, .202, .498, 'madeira', .0015, 1); o['veio'] = 1; o['desl'] = i * .8
    caixa('tv', 869.6, 873.6, MOVEL - 40, MOVEL + 40, .85, 1.35, 'preto'); caixa('tv', 867.4, 869.8, MOVEL - 72.5, MOVEL + 72.5, .72, 1.535, 'preto', .002, 1); caixa('tve', 867.2, 867.5, MOVEL - 71.8, MOVEL + 71.8, .73, 1.528, 'ecra')
    caixa('liv', 844, 866, a0 + 10, a0 + 40, .501, .52, 'livro2', .002, 1); caixa('liv', 845, 864, a0 + 12, a0 + 38, .52, .536, 'papel', .002, 1); torno('taca', 855, a0 + 25, [(.001, .537), (.03, .537), (.058, .566), (.062, .588), (.058, .588), (.05, .57), (.001, .545)], 'areia', 40)
    # mesa de refeições 180 x 90 no sentido da sala, seis lugares: dois nas pontas
    x, y = MESA; caixa('mj', x - 45, x + 45, y - 90, y + 90, .715, .75, 'madeira', .008, 3)
    for s in (-1, 1): caixa('mjp', x - 30, x + 30, y + s * 58 - 5, y + s * 58 + 5, 0, .715, 'madeira', .012, 3)
    for q in (-1, 1):
        for dy in (-36, 36): Y.cadeira_m(x + q * 55, y + dy, q * math.pi / 2)
        Y.cadeira_m(x, y + q * 101, 0 if q > 0 else math.pi)
    caixa('caminho', x - 17, x + 17, y - 52, y + 52, .7503, .7525, 'linho', .001, 1)
    torno('jarra', x, y - 6, [(.001, .753), (.06, .753), (.082, .80), (.082, .87), (.055, .935), (.036, .96), (.040, .985), (.034, .985), (.03, .96), (.001, .94)], 'papel', 56); folhas('ramagem', (x / 100, -(y - 6) / 100, 1.12), 420, .26, .36, .05)
    torno('prato', x + 2, y + 30, [(.001, .753), (.10, .753), (.14, .775), (.142, .781), (.10, .762), (.001, .76)], 'nogueira', 56)
    for a, d, h in ((.3, .042, 0), (2.4, .042, 0), (4.5, .042, 0), (1.2, .005, .055)): torno('fruta', x + 2 + 100 * d * math.cos(a), y + 30 + 100 * d * math.sin(a), [(.001, 0), (.02, .003), (.034, .018), (.038, .036), (.034, .055), (.02, .068), (.001, .071)], 'laranja', 28, .762 + h)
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
            uv_metros(o)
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
NAV = (2.4, -9.4, 13.0, 9.0); INI = (6.2, -2.4); FORA = (8.0, -6.0, 1.5)
CAMS_EXTRA = [(11.94, -ESPELHO / 100 + u, z) for u in (-.55, 0, .55) for z in (.12, .7, 1.3, 1.95)]      # pontos junto ao espelho da suite
CHEGADAS = {'Sala': (5.75, -4.65), 'Cozinha': (4.05, -4.8), 'Entrada': (6.2, -2.4), 'Corredor': (9.4, -3.25), 'Suite': (12.35, -3.9), 'Quarto': (11.2, -5.0), 'IS suite': (13.15, -2.1), 'IS': (10.4, -1.9)}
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
    a, b = (Vector((p[0] / 100, -p[1] / 100)) for p in ARCO); p = a + (b - a).normalized() * 1.80; nova('POINT', 70, (p.x, p.y, 1.875), shadow_soft_size=.03)
    for v, x, y in CAMAS:
        for u in (-93, 93): nova('SPOT', 15, R(v, x, y, 23.5, 1.33, u), (1, .85, .68), spot_size=math.radians(150), spot_blend=.35, shadow_soft_size=.03)
    for x, y, v in ESPELHOS: nova('POINT', 7, R(v, x, y, 9, 2.06), (1, .85, .68), shadow_soft_size=.05)
def interior(x, y):                                                   # divisão de um ponto (cm), para sondas e luz de dia
    if x < 880: return 'cozinha' if y > 340 and x < (530 if y < 481 else 415) else 'entrada' if y < 345 else 'sala'
    if x < 1172: return 'quarto' if y > 391 else 'corredor' if y > 258 else 'is1'
    return 'suite' if y > 281 else 'is2' if x > 1178 else 'is1'
