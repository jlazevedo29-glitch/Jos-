#!/usr/bin/env python3
"""Fração H (T1 a sul e poente, piso 1; fração 2.3 do projeto), a partir da planta ARQ-103 e da planta de tetos ARQ-143 (paredes lidas dos vetores do DWG, em cm).
x para nascente, y para sul; face interior da parede poente em x = 100,4 e da parede norte em y = 100,1. Mobiliário nas posições da ARQ-103, com a sala toda no eixo x = 345."""
import bpy, bmesh, math
import cena as J, cena_y as Y, cena_u as U, cena_v as V, pecas_y as P
from cena import caixa, cil, torno, tubo, novo, ramos, folhas, puxador, frentes, uv_metros, _vira, GRUPOS, G, MATS, DEF, H
from cena_y import com, poe, T, base, meio, pecas, copia, tira, porta, I4, par, _c, _I, _E, _T, _t as _tom, PADV
from cena_d import janela, roupeiro
from cena_a import loc, pousado
from cena_u import forno
from cena_ag import troca, novas
from mathutils import Vector, Matrix
# paleta própria desta fração: bouclé natural, ameixa e rosa-seco
DEF['sofa_h'] = ((.77, .69, .60), *DEF['sofa_y'][1:]); DEF['ameixa'] = ((.170, .062, .070), *DEF['manta'][1:]); DEF['rosa'] = ((.58, .375, .31), *DEF['manta'][1:]); DEF['travertino'] = ((.93, .86, .76), 'estremoz', (.9, .9), .55, 0, None); DEF['quadro_h1'] = (None, 'quadro_h1', 'uv', .85, 0, None)

# ---------------------------------------------------------------- paredes
YI, YP, YN = 611.4, 620.9, 632.9
PAR = ((60, 100.4, 60, YP), (100.4, 430.8, 60, 100.1), (430.8, 478.9, 60, 130.1), (568.9, 576.9, 60, 130.1), (576.9, 1096, 60, 132.1), (576.9, 588.9, 132.1, 191.6), (576.9, 588.9, 279.6, 283.1), (870.8, 1096, 132.1, 328.1),
 (576.9, 648.9, 283.1, 295.1), (636.9, 648.9, 295.1, 482.1), (576.9, 648.9, 482.1, 494.1), (648.9, 1096, 328.1, 340.1), (576.9, 588.9, 494.1, 494.4), (576.9, 588.9, 582.4, YP), (588.9, 706.9, 585.2, YP), (1065.8, 1096, 340.1, 585.2),
 (937.4, 1096, 585.2, YP), (886.9, 937.4, 610.2, YP), (60, 160.4, 580.1, YP), (340.4, 396.9, 595.2, YP))
