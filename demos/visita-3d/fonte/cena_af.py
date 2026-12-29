#!/usr/bin/env python3
"""Fração AF (2.14, piso 5, T1), a partir da planta 1:100 do projeto de execução (folha MCL-161, paredes lidas dos vetores do PDF, em cm; x = planta + 760).
Canto poente do piso recuado: quarto a poente, sala com vãos a poente e a sul, terraço a toda a volta. x para nascente, y para sul.
Pontos de luz, interruptores e tomadas segundo o projeto de eletricidade (XR-ELE-400, 440, 500 e 600, piso 5), centrados com os objetos; tetos segundo a ARQ-147 (2,40 m)."""
import bpy, bmesh, math
import cena as J, cena_a as A, cena_y as Y, cena_u as U, cena_v as V, cena_w as WW, cena_ag as AG, pecas_y as P
from cena import caixa, cil, torno, tubo, macio, novo, folhas, puxador, frentes, uv_metros, _vira, GRUPOS, G, MATS, DEF, H
from cena_y import com, poe, T, base, meio, pecas, copia, tira, porta, I4, par, _I, _E, _T, _t as _tom, PADV
from cena_d import janela, roupeiro
from cena_a import loc, pousado
from cena_u import forno
from cena_ag import troca, novas, mesa_ext, sofa_ext
from mathutils import Vector, Matrix
# paleta própria desta fração: linho cru, ocre e azul-petróleo
DEF['sofa_af'] = ((.79, .73, .64), *DEF['sofa_y'][1:]); DEF['ocre'] = ((.56, .345, .095), *DEF['manta'][1:]); DEF['petroleo'] = ((.085, .155, .165), *DEF['manta'][1:]); DEF['quadro_af1'] = (None, 'quadro_af1', 'uv', .85, 0, None)

# ---------------------------------------------------------------- paredes
N0, N1 = 82.1, 94.1; S0, S1, S2 = 976.5, 964.5, 956.5; W0, W1 = 61.2, 73.2; HQ = 2.30
PAR = ((W1, 122.7, N1, 128.6), (122.7, 565.3, N1, 103.6), (W1, 97.7, 398.6, 468.8), (W1, 107.7, 468.8, 618.8), (W1, 97.7, 888.9, 930), (W1, 177.7, 930, S1), (467.8, 576, 930, S1),
 (378.8, 390.8, 103.6, 436.8), (378.8, 390.8, 524.8, 528.8), (107.7, 390.8, 528.8, 558.8), (390.8, 396.3, 373.6, 385.6), (484.3, 555.8, 373.6, 385.6), (553.8, 565.3, 103.6, 373.6), (555.8, 565.3, 373.6, 385.6), (546.3, 555.8, 385.6, 616.1),
 (546.3, 566.5, 616.1, 625.6), (566.5, 596, 616.1, 634.8), (566.5, 596, 724.8, 731.6), (566.5, 576, 731.6, 930))
