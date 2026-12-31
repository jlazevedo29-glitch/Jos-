#!/usr/bin/env python3
"""Fração I (T2 a norte, piso 1, com terraço de 79 m2; fração 2.2 do projeto).
Parte do texto de cena_u.py e muda só o que o projeto tem de diferente (ARQ-103 e vetores das folhas ELE-401, 441, 501 e 601 e MCL-161 do piso 1):
roupeiro da entrada (ARM 13) ao lado da instalação sanitária comum, parede sul da sala direita, porta de correr VI 04 entre a sala e o corredor,
instalações sanitárias SAN 03 e SAN 02 e terraço fechado por floreiras em vez da varanda. Terraço e mobiliário exterior com as peças da G."""
import os
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cena_u.py'); _s = open(_f).read()
def _t(a, b, n=1):
    global _s; assert _s.count(a) == n, (_s.count(a), a); _s = _s.replace(a, b)
# paredes e cerâmicos
_t('S1 = (887.6, 1164.5, 644.1, 802.2); S2 = (1192.9,', 'S1 = (946.6, 1174.1, 644.1, 802.2); S2 = (1202.7,')
_t('(479.7, 666, 861, 891), (666, 886.1, 802.2, 891)', '(479.7, 489, 861, 891), (489, 945.1, 808.5, 891), (933.2, 945.1, 642.6, 808.5)')
_t('(873.9, 886.1, 584.9, 802.2)', '(873.9, 886.1, 584.9, 642.6)'); _t('(886.1, 949.2, 582.5, 629.4), (886.1, 1025.4, 629.4, 642.6), (1113.4, 1166, 629.4, 642.6)', '(886.1, 946.2, 582.5, 629.4), (886.1, 1030.5, 629.4, 642.6), (1118.5, 1166, 629.4, 642.6)')
_t('(1166, 1191.4, 620.1, 803.7), (886.1, 1458.1, 803.7, 816)', '(1166, 1201.2, 620.1, 642.6), (1175.6, 1201.2, 642.6, 803.7), (945.1, 1458.1, 803.7, 816)')
_t('(886.1, 887.6, 642.6, 803.7), (1164.5, 1166, 642.6, 803.7), (887.6, 1025.4, 642.6, 644.1), (1113.4, 1164.5, 642.6, 644.1), (887.6, 1164.5, 802.2, 803.7)', '(945.1, 946.6, 642.6, 803.7), (1174.1, 1175.6, 642.6, 803.7), (946.6, 1030.5, 642.6, 644.1), (1118.5, 1174.1, 642.6, 644.1), (946.6, 1174.1, 802.2, 803.7)')
_t('(1191.4, 1192.9, 620.1, 803.7)', '(1201.2, 1202.7, 620.1, 803.7)'); _t('(1192.9, 1258.2, 620.1, 621.6)', '(1202.7, 1258.2, 620.1, 621.6)'); _t('(1192.9, 1456.6, 802.2, 803.7)', '(1202.7, 1456.6, 802.2, 803.7)')
_t("PORTAS = (('y', 873.9, 496.9, 88, 12.2, 'a', -1), ", 'PORTAS = ('); _t("('x', 1025.4, 629.4, 88, 14.7", "('x', 1030.5, 629.4, 88, 14.7")
_t('for r in ((873.9, 886.1, 496.9, 584.9), (1074.1', 'p(873.9, 886.1, 496.9, 584.9, z0=HQ)\n    for r in ((1074.1'); _t('(1025.4, 1113.4, 629.4, 642.6)', '(1030.5, 1118.5, 629.4, 642.6)'); _t('p(1025.4, 1113.4, 642.6, 644.1', 'p(1030.5, 1118.5, 642.6, 644.1')
_t('(370.1, 880, 805, 891), (880, 1172, 80, 636)', '(370.1, 880, 805, 891), (880, 939, 636, 812), (880, 1172, 80, 636)'); _t('(880, 1178.7, 636, 816), (1178.7, 1497, 614, 816)', '(939, 1172, 636, 816), (1172, 1188.4, 625, 816), (1188.4, 1497, 614, 816)')
_t('def arquitetura():', '''HQ = 2.30
def correr():
    """VI 04 entre a sala e o corredor: folha lacada de correr pelo lado da sala, do chão ao teto, com calha embutida e puxador entalhado. Aqui aberta, recolhida para norte.
    Local: x para norte, a partir do lado sul do vão; y para nascente, 0 na face da sala"""
    q = dict(m='lacado', bisel=.002, seg=1); a, b, y0, y1 = 0, 88, 0, 12.2
    for r in ((a - 6, a), (b, b + 6)): caixa('guarn', *r, y0 - 1.5, y0, 0, 2.398, **q); caixa('guarn', *r, y1, y1 + 1.5, 0, 2.398, **q)
    for y in ((y0 - 1.5, y0), (y1, y1 + 1.5)): caixa('guarn', a, b, *y, HQ, 2.398, **q)
    for r in ((a, a + 3), (b - 3, b)): caixa('aro', *r, y0, y1, 0, HQ, 'lacado')
    caixa('aro', a + 3, b - 3, y0, y1, HQ - .02, HQ, 'lacado'); caixa('calhap', a - 6, b + 88, y0 - 6, y0 - 3.3, 2.3965, 2.41, 'junta')
    x0, x1, z0, z1 = b - 1, b + 87, .008, 2.394; c, d, e, f = x0 + 7, x0 + 11, .95, 1.17; u, v = y0 - 6.8, y0 - 2.5; caixa('folha', x0, x1, u + 1.4, v, z0, z1, 'lacado')      # rasgo do puxador: 4 x 22 cm, 1,4 cm de fundo
    for r in ((x0, c, z0, z1), (d, x1, z0, z1), (c, d, z0, e), (c, d, f, z1)): caixa('folha', r[0], r[1], u, u + 1.4, r[2], r[3], 'lacado')
    caixa('puxent', c, d, u + 1.15, u + 1.4, e, f, 'inox')
def arquitetura():''')
_t('    for f, a, l, k, xm in VAOS: com(eixo_vao(f, a, l), janela, l, k, xm)', '''    com(Matrix.Translation((8.739, -5.849, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), correr)
    for f, a, l, k, xm in VAOS: com(eixo_vao(f, a, l), janela, l, k, xm)''')
