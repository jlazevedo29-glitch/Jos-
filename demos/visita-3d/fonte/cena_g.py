#!/usr/bin/env python3
"""Fração G (T1 a norte, piso 1, com terraço de 41 m2; fração 2.4 do projeto), a partir das folhas ARQ-103, ARQ-143, ARQ-207 e ARQ-209 (paredes lidas dos vetores do DWG, em cm).
x para nascente, y para sul; face exterior da fachada norte em y = 79,5. Mobiliário interior nas posições da ARQ-103; o do terraço é a proposta aprovada pelo cliente."""
import bpy, bmesh, math, random
import cena as J, cena_y as Y, cena_u as U, cena_v as V, cena_a as A, pecas_y as P
from cena import caixa, cil, torno, tubo, novo, ramos, folhas, puxador, frentes, uv_metros, _vira, GRUPOS, G, MATS, DEF, H
from cena_y import com, poe, T, base, meio, pecas, copia, tira, porta, I4, par, _c, _I, _E, _T, _t as _tom, PADV
from cena_d import janela, roupeiro
from cena_a import loc, pousado, macio
from cena_u import forno
from cena_ag import troca, novas, sofa_ext, mesa_ext, caixa_ac
from mathutils import Vector, Matrix
# paleta própria desta fração: linho natural, sálvia e ocre
DEF['sofa_g'] = ((.76, .69, .59), *DEF['sofa_y'][1:]); DEF['salvia'] = ((.185, .225, .150), *DEF['manta'][1:]); DEF['polt_g'] = ((.200, .240, .160), *DEF['sofa_y'][1:]); DEF['ocre'] = ((.56, .37, .14), *DEF['manta'][1:]); DEF['graminea'] = ((.125, .170, .050), None, 1, .7, 0, None); DEF['espiga'] = ((.40, .275, .150), None, 1, .9, 0, None); DEF['prata'] = ((.135, .185, .095), None, 1, .8, 0, None); DEF['alfazema'] = ((.180, .085, .320), None, 1, .8, 0, None); DEF['travertino'] = ((.93, .86, .76), 'estremoz', (.9, .9), .55, 0, None); DEF['quadro_g1'] = (None, 'quadro_g1', 'uv', .85, 0, None)

# ---------------------------------------------------------------- paredes
YN, YP, YI = 79.5, 91.5, 101
PAR = ((58.9, 80.4, YP, 450.3), (80.4, 115.4, YP, 160.9), (115.4, 250.4, YP, 101), (250.4, 339.4, YP, 118), (559.4, 590.9, YP, 502.6), (559.4, 571.4, 502.6, 595.2), (590.9, 690.9, YP, 126), (870.9, 892, YP, 463.2), (861.5, 892, 463.2, 643.2),
 (80.4, 250.4, 420.8, 450.3), (220.9, 250.4, 450.3, 892.3), (250.4, 463.4, 862.8, 892.3), (553.4, 559.4, 862.8, 892.3), (571.4, 577, 583.2, 595.2), (665, 681.5, 583.2, 595.2), (669.5, 681.5, 595.2, 703.2), (559.4, 577.5, 692.2, 703.2), (665.5, 669.5, 692.2, 703.2),
 (559.4, 571.4, 703.2, 892.3), (681.5, 892, 643.2, 657.2), (850.9, 892, 657.2, 892.3), (571.4, 850.9, 832.6, 892.3))
LIO = ((571.4, 572.9, 703.2, 832.6), (572.9, 577.5, 703.2, 704.7), (665.5, 683, 703.2, 704.7), (681.5, 683, 657.2, 703.2), (683, 850.9, 657.2, 658.7), (849.4, 850.9, 658.7, 832.6), (572.9, 849.4, 831.1, 832.6))      # cerâmico Specks
# eixo, origem, vão, espessura, dobradiça, lado (ver cena_y): quarto e SAN 06, ambas a abrir para dentro
PORTAS = (('x', 577, 583.2, 88, 12, 'a', -1), ('x', 577.5, 692.2, 88, 12.5, 'a', 1))
# fachada, início, largura, folha de abrir, largura da folha: VE 05 na sala e VE 03 no quarto
VAOS = (('n', 339.4, 220, -1, 100), ('n', 690.9, 180, 1, 78)); ENT = (463.4, 553.4)
def eixo_vao(f, a, l): return _vira('n', a + l, YP, 0)
def arquitetura():
    G[0] = 'casca'; p = lambda *a, z0=-.01, z1=H + .01, m='parede': caixa('parede', *a, z0, z1, m)
    for r in PAR: p(*r)
    for r in LIO: p(*r, m='specks')
    for r in ((577, 665, 583.2, 595.2), (577.5, 665.5, 692.2, 703.2), (*ENT, 862.8, 892.3)): p(*r, z0=2.12)
    p(577.5, 665.5, 703.2, 704.7, z0=2.12, m='specks')
    for _, a, l, *_ in VAOS: p(a, a + l, YP, YI, z0=PADV)
    caixa('teto', 58.9, 892, 80, 892, H, H + .12, 'teto')
    for r in ((250.4, 565, 80, 892), (565, 675.5, 80, 698), (675.5, 892, 80, 650)): caixa('soalho', *r, -.1, 0, 'soalho')
    for r in ((565, 675.5, 698, 892), (675.5, 892, 650, 892)): caixa('flow', *r, -.1, 0, 'specks')
    caixa('grescoz', 58.9, 250.4, 80, 450, -.1, 0, 'flowstone')          # cerâmico até à face das colunas, como na ARQ-103
    G[0] = 'fixo'
    # rodapés 70 x 12 mm: (vira a, coordenada da face, início, fim)
    for v, c, a, b in (('s',118,250.4,339.4),('e',339.4,101,118),('w',559.4,101,595.2),('s',595.2,559.4,571),('w',669.5,595.2,692.2),('n',692.2,559.4,571.5),('w',559.4,692.2,862.8),('n',862.8,450.4,457.4),('e',250.4,420.8,802.8),
                       ('s',126,590.9,690.9),('e',690.9,101,126),('w',870.9,101,463.2),('n',463.2,861.5,870.9),('e',590.9,126,502.6),('s',502.6,571.4,590.9),('e',571.4,502.6,583.2),('n',583.2,671,681.5)):
        t = 1.2; caixa('rodape', *{'e': (c, c + t, a, b), 'w': (c - t, c, a, b), 's': (a, b, c, c + t), 'n': (a, b, c - t, c)}[v], 0, .07, 'lacado', .002, 1)
    for k, (e, x, y, l, es, d, s) in enumerate(PORTAS):
        n0 = len(GRUPOS['fixo']); com(T(x, y), porta, l, es, d, s)
        if k: poe(T(0, -2.4), [o for o in GRUPOS['fixo'][n0:] if base(o) in ('folha', 'mac')])      # aberta, a folha fica à face do móvel do lavatório
    for f, a, l, k, xm in VAOS: com(eixo_vao(f, a, l), janela, l, k, xm)
    n0 = len(GRUPOS['fixo']); com(_vira('n', ENT[0], 862.8, 0) @ Matrix.Diagonal((-1, 1, 1, 1)), Y.entrada)      # dobradiça a nascente, puxador a poente
    for o in GRUPOS['fixo'][n0:]: o.data.flip_normals()