LIO = ((390.8, 392.3, 103.6, 373.6), (392.3, 552.3, 103.6, 105.1), (552.3, 553.8, 103.6, 373.6), (484.3, 552.3, 372.1, 373.6), (392.3, 396.3, 372.1, 373.6))      # cerâmico Specks
# eixo, origem, vão, espessura, dobradiça, lado (ver cena_y): quarto e instalação sanitária, ambas a abrir para dentro, como na planta
PORTAS = (('y', 378.8, 436.8, 88, 12, 'b', 1), ('x', 396.3, 372.1, 88, 13.5, 'a', -1))
# fachada, início, largura, lado da folha de abrir, largura da folha: quarto e sala a poente, sala a sul
VAOS = (('w', 128.6, 270, -1, 100), ('w', 618.8, 270.1, -1, 100), ('s', 177.7, 290.1, -1, 100))
def eixo_vao(f, a, l): return _vira('w', W1, a, 0) if f == 'w' else _vira('s', a, S1, 0)
def arquitetura():
    G[0] = 'casca'; p = lambda *a, z0=-.01, z1=H + .01, m='parede': caixa('parede', *a, z0, z1, m)
    for r in PAR: p(*r)
    for r in LIO: p(*r, m='specks')
    for r in ((378.8, 390.8, 436.8, 524.8), (396.3, 484.3, 373.6, 385.6), (566.5, 596, 634.8, 724.8)): p(*r, z0=2.12)
    p(396.3, 484.3, 372.1, 373.6, z0=2.12, m='specks')
    for f, a, l, *_ in VAOS: p(*((W1, W1 + 8, a, a + l) if f == 'w' else (a, a + l, S2, S1)), z0=PADV)
    caixa('teto', 60, 598, 82, 977, H, H + .12, 'teto')
    for r in ((60, 385, 82, 545), (385, 598, 379, 545), (390.8, 598, 545, 678.7), (60, 598, 678.7, 977)): caixa('soalho', *r, -.1, 0, 'soalho')
    caixa('flow', 385, 560, 82, 379, -.1, 0, 'specks'); caixa('grescoz', 60, 390.8, 545, 678.7, -.1, 0, 'flowstone')      # 60 cm à frente dos armários, como na planta do piso 5
    G[0] = 'fixo'
    # rodapés 70 x 12 mm: (vira a, coordenada da face, início, fim)
    for v, c, a, b in (('s',103.6,122.7,378.8),('e',122.7,103.6,128.6),('s',128.6,81.2,123.9),('n',398.6,81.2,98.9),('e',97.7,398.6,468.8),('w',378.8,103.6,430.8),('n',528.8,289.2,377.6),
                       ('e',390.8,386.8,430.8),('e',390.8,530.8,558.8),('s',625.6,547,566.5),('w',566.5,625.6,628.9),
                       ('s',618.8,81.2,107.7),('n',888.9,81.2,98.9),('e',97.7,888.9,930),('n',930,97.7,178.9),('e',177.7,930,956.5),('w',467.8,930,956.5),('n',930,466.6,566.5),('w',566.5,731.1,930)):
        if b - a < 1: continue
        t = 1.2; caixa('rodape', *{'e': (c, c + t, a, b), 'w': (c - t, c, a, b), 's': (a, b, c, c + t), 'n': (a, b, c - t, c)}[v], 0, .07, 'lacado', .002, 1)
    for e, x, y, l, es, d, s in PORTAS: com(T(x, y) if e == 'x' else Matrix.Translation(((x + es) / 100, -y / 100, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), porta, l, es, d, s)
    for f, a, l, k, xm in VAOS: com(eixo_vao(f, a, l), janela, l, k, xm)
    n = {q: len(v) for q, v in GRUPOS.items()}; com(_vira('w', 566.5, 634.8, 0) @ Matrix.Translation((.902, 0, 0)) @ Matrix.Diagonal((-1, 1, 1, 1)), Y.entrada)      # porta de entrada em espelho: dobradiça a norte, puxador a sul
    for q, v in GRUPOS.items():
        for o in v[n.get(q, 0):]: o.data.flip_normals()

# ---------------------------------------------------------------- cozinha e roupeiros
TT = 2.392; XC = (60.2, 119.2, 178, 222.9, 283.1)
def bancada():
    """COZ 10, parede norte da sala; local: x de poente (107,7) para nascente: forno com placa, máquina de loiça, lava-loiça, armário de 45 e coluna do frigorífico. Sem micro-ondas, como na planta"""
    G[0] = 'fixo'; g = 'greige'; L = 57.5; F = 59; fo, ml, ll, W, Z = XC; a, b, c, d = 125, 172, 9, 49
    caixa('rodacoz', .05, Z - 1.9, 0, 49, 0, .1, g)
    for r in ((.1, a - 1, 0, 54, .1, .868), (b + 1, W - .1, 0, 54, .1, .868), (a - 1, b + 1, 0, 54, .1, .66), (a - 1, b + 1, 0, c - 1, .66, .868), (a - 1, b + 1, d + 1, 54, .66, .868)): caixa('fundo', *r, 'junta')
    frentes(0, fo, L, .1, .27, [], 'carvalho'); forno(0, fo, .275, .86, L)
    for p, q, x in ((fo, ml, (fo + ml) / 2), (ml, ll, ml + 6), (ll, W, W - 6)): frentes(p, q, L, .1, .868, [], 'carvalho'); puxador(x, L, .80, 0, 1)
    for r in ((0, a, 0, F), (b, W, 0, F), (a, b, 0, c), (a, b, d, F)): caixa('tampo', *r, .868, .888, 'pedra')
    caixa('backsplash', 0, W, 0, 1.2, .888, 1.60, 'pedra'); caixa('backsplash', 0, 1.2, 1.2, F, .888, 1.60, 'pedra'); caixa('placa', 2, 58.6, 5, 55, .888, .8925, 'preto', .002, 2)
    for r in ((a, b, c, c + .4), (a, b, d - .4, d), (a, a + .4, c, d), (b - .4, b, c, d)): caixa('cuba', *r, .70, .886, 'inox')
    e = (a + b) / 2; caixa('cuba', a, b, c, d, .696, .702, 'inox'); torno('ralo', e, 29, [(.001, .7035), (.035, .7035), (.042, .7025)], 'cromado', 32)
    x, y = e / 100, -.052; cil('tor', e, 5.2, .888, .90, .026, 'cromado', bisel=.003); tubo('tor', [(x, y, .89), (x, y, 1.12), (x, y, 1.27), (x, y - .05, 1.315), (x, y - .13, 1.315), (x, y - .185, 1.27), (x, y - .19, 1.17)], .0115, 'cromado', res=16); tubo('tor', [(x + .02, y, .955), (x + .075, y, .985)], .007, 'cromado', suave=False)
    caixa('corpos', .1, W - .1, 0, 32.8, 1.60, TT, g); frentes(0, W, 34.8, 1.60, TT, [fo, ml, ll], g)
    for x in (fo - 6, fo + 6, ll - 6, ll + 6): puxador(x, 34.8, 1.665, 0, 1)
    caixa('exaustor', .4, fo - .4, 2.5, 37.3, 1.572, 1.60, 'inox', .002, 1); caixa('led', 3, W - 3, 27.5, 29, 1.594, 1.5995, 'luz')
    caixa('corpo', W, Z - 1.9, 0, 55.2, .1, TT, g); caixa('corpo', Z - 1.9, Z, 0, 55.2, 0, TT, g); frentes(W, Z, L, .1, .88, [], g); frentes(W, Z, L, .88, 2.02, [], g); frentes(W, Z, L, 2.02, TT, [], g)
    for z in (.80, .97): puxador(W + 6, L, z, 0, 1)
def cozinha(): com(_vira('s', 107.7, 558.8, 0), bancada)
def roupeiros():
    com(_vira('n', 288, 528.8, 0), roupeiro, 180.2, 60, [60, 120], (54, 114, 126), 2.392)                                   # quarto, em toda a parede sul até à porta
    com(_vira('w', 546.3, 387.2, 0), roupeiro, 236.8, 60, [59.2, 118.4, 177.6], (54.2, 64.2, 172.6, 182.6), 2.392)         # corredor: bomba de calor, a norte, e quadro elétrico com máquina de lavar roupa, a sul
    G[0] = 'fixo'; caixa('roupl', 486.4, 546.3, 624.05, 625.6, 0, TT, 'greige')

# ---------------------------------------------------------------- instalação sanitária (peças da J)
LAVS = (('w', 552.3, 322.5, -39.6, 40.4),); ESPELHOS = [(x, y, v) for v, x, y, *_ in LAVS]
WCS = (('w', 552.3, 249, -30),); DUCHES = (('w', 552.3, 150),); TOALHEIROS = (('e', 392.3, 240),)
def sanitarias():
    L = pecas(J.sanitaria); N = lambda *n: [o for o in L if base(o) in n]; s = .776
    lav = N('lav', 'valv', 'torlav', 'espelho', 'esparo', 'aplq', 'aplql', 'frasco', 'frascot', 'copo'); wc = N('sanita', 'tampo_s', 'placac', 'placab'); rolo = N('rolo', 'rolop'); du = N('ralol', 'braco', 'chuv', 'term', 'mang', 'mchuv')
    Ml = Matrix.Translation((-5.75, s, 0)); Mw = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-6.365, 2.424, 0)); Md = Matrix.Translation((-7.30, s, 0))
    for v, x, y, x0, x1 in LAVS: M = _vira(v, x, y, 0); poe(M @ Ml, copia(lav)); com(M, Y.movel_is, x0, x1, (x0 + x1) / 2)
    for v, x, y, dr in WCS: M = _vira(v, x, y, 0); poe(M @ Mw, copia(wc)); poe(M @ T(dr, 0) @ Mw, copia(rolo))
    for v, x, y in DUCHES: poe(_vira(v, x, y, 0) @ Md, copia(du))
    tira(L); com(_vira('s', 392.3, 195.8, 0), Y.resguardo, 160)
    for v, x, y in TOALHEIROS: com(_vira(v, x, y, 0), P.toalheiro, 1)