# rodapés
_t("('w',873.9,590.9,802.2),('n',802.2,667,873.9)", "('w',873.9,590.9,642.4),('n',808.5,489,873.9),('w',489,807.3,861)"); _t("('n',861,485.7,513)", "('n',861,485.7,487.8)")
_t("('n',629.4,949.2,1019.4),('n',629.4,1119.4,1166),('n',582.5,887,949.2),('e',949.2,582.5,629.4)", "('n',629.4,946.2,1024.5),('n',629.4,1124.5,1166),('n',582.5,887.6,946.2),('e',946.2,582.5,629.4)")
# roupeiro da entrada (ARM 13): quadro elétrico, telecomunicações e máquina de lavar roupa
_t("com(_vira('n', 665.9, 861, 0), roupeiro, 152.7, 59.3, [50.9, 101.8], (45.9, 55.9, 106.8), 2.392)", "com(_vira('w', 933.1, 642.7, 0), roupeiro, 165.7, 59.3, [41.4, 82.8, 124.3], (36.4, 46.4, 119.3, 129.3), 2.392)")
_t("((511.4, 513.2, 800.2, 804, 0, 2.398), (665.9, 667.7, 800.2, 804, 0, 2.398), (513.2, 665.9, 800.2, 804, 2.392, 2.3985))", "((872, 875.8, 640.8, 642.6, 0, 2.398), (872, 875.8, 642.6, 808.4, 2.392, 2.3985))")
# instalações sanitárias
_t("(('n', 1053, 802.2, -111.4, 53.4), ('n', 1302, 802.2, -55.8, 109))", "(('n', 1080, 802.2, -94, 48.5), ('n', 1251, 802.2, -96.6, 48.2))")
_t("WCS = (('w', 1164.5, 683, 34), ('e', 1192.9, 662, -34)); DUCHES = (('n', 932.8, 802.2)", "WCS = (('w', 1174.1, 684, 34), ('e', 1202.7, 660, -34)); DUCHES = (('n', 986.8, 802.2)")
_t("TOALHEIROS = (('w', 1164.5, 729), ('e', 1192.9, 714))", "TOALHEIROS = (('w', 1174.1, 730), ('e', 1202.7, 714))"); _t("com(_vira('w', 978.2, 644.1, 0), Y.resguardo", "com(_vira('w', 1027.5, 644.1, 0), Y.resguardo"); _t('zip(LAVS, (-52, -6))', 'zip(LAVS, (-40, -40))')
# eletricidade e AVAC
_t('(1053, 722, 18, H), (1130, 722, 18, H), (1218, 711, 18, H), (1302, 711, 18, H)', '(1080, 722, 18, H), (1142, 722, 18, H), (1251, 711, 18, H), (1322, 711, 18, H)')
_t('MOVEL = 330', 'MOVEL = 312'); _t("(690, 802.2, 'n', 1.75), (850, 802.2, 'n', 1.75)", "(561, 808.5, 'n', 1.75), (761, 808.5, 'n', 1.75)")
for _k in '123': _t('UI 2.8.' + _k, 'UI 2.2.' + _k)
_t("('i2', 873.9, 446, 1.10, 'w', _I, 'Comutador duplo: apliques e ponto de teto da zona de estar, este deixado por equipar.'), ('i2', 873.9, 453.1, 1.10, 'w', _I, 'Comutador duplo: apliques e candeeiro da mesa.')", "('i2', 873.9, 604, 1.10, 'w', _I, 'Comutador duplo: apliques e ponto de teto da zona de estar, este deixado por equipar. No projeto calha atrás da porta de correr aberta.'), ('i2', 873.9, 611.1, 1.10, 'w', _I, 'Comutador duplo: apliques e candeeiro da mesa. No projeto calha atrás da porta de correr aberta.')")
_t("('i2', 513.2, 826, 1.10, 'w'", "('i2', 503, 808.5, 1.10, 'n'"); _t("('e', 513.2, 833.1, 1.10, 'w'", "('e', 510.1, 808.5, 1.10, 'n'"); _t("('e', 513.2, 840.2, 1.10, 'w'", "('e', 517.2, 808.5, 1.10, 'n'")
_t("*par(681, 802.2, .30, 'n', 2, 'Conjunto de duas tomadas Schuko, junto ao roupeiro: no projeto calham atrás dele.', 'x')", "*par(661, 808.5, .30, 'n', 2, 'Conjunto de duas tomadas Schuko.', 'x')")
for _k in ("873.9, 131, 1.10, 'w'", "973, 124.4, 1.10, 's'", "1458.1, 150, 1.10, 'w'"): _t(f"('i1', {_k}, _I, 'Comutador: luzes da varanda.')", f"('i2', {_k}, _I, 'Comutador duplo: luzes do terraço, em dois circuitos.')")
_t("('i2', 1008, 629.4", "('i2', 1013, 629.4"); _t("*par(980, 629.4", "*par(985, 629.4")
_t("*par(1164.5, 780", "*par(1174.1, 780"); _t("*par(1164.5, 729", "*par(1174.1, 730"); _t("*par(1192.9, 780", "*par(1202.7, 780"); _t("*par(1192.9, 714", "*par(1202.7, 714")
# cálculo da luz e circulação
_t('IS_LUZ = ((1060, 725)', 'IS_LUZ = ((1088, 725)'); _t("'is1': (10.6, -7.2, 1.35)", "'is1': (10.85, -7.2, 1.35)"); _t("'IS': (10.4, -7.0)", "'IS': (10.75, -7.05)")
_t('    if x < 880: return', '    if x < 880 or x < 939 and y > 636: return'); _t("'is2' if x > 1178 else", "'is2' if x > 1188.4 else")
exec(compile(_s, _f, 'exec'), globals())
import random
import cena_g as TG
from cena_ag import sofa_ext, mesa_ext, caixa_ac