# ---------------------------------------------------------------- cozinha e roupeiros
TT = 2.392
def pux2(x, L):
    for z in (.80, .97): puxador(x, L, z, 0, 1)
def coluna(a, b, L, x):
    g = 'greige'; frentes(a, b, L, .1, .88, [], g); frentes(a, b, L, .88, 2.02, [], g); frentes(a, b, L, 2.02, TT, [], g); pux2(x, L)
def coz_poente():
    """COZ 03, parede poente; local: x de sul (y = 420,8) para norte: canto, armário estreito, forno com placa, gavetas e lava-loiça"""
    G[0] = 'fixo'; g = 'greige'; L = 59.5; F = 60.5; W = 259.9; k, fo, ga, ll = 63, 80, 140, 200; a, b, c, d = 206, 254, 12, 48
    caixa('rodacoz', .1, W, 0, 51, 0, .1, g)
    for r in ((.1, a - 1, 0, 56, .1, .868), (b + 1, W - .1, 0, 56, .1, .868), (a - 1, b + 1, 0, 56, .1, .66), (a - 1, b + 1, 0, c - 1, .66, .868), (a - 1, b + 1, d + 1, 56, .66, .868)): caixa('fundo', *r, 'junta')
    caixa('frente', 59.6, k - .1, 56, L, .1, .868, 'carvalho', .0015, 1)      # remate do canto
    frentes(k, fo, L, .1, .868, [], 'carvalho'); frentes(fo, ga, L, .1, .27, [], 'carvalho'); forno(fo, ga, .275, .86, L); puxador(fo - 5, L, .80, 0, 1)
    for z0, z1 in ((.1, .36), (.36, .62), (.62, .868)): frentes(ga, ll, L, z0, z1, [], 'carvalho'); puxador((ga + ll) / 2, L, (z0 + z1) / 2, 0, 1)
    frentes(ll, W - 3, L, .1, .868, [], 'carvalho'); puxador(ll + 6, L, .80, 0, 1); caixa('frente', W - 2.9, W, 56, L, .1, .868, 'carvalho', .0015, 1)
    for r in ((0, a, 0, F), (b, W, 0, F), (a, b, 0, c), (a, b, d, F)): caixa('tampo', *r, .868, .888, 'pedra')
    caixa('backsplash', 0, W, 0, 1.2, .888, 1.60, 'pedra'); caixa('backsplash', W - 1.2, W, 1.2, 35, .888, 1.60, 'pedra'); caixa('placa', fo + 1, ga - 1, 5, 55.5, .888, .8925, 'preto', .002, 2)
    for r in ((a, b, c, c + .4), (a, b, d - .4, d), (a, a + .4, c, d), (b - .4, b, c, d)): caixa('cuba', *r, .70, .886, 'inox')
    e = (a + b) / 2; caixa('cuba', a, b, c, d, .696, .702, 'inox'); torno('ralo', e, 30, [(.001, .7035), (.035, .7035), (.042, .7025)], 'cromado', 32)
    x, y = e / 100, -.065; cil('tor', e, 6.5, .888, .90, .026, 'cromado', bisel=.003); tubo('tor', [(x, y, .89), (x, y, 1.12), (x, y, 1.27), (x, y - .05, 1.315), (x, y - .13, 1.315), (x, y - .185, 1.27), (x, y - .19, 1.17)], .0115, 'cromado', res=16); tubo('tor', [(x + .02, y, .955), (x + .075, y, .985)], .007, 'cromado', suave=False)
    # superiores com 35 cm, à face do ressalto da parede norte e a fechar o canto sul em L
    caixa('corpos', .1, W - .1, 0, 32.8, 1.60, TT, g); caixa('frente', 35.1, 37.9, 32.8, 34.8, 1.60, TT, g, .0015, 1); frentes(38, W, 34.8, 1.60, TT, [fo, ga, ll], g)
    for x in (fo - 6, ga - 6, ga + 6, ll + 6): puxador(x, 34.8, 1.665, 0, 1)
    caixa('exaustor', fo + .4, ga - .4, 2.5, 37.3, 1.572, 1.60, 'inox', .002, 1); caixa('led', 38, W - 3, 27.5, 29, 1.594, 1.5995, 'luz')
def coz_sul():
    """parede sul; local: x de nascente (x = 250,4) para poente: coluna da bomba de calor e armário de canto"""
    G[0] = 'fixo'; g = 'greige'; L = 59.5; W = 109.9
    caixa('rodacoz', 2, W + 9, 0, 51, 0, .1, g); caixa('corpo', 1.9, 60, 0, 57.2, .1, TT, g); caixa('corpo', .1, 1.9, 0, 57.2, 0, TT, g); coluna(0, 60, L, 54)
    caixa('fundo', 60.1, W, 0, 56, .1, .868, 'junta'); frentes(60, W - 3, L, .1, .868, [], 'carvalho'); puxador(66, L, .80, 0, 1); caixa('frente', W - 2.9, W, 56, L, .1, .868, 'carvalho', .0015, 1)
    caixa('tampo', 60, 109.5, 0, 60.5, .868, .888, 'pedra'); caixa('backsplash', 60, 168.8, 0, 1.2, .888, 1.60, 'pedra')
    caixa('corpos', 60.1, 135, 0, 32.8, 1.60, TT, g); frentes(60, 132, 34.8, 1.60, TT, [96], g); caixa('frente', 132.1, 134.9, 32.8, 34.8, 1.60, TT, g, .0015, 1)
    for x in (90, 102): puxador(x, 34.8, 1.665, 0, 1)
def coz_norte():
    """parede norte; local: x de poente (x = 115,4) para nascente: máquina de loiça de 45 cm e frigorífico encastrado"""
    G[0] = 'fixo'; g = 'greige'; L = 59.5
    caixa('rodacoz', 16, 133, 0, 51, 0, .1, g); caixa('fundo', .1, 74.9, 0, 56, .1, .868, 'junta'); caixa('frente', 25.1, 28, 56, L, .1, .868, 'carvalho', .0015, 1); frentes(28, 75, L, .1, .868, [], 'carvalho'); puxador(51.5, L, .80, 0, 1)
    caixa('tampo', 0, 25.5, 0, 59.9, .868, .888, 'pedra'); caixa('tampo', 25.5, 75, 0, 60.5, .868, .888, 'pedra'); caixa('backsplash', 0, 75, 0, 1.2, .888, 1.60, 'pedra'); caixa('backsplash', 0, 1.2, 1.2, 59.9, .888, 1.60, 'pedra')
    caixa('corpo', 75, 133.1, 0, 57.2, .1, TT, g); caixa('corpo', 133.1, 134.9, 0, 57.2, 0, TT, g); coluna(75, 135, L, 81)