# ---------------------------------------------------------------- eletricidade e AVAC (projeto: MCL-161, fração 2.14)
COZ = ((170, 655), (282, 655))                              # focos da cozinha: proposta, como nas outras frações
FOCOS = (*((x, y, 18, H) for x, y in COZ), (442, 447, 18, H), (442, 565, 18, H), (148, 434, 20, H), (242, 434, 20, H), (336, 434, 20, H), (476, 240, 18, H), (476, 329, 18, H))
MESA = (184, 780); SOFA = (306, 802); MC = (464, 802); MOVEL = 802; PAPEL = (0, 0); APT = (195, -100, -232)
SOBRE = 2.08; DISCOS = [(566.5, 892, 'w', 1.62), (137.7, 930, 'n', SOBRE)]      # projeto: (547, 861), centrado entre a televisão e o canto; (142, 920), por cima do quadro. O ponto de teto por cima do sofá não entra (só para os proprietários)
CAMAS = (('w', 378.8, 253.7),); ESPELHO = 433
PLP_EXT = ((315, N0, 'n'), (122, S0, 's'), (518, S0, 's'), (W0, 508, 'w')); PAVIM = None
UIS = (('s', 166, 103.6, 'UI 2.14.1'), ('w', 566.5, 802, 'UI 2.14.2')); UI_Z = J.UI_Z
_V = 'Comutador: luzes do terraço.'; _A = 'Comutador duplo: candeeiro da mesa e aplique.'; _B = 'Comutador duplo: aplique da sala.'
APARELHOS = [      # os que no projeto calham atrás do quadro, do espelho e do roupeiro (172, 910; 94, 878; 94, 389; 497, 396) passam para o conjunto livre mais próximo
    ('i2', 566.5, 741, 1.10, 'w', _I, _B), ('i2', 566.5, 741, 1.171, 'w', _I, _A), ('e', 566.5, 741, 1.242, 'w', _E, 'Comando local do estore da sala, vão poente.'), ('e', 566.5, 741, 1.029, 'w', _E, 'Comando local do estore da sala, vão sul.'), *par(566.5, 741, .30, 'w', 1, _tom, 'y'),
    *par(566.5, MOVEL, .62, 'w', 3, 'Conjunto de três tomadas Schuko, para a televisão.', 'y'),
    ('i2', 483, 930, 1.10, 'n', _I, _B), ('i2', 490.1, 930, 1.10, 'n', _I, _A), ('i1', 497.2, 930, 1.10, 'n', _I, _V), *par(535, 930, .30, 'n', 1, _tom, 'x'),
    ('i1', 318, 560, 1.10, 's', _I, 'Interruptor: luz da bancada.'), *par(199, 560, 1.10, 's', 2, 'Conjunto de duas tomadas Schuko na bancada, IP21.', 'x'),
    ('i1', 390.8, 411, 1.10, 'e', _I, 'Comutador: focos do corredor.'), ('i2', 390.8, 411, 1.171, 'e', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), ('i1', 390.8, 544.8, 1.10, 'e', _I, 'Comutador: focos do corredor.'), *par(390.8, 544.8, .30, 'e', 1, _tom, 'y'),
    ('i2', 378.8, 421, 1.10, 'w', _I, 'Comutador duplo: focos e apliques do quarto.'), ('e', 378.8, 421, 1.171, 'w', _E, 'Comando local do estore do quarto.'), ('i1', 378.8, 421, 1.242, 'w', _I, _V), *par(378.8, 421, .30, 'w', 1, _tom, 'y'), *par(157, 103.6, .30, 's', 1, _tom, 'x'),
    *par(529, 372.1, 1.10, 'n', 1, 'Tomada Schuko junto ao lavatório.', 'x')]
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
def mesa4():
    """mesa redonda de 90 cm com quatro cadeiras, como na planta, e candeeiro de papel; na origem"""
    torno('mj', 0, 0, [(.001, .715), (.435, .715), (.447, .722), (.45, .733), (.447, .744), (.438, .75), (.001, .75)], 'madeira', 112); torno('mjp', 0, 0, [(.001, 0), (.215, 0), (.22, .006), (.16, .10), (.115, .30), (.115, .45), (.17, .64), (.24, .715), (.001, .715)], 'madeira', 80)
    for a in (45, 135, 225, 315): a = math.radians(a); Y.cadeira_m(55 * math.sin(a), 55 * math.cos(a), a)
    torno('jarra', -6, -4, [(.001, .753), (.05, .753), (.070, .79), (.072, .85), (.048, .91), (.032, .93), (.036, .955), (.030, .955), (.027, .93), (.001, .92)], 'petroleo', 56); folhas('ramagem', (-.06, .04, 1.07), 330, .22, .32, .05)
    torno('prato', 17, 13, [(.001, .753), (.10, .753), (.14, .775), (.142, .781), (.10, .762), (.001, .76)], 'nogueira', 56)
    for a, d, h in ((.3, .042, 0), (2.4, .042, 0), (4.5, .042, 0), (1.2, .005, .055)): torno('fruta', 17 + 100 * d * math.cos(a), 13 + 100 * d * math.sin(a), [(.001, 0), (.02, .003), (.034, .018), (.038, .036), (.034, .055), (.02, .068), (.001, .071)], 'laranja', 28, .762 + h)
    p = []
    for i in range(73): t = math.pi * (i / 72 - .5) * .97; p.append((.28 * math.cos(t)**.72 + .045 - .0025 * (i % 2), 1.72 + .125 * math.sin(t)))
    torno('cand', 0, 0, p, 'papel', 80); tubo('cabo', [(0, 0, 1.53), (0, 0, 1.98)], .006, 'preto', suave=False); tubo('cabo', [(0, 0, 1.98), (0, 0, H)], .0028, 'preto', suave=False); cil('floreta', 0, 0, H - .03, H, .055, 'preto', bisel=.004); torno('lamp', 0, 0, [(.001, 1.67), (.03, 1.68), (.045, 1.72), (.03, 1.76), (.001, 1.77)], 'luz', 24)