LIO = ((590.4, 869.3, 132.1, 133.6), (588.9, 590.4, 132.1, 191.6), (588.9, 590.4, 279.6, 283.1), (590.4, 650.4, 281.6, 283.1), (648.9, 650.4, 283.1, 328.1), (650.4, 869.3, 326.6, 328.1), (869.3, 870.8, 132.1, 328.1))      # cerâmico Specks
# eixo, origem, vão, espessura, dobradiça, lado (ver cena_y): SAN 15 e quarto, ambas a abrir para dentro
PORTAS = (('y', 576.9, 191.6, 88, 13.5, 'a', -1), ('y', 576.9, 494.4, 88, 12, 'b', -1))
# fachada, início, largura, folha de abrir (-1 a poente, 1 a nascente), largura da folha: três VE 03
VAOS = (('s', 160.4, 180, -1, 78), ('s', 396.9, 180, 1, 78), ('s', 706.9, 180, -1, 78))
def eixo_vao(f, a, l): return _vira('s', a, YP, 0)
def arquitetura():
    G[0] = 'casca'; p = lambda *a, z0=-.01, z1=H + .01, m='parede': caixa('parede', *a, z0, z1, m)
    for r in PAR: p(*r)
    for r in LIO: p(*r, m='specks')
    for r in ((576.9, 588.9, 191.6, 279.6), (576.9, 588.9, 494.4, 582.4), (478.9, 568.9, 60, 130.1)): p(*r, z0=2.12)
    p(588.9, 590.4, 191.6, 279.6, z0=2.12, m='specks')
    for _, a, l, *_ in VAOS: p(a, a + l, YI, YP, z0=PADV)
    caixa('teto', 60, 1096, 60, 632, H, H + .12, 'teto')
    for r in ((220.4, 583, 60, 632), (583, 649, 289, 632), (649, 1096, 334, 632)): caixa('soalho', *r, -.1, 0, 'soalho')
    for r in ((583, 649, 60, 289), (649, 1096, 60, 334)): caixa('flow', *r, -.1, 0, 'specks')
    caixa('grescoz', 60, 220.4, 60, 632, -.1, 0, 'flowstone')            # faixa de 60 cm à frente dos armários, como na ARQ-103
    G[0] = 'fixo'
    # rodapés 70 x 12 mm: (vira a, coordenada da face, início, fim)
    for v, c, a, b in (('s',100.1,160.4,430.8),('w',430.8,100.1,130.1),('s',130.1,430.8,472.9),('w',576.9,130.1,185.6),('w',576.9,285.6,291.3),('w',576.9,485.9,488.4),('w',576.9,588.4,609),('n',595.2,340.4,396.9),('e',396.9,595.2,609),('w',340.4,595.2,609),('e',160.4,580.1,609),
                       ('s',494.1,590.4,648.9),('e',648.9,340.1,494.1),('s',340.1,648.9,1005.6),('n',585.2,590.4,706.9),('e',706.9,585.2,609),('w',937.4,585.2,610.2),('n',610.2,888,937.4),('n',585.2,937.4,1005.6)):
        t = 1.2; caixa('rodape', *{'e': (c, c + t, a, b), 'w': (c - t, c, a, b), 's': (a, b, c, c + t), 'n': (a, b, c - t, c)}[v], 0, .07, 'lacado', .002, 1)
    for e, x, y, l, es, d, s in PORTAS: com(T(x, y) if e == 'x' else Matrix.Translation(((x + es) / 100, -y / 100, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), porta, l, es, d, s)
    for f, a, l, k, xm in VAOS: com(eixo_vao(f, a, l), janela, l, k, xm)
    com(_vira('s', 478.9, 130.1, 0), Y.entrada)                          # dobradiça a nascente, puxador a poente

# ---------------------------------------------------------------- cozinha e roupeiros
TT = 2.392; XC = (60, 120, 180, 240); WB = 300
def bancada():
    """COZ 07, parede poente; local: x de sul (y = 580,1) para norte: armário, forno com placa, gavetas, lava-loiça e máquina de loiça. O exaustor fica centrado com a placa"""
    G[0] = 'fixo'; g = 'greige'; W = WB; L = 59.5; F = 60.5; ar, fo, ga, ll = XC; a, b, c, d = 187, 233, 10, 49
    caixa('rodacoz', .05, W, 0, 51, 0, .1, g)
    for r in ((.1, a - 1, 0, 56, .1, .868), (b + 1, W - .1, 0, 56, .1, .868), (a - 1, b + 1, 0, 56, .1, .66), (a - 1, b + 1, 0, c - 1, .66, .868), (a - 1, b + 1, d + 1, 56, .66, .868)): caixa('fundo', *r, 'junta')
    frentes(ar, fo, L, .1, .27, [], 'carvalho'); forno(ar, fo, .275, .86, L)
    for z0, z1 in ((.1, .36), (.36, .62), (.62, .868)): frentes(fo, ga, L, z0, z1, [], 'carvalho'); puxador((fo + ga) / 2, L, (z0 + z1) / 2, 0, 1)
    for p, q, x in ((0, ar, ar - 6), (ga, ll, ll - 6), (ll, W, ll + 6)): frentes(p, q, L, .1, .868, [], 'carvalho'); puxador(x, L, .80, 0, 1)
    for r in ((0, a, 0, F), (b, W, 0, F), (a, b, 0, c), (a, b, d, F)): caixa('tampo', *r, .868, .888, 'pedra')
    caixa('backsplash', 0, W, 0, 1.2, .888, 1.60, 'pedra'); caixa('backsplash', 0, 1.2, 1.2, F, .888, 1.60, 'pedra'); caixa('placa', ar + 1, fo - 1, 5, 55.5, .888, .8925, 'preto', .002, 2)
    for r in ((a, b, c, c + .4), (a, b, d - .4, d), (a, a + .4, c, d), (b - .4, b, c, d)): caixa('cuba', *r, .70, .886, 'inox')
    e = (a + b) / 2; caixa('cuba', a, b, c, d, .696, .702, 'inox'); torno('ralo', e, 29, [(.001, .7035), (.035, .7035), (.042, .7025)], 'cromado', 32)
    x, y = e / 100, -.055; cil('tor', e, 5.5, .888, .90, .026, 'cromado', bisel=.003); tubo('tor', [(x, y, .89), (x, y, 1.12), (x, y, 1.27), (x, y - .05, 1.315), (x, y - .13, 1.315), (x, y - .185, 1.27), (x, y - .19, 1.17)], .0115, 'cromado', res=16); tubo('tor', [(x + .02, y, .955), (x + .075, y, .985)], .007, 'cromado', suave=False)
    caixa('corpos', .1, W - .1, 0, 32.8, 1.60, TT, g); frentes(0, W, 34.8, 1.60, TT, [ar, fo, ga, ll], g)
    for x in (ar - 6, fo - 6, ga - 6, ga + 6, ll + 6): puxador(x, 34.8, 1.665, 0, 1)
    caixa('exaustor', ar + .4, fo - .4, 2.5, 37.3, 1.572, 1.60, 'inox', .002, 1); caixa('led', 3, W - 3, 27.5, 29, 1.594, 1.5995, 'luz')
def colunas():
    """três colunas altas; local: x de sul (y = 280,1) para norte: despenseiro, frigorífico encastrado e bomba de calor (sem micro-ondas, a pedido do cliente)"""
    G[0] = 'fixo'; g = 'greige'; L = 59.5; a, b, W = 60, 120, 180; caixa('rodacoz', .1, W, 0, 51, 0, .1, g); caixa('corpo', .1, W, 0, 57.2, .1, TT, g)
    for p, q, x in ((0, a, a - 6), (a, b, a + 6), (b, W, b + 6)):
        frentes(p, q, L, .1, .88, [], g); frentes(p, q, L, .88, 2.02, [], g); frentes(p, q, L, 2.02, TT, [], g)
        for z in (.80, .97): puxador(x, L, z, 0, 1)
def cozinha(): com(_vira('e', 100.4, 580.1, 0), bancada); com(_vira('e', 100.4, 280.1, 0), colunas)
def roupeiros():
    com(_vira('w', 636.9, 296.9, 0), roupeiro, 183.4, 58.2, [45.85, 91.7, 137.55], (40.85, 50.85, 132.55, 142.55), 2.392)      # sala: quadro elétrico e máquina de lavar roupa
    for r in ((575.1, 579, 295.1, 296.9, 0, 2.398), (575.1, 579, 480.3, 482.1, 0, 2.398), (575.1, 579, 296.9, 480.3, 2.392, 2.3985)): caixa('aroroup', *r, 'carvalho')
    com(_vira('w', 1065.8, 340.2, 0), roupeiro, 244.9, 60, [61.2, 122.45, 183.7], (56.2, 66.2, 178.7, 188.7), 2.392)            # quarto
    com(_vira('s', 590.5, 133.6, 0), roupeiro, 59.9, 56, [], (), 2.392)                                                          # instalação sanitária: torre de lavandaria, abertura por toque

# ---------------------------------------------------------------- instalação sanitária (peças da J)
LAVS = (('n', 705.4, 326.6, -54.9, 54.9),); ESPELHOS = [(x, y, v) for v, x, y, *_ in LAVS]
WCS = (('s', 697.6, 133.6, 31),); DUCHES = (('n', 824.3, 326.6),)
TOALHEIROS = (('s', 697.6, 133.6),); ZT = .40                         # por cima da sanita: no ponto do projeto só há 30 cm até à torre de lavandaria
def sanitarias():
    L = pecas(J.sanitaria); N = lambda *n: [o for o in L if base(o) in n]; s = .776
    lav = N('lav', 'valv', 'torlav', 'espelho', 'esparo', 'aplq', 'aplql', 'frasco', 'frascot', 'copo'); wc = N('sanita', 'tampo_s', 'placac', 'placab'); rolo = N('rolo', 'rolop'); du = N('ralol', 'braco', 'chuv', 'term', 'mang', 'mchuv'); toa = N('toalha')
    Ml = Matrix.Translation((-5.75, s, 0)); Mw = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-6.365, 2.424, 0)); Md = Matrix.Translation((-7.30, s, 0)); prof = I4
    for v, x, y, x0, x1 in LAVS:
        M = _vira(v, x, y, 0); poe(M @ T(0, -1.5) @ Ml, copia([o for o in lav if base(o) in ('lav', 'valv', 'torlav')])); poe(M @ Ml, copia([o for o in lav if base(o) not in ('lav', 'valv', 'torlav')])); com(M @ prof, Y.movel_is, x0, x1, (x0 + x1) / 2); poe(M @ prof @ T(-6, 0) @ Ml, copia(toa))
    for v, x, y, dr in WCS: M = _vira(v, x, y, 0); poe(M @ Mw, copia(wc)); poe(M @ T(dr, 0) @ Mw, copia(rolo))
    for v, x, y in DUCHES: poe(_vira(v, x, y, 0) @ Md, copia(du))
    tira(L); com(_vira('e', 779.3, 326.5, 0), Y.resguardo, 192.8)
    for v, x, y in TOALHEIROS: com(_vira(v, x, y, ZT), P.toalheiro, 1)