def cozinha(): com(_vira('e', 80.4, 420.8, 0), coz_poente); com(_vira('n', 250.4, 420.8, 0), coz_sul); com(_vira('s', 115.4, 101, 0), coz_norte)
def roupeiros():
    com(_vira('n', 450.4, 862.8, 0), roupeiro, 200, 60, [50, 100, 150], (45, 55, 145, 155), 2.392)      # entrada: quadro elétrico, do lado da porta, e máquina de lavar roupa
    com(_vira('w', 861.5, 463.2, 0), roupeiro, 120, 60, [60], (54, 66), 2.392); com(_vira('n', 801.5, 643.2, 0), roupeiro, 120, 60, [60], (54, 66), 2.392); caixa('roup', 801.5, 861.5, 583.2, 643.2, 0, 2.392, 'greige')      # quarto, em L

# ---------------------------------------------------------------- instalação sanitária (peças da J)
LAVS = (('n', 617, 831.1, -90.9, 44),); ESPELHOS = [(x, y, v) for v, x, y, *_ in LAVS]
WCS = (('s', 714, 658.7, 31),); DUCHES = (('s', 805, 658.7),); TOALHEIROS = (('s', 720.5, 658.7),); ZT = .40      # por cima da sanita: no ponto do projeto a porta aberta encosta à parede
def sanitarias():
    L = pecas(J.sanitaria); N = lambda *n: [o for o in L if base(o) in n]; s = .776
    lav = N('lav', 'valv', 'torlav', 'espelho', 'esparo', 'aplq', 'aplql', 'frasco', 'frascot', 'copo'); wc = N('sanita', 'tampo_s', 'placac', 'placab'); rolo = N('rolo', 'rolop'); du = N('ralol', 'braco', 'chuv', 'term', 'mang', 'mchuv'); toa = N('toalha')
    Ml = Matrix.Translation((-5.75, s, 0)); Mw = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-6.365, 2.424, 0)); Md = Matrix.Translation((-7.30, s, 0)); prof = I4
    for v, x, y, x0, x1 in LAVS:
        M = _vira(v, x, y, 0); poe(M @ T(0, -1.5) @ Ml, copia([o for o in lav if base(o) in ('lav', 'valv', 'torlav')])); poe(M @ Ml, copia([o for o in lav if base(o) not in ('lav', 'valv', 'torlav')])); com(M @ prof, Y.movel_is, x0, x1, (x0 + x1) / 2); poe(M @ prof @ T(-6, 0) @ Ml, copia(toa))
    for v, x, y, dr in WCS: M = _vira(v, x, y, 0); poe(M @ Mw, copia(wc)); poe(M @ T(dr, 0) @ Mw, copia(rolo))
    for v, x, y in DUCHES: poe(_vira(v, x, y, 0) @ Md, copia(du))
    tira(L); com(_vira('e', 758.5, 831.05, 0), Y.resguardo, 172.3)
    for v, x, y in TOALHEIROS: com(_vira(v, x, y, ZT), P.toalheiro, 1)

# ---------------------------------------------------------------- eletricidade e AVAC (projeto 1697, fração 2.4 do piso 1: ELE-401, 441, 501 e 601; UI: MCL-161)
# pontos centrados com os objetos, a pedido do cliente
FOCOS = ((628, 542.9, 20, H), (741.5, 542.9, 20, H), (617, 745, 18, H), (714, 745, 18, H), (195.4, 206, 18, H), (195.4, 316, 18, H))
MESA = (367, 650); SOFA = (305, 290); MC = (459, 290); EIXO = 290; POLT = (488, 456, 20); PAPEL = (0, 0); APT = (142, -110, 47)
DISCOS = [(294.9, 118, 's', 1.75), (250.4, 500, 'e', 1.75), (669.5, 643.7, 'w', 1.75)]
CAMAS = (('w', 870.9, 322),)
PLP_EXT = ((294.9, YN, 'n'), (645, YN, 'n')); PLP_MURO = ((122.9, -215, 'e'), (885, -215, 'w')); PAVIM = None
UIS = (('s', 294.9, 118, 'UI 2.4.2'), ('s', 640.9, 126, 'UI 2.4.1')); UI_Z = J.UI_Z
_V = 'Comutador duplo: luzes do terraço.'; _A = 'Comutador duplo: candeeiro da mesa e apliques.'; _B = 'Comutador duplo: aplique junto à janela e ponto de teto da zona de estar, este deixado por equipar.'; _Q = 'Comutador duplo: focos do quarto e apliques de cabeceira.'
APARELHOS = [
    ('i2', 559.4, 113, 1.10, 'w', _I, _V), *par(559.4, EIXO, .62, 'w', 3, 'Conjunto de três tomadas Schuko, para a televisão.', 'y'), ('i2', 559.4, 523.4, 1.10, 'w', _I, _B), ('i2', 559.4, 530.5, 1.10, 'w', _I, _A), ('e', 559.4, 537.6, 1.10, 'w', _E, 'Comando local do estore da sala.'),
    ('i2', 559.4, 768, 1.10, 'w', _I, _A), ('e', 559.4, 760.9, 1.10, 'w', _E, 'Comando local do estore da sala.'), *par(559.4, 764.5, .30, 'w', 1, _tom, 'y'),
    *par(294.9, 118, .30, 's', 1, _tom, 'x'), ('i1', 250.4, 441, 1.10, 'e', _I, 'Comutador: luz da bancada.'), ('i2', 250.4, 448.1, 1.10, 'e', _I, _B), *par(250.4, 576, .30, 'e', 2, 'Conjunto de duas tomadas Schuko.', 'y'),
    ('i1', 81.6, 268, 1.10, 'e', _I, 'Comutador: luz da bancada.'), *par(81.6, 244, 1.10, 'e', 2, 'Conjunto de duas tomadas Schuko na bancada, IP21, ao lado da placa: no projeto calham por cima dela.', 'y'),
    ('i2', 565.4, 692.2, 1.10, 'n', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), *par(669.5, 643.7, .30, 'w', 1, _tom, 'y'), *par(572.9, 800, 1.10, 'e', 1, 'Tomada Schuko junto ao lavatório.', 'y'),
    ('i2', 676.4, 583.2, 1.10, 'n', _I, _Q), ('e', 676.4, 583.2, 1.171, 'n', _E, 'Comando local do estore do quarto.'), ('i2', 684, 126, 1.10, 's', _I, _V),
    *par(590.9, 151, .90, 'e', 2, 'Conjunto de duas tomadas Schuko à secretária.', 'y'), *par(590.9, 322, .30, 'e', 2, 'Conjunto de duas tomadas Schuko.', 'y'), *par(590.9, 476, .30, 'e', 1, _tom, 'y')]