def mobiliario():
    L = pecas(J.mobiliario); G[0] = 'movel'
    cl = [o for o in L if meio(o)[0] > 500 and meio(o)[1] > 490 and base(o) not in ('cortina', 'calha', 'painel', 'painelt', 'ap', 'apa', 'apf', 'apt', 'apo')]
    Y.cama(cl, *CAMAS[0], {'terracota': 'ocre', 'manta': 'areia'}, (P.mesa_latao, P.mesa_latao))
    # zona de estar: sofá de dois lugares e meio como na planta, de costas para a mesa e de frente para a televisão
    s = novas(WW.sofa, 0, 0); poe(T(*SOFA), s); troca(s, {'sofa': 'sofa_af', 'tabaco': 'ocre', 'azeitona': 'petroleo'})
    caixa('tapete', 366, 520, SOFA[1] - 106, SOFA[1] + 108, 0, .024, 'tapete_v', .011, 4); troca(novas(V.mesa_japandi, *MC, 23, 46), {'salva': 'ocre'})
    # móvel suspenso e televisão, centrados com a máquina de ar condicionado
    a0, a1 = MOVEL - 53, MOVEL + 53; w = 566.5; o = caixa('mbaixo', w - 35.9, w - .2, a0, a1, .20, .50, 'madeira', .002, 1); o['veio'] = 1
    for i in range(2): o = caixa('mbaixof', w - 37.9, w - 35.9, a0 + 53 * i + .15, a0 + 53 * i + 52.85, .202, .498, 'madeira', .0015, 1); o['veio'] = 1; o['desl'] = i * .8
    caixa('tv', w - 4.3, w - .3, MOVEL - 30, MOVEL + 30, .85, 1.25, 'preto'); caixa('tv', w - 6.5, w - 4.1, MOVEL - 52, MOVEL + 52, .74, 1.33, 'preto', .002, 1); caixa('tve', w - 6.7, w - 6.4, MOVEL - 51.4, MOVEL + 51.4, .748, 1.322, 'ecra')
    caixa('liv', w - 28, w - 8, a1 - 36, a1 - 8, .501, .52, 'livro2', .002, 1); caixa('liv', w - 26, w - 9, a1 - 34, a1 - 10, .52, .536, 'papel', .002, 1); torno('taca', w - 18, a1 - 22, [(.001, .537), (.03, .537), (.058, .566), (.062, .588), (.058, .588), (.05, .57), (.001, .545)], 'ocre', 40)
    poe(T(*MESA), novas(mesa4))
    # quadro alto pousado no chão, no troço opaco entre os dois vãos da sala; no quarto, espelho da mesma família junto à janela
    troca(novas(pousado, _vira('n', 137.7, 928.7, 0) @ Matrix.Diagonal((.56, 1, .84, 1))), {'quadro2': 'quadro_af1'}); pousado(_vira('e', 99, ESPELHO, 0) @ Matrix.Diagonal((.50, 1, .84, 1)), True)
    # cozinha: apontamentos da J, ao longo da bancada
    K = _vira('s', 107.7, 558.8, 0); c = [o for o in L if meio(o)[1] < 110 and meio(o)[0] < 480 and meio(o)[2] > .8]
    for o in copia(c): q = meio(o)[0]; poe(K @ (T(APT[0] - 100, -76.5) if q < 170 else T(APT[1] - 90, -76.5) if q > 370 else T(APT[2], -76.5)), [o])
    tira(L); G[0] = 'movel'
    # véus de teto a chão; na sala, com cortinado em linho nas pontas
    for M, F, C in ((_vira('n', 467.8, 930, 0), ((22, 112), (194, 250)), ((-8, 20), (252, 276))), (_vira('e', 107.7, 888.9, 0), ((24, 116),), ((-6, 22),)), (_vira('e', 97.7, 398.6, 0), ((2, 24), (70, 160), (240, 267)), ())):
        for p, q in C: troca(novas(com, M, Y.veus, p, q, 8), {'veu': 'cortina'})
        for p, q in F: com(M, Y.veus, p, q, 8)
        com(M, lambda: caixa('calha', min(p for p, _ in (*F, *C)) - .9, max(q for _, q in (*F, *C)) + .9, 5.5, 10.5, 2.385, 2.40, 'branco'))