# ---------------------------------------------------------------- eletricidade e AVAC (projeto 1697, fração 2.3 do piso 1: ELE-401, 441, 501 e 601; UI: MCL-161)
# pontos centrados com os objetos, a pedido do cliente
FOCOS = ((967.3, 401.3, 20, H), (967.3, 524.1, 20, H), (635, 236, 18, H), (705.4, 236, 18, H), (190.4, 190, 18, H), (190.4, 370, 18, H), (190.4, 490, 18, H))
EIXO = 345; MESA = (EIXO, 514); SOFA = (EIXO, 404); MC = (EIXO, 226); TETO = (EIXO, 226); QUADRO = 211; PAPEL = (0, 0); APT = (122, -130, 27); SOBRE = 2.08
DISCOS = [(QUADRO, 100.1, 's', SOBRE), (368.65, 595.2, 'n', 1.75)]
CAMAS = (('s', 835.7, 340.1),)
PLP_EXT = ((368.65, YN, 's'), (672.3, YN, 's')); PAVIM = None
UIS = (('e', 648.9, 415, 'UI 2.3.1'), ('s', EIXO, 100.1, 'UI 2.3.2')); UI_Z = J.UI_Z
_V = 'Comutador: luzes da varanda.'; _A = 'Comutador duplo: aplique do quadro e candeeiro da zona de estar.'; _B = 'Comutador duplo: aplique e candeeiro da mesa.'
APARELHOS = [
    ('i2', 441.2, 130.1, 1.10, 's', _I, _A), ('i2', 448.3, 130.1, 1.10, 's', _I, _B), ('e', 455.4, 130.1, 1.10, 's', _E, 'Comando local do estore da sala, a poente.'), ('e', 462.5, 130.1, 1.10, 's', _E, 'Comando local do estore da sala, a nascente.'), *par(451.85, 130.1, .30, 's', 1, _tom, 'x'),
    ('i2', 368.65, 595.2, 1.10, 'n', _I, _B), *par(368.65, 595.2, .30, 'n', 2, 'Conjunto de duas tomadas Schuko.', 'x'), ('i1', 576.9, 599.5, 1.10, 'w', _I, _V),
    *par(EIXO, 100.1, .62, 's', 3, 'Conjunto de três tomadas Schuko, para a televisão. Proposta: no projeto estão dentro do roupeiro da sala.', 'x'),
    ('i1', 101.6, 299, 1.10, 'e', _I, 'Interruptor: luz da bancada.'), *par(101.6, 430, 1.10, 'e', 2, 'Conjunto de duas tomadas Schuko na bancada, IP21.', 'y'),
    ('i2', 604, 281.6, 1.10, 'n', _I, 'Comutador de lustre: espelho e focos da instalação sanitária. No projeto fica do lado da sala, onde só há 8 cm de parede livre.'), *par(650.4, 304, 1.10, 'e', 1, 'Tomada Schuko junto ao lavatório.', 'y'),
    ('i2', 610.5, 494.1, 1.10, 's', _I, 'Comutador duplo: apliques de cabeceira e focos do quarto.'), ('e', 617.6, 494.1, 1.10, 's', _E, 'Comando local do estore do quarto.'),
    ('i2', 685.7, 340.1, 1.10, 's', _I, 'Comutador duplo: apliques de cabeceira e focos do quarto.'), *par(648.9, 374, .90, 'e', 2, 'Conjunto de duas tomadas Schuko à secretária. Proposta: ponto a acrescentar ao projeto de eletricidade.', 'y'),
    ('i1', 692, 585.2, 1.10, 'n', _I, _V), *par(692, 585.2, .30, 'n', 1, _tom, 'x'), *par(912, 610.2, .30, 'n', 2, 'Conjunto de duas tomadas Schuko.', 'x')]