CAB = [(tp, *loc(*c, u + (k - .5) * 7.1, 3.6), .78, c[0], tt, tx) for c in CAMAS for u in (-93, 95) for k, tp, tt, tx in ((0, 'i2', _I, 'Comutador duplo: focos e aplique de cabeceira.'), (1, 't', _T, 'Tomada Schuko à cabeceira.'))]
def _u(): U.__dict__.update({k: globals()[k] for k in 'FOCOS DISCOS MESA CAMAS ESPELHOS TOALHEIROS PLP_EXT UIS UI_Z APARELHOS CAB PAPEL'.split()})      # as funções da U passam a ler os pontos desta fração
def eletrico():
    _u(); L = [q for q in U.eletrico() if q[4] != 'Candeeiro de chão']; dp = 'Posição do projeto de eletricidade, centrada com o objeto.'
    for q in L:
        if q[4] == 'Foco de teto': q[5] = 'Foco encastrado no teto falso. Proposta: ponto de luz a acrescentar ao projeto de eletricidade.' if q[0] < 2.3 else 'Foco encastrado no teto falso. ' + dp + ' Modelo de luminária ilustrativo.'
        if q[4] == 'Candeeiro da mesa': q[5] = q[5].replace(dp, 'Ponto de luz previsto no projeto de eletricidade, centrado com a mesa.')
        if q[4] == 'Aplique da varanda': q[4] = 'Aplique do terraço'
        if q[4] == 'Toalheiro elétrico': q[1] += ZT; q[5] = 'Toalheiro elétrico cromado, 50 x 90 cm. Posição proposta: no ponto do projeto de eletricidade, a porta aberta encosta à parede. Modelo ilustrativo.'
    for x, y, v in PLP_MURO: a, b = loc(v, x, y, 0, 4); L.append([a / 100, ZM, b / 100, .15, 'Aplique do terraço', 'Ponto de luz na floreira, a iluminar o chão. ' + dp + ' Modelo de luminária ilustrativo.'])
    return L
ZM = .62
def eletricidade():
    _u(); U.eletricidade(); G[0] = 'fora'
    for x, y, v in PLP_MURO: com(_vira(v, x, y, ZM), Y.caixilho, 9, 5, .06, 'bronze')
    G[0] = 'fixo'

# ---------------------------------------------------------------- mobiliário
def mesa_redonda(x, y):
    """mesa de centro japandi em pedra clara, Ø70 x 33 cm: tampo espesso de aresta boleada sobre três pés cilíndricos recuados, com tabuleiro em nogueira, jarro e livro"""
    torno('mc', x, y, [(.001, .245), (.312, .245), (.333, .252), (.347, .270), (.350, .290), (.346, .309), (.333, .325), (.314, .332), (.001, .332)], 'travertino', 128)
    for k in range(3): a = math.pi / 6 + k * 2 * math.pi / 3; torno('mcp', x + 18 * math.cos(a), y + 18 * math.sin(a), [(.001, .024), (.082, .024), (.088, .030), (.088, .245), (.001, .245)], 'travertino', 64)
    torno('tabuleiro', x - 9, y + 6, [(.001, .3325), (.140, .3325), (.148, .338), (.153, .358), (.147, .358), (.140, .342), (.001, .342)], 'nogueira', 72)
    torno('jarro', x - 13, y + 4, [(.001, .343), (.036, .343), (.056, .373), (.058, .408), (.040, .450), (.022, .466), (.024, .488), (.019, .488), (.001, .458)], 'salvia', 48); ramos((x - 13) / 100, -(y + 4) / 100, .473, 6, .26, .10, 'areia', .006)
    torno('copo', x - 3, y + 11, [(.001, .343), (.028, .343), (.034, .354), (.035, .403), (.031, .403), (.029, .358), (.001, .354)], 'papel', 36)
    n0 = len(GRUPOS['movel'])
    for k, (w, h, m) in enumerate(((11, 14.5, 'livro2'), (9.5, 13, 'papel'))): caixa('liv', -w, w, -h, h, .3325 + .02 * k, .3515 + .02 * k, m, .0015, 1)
    for o in GRUPOS['movel'][n0:]: poe(T(x + 15, y - 9) @ Matrix.Rotation(math.radians(24), 4, 'Z'), [o])
def poltrona(x, y, ang):
    """poltrona baixa estofada, 74 x 76 cm, de braços redondos; local: frente para sul"""
    n0 = len(GRUPOS['movel']); b = Y.bloco; b('sofab', -31, 31, -30, 34, .06, .26, raio=.05, barriga=.006); b('sofabr', -37, 37, -38, -14, .06, .72, raio=.11, barriga=.02)
    for s in (-1, 1): b('sofabr', *sorted((s * 37, s * 21)), -34, 36, .06, .56, raio=.078, barriga=.014)
    b('sofaas', -21.5, 21.5, -20, 38, .22, .43, raio=.08, barriga=.026); L = GRUPOS['movel'][n0:]; troca(L, {'sofa': 'polt_g'}); poe(T(x, y) @ Matrix.Rotation(math.radians(ang), 4, 'Z'), L)