# ---------------------------------------------------------------- terraço e envolvente
def mobiliario_exterior():
    """zona de estar no terraço poente, em frente ao troço opaco entre o quarto e a sala; provisório até chegarem as peças do cliente"""
    n0 = len(GRUPOS['fora']); sofa_ext(0, 0, 0); poe(_vira('w', 4, 508, 0), GRUPOS['fora'][n0:]); A.poltrona_ext(-108, 392, math.radians(35)); A.poltrona_ext(-108, 624, math.radians(145)); mesa_ext(-92, 508, .36, .34); mesa_ext(-138, 560, .22, .44)
    torno('taca', -92, 504, [(.001, .341), (.05, .341), (.095, .372), (.10, .40), (.094, .40), (.085, .376), (.001, .352)], 'petroleo', 40)
    A.oliveira(-170, 1190)
    for o in GRUPOS['fora'][n0:]: o.data.transform(Matrix.Translation((0, 0, -.02)) @ o.matrix_world); o.matrix_world = I4.copy()
def exterior():
    """piso recuado, no canto poente: terraço em L e a norte, com lajetas 50 x 50, guarda de 1,10 m no limite das lajetas, faixa de godo até ao bordo da cobertura de baixo e pala a toda a volta (ver cena_ag). O desenho da guarda é ilustrativo"""
    G[0] = 'fora'; X0, X1 = -235, 2400; GN, GS = -224, 1266
    caixa('lajes', 9, 3503, -16, 1074, 2.61, 3.00, 'betao'); caixa('lajes', -395, X1, -377, 1380, -.36, -.075, 'betao')
    caixa('murete', X0 - 6, X0 + 6, GN, GS, -.075, .04, 'betao'); caixa('godo', -381, X0 - 6, -363, 1366, -.075, -.03, 'creme'); caixa('corrimao', X0 - 2.5, X0 + 2.5, GN, GS, 1.06, 1.08, 'bronze', .002, 1); caixa('corrimao', X0 - 1, X0 + 1, GN, GS, .07, .09, 'bronze'); caixa('murete', -395, -381, -377, 1380, -.075, .10, 'betao'); k = GN + 5
    while k < GS: caixa('balaustres', X0 - .75, X0 + .75, k - .75, k + .75, .09, 1.06, 'bronze'); k += 11
    for xa, xb, a, b in ((X0 + 7, W0, GN + 7, GS - 7), (W0, X1, GN + 7, N0), (W0, X1, S0, GS - 7)):      # poente, norte e sul
        bm = bmesh.new(); nx, ny = max(1, round((xb - xa) / 50)), round((b - a) / 50); w, h = (xb - xa) / nx, (b - a) / ny
        for i in range(nx):
            for j in range(ny): x, y = (xa + i * w + .25) / 100, -(a + j * h + .25) / 100; bm.faces.new([bm.verts.new(p) for p in ((x, y, -.02), (x, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y, -.02))])
        novo('lajetas', bm, 'betao')
    for y, a, b in ((GN, -363, GN - 6), (GS, GS + 6, 1366)):
        caixa('murete', X0, X1, y - 6, y + 6, -.075, .04, 'betao'); caixa('godo', X0, X1, a, b, -.075, -.03, 'creme'); caixa('corrimao', X0, X1, y - 2.5, y + 2.5, 1.06, 1.08, 'bronze', .002, 1); caixa('corrimao', X0, X1, y - 1, y + 1, .07, .09, 'bronze'); k = X0 + 5
        while k < X1: caixa('balaustres', k - .75, k + .75, y - .75, y + .75, .09, 1.06, 'bronze'); k += 11
    for y0, y1 in ((-377, -363), (1366, 1380)): caixa('murete', X0, X1, y0, y1, -.075, .10, 'betao')
    caixa('fach', W0, X1, N0, N1, -.075, 2.61, 'betao')
    f, a, l, *_ = VAOS[2]; caixa('fach', W0, a + 5, S1, S0, -.075, 2.61, 'betao'); caixa('fach', a + 5, a + l - 5, S1, S0, 2.13, 2.61, 'betao'); caixa('fach', a + l - 5, X1, S1, S0, -.075, 2.61, 'betao'); p = N1
    for f, a, l, *_ in VAOS[:2]: caixa('fach', W0, W1, p, a + 6, -.075, 2.61, 'betao'); caixa('fach', W0, W1, a + 6, a + l - 5, 2.13, 2.61, 'betao'); p = a + l - 5
    caixa('fach', W0, W1, p, S1, -.075, 2.61, 'betao')
    caixa('fach', 566, 864, 37, N0, -.075, 2.61, 'betao'); caixa('fach', 566, 789, S0, 1010, -.075, 2.61, 'betao')      # corpo das escadas
    AG.separacoes(760)
    mobiliario_exterior()