CAB = [(tp, *loc(*c, u + (k - .5) * 7.1, 3.6), .78, c[0], tt, tx) for c in CAMAS for u in (-93, 95) for k, tp, tt, tx in ((0, 'i2', _I, 'Comutador duplo: focos e aplique de cabeceira.'), (1, 't', _T, 'Tomada Schuko à cabeceira.'))]
def _u(): U.__dict__.update({k: globals()[k] for k in 'FOCOS DISCOS MESA CAMAS ESPELHOS TOALHEIROS PLP_EXT UIS UI_Z APARELHOS CAB PAPEL'.split()})      # as funções da U passam a ler os pontos desta fração
def eletrico():
    _u(); L = [q for q in U.eletrico() if q[4] != 'Candeeiro de chão']; dp = 'Posição do projeto de eletricidade, centrada com o objeto.'
    for q in L:
        if q[4] == 'Foco de teto': q[5] = 'Foco encastrado no teto falso. Proposta: ponto de luz a acrescentar ao projeto de eletricidade.' if q[0] < 2.3 else 'Foco encastrado no teto falso. ' + dp + ' Modelo de luminária ilustrativo.'
        if q[4] == 'Aplique' and abs(q[1] - SOBRE) < .01: q[5] = q[5].replace(dp, 'Ponto de luz previsto no projeto de eletricidade, centrado por cima do quadro.')
        if q[4] == 'Candeeiro da mesa': q[5] = q[5].replace(dp, 'Ponto de luz previsto no projeto de eletricidade, centrado com a mesa.')
        if q[4] == 'Toalheiro elétrico': q[1] += ZT; q[5] = 'Toalheiro elétrico cromado, 50 x 90 cm. Posição proposta: no ponto do projeto de eletricidade só há 30 cm até à torre de lavandaria. Modelo ilustrativo.'
        if '2.3.2' in q[5]: q[5] = q[5].replace('Posição do projeto de AVAC.', 'Parede do projeto de AVAC, centrada com a televisão.')
    L.append([TETO[0] / 100, 2.24, TETO[1] / 100, .30, 'Candeeiro de teto', 'Candeeiro de papel junto ao teto. Ponto de luz previsto no projeto de eletricidade, centrado com a mesa de centro. Modelo de luminária ilustrativo.'])
    return L