def mobiliario():
    L = pecas(J.mobiliario); N = lambda *n: [o for o in L if base(o) in n]; G[0] = 'movel'
    cl = [o for o in L if meio(o)[0] > 500 and meio(o)[1] > 490 and base(o) not in ('cortina', 'calha', 'painel', 'painelt', 'ap', 'apa', 'apf', 'apt', 'apo')]
    Y.cama(cl, *CAMAS[0], {'terracota': 'ocre', 'manta': 'salvia'}, (P.mesa_toro, P.mesa_toro))
    # zona de estar: sofá de três lugares, de costas para a cozinha e de frente para a televisão, mesa de centro redonda em pedra e poltrona
    s = novas(V.sofa, 0, 0); poe(T(*SOFA) @ Matrix.Diagonal((.9, 1, 1, 1)), s); troca(s, {'sofa': 'sofa_g', 'salva': 'salvia', 'areia': 'ocre'})
    caixa('tapete', 312, 516, 168, 412, 0, .024, 'tapete_v', .011, 4); mesa_redonda(*MC); poltrona(POLT[0], POLT[1], 180 + POLT[2])
    def tv():
        o = caixa('mbaixo', -82.5, 82.5, .2, 32.9, .20, .50, 'madeira', .002, 1); o['veio'] = 1
        for i in range(3): o = caixa('mbaixof', -82.5 + 55 * i + .15, -82.5 + 55 * i + 54.85, 32.9, 34.9, .202, .498, 'madeira', .0015, 1); o['veio'] = 1; o['desl'] = i * .8
        caixa('tv', -40, 40, .3, 4.3, .85, 1.35, 'preto'); caixa('tv', -72.5, 72.5, 4.1, 6.5, .72, 1.535, 'preto', .002, 1); caixa('tve', -71.8, 71.8, 6.4, 6.7, .73, 1.528, 'ecra')
        caixa('liv', 43, 73, 8, 28, .501, .52, 'livro2', .002, 1); caixa('liv', 45, 71, 9, 26, .52, .536, 'papel', .002, 1); torno('taca', 58, 17, [(.001, .537), (.03, .537), (.058, .566), (.062, .588), (.058, .588), (.05, .57), (.001, .545)], 'ocre', 40)
    com(_vira('w', 559.4, EIXO, 0), tv)
    # mesa redonda de 100 cm com quatro cadeiras, como na planta
    x, y = MESA; torno('mj', x, y, [(.001, .715), (.485, .715), (.497, .722), (.50, .733), (.497, .744), (.488, .75), (.001, .75)], 'madeira', 112); torno('mjp', x, y, [(.001, 0), (.215, 0), (.22, .006), (.16, .10), (.115, .30), (.115, .45), (.17, .64), (.24, .715), (.001, .715)], 'madeira', 80)
    for a in (45, 135, 225, 315): a = math.radians(a); Y.cadeira_m(x + 64 * math.sin(a), y + 64 * math.cos(a), a)
    torno('jarra', x - 6, y - 4, [(.001, .753), (.05, .753), (.070, .79), (.072, .85), (.048, .91), (.032, .93), (.036, .955), (.030, .955), (.027, .93), (.001, .92)], 'salvia', 56); folhas('ramagem', ((x - 6) / 100, -(y - 4) / 100, 1.07), 330, .22, .32, .05)
    torno('prato', x + 17, y + 13, [(.001, .753), (.10, .753), (.14, .775), (.142, .781), (.10, .762), (.001, .76)], 'nogueira', 56)
    for a, d, h in ((.3, .042, 0), (2.4, .042, 0), (4.5, .042, 0), (1.2, .005, .055)): torno('fruta', x + 17 + 100 * d * math.cos(a), y + 13 + 100 * d * math.sin(a), [(.001, 0), (.02, .003), (.034, .018), (.038, .036), (.034, .055), (.02, .068), (.001, .071)], 'laranja', 28, .762 + h)
    p = []
    for i in range(73): t = math.pi * (i / 72 - .5) * .97; p.append((.28 * math.cos(t)**.72 + .045 - .0025 * (i % 2), 1.72 + .125 * math.sin(t)))
    torno('cand', x, y, p, 'papel', 80); tubo('cabo', [(x / 100, -y / 100, 1.53), (x / 100, -y / 100, 1.98)], .006, 'preto', suave=False); tubo('cabo', [(x / 100, -y / 100, 1.98), (x / 100, -y / 100, H)], .0028, 'preto', suave=False); cil('floreta', x, y, H - .03, H, .055, 'preto', bisel=.004); torno('lamp', x, y, [(.001, 1.67), (.03, 1.68), (.045, 1.72), (.03, 1.76), (.001, 1.77)], 'luz', 24)
    # quadro pousado no chão, na parede poente, no eixo da mesa
    troca(novas(pousado, _vira('e', 251.6, MESA[1], 0) @ Matrix.Diagonal((.80, 1, .86, 1))), {'quadro2': 'quadro_g1'})
    # secretária do quarto, junto à janela, como na ARQ-103
    caixa('secr', 592.4, 699, 127.3, 176, .715, .745, 'madeira', .004, 2)['veio'] = 1
    for sx in (597, 694):
        for sy in (132, 171): J.perna((sx / 100, -sy / 100, .715), (sx / 100, -sy / 100, 0), .017, .012)
    J.cadeira(645.7, 193, 0); sec = [o for o in N('port', 'lapis') + [o for o in N('liv') if meio(o)[1] < 480 and meio(o)[0] > 590]]
    poe(T(645.7, 151) @ Matrix.Rotation(math.pi, 4, 'Z') @ T(-656, -440), copia(sec))
    # cozinha: apontamentos da J, ao longo da bancada
    K = _vira('e', 80.4, 420.8, 0); c = [o for o in L if meio(o)[1] < 110 and meio(o)[0] < 480 and meio(o)[2] > .8]
    for o in copia(c): q = meio(o)[0]; poe(K @ (T(APT[0], -74) if q < 170 else T(APT[1], -74) if q > 370 else T(APT[2], -76.5)), [o])
    tira(L); G[0] = 'movel'
    # véus de teto a chão, dentro dos vãos, recolhidos às pontas; na sala, com linho nas pontas de fora
    for y, a, F, C in ((YI, 339.4, ((32, 72),), ((3, 30), (190, 217))), (YI, 690.9, ((3, 38), (142, 177)), ())):
        M = _vira('s', a, y, 0); n0 = len(GRUPOS['movel'])
        for p, q in C: com(M, Y.veus, p, q, 8)
        for o in GRUPOS['movel'][n0:]: o['mat'] = 'cortina'; o.data.materials.clear(); o.data.materials.append(J.mat('cortina'))
        for p, q in F: com(M, Y.veus, p, q, 8)
        com(M, lambda: caixa('calha', min(p for p, _ in (*F, *C)) - 1, max(q for _, q in (*F, *C)) + 1, 5.5, 10.5, 2.385, 2.40, 'branco'))