# ---------------------------------------------------------------- pontos de luz do terraço
PLP_MURO = ((128.6, -215.6, 'e'), (1466.2, -215.6, 'w')); ZM = TG.ZM
_eletrico, _eletricidade, _noturno = eletrico, eletricidade, noturno
def eletrico():
    L = _eletrico(); dp = 'Posição do projeto de eletricidade, centrada com o objeto.'
    for q in L:
        if q[4] == 'Aplique da varanda': q[4] = 'Aplique do terraço'
    for x, y, v in PLP_MURO: a, b = loc(v, x, y, 0, 4); L.append([a / 100, ZM, b / 100, .15, 'Aplique do terraço', 'Ponto de luz na floreira, a iluminar o chão. ' + dp + ' Modelo de luminária ilustrativo.'])
    return L
def eletricidade():
    _eletricidade(); G[0] = 'fora'
    for x, y, v in PLP_MURO: com(_vira(v, x, y, ZM), Y.caixilho, 9, 5, .06, 'bronze')
    G[0] = 'fixo'
def noturno(nova):
    """a noite da U, com o terraço nas intensidades da G"""
    R = lambda v, x, y, d, z: tuple(_vira(v, x, y, z) @ Vector((0, -d / 100, 0))); global PLP_EXT; k = PLP_EXT; PLP_EXT = (); _noturno(nova); PLP_EXT = k
    for x, y, v in PLP_EXT:
        for s, e in ((1, 26), (-1, 120)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    for x, y, v in PLP_MURO: q = nova('SPOT', 80, R(v, x, y, 6, ZM), spot_size=math.radians(140), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (0, 0, 0)
    for x, y, z, h in LANT: nova('POINT', 45 if h > .12 else 20, (x / 100, -y / 100, z + .022 + h / 2), (1, .80, .58), shadow_soft_size=.03)

# ---------------------------------------------------------------- terraço
SOLO, TOPO = TG.SOLO, TG.TOPO
_u = lambda x0, x1, y: ((x0, YN), (x0, y), (x1, y), (x1, YN))
TE, ME, MI, TI = _u(73.6, 1520, -580), _u(86, 1508, -567.9), _u(116, 1478, -528), _u(128.6, 1466.2, -515.8)      # faces das duas paredes das floreiras, de fora para dentro
LANT = ((250, -395, 0, .15), (935, -452, 0, .15), (470, -262, .745, .10))
def plantas():
    r = random.Random(12); M = [((a + c) / 2, (b + d) / 2) for (a, b), (c, d) in zip(ME, MI)]; M[0] = (M[0][0], 60); M[-1] = (M[-1][0], 60)
    S = TG.ao_longo(M, 37, -8, 'BGBBGBGBBG', {'B': .74, 'G': 1.02}, r) + TG.ao_longo(M, 45, 8, 'LGLLBLG', {'B': .46, 'G': .80, 'L': .74}, r)
    TG.canteiro(S); TG.canteiro([('G', 622, 32, .80, 0, .40), ('L', 616, 38, .55, 0, .40), ('L', 630, 24, .55, 0, .40)])
def espreguicadeira(x, y):
    """espreguiçadeira de exterior, 66 x 196 cm, com encosto levantado: estrutura à cor bronze e colchão em tecido claro; cabeceira a norte"""
    n0 = len(GRUPOS[G[0]]); t = lambda *p: tubo('pext', p, .012, 'bronze', suave=False); a = .32; k = math.radians(38); L = .70
    for s in (-1, 1):
        t((s * a, .30, .27), (s * a, -.98, .27))
        for yy in (.62, -.86): t((s * a, yy, .27), (s * a, yy, 0))
        t((s * a, .30, .27), (s * a, .98, .27)); t((s * a, .28, .28), (s * a, .28 + L * math.cos(k), .28 + L * math.sin(k))); t((s * a * .9, .70, .27), (s * a * .9, .66, .57))
    for yy in (-.98, -.5, 0, .30, .98): t((-a, yy, .27), (a, yy, .27))
    t((-a, .28 + L * math.cos(k), .28 + L * math.sin(k)), (a, .28 + L * math.cos(k), .28 + L * math.sin(k))); macio('aext', -31, 31, -27, 98, .285, .365, 'linho', .03, .006)
    m0 = len(GRUPOS[G[0]]); macio('aext', -31, 31, -72, 0, .005, .085, 'linho', .03, .006); macio('aext', -22, 22, -70, -50, .085, .155, 'salvia', .03, .010)
    poe(Matrix.Translation((0, .28, .28)) @ Matrix.Rotation(k, 4, 'X'), GRUPOS[G[0]][m0:]); poe(T(x, y), GRUPOS[G[0]][n0:])
from cena_a import macio
def mobiliario_exterior():
    """refeições em frente ao primeiro vão da sala, estar em frente ao segundo e duas espreguiçadeiras em frente à suite, com as peças da G"""
    n0 = len(GRUPOS['fora']); x, y = 430, -262; TG.mesa_jantar_ext(x, y, 120)
    for u in (-76, 0, 76): TG.cadeira_ext(x + u, y - 57, 0); TG.cadeira_ext(x + u, y + 57, math.pi)
    for q in (-1, 1): TG.cadeira_ext(x + q * 143, y, q * math.pi / 2)
    torno('jarraext', x - 8, y, [(.001, .746), (.055, .746), (.085, .79), (.088, .85), (.055, .90), (.05, .92), (.044, .92), (.05, .89), (.001, .86)], 'salvia', 48); folhas('ramagem', ((x - 8) / 100, -y / 100, 1.05), 260, .22, .22, .045, 'oliva')
    x, y = 795, -366; caixa('tapext', x - 115, x + 115, y - 108, y + 108, 0, .012, 'tapete_v', .005, 2); sofa_ext(x, y - 78, 0); A.poltrona_ext(x - 47, y + 82, math.radians(188)); A.poltrona_ext(x + 47, y + 82, math.radians(172)); mesa_ext(x, y, .34, .34); mesa_ext(x + 100, y - 80, .19, .46)
    torno('taca', x - 9, y - 4, [(.001, .341), (.05, .341), (.095, .372), (.10, .40), (.094, .40), (.085, .376), (.001, .352)], 'salvia', 40)
    for u in (-52, 52): espreguicadeira(1222 + u, -330)
    mesa_ext(1222, -368, .19, .40); A.oliveira(205, -432); A.oliveira(1388, -432)
    for q in LANT: TG.lanterna(*q)
    torno('potoext', 622, 32, [(.001, 0), (.17, 0), (.185, .012), (.225, .38), (.225, .44), (.205, .44), (.20, .405), (.001, .405)], 'ardosia', 64); torno('terra', 622, 32, [(.001, .41), (.20, .408)], 'terra', 40)
    for o in GRUPOS['fora'][n0:]:                                        # ramos das oliveiras: só se veem de dentro de casa, a mais de 4 m
        if o['mat'] == 'ramo': J.modif(o, 'DECIMATE', ratio=.35); J.aplicar(o)
    for o in GRUPOS['fora'][n0:]: o.data.transform(Matrix.Translation((0, 0, -.02)) @ o.matrix_world); o.matrix_world = I4.copy()
def exterior():
    """piso 1, lado norte: terraço em lajetas 50 x 50 fechado nos três lados por floreiras em betão com 1,10 m, em peças de 2 m com junta de 10 mm, como na G. A varanda do piso de cima cobre os primeiros 1,35 m"""
    G[0] = 'fora'; X0, X1 = -200, 1800; pol = TG.poligono
    caixa('lajes', X0, X1, -56, 92, 2.61, 2.86, 'betao'); caixa('lajes', TE[0][0], TE[-1][0], TE[1][1], 92, -.36, -.075, 'betao')
    bm = bmesh.new()                                                     # lajetas, a partir do canto nascente
    for i in range(28):
        for j in range(13):
            x, y = TI[-1][0] - i * 50, YN - j * 50; x0, y0 = max(x - 49.75, TI[0][0]), max(y - 49.75, TI[1][1])
            if x - x0 > 1 and y - y0 > 1: bm.faces.new([bm.verts.new((a / 100, -b / 100, -.02)) for a, b in ((x0, y - .25), (x - .25, y - .25), (x - .25, y0), (x0, y0))])
    novo('lajetas', bm, 'betao'); b = [X0]; c = (YN, YP)
    for a, l, z in ((VC[0], VC[1], VC[2]), *((a, l, 0) for _, a, l, *_ in VAOS)):
        b += [a + 5, a + l - 5]; caixa('fach', a + 5, a + l - 5, *c, 2.13, 2.61, 'betao')
        if z: caixa('fach', a + 5, a + l - 5, *c, -.075, z - .02, 'betao')
    for p, q in zip(b[::2], [*b[1::2], X1]): caixa('fach', p, q, *c, -.075, 2.61, 'betao')
    for a, b in ((TE, ME), (MI, TI)):                                    # paredes de 12 cm, em peças
        for k in range(3):
            L = math.hypot(TE[k + 1][0] - TE[k][0], TE[k + 1][1] - TE[k][1]); n = max(1, round(L / 199)); I = lambda P, t: (P[k][0] + t * (P[k + 1][0] - P[k][0]), P[k][1] + t * (P[k + 1][1] - P[k][1])); j = .5 / L
            for i in range(n): t0, t1 = i / n + (j if i else 0), (i + 1) / n - (j if i < n - 1 else 0); pol('muro', [I(a, t0), I(a, t1), I(b, t1), I(b, t0)], -.35, TOPO, 'betao')
    d = lambda P, Q, u: (P[0] + u * (Q[0] - P[0]), P[1] + u * (Q[1] - P[1]))
    for k in range(3): e, f = -.01, 1.01; pol('solo', [d(ME[k], MI[k], e), d(ME[k + 1], MI[k + 1], e), d(ME[k + 1], MI[k + 1], f), d(ME[k], MI[k], f)], .3, SOLO, 'relva')
    r = random.Random(8); bm = bmesh.new()                               # relva
    for i in range(4800):
        k = r.choices(range(3), (645, 1420, 645))[0]; t = r.random(); p, q = d(ME[k], ME[k + 1], t), d(MI[k], MI[k + 1], t); x, y = d(p, q, r.uniform(.03, .97)); h, g, w = r.uniform(.035, .085), r.uniform(0, 6.28), r.uniform(.0025, .004); v = Vector((r.gauss(0, .02), r.gauss(0, .02), h)); u = Vector((math.cos(g) * w, math.sin(g) * w, 0)); p = Vector((x / 100, -y / 100, SOLO - .003)); bm.faces.new([bm.verts.new(q) for q in (p - u, p + u, p + v)])
    novo('relvado', bm, 'folha'); plantas()
    for x in (66, 365, 661, 955, 1250, 1544): caixa('pilar', x - 7.5, x + 7.5, -52.4, -37.4, -.02, 2.61, 'bronze', .003, 1)
    com(_vira('n', 281, 14.5, 0), caixa_ac, 110, 2, {}, (0,), 62)         # caixa de ocultação da máquina exterior UE 2.2: proposta, no projeto está à vista
    mobiliario_exterior()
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