def eletricidade(): _u(); U.eletricidade()

# ---------------------------------------------------------------- mobiliário
def mesa_redonda(x, y):
    """mesa de centro japandi em pedra clara, Ø80 x 33 cm: tampo espesso de aresta boleada sobre três pés cilíndricos recuados, com tabuleiro em nogueira, jarro e livro"""
    torno('mc', x, y, [(.001, .245), (.360, .245), (.383, .252), (.397, .270), (.400, .290), (.396, .309), (.383, .325), (.362, .332), (.001, .332)], 'travertino', 128)
    for k in range(3): a = math.pi / 6 + k * 2 * math.pi / 3; torno('mcp', x + 21 * math.cos(a), y + 21 * math.sin(a), [(.001, .024), (.082, .024), (.088, .030), (.088, .245), (.001, .245)], 'travertino', 64)
    torno('tabuleiro', x - 12, y + 6, [(.001, .3325), (.140, .3325), (.148, .338), (.153, .358), (.147, .358), (.140, .342), (.001, .342)], 'nogueira', 72)
    torno('jarro', x - 16, y + 4, [(.001, .343), (.036, .343), (.056, .373), (.058, .408), (.040, .450), (.022, .466), (.024, .488), (.019, .488), (.001, .458)], 'ameixa', 48); ramos((x - 16) / 100, -(y + 4) / 100, .473, 6, .26, .10, 'areia', .006)
    torno('copo', x - 6, y + 11, [(.001, .343), (.028, .343), (.034, .354), (.035, .403), (.031, .403), (.029, .358), (.001, .354)], 'papel', 36)
    n0 = len(GRUPOS['movel'])
    for k, (w, h, m) in enumerate(((11, 14.5, 'livro2'), (9.5, 13, 'papel'))): caixa('liv', -w, w, -h, h, .3325 + .02 * k, .3515 + .02 * k, m, .0015, 1)
    for o in GRUPOS['movel'][n0:]: poe(T(x + 17, y - 8) @ Matrix.Rotation(math.radians(24), 4, 'Z'), [o])