# ---------------------------------------------------------------- terraço e envolvente
SOLO, TOPO = .86, 1.08                                                # terra 22 cm abaixo do topo; floreiras com 1,10 m acima do pátio
TE = ((58.9, 79.5), (58.9, -402), (618, -578), (939, -578), (939, 79.5)); TI = ((122.9, 79.5), (122.9, -356), (628, -514), (885, -514), (885, 79.5))
ME = ((70.9, 79.5), (70.9, -393.5), (620, -566), (927, -566), (927, 79.5)); MI = ((110.9, 79.5), (110.9, -364), (626, -526), (897, -526), (897, 79.5))
def canteiro(sitios, grupo='planta'):
    """plantação das floreiras, proposta, com as espécies da H: gramíneas ornamentais, sálvia-russa e arbustos; sitios: (espécie, x, y, altura, raio, cota)"""
    r = random.Random(33); B = {k: bmesh.new() for k in ('graminea', 'espiga', 'prata', 'alfazema', 'folha')}; Z = Vector((0, 0, 1))
    def lamina(bm, p, a, L, inc, w, n=3, cai=1.0):                       # folha comprida e arqueada, a afilar
        d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); an = None
        for i in range(n + 1):
            u = i / n; c = p + d * L * (inc * u + .38 * cai * inc * u * u) + Z * L * (u - .42 * cai * u * u * (.35 + inc)); k = w * (1 - u**1.6)
            v = [bm.verts.new(c - s * k), bm.verts.new(c + s * k)] if i < n else [bm.verts.new(c)]
            if an: bm.faces.new((an[0], an[1], *v[::-1]))
            an = v
        return c
    def losango(bm, p, d, L, w):
        s = d.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized(); bm.faces.new([bm.verts.new(q) for q in (p, p + d * L * .5 + s * w, p + d * L, p + d * L * .5 - s * w)])
    def tufo(p, h):
        ab = lambda L, m: min(m, .25 / L)                                # abertura limitada: não invade a passagem
        for i in range(78): a = r.uniform(0, 6.283); o = r.uniform(0, .065); L = h * r.uniform(.5, 1); lamina(B['graminea'], p + Vector((o * math.cos(a), o * math.sin(a), 0)), a + r.gauss(0, .35), L, r.uniform(.04, ab(L, .5)), r.uniform(.0062, .0100), 3)
        for i in range(7):
            a = r.uniform(0, 6.283); L = h * r.uniform(.98, 1.2); inc = r.uniform(.03, .17); c = lamina(B['espiga'], p, a, L, inc, .0014, 4, .4); e = Vector((math.cos(a) * inc * 1.6, math.sin(a) * inc * 1.6, 1)).normalized()
            for k in range(16): u = k / 15; losango(B['espiga'], c + e * (u * .19 - .09), (e + Vector((r.gauss(0, .38), r.gauss(0, .38), 0))).normalized(), .046 * (1.15 - .6 * u), .0062)
    def lavanda(p, h):
        for i in range(16):                                              # hastes prateadas com folhas pequenas em baixo e espiga lilás na metade de cima
            a = r.uniform(0, 6.283); L = h * r.uniform(.72, 1.05); inc = r.uniform(.02, min(.34, .26 / L)); o = Vector((r.gauss(0, .035), r.gauss(0, .035), 0)); d = Vector((math.cos(a), math.sin(a), 0)); f = lambda u: p + o + d * L * (inc * u + .095 * inc * u * u) + Z * L * (u - .105 * u * u * (.35 + inc))
            lamina(B['prata'], p + o, a, L, inc, .0016, 4, .25)
            for k in range(12): losango(B['prata'], f(r.uniform(.04, .62)), (d * r.gauss(.2, .6) + Vector((r.gauss(0, .6), r.gauss(0, .6), .55))).normalized(), r.uniform(.044, .078), .0105)
            for k in range(17): u = r.uniform(.50, 1.0); losango(B['alfazema'], f(u), (d * r.gauss(0, .5) + Vector((r.gauss(0, .5), r.gauss(0, .5), .7))).normalized(), .034 * (1.35 - .5 * u), .0100)
    def bola(p, h, R):
        for v in bmesh.ops.create_icosphere(B['folha'], subdivisions=2, radius=1)['verts']: k = r.uniform(.66, .78); v.co = p + Vector((v.co.x * R * k, v.co.y * R * k, max(0, h * (.5 + v.co.z * .5 * k))))      # miolo opaco
        for i in range(int(680 * h)):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); k = r.uniform(.74, 1.06); q = p + Vector((d.x * R * k, d.y * R * k, max(.01, h * (.5 + d.z * .5 * k)))); losango(B['folha'], q, (d + Vector((r.gauss(0, .5), r.gauss(0, .5), r.gauss(.35, .4)))).normalized(), r.uniform(.056, .092), .0215)
    for q, x, y, h, R, z in sitios:
        p = Vector((x / 100, -y / 100, z - .01))
        if q == 'G': tufo(p, h)
        elif q == 'L': lavanda(p, h)
        else: bola(p, h, R)
    for m, bm in B.items():
        if len(bm.faces): novo(grupo, bm, m)
        else: bm.free()
def ao_longo(P, passo, desvio, ordem, alt, r):
    """pontos ao longo de uma linha, em ziguezague"""
    S = []; k = 0
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, round(L / passo)); u, v = (x1 - x0) / L, (y1 - y0) / L
        for i in range(n):
            t = (i + .5) / n * L + r.uniform(-4, 4); d = desvio + r.uniform(-1.5, 1.5); q = ordem[k % len(ordem)]; k += 1; f = r.uniform(.66, 1.12) if q == 'B' else r.uniform(.90, 1.10)      # arbustos de tamanhos diferentes, baixos e largos
            S.append((q, x0 + u * t - v * d, y0 + v * t + u * d, alt[q] * f, r.uniform(.21, .27) if d < 0 else r.uniform(.17, .20), SOLO))
    return S
def plantas():
    r = random.Random(9); M = [((a + c) / 2, (b + d) / 2) for (a, b), (c, d) in zip(ME, MI)]; M[0] = (M[0][0], 62); M[-1] = (M[-1][0], 62)
    # percurso de poente para nascente: o desvio positivo fica do lado do terraço
    S = ao_longo(M, 37, -8, 'BGBBGBGBBG', {'B': .74, 'G': 1.02}, r) + ao_longo(M, 45, 8, 'LGLLBLG', {'B': .46, 'G': .80, 'L': .74}, r)
    canteiro([q for q in S if not any(abs(q[1] - x) < 17 and abs(q[2] + 43) < 17 for x in (81.4,))])
    canteiro([('G', 842, 20, .80, 0, .40), ('L', 836, 26, .55, 0, .40), ('L', 850, 12, .55, 0, .40)])
def cadeira_ext(x, y, ang):
    """cadeira de refeições de exterior, 52 x 54 cm, estrutura à cor bronze e almofadas em tecido claro; local: frente para sul"""
    n0 = len(GRUPOS[G[0]]); t = lambda *p: tubo('pext', p, .010, 'bronze', suave=False)
    for s in (-1, 1): a = s * .25; t((a, -.25, 0), (a, -.25, .64), (a, .22, .64)); t((a, .20, 0), (a, .22, .64), (a, .26, .82)); t((a, -.25, .40), (a, .21, .40))
    for yy in (-.25, .21): t((-.25, yy, .40), (.25, yy, .40))
    t((-.25, .26, .82), (.25, .26, .82)); macio('aext', -23, 23, -20, 24, .405, .47, 'linho', .03, .008); macio('aext', -23, 23, -25, -20, .50, .80, 'linho', .022, .008)
    poe(T(x, y) @ Matrix.Rotation(ang, 4, 'Z'), GRUPOS[G[0]][n0:])