def envolvente(): AG.envolvente()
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
def luz(sc, sol=(24, 234)): _u(); V.VAOS = VAOS; V.eixo_vao = eixo_vao; V.luz(sc, sol)       # sol de meio da tarde: entra pelo vão sul e, de lado, pelos vãos a poente
DIA = dict(sol=2.4, ceu=2.2, tom=(1.10, .98, .85))
def reforcos(): return [(eixo_vao(f, a, l) @ Matrix.Translation((l / 200, .50, 1.2)) @ Matrix.Rotation(math.radians(90), 4, 'X'), l / 100, e) for (f, a, l, *_), e in zip(VAOS, (12, 12, 12))]
IS_LUZ = ((472, 270),)
SONDAS = {'sala': (4.5, -7.2, 1.35), 'cozinha': (2.6, -6.6, 1.35), 'hall': (4.4, -4.9, 1.35), 'quarto': (2.3, -4.2, 1.35), 'is1': (4.7, -2.7, 1.35)}
NAV = (0.5, -9.8, 5.5, 9.0); INI = (4.9, -6.7); FORA = (3.2, -7.0, 1.5)
CHEGADAS = {'Sala': (4.5, -6.75), 'Cozinha': (2.6, -6.6), 'Entrada': (4.9, -6.7), 'Corredor': (4.4, -4.9), 'Quarto': (2.3, -4.2), 'IS': (4.7, -2.6)}
def tapar():
    """envolvente opaca só para o cálculo: caixa exterior menos os vãos, e o miolo dos caixilhos"""
    bm = bmesh.new()
    def cx(x0, x1, y0, y1, z0, z1, M=I4):
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = M @ Vector(((x0 + (v.co.x + .5) * (x1 - x0)) / 100, -(y0 + (v.co.y + .5) * (y1 - y0)) / 100, z0 + (v.co.z + .5) * (z1 - z0)))
    Z = (-.3, 2.6); cx(W0, 599, 82, 977, 2.425, 2.6); cx(W0, 599, 82, 977, -.3, -.02); cx(W0, 566, 84, 93, *Z); cx(557, 565, 84, 620, *Z); cx(557, 599, 617.5, 624, *Z); cx(591, 599, 617.5, 745, *Z); cx(568, 599, 733, 745, *Z); cx(568, 576, 733, 975, *Z)
    for f, c in (('w', (63.2, 72)), ('s', (965.6, 974.5))):
        q = lambda a, b, z0, z1: cx(*((*c, a, b) if f == 'w' else (a, b, *c)), z0, z1); p, fim = (84, 975) if f == 'w' else (W0, 576)
        for a, l in (*((a + 5, l - 10) for g, a, l, *_ in VAOS if g == f), (fim, 0)):
            q(p, a, *Z)
            if l: q(a, a + l, 2.14, 2.6); q(a, a + l, -.3, -.03)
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
    nova('AREA', 9, R('s', 107.7, 558.8, 28.2, 1.592, 111.5), shape='RECTANGLE', size=2.16, size_y=.02)
    for x, y, v, z in DISCOS:
        nova('POINT', .28, R(v, x, y, 5, z), (1, .80, .58), shadow_soft_size=.012); q = nova('AREA', 6, R(v, x, y, 5.6, z), shape='DISK', size=.33); q.matrix_world = _vira(v, x, y, z) @ T(0, 5.6) @ Matrix.Rotation(math.radians(-90), 4, 'X'); q.visible_camera = False
    for x, y, v in PLP_EXT:
        for s, e in ((1, 8), (-1, 22)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    nova('POINT', 52, (MESA[0] / 100, -MESA[1] / 100, 1.72), (1, .85, .68), shadow_soft_size=.15)
    for v, x, y in CAMAS:
        for u in (-93, 93): nova('SPOT', 15, R(v, x, y, 23.5, 1.33, u), (1, .85, .68), spot_size=math.radians(150), spot_blend=.35, shadow_soft_size=.03)
    for x, y, v in ESPELHOS: nova('POINT', 7, R(v, x, y, 9, 2.06), (1, .85, .68), shadow_soft_size=.05)
def interior(x, y):                                                   # divisão de um ponto (cm), para sondas e luz de dia
    if y < 543 and x < 384.8: return 'quarto'
    if y < 379: return 'is1'
    if y < 612 and x > 391: return 'hall'
    return 'cozinha' if y < 679 and x < 391 else 'sala'