def mobiliario():
    L = pecas(J.mobiliario); N = lambda *n: [o for o in L if base(o) in n]; G[0] = 'movel'
    cl = [o for o in L if meio(o)[0] > 500 and meio(o)[1] > 490 and base(o) not in ('cortina', 'calha', 'painel', 'painelt', 'ap', 'apa', 'apf', 'apt', 'apo')]
    Y.cama(cl, *CAMAS[0], {'terracota': 'ameixa', 'manta': 'rosa'}, (P.mesa_toro, P.mesa_toro))
    # zona de estar: sofá de três lugares, de costas para a mesa e de frente para a televisão, e mesa de centro redonda em pedra
    s = novas(V.sofa, 0, 0); poe(T(*SOFA) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), s); troca(s, {'sofa': 'sofa_h', 'salva': 'ameixa', 'areia': 'rosa'})
    caixa('tapete', EIXO - 122, EIXO + 116, 164, 376, 0, .024, 'tapete_v', .011, 4); mesa_redonda(*MC)
    # móvel suspenso e televisão na parede norte, por baixo do ar condicionado
    def tv():
        o = caixa('mbaixo', -82.5, 82.5, .2, 37.9, .20, .50, 'madeira', .002, 1); o['veio'] = 1
        for i in range(3): o = caixa('mbaixof', -82.5 + 55 * i + .15, -82.5 + 55 * i + 54.85, 37.9, 39.9, .202, .498, 'madeira', .0015, 1); o['veio'] = 1; o['desl'] = i * .8
        caixa('tv', -40, 40, .3, 4.3, .85, 1.35, 'preto'); caixa('tv', -72.5, 72.5, 4.1, 6.5, .72, 1.535, 'preto', .002, 1); caixa('tve', -71.8, 71.8, 6.4, 6.7, .73, 1.528, 'ecra')
        caixa('liv', -73, -43, 8, 30, .501, .52, 'livro2', .002, 1); caixa('liv', -71, -45, 9, 28, .52, .536, 'papel', .002, 1); torno('taca', -58, 19, [(.001, .537), (.03, .537), (.058, .566), (.062, .588), (.058, .588), (.05, .57), (.001, .545)], 'areia', 40)
    com(_vira('s', EIXO, 100.1, 0), tv)
    # mesa redonda de 100 cm com quatro cadeiras, como na planta
    x, y = MESA; torno('mj', x, y, [(.001, .715), (.485, .715), (.497, .722), (.50, .733), (.497, .744), (.488, .75), (.001, .75)], 'madeira', 112); torno('mjp', x, y, [(.001, 0), (.215, 0), (.22, .006), (.16, .10), (.115, .30), (.115, .45), (.17, .64), (.24, .715), (.001, .715)], 'madeira', 80)
    for a in (45, 135, 225, 315): a = math.radians(a); Y.cadeira_m(x + 64 * math.sin(a), y + 64 * math.cos(a), a)
    torno('jarra', x - 6, y - 4, [(.001, .753), (.05, .753), (.070, .79), (.072, .85), (.048, .91), (.032, .93), (.036, .955), (.030, .955), (.027, .93), (.001, .92)], 'ameixa', 56); folhas('ramagem', ((x - 6) / 100, -(y - 4) / 100, 1.07), 330, .22, .32, .05)
    torno('prato', x + 17, y + 13, [(.001, .753), (.10, .753), (.14, .775), (.142, .781), (.10, .762), (.001, .76)], 'nogueira', 56)
    for a, d, h in ((.3, .042, 0), (2.4, .042, 0), (4.5, .042, 0), (1.2, .005, .055)): torno('fruta', x + 17 + 100 * d * math.cos(a), y + 13 + 100 * d * math.sin(a), [(.001, 0), (.02, .003), (.034, .018), (.038, .036), (.034, .055), (.02, .068), (.001, .071)], 'laranja', 28, .762 + h)
    p = []
    for i in range(73): t = math.pi * (i / 72 - .5) * .97; p.append((.28 * math.cos(t)**.72 + .045 - .0025 * (i % 2), 1.72 + .125 * math.sin(t)))
    torno('cand', x, y, p, 'papel', 80); tubo('cabo', [(x / 100, -y / 100, 1.53), (x / 100, -y / 100, 1.98)], .006, 'preto', suave=False); tubo('cabo', [(x / 100, -y / 100, 1.98), (x / 100, -y / 100, H)], .0028, 'preto', suave=False); cil('floreta', x, y, H - .03, H, .055, 'preto', bisel=.004); torno('lamp', x, y, [(.001, 1.67), (.03, 1.68), (.045, 1.72), (.03, 1.76), (.001, 1.77)], 'luz', 24)
    # candeeiro de papel junto ao teto, a eixo com a mesa de centro
    x, y = TETO; p = [(.27 * math.cos(t)**.6 + .045 - .0025 * (i % 2), 2.235 + .10 * math.sin(t)) for i in range(57) for t in [math.pi * (i / 56 - .5) * .97]]; torno('cand', x, y, p, 'papel', 80); cil('floreta', x, y, 2.33, H, .055, 'preto', bisel=.004); torno('lamp', x, y, [(.001, 2.18), (.03, 2.19), (.045, 2.23), (.03, 2.27), (.001, 2.28)], 'luz', 24)
    # quadro pousado no chão, entre as colunas da cozinha e o móvel da televisão
    troca(novas(pousado, _vira('s', QUADRO, 101.3, 0) @ Matrix.Diagonal((.68, 1, .84, 1))), {'quadro2': 'quadro_h1'})
    # secretária do quarto, na parede poente, como na ARQ-103
    caixa('secr', 650.3, 699, 342, 493, .715, .745, 'madeira', .004, 2)['veio'] = 1
    for sx in (655, 694):
        for sy in (347, 488): J.perna((sx / 100, -sy / 100, .715), (sx / 100, -sy / 100, 0), .017, .012)
    J.cadeira(716, 417.5, math.pi / 2); sec = [o for o in N('port', 'lapis') + [o for o in N('liv') if meio(o)[1] < 480 and meio(o)[0] > 590]]
    poe(T(674, 417.5) @ Matrix.Rotation(-math.pi / 2, 4, 'Z') @ T(-656, -440), copia(sec))
    # cozinha: apontamentos da J, ao longo da bancada
    K = _vira('e', 100.4, 580.1, 0); c = [o for o in L if meio(o)[1] < 110 and meio(o)[0] < 480 and meio(o)[2] > .8]
    for o in copia(c): q = meio(o)[0]; poe(K @ (T(APT[0], -74) if q < 170 else T(APT[1], -74) if q > 370 else T(APT[2], -76.5)), [o])
    tira(L); G[0] = 'movel'
    # véus de teto a chão, dentro dos vãos, recolhidos às pontas; na sala, com linho nas pontas de fora
    for y, a, F, C in ((603, 340.4, ((3, 34),), ((150, 177),)), (603, 576.9, ((146, 177),), ((3, 30),)), (603, 886.9, ((3, 46), (140, 177)), ())):
        M = _vira('n', a, y, 0); n0 = len(GRUPOS['movel'])
        for p, q in C: com(M, Y.veus, p, q, 8)
        for o in GRUPOS['movel'][n0:]: o['mat'] = 'cortina'; o.data.materials.clear(); o.data.materials.append(J.mat('cortina'))
        for p, q in F: com(M, Y.veus, p, q, 8)
        com(M, lambda: caixa('calha', min(p for p, _ in (*F, *C)) - 1, max(q for _, q in (*F, *C)) + 1, 5.5, 10.5, 2.385, 2.40, 'branco'))