def mesa_jantar_ext(x, y, m=90):
    """mesa de exterior, 180 (2 m) x 90 cm: ripas de madeira sobre estrutura à cor bronze"""
    for i in range(9): o = caixa('mjext', x - m, x + m, y - 45 + 10 * i + .3, y - 45 + 10 * i + 9.7, .715, .745, 'nogueira', .003, 1); o['veio'] = 1; o['desl'] = i * .7
    for s in (-1, 1): caixa('mjextp', x - m + 4, x + m - 4, *sorted((y + s * 36, y + s * 41)), .665, .715, 'bronze', .002, 1)
    for u in (-1, 1):
        caixa('mjextp', *sorted((x + u * (m - 9), x + u * (m - 4))), y - 36, y + 36, .665, .715, 'bronze', .002, 1)
        for s in (-1, 1): caixa('mjextp', *sorted((x + u * (m - 9), x + u * (m - 4))), *sorted((y + s * 36, y + s * 41)), 0, .665, 'bronze', .002, 1)
LANT = ((206, -286, 0, .15), (640, -470, 0, .15), (330, -185, .745, .10))      # lanternas portáteis de decoração: x, y, cota, altura do difusor
def lanterna(x, y, z, h):
    r = h * .52; torno('lantb', x, y, [(.001, 0), (r + .012, 0), (r + .012, .022), (.001, .022)], 'bronze', 48, z); torno('lantd', x, y, [(r, .022), (r, .022 + h), (r - .012, .034 + h), (.001, .034 + h)], 'papel', 48, z); torno('lantb', x, y, [(.001, .034 + h), (r - .01, .034 + h), (r - .01, .046 + h), (.001, .046 + h)], 'bronze', 48, z)
    tubo('lanta', [((x + 100 * r * math.cos(t)) / 100, -y / 100, z + .05 + h * .9 + (r + .02) * math.sin(t)) for t in [math.pi * i / 8 for i in range(9)]], .004, 'bronze', suave=False)
def mobiliario_exterior():
    """refeições a poente e estar a nascente, na proposta aprovada pelo cliente"""
    n0 = len(GRUPOS['fora']); mesa_jantar_ext(290, -185)
    for x in (233, 290, 347): cadeira_ext(x, -242, 0); cadeira_ext(x, -128, math.pi)
    torno('jarraext', 290, -185, [(.001, .746), (.055, .746), (.085, .79), (.088, .85), (.055, .90), (.05, .92), (.044, .92), (.05, .89), (.001, .86)], 'salvia', 48); folhas('ramagem', (2.90, 1.85, 1.05), 260, .22, .22, .045, 'oliva')
    caixa('tapext', 616, 846, -478, -262, 0, .012, 'tapete_v', .005, 2); sofa_ext(731, -446, 0); A.poltrona_ext(686, -282, math.radians(188)); A.poltrona_ext(776, -282, math.radians(172)); mesa_ext(731, -366, .34, .34); mesa_ext(830, -450, .19, .46)
    torno('taca', 722, -370, [(.001, .341), (.05, .341), (.095, .372), (.10, .40), (.094, .40), (.085, .376), (.001, .352)], 'salvia', 40)
    A.oliveira(172, -318)
    for q in LANT: lanterna(*q)
    torno('potoext', 842, 20, [(.001, 0), (.17, 0), (.185, .012), (.225, .38), (.225, .44), (.205, .44), (.20, .405), (.001, .405)], 'ardosia', 64); torno('terra', 842, 20, [(.001, .41), (.20, .408)], 'terra', 40)
    for o in GRUPOS['fora'][n0:]: o.data.transform(Matrix.Translation((0, 0, -.02)) @ o.matrix_world); o.matrix_world = I4.copy()
DEF['ardosia'] = ((.150, .165, .150), *DEF['manta'][1:])
def poligono(n, P, z0, z1, m):
    bm = bmesh.new(); A_, B_ = [[bm.verts.new((x / 100, -y / 100, z)) for x, y in P] for z in (z0, z1)]; k = len(P)
    for i in range(k): bm.faces.new((A_[i], A_[(i + 1) % k], B_[(i + 1) % k], B_[i]))
    bm.faces.new(A_); bm.faces.new(B_); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return novo(n, bm, m)
def corta(P, C):
    """recorta o polígono P pelo polígono convexo C (Sutherland-Hodgman)"""
    s = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(C, [*C[1:], C[0]])) > 0 else -1
    for a, b in zip(C, [*C[1:], C[0]]):
        d = lambda p: s * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])); R = []
        for p, q in zip(P, [*P[1:], P[0]]):
            e, f = d(p), d(q)
            if e >= 0: R.append(p)
            if e * f < 0: t = e / (e - f); R.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        P = R
        if len(P) < 3: return []
    return P