# ---------------------------------------------------------------- varanda e envolvente
def exterior():
    """varanda corrida a sul, com 1,08 m: lajetas 50 x 50, guarda de 1,10 m e pilares em aço à cor bronze, tapa-vistas nas duas pontas e máquina exterior em frente à cozinha"""
    G[0] = 'fora'; X0, X1, Y1 = -900, 2100, 735
    caixa('lajes', X0, X1, 0, Y1 + 6, 2.61, 2.86, 'betao'); caixa('lajes', X0, X1, 0, Y1 + 6, -.36, -.075, 'betao')
    bm = bmesh.new(); nx, ny = 60, 2; w, h = (X1 - X0) / nx, (Y1 - YN) / ny
    for i in range(nx):
        for j in range(ny): x, y = (X0 + i * w + .25) / 100, -(YN + j * h + .25) / 100; bm.faces.new([bm.verts.new(p) for p in ((x, y, -.02), (x, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y, -.02))])
    novo('lajetas', bm, 'betao'); b = [X0]; c = (YP, YN)
    for _, a, l, *_ in VAOS: b += [a + 5, a + l - 5]; caixa('fach', a + 5, a + l - 5, *c, 2.13, 2.61, 'betao')
    for p, q in zip(b[::2], [*b[1::2], X1]): caixa('fach', p, q, *c, -.075, 2.61, 'betao')
    caixa('fach', X0, 60, 0, YP, -.075, 2.61, 'betao'); caixa('fach', 1096, X1, 0, YP, -.075, 2.61, 'betao')
    for x in (-724.9, -456, -187.1, 81.7, 337.4, 606, 875.6, 1144, 1413, 1682, 1951): caixa('pilar', x - 7.4, x + 7.4, 706.3, 721.1, -.02, 2.61, 'bronze', .003, 1)
    y = 733; caixa('corrimao', X0, X1, y - 2.5, y + 2.5, 1.06, 1.08, 'bronze', .002, 1); caixa('corrimao', X0, X1, y - 1, y + 1, .06, .08, 'bronze'); k = X0 + 5
    while k < X1: caixa('balaustres', k - .75, k + .75, y - .75, y + .75, .08, 1.06, 'bronze'); k += 11
    n0 = len(GRUPOS['fora']); J.tapavista(0, 1.5, 100); poe(_vira('s', 71, YN, 0), GRUPOS['fora'][n0:]); caixa('fach', 1067.3, 1087.3, YN, 741, -.075, 2.61, 'betao')      # a poente tapa-vistas, a nascente parede
    # unidade exterior UE 2.3
    caixa('ue', 954, 1050, 640, 674, .06, .78, 'branco', .012, 3); caixa('uep', 960, 966, 643, 671, -.02, .06, 'junta'); caixa('uep', 1038, 1044, 643, 671, -.02, .06, 'junta')
    com(_vira('s', 994, 674, 0), lambda: [tubo('ueg', [(r * math.cos(t * math.pi / 16), -.006, .42 + r * math.sin(t * math.pi / 16)) for t in range(33)], .003, 'junta', suave=False) for r in (.06, .12, .18, .24, .29)])
def envolvente():
    V.envolvente()
    for o in GRUPOS['longe']: o.matrix_world = Matrix.Translation((-3, 1.9, 0)) @ o.matrix_world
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
def luz(sc, sol=(24, 212)): _u(); V.VAOS = VAOS; V.eixo_vao = eixo_vao; V.luz(sc, sol)      # fachada a sul, como a V
DIA = V.DIA
def reforcos(): return [(eixo_vao(f, a, l) @ Matrix.Translation((l / 200, .50, 1.2)) @ Matrix.Rotation(math.radians(90), 4, 'X'), l / 100, e) for (f, a, l, *_), e in zip(VAOS, (20, 20, 14))]
IS_LUZ = ((720, 230),)
SONDAS = {'sala': (3.9, -4.1, 1.35), 'entrada': (5.1, -2.2, 1.35), 'cozinha': (1.95, -4.1, 1.35), 'quarto': (7.25, -5.3, 1.35), 'is1': (7.2, -2.25, 1.35)}
NAV = (0.4, -7.6, 10.6, 7.0); INI = (5.2, -2.2); FORA = (4.9, -4.6, 1.5)
CAMS_EXTRA = []
CHEGADAS = {'Sala': (4.95, -3.3), 'Cozinha': (2.05, -4.3), 'Entrada': (5.2, -2.2), 'Quarto': (7.2, -5.35), 'IS': (7.1, -2.4)}
def tapar():
    """envolvente opaca só para o cálculo: caixa exterior menos os vãos, e o miolo dos caixilhos"""
    bm = bmesh.new()
    def cx(x0, x1, y0, y1, z0, z1, M=I4):
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = M @ Vector(((x0 + (v.co.x + .5) * (x1 - x0)) / 100, -(y0 + (v.co.y + .5) * (y1 - y0)) / 100, z0 + (v.co.z + .5) * (z1 - z0)))
    A, B = 60, 1096; cx(A, B, 58, 632, 2.425, 2.6); cx(A, B, 58, 632, -.3, -.02); cx(A, 93, 58, 621, -.3, 2.6); cx(A, B, 56, 93, -.3, 2.6); cx(437, B, 90, 112, -.3, 2.6); cx(582, B, 90, 125, -.3, 2.6); cx(878, B, 90, 321, -.3, 2.6); cx(1073, B, 90, 621, -.3, 2.6); p = A
    for a, l in (*((a + 5, l - 10) for _, a, l, *_ in VAOS), (B, 0)):
        cx(p, a, 621.5, 632, -.3, 2.6)
        if l: cx(a, a + l, 621.5, 632, 2.14, 2.6); cx(a, a + l, 621.5, 632, -.3, -.03)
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
    nova('AREA', 11.5, R('e', 100.4, 580.1, 28.2, 1.592, 150), shape='RECTANGLE', size=.02, size_y=2.92)
    for x, y, v, z in DISCOS:
        nova('POINT', .28, R(v, x, y, 5, z), (1, .80, .58), shadow_soft_size=.012); q = nova('AREA', 6, R(v, x, y, 5.6, z), shape='DISK', size=.33); q.matrix_world = _vira(v, x, y, z) @ T(0, 5.6) @ Matrix.Rotation(math.radians(-90), 4, 'X'); q.visible_camera = False
    for x, y, v in PLP_EXT:
        for s, e in ((1, 8), (-1, 22)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    nova('POINT', 58, (MESA[0] / 100, -MESA[1] / 100, 1.72), (1, .85, .68), shadow_soft_size=.15)
    nova('POINT', 30, (TETO[0] / 100, -TETO[1] / 100, 2.235), (1, .85, .68), shadow_soft_size=.12)
    for v, x, y in CAMAS:
        for u in (-93, 93): nova('SPOT', 15, R(v, x, y, 23.5, 1.33, u), (1, .85, .68), spot_size=math.radians(150), spot_blend=.35, shadow_soft_size=.03)
    for x, y, v in ESPELHOS: nova('POINT', 7, R(v, x, y, 9, 2.06), (1, .85, .68), shadow_soft_size=.05)
def interior(x, y):                                                   # divisão de um ponto (cm), para sondas e luz de dia
    if x < 583: return 'cozinha' if x < 222 else 'entrada' if y < 290 and x > 470 else 'sala'
    return 'is1' if y < 289 or x > 649 and y < 334 else 'quarto'