def exterior():
    """piso 1, lado norte: terraço em lajetas 50 x 50, fechado por floreiras em betão com 1,10 m (FL 01 a poente e a norte, FL 02 a nascente), em peças de 2 m com junta de 10 mm; pilares e caixa da máquina à cor bronze. A varanda do piso de cima cobre os primeiros 1,35 m"""
    G[0] = 'fora'; X0, X1 = -200, 1250
    caixa('lajes', X0, X1, -56, 92, 2.61, 2.86, 'betao'); poligono('lajes', [*TE, (939, 92), (58.9, 92)], -.36, -.075, 'betao')
    bm = bmesh.new()                                                     # lajetas, a partir do canto nascente
    for i in range(16):
        for j in range(12):
            x, y = 885 - i * 50, YN - j * 50; P = corta([(x - .25, y - .25), (x - 49.75, y - .25), (x - 49.75, y - 49.75), (x - .25, y - 49.75)], TI)
            if P:
                f = bm.faces.new([bm.verts.new((a / 100, -b / 100, -.02)) for a, b in P]); f.normal_update()
                if f.normal.z < 0: f.normal_flip()
    novo('lajetas', bm, 'betao'); b = [X0]; c = (YN, YP)
    for _, a, l, *_ in VAOS: b += [a + 5, a + l - 5]; caixa('fach', a + 5, a + l - 5, *c, 2.13, 2.61, 'betao')
    for p, q in zip(b[::2], [*b[1::2], X1]): caixa('fach', p, q, *c, -.075, 2.61, 'betao')
    for a, b in ((TE, ME), (MI, TI)):                                    # paredes de 12 cm, em peças
        for k in range(4):
            L = math.hypot(TE[k + 1][0] - TE[k][0], TE[k + 1][1] - TE[k][1]); n = max(1, round(L / 199)); I = lambda P, t: (P[k][0] + t * (P[k + 1][0] - P[k][0]), P[k][1] + t * (P[k + 1][1] - P[k][1])); j = .5 / L
            for i in range(n): t0, t1 = i / n + (j if i else 0), (i + 1) / n - (j if i < n - 1 else 0); poligono('muro', [I(a, t0), I(a, t1), I(b, t1), I(b, t0)], -.35, TOPO, 'betao')
    d = lambda P, Q, u: (P[0] + u * (Q[0] - P[0]), P[1] + u * (Q[1] - P[1]))
    for k in range(4): e, f = -.01, 1.01; poligono('solo', [d(ME[k], MI[k], e), d(ME[k + 1], MI[k + 1], e), d(ME[k + 1], MI[k + 1], f), d(ME[k], MI[k], f)], .3, SOLO, 'relva')
    r = random.Random(8); bm = bmesh.new()                               # relva
    for i in range(3600):
        k = r.choices(range(4), (480, 575, 310, 640))[0]; t = r.random(); p, q = d(ME[k], ME[k + 1], t), d(MI[k], MI[k + 1], t); x, y = d(p, q, r.uniform(.03, .97)); h, g, w = r.uniform(.035, .085), r.uniform(0, 6.28), r.uniform(.0025, .004); v = Vector((r.gauss(0, .02), r.gauss(0, .02), h)); u = Vector((math.cos(g) * w, math.sin(g) * w, 0)); p = Vector((x / 100, -y / 100, SOLO - .003)); bm.faces.new([bm.verts.new(q) for q in (p - u, p + u, p + v)])
    novo('relvado', bm, 'folha'); plantas()
    for x in (81.4, 337.7, 606.4, 875.3): caixa('pilar', x - 7.5, x + 7.5, -50.5, -35.5, SOLO - .05 if x < 100 else -.02, 2.61, 'bronze', .003, 1)
    com(_vira('n', 271.5, 14.5, 0), caixa_ac, 110, 2, {}, (0,), 62)       # caixa de ocultação da máquina exterior: proposta, no projeto está à vista
    mobiliario_exterior()
def envolvente():
    U.envolvente()
    for o in GRUPOS['longe']: o.matrix_world = Matrix.Translation((-3, 0, 0)) @ o.matrix_world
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
def luz(sc, sol=(24, 232)): _u(); V.VAOS = VAOS; V.eixo_vao = eixo_vao; V.luz(sc, sol)      # fachada a norte: o sol ilumina a paisagem e não entra em casa
DIA = dict(sol=3.2, ceu=4.0, tom=(1.17, .97, .77))
def reforcos(): return [(eixo_vao(f, a, l) @ Matrix.Translation((l / 200, .50, 1.2)) @ Matrix.Rotation(math.radians(90), 4, 'X'), l / 100, e) for (f, a, l, *_), e in zip(VAOS, (52, 26))]
IS_LUZ = ((690, 750),)
SONDAS = {'sala': (4.55, -5.4, 1.35), 'cozinha': (1.95, -2.6, 1.35), 'entrada': (4.9, -7.3, 1.35), 'corredor': (6.15, -6.44, 1.35), 'quarto': (7.0, -4.6, 1.35), 'is1': (6.9, -7.5, 1.35)}
NAV = (0.4, -9.1, 8.8, 8.2); INI = (5.05, -7.5); FORA = (5.0, 1.6, 1.5)
CAMS_EXTRA = []
CHEGADAS = {'Sala': (4.55, -5.5), 'Cozinha': (1.95, -2.7), 'Entrada': (5.05, -7.5), 'Quarto': (6.6, -4.9), 'IS': (6.75, -7.5)}
def tapar():
    """envolvente opaca só para o cálculo: caixa exterior menos os vãos, e o miolo dos caixilhos"""
    bm = bmesh.new()
    def cx(x0, x1, y0, y1, z0, z1, M=I4):
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = M @ Vector(((x0 + (v.co.x + .5) * (x1 - x0)) / 100, -(y0 + (v.co.y + .5) * (y1 - y0)) / 100, z0 + (v.co.z + .5) * (z1 - z0)))
    A_, B_ = 57, 894; Z = (-.3, 2.6); cx(A_, B_, 80.5, 896, 2.425, 2.6); cx(A_, B_, 80.5, 896, -.3, -.02); cx(A_, 78, 82, 455, *Z); cx(A_, 112, 82, 158, *Z); cx(A_, 248, 424, 455, *Z); cx(A_, 248, 424, 896, *Z); cx(874, B_, 82, 896, *Z); cx(A_, B_, 893, 899, *Z); p = A_
    for a, l in (*((a + 5, l - 10) for _, a, l, *_ in VAOS), (B_, 0)):
        cx(p, a, 80.5, 91, *Z)
        if l: cx(a, a + l, 80.5, 91, 2.14, 2.6); cx(a, a + l, 80.5, 91, -.3, -.03)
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
    nova('AREA', 9, R('e', 80.4, 420.8, 28.2, 1.592, 147.5), shape='RECTANGLE', size=.02, size_y=2.19)
    for x, y, v, z in DISCOS:
        nova('POINT', .28, R(v, x, y, 5, z), (1, .80, .58), shadow_soft_size=.012); q = nova('AREA', 6, R(v, x, y, 5.6, z), shape='DISK', size=.33); q.matrix_world = _vira(v, x, y, z) @ T(0, 5.6) @ Matrix.Rotation(math.radians(-90), 4, 'X'); q.visible_camera = False
    for x, y, v in PLP_EXT:
        for s, e in ((1, 26), (-1, 120)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    for x, y, v in PLP_MURO: q = nova('SPOT', 80, R(v, x, y, 6, ZM), spot_size=math.radians(140), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (0, 0, 0)
    for x, y, z, h in LANT: nova('POINT', 45 if h > .12 else 20, (x / 100, -y / 100, z + .022 + h / 2), (1, .80, .58), shadow_soft_size=.03)
    nova('POINT', 58, (MESA[0] / 100, -MESA[1] / 100, 1.72), (1, .85, .68), shadow_soft_size=.15)
    for v, x, y in CAMAS:
        for u in (-93, 93): nova('SPOT', 15, R(v, x, y, 23.5, 1.33, u), (1, .85, .68), spot_size=math.radians(150), spot_blend=.35, shadow_soft_size=.03)
    for x, y, v in ESPELHOS: nova('POINT', 7, R(v, x, y, 9, 2.06), (1, .85, .68), shadow_soft_size=.05)
def interior(x, y):                                                   # divisão de um ponto (cm), para sondas e luz de dia
    if x < 250.4 and y < 421: return 'cozinha'
    if x > 565 and y < 589: return 'quarto'
    if x > 565: return 'corredor' if x < 675.5 and y < 698 else 'is1'
    return 'entrada' if y > 690 else 'sala'
