#!/usr/bin/env python3
"""Fração M (T3 nascente, piso 1, com terraço em L a norte e a nascente; fração 1.3 do projeto).
Parte do texto de cena_y.py e muda só o que o projeto tem de diferente (ARQ-103, ELE-401, 441, 501 e 601 e MCL-161 do piso 1):
parede entre a suite e o quarto 2 a 10,5 cm mais a norte, com portas, vão e roupeiro a acompanhar; recanto da janela da suite 10 cm mais fundo;
lavandaria com dois armários ao longo da parede poente (a bomba de calor fica dentro do armário); terraço fechado por floreiras em vez da varanda. Exterior com as peças da G e da I."""
import os
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cena_y.py'); _s = open(_f).read()
def _t(a, b, n=1):
    global _s; assert _s.count(a) == n, (_s.count(a), a); _s = _s.replace(a, b)
# lavandaria
_t('(-54.9,88,1285,1294.5),(-54.9,-45.4,1294.5,1565.4),(-45.4,85.5,1555.9,1565.4)', '(-107.4,88,1288.7,1298.2),(-107.4,-97.9,1298.2,1540.4),(-97.9,-77.6,1530.9,1540.4),(-87.1,-77.6,1540.4,1565.4),(-77.6,85.5,1555.9,1565.4)')
_t("caixa('teto', -60,", "caixa('teto', -112,"); _t('(-60,334,1285,1577)', '(-112,334,1285,1577)')
_t("com(_vira('s', -45.3, 1294.5, 0), roupeiro, 130.7, 69.5, [65.3], (60.3, 70.3)) ", "com(_vira('e', -97.9, 1530.8, 0), roupeiro, 232.5, 60, [58.1, 116.2, 174.4], (53.1, 63.1, 169.4, 179.4)) ")
_t("('w',85.5,1366,1436),('e',-45.4,1366,1555.9),('n',1555.9,-45.4,85.5)", "('w',85.5,1298.2,1436),('s',1298.2,-37.5,85.5),('n',1530.9,-77.6,-77.5),('e',-77.6,1531,1555.9),('n',1555.9,-77.6,85.5)")
_t("('n',1530.9,-77.6,-77.5),", '')
# parede suite / quarto 2
_t('(352.5,364.5,547.8,552.3)', '(352.5,364.5,537.3,541.8)'); _t('(352.5,364.5,640.3,644.3)', '(352.5,364.5,629.8,644.3)'); _t('(352.5,391,535.8,547.8)', '(352.5,391,525.3,537.3)'); _t('(375,387,375.8,535.8)', '(375,387,375.8,525.3)')
_t('(479,895.6,535.8,547.8)', '(479,895.6,525.3,537.3)'); _t('(485.4,497.4,547.8,552.3)', '(485.4,497.4,537.3,541.8)'); _t('(485.4,497.4,640.3,850.8)', '(485.4,497.4,629.8,850.8)')
_t('(861.1,870.6,417.1,535.8)', '(861.1,870.6,417.1,525.3)'); _t('(861.1,870.6,777.8,888.3)', '(861.1,870.6,766.2,888.3)'); _t('(870.6,895.6,777.8,787.3)', '(870.6,895.6,766.2,775.7)')
_t("('y',352.5,552.3,", "('y',352.5,541.8,"); _t("('x',391,535.8,", "('x',391,525.3,"); _t("('y',485.4,552.3,", "('y',485.4,541.8,"); _t("('e',547.8,230,1)", "('e',537.3,228.9,1)")
_t('(85,358,541,650),(358,900,541,857),(572,900,76,369),(397,900,369,541)', '(85,358,531,650),(358,900,531,857),(572,900,76,369),(397,900,369,531)'); _t('(85,397,76,541)', '(85,397,76,531)')
_t("com(_vira('n', 861, 535.8, 0), roupeiro", "com(_vira('n', 861, 525.3, 0), roupeiro")
# recanto da janela da suite
_t('(584,681.1,104.3,113.8)', '(584,681.1,114.3,123.8)'); _t('(671.6,681.1,89.3,104.3)', '(671.6,681.1,89.3,114.3)'); _t('p(681.1, 861.1, 98.8, 113.8, z0=PADV)', 'p(681.1, 861.1, 98.8, 123.8, z0=PADV)'); _t('123.8 if a < 600 else 113.8, 0)', '123.8, 0)')
# rodapés
_t("('w',375,123.8,535.8),('n',535.8,352.5,375)", "('w',375,123.8,525.3),('n',525.3,352.5,375)"); _t("('s',113.8,584,681)", "('s',123.8,584,681)"); _t("('w',861.1,417,475),('n',535.8,485,502),('e',387,375.8,535.8)", "('w',861.1,417,465),('n',525.3,485,502),('e',387,375.8,525.3)")
_t("('e',364.5,646.5,700.5)", "('e',364.5,636,700.5)"); _t("('w',485.4,646.5,850.8),('e',497.4,646.5,671),('s',547.8,497.4,861)", "('w',485.4,636,850.8),('e',497.4,636,671),('s',537.3,497.4,861)"); _t("('w',861.1,777.8,850.8)", "('w',861.1,766.2,850.8)")
# eletricidade e AVAC
_t('(444.5, 425, 20, 0), (562, 425, 22, 0), (681.5, 425, 22, 0), (801, 425, 22, 0)', '(444.5, 415, 20, 0), (562, 415, 22, 0), (681.5, 415, 22, 0), (801, 415, 22, 0)'); _t('(588, 596, 20, 0)', '(588, 588, 20, 0)'); _t('(20, 1400, 18, 0), (20, 1490, 18, 0)', '(24, 1364, 18, 0), (24, 1493, 18, 0)'); _t('(20, 1440))', '(24, 1430))')
_t("PLP = ((485.4, 745, 'w'),)", "PLP = ((485.4, 740, 'w'),)"); _t("('i1', 375, 547.8, 1.10, 's'", "('i1', 375, 537.3, 1.10, 's'")
for _a, _b in (('431.5', '425'), ('510', '499.5'), ('502.9', '492.4'), ('517.1', '506.6')): _t(f"375, {_a}, 1.10, 'w'", f"375, {_b}, 1.10, 'w'")
_t("('i2', 492.3, 535.8, 1.10", "('i2', 492.3, 525.3, 1.10"); _t("('e', 492.3, 535.8, z", "('e', 492.3, 525.3, z"); _t('*par(492.3, 535.8,', '*par(492.3, 525.3,'); _t("('i1', 655, 113.8,", "('i1', 655, 123.8,"); _t('*par(690, 547.8,', '*par(690, 537.3,'); _t("('i1', 846, 547.8,", "('i1', 846, 537.3,")
_t("(632.5, 113.8, 's', 'UI 1.9.2', 1), (806, 547.8, 's', 'UI 1.9.3', 1)", "(632.5, 123.8, 's', 'UI 1.3.2', 1), (806, 537.3, 's', 'UI 1.3.3', 1)"); _t("'UI 1.9.1'", "'UI 1.3.1'"); _t("'UI 1.9.4'", "'UI 1.3.4'")
_t('luzes da varanda', 'luzes do terraço', _s.count('luzes da varanda'))
# cálculo da luz e circulação
_t('cx(-60, 906, 78, 1576, 2.425, 2.6); cx(-60, 906, 78, 1576, -.3, -.02)', 'cx(-112, 906, 78, 1576, 2.425, 2.6); cx(-112, 906, 78, 1576, -.3, -.02)')
_t('cx(-60, -56, 1284, 1576, -.3, 2.6); cx(-60, 66, 1280, 1284, -.3, 2.6)', 'cx(-112, -108, 1284, 1576, -.3, 2.6); cx(-112, 66, 1280, 1284, -.3, 2.6)'); _t("('s', (1566, 1576), -60, 906)", "('s', (1566, 1576), -112, 906)")
_t("'lav': (.2, -14.6, 1.35)}", "'lav': (.25, -14.3, 1.35)}"); _t('NAV = (-1.2,', 'NAV = (-1.4,'); _t("'Lavandaria': (.2, -14.6)", "'Lavandaria': (.25, -14.5)")
_t('491 and y > 541: return \'corredor\'', '491 and y > 531: return \'corredor\''); _t("x > 491 and y > 541", "x > 491 and y > 531")
exec(compile(_s, _f, 'exec'), globals())
_mat = dict(J.DEF)                                                   # materiais da Y: as peças de exterior vêm de outras frações, que redefinem alguns
import random
import cena_g as TG
import cena_a as A
import cena_i as TI_
from cena_a import macio
from cena_ag import sofa_ext, mesa_ext, caixa_ac
TROCADOS = [k for k in _mat if J.DEF[k] != _mat[k]]; J.DEF.update(_mat)

# ---------------------------------------------------------------- pontos de luz do terraço
PLP_MURO = ((85.5, -215.8, 'e'),); ZM = TG.ZM
_eletrico, _eletricidade, _noturno = eletrico, eletricidade, noturno
def eletrico():
    L = _eletrico(); dp = 'Posição do projeto de eletricidade, centrada com o objeto.'
    for q in L:
        if q[4] == 'Aplique da varanda': q[4] = 'Aplique do terraço'
    for x, y, v in PLP_MURO: a, b = loc(v, x, y, 0, 4); L.append([a / 100, ZM, b / 100, .15, 'Aplique do terraço', 'Ponto de luz na floreira, a iluminar o chão. ' + dp + ' Modelo de luminária ilustrativo.'])
    return L
def eletricidade():
    _eletricidade(); G[0] = 'fora'
    for x, y, v in PLP_MURO: com(_vira(v, x, y, ZM), caixilho, 9, 5, .06, 'bronze')
    G[0] = 'fixo'
def noturno(nova):
    """a noite da Y, com o terraço nas intensidades da G"""
    R = lambda v, x, y, d, z: tuple(_vira(v, x, y, z) @ Vector((0, -d / 100, 0))); global PLP_EXT; k = PLP_EXT; PLP_EXT = (); _noturno(nova); PLP_EXT = k
    for x, y, v in PLP_EXT:
        for s, e in ((1, 26), (-1, 120)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    for x, y, v in PLP_MURO: q = nova('SPOT', 80, R(v, x, y, 6, ZM), spot_size=math.radians(140), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (0, 0, 0)
    for x, y, z, h in LANT: nova('POINT', 45 if h > .12 else 20, (x / 100, -y / 100, z + .022 + h / 2), (1, .80, .58), shadow_soft_size=.03)

# ---------------------------------------------------------------- terraço
SOLO, TOPO = TG.SOLO, TG.TOPO; NF, SF, EF = 77.3, 1577.4, 907.6           # faces das fachadas norte, sul e nascente
_sul = lambda y, x: y + (x - 830) * .0067                                 # a floreira sul abre 0,4 graus com a fachada (ARQ-103)
def _volta(w, n, e, s): return ((w, NF), (w, n), (e, n), (e, _sul(s, e)), (-119, _sul(s, -119)))
TE, ME, MI, TI = _volta(31.5, -581, 1417.3, 1699), _volta(43.5, -569, 1405.3, 1687), _volta(73.5, -529, 1365.3, 1647), _volta(85.5, -517, 1353.3, 1635)      # faces das duas paredes das floreiras, de fora para dentro
LANT = ((640, -120, 0, .15), (1075, 1330, 0, .15), (1195, 940, .745, .10))
def plantas():
    r = random.Random(12); M = [((a + c) / 2, (b + d) / 2) for (a, b), (c, d) in zip(ME, MI)]; M[0] = (M[0][0], 60); M[-1] = (-100, M[-1][1])
    S = TG.ao_longo(M, 37, -8, 'BGBBGBGBBG', {'B': .74, 'G': 1.02}, r) + TG.ao_longo(M, 45, 8, 'LGLLBLG', {'B': .46, 'G': .80, 'L': .74}, r)
    TG.canteiro([q for q in S if not any(abs(q[1] - x) < 16 and abs(q[2] - 1658.7) < 16 for x in (93, 362.5, 631, 890))])      # os pilares do lado sul nascem dentro da floreira
def mobiliario_exterior():
    """refeições em frente à porta da sala, duas espreguiçadeiras em frente ao vão fixo da sala e estar no canto da suite, com as peças da G e da I"""
    n0 = len(GRUPOS['fora']); x, y = 0, 0; TG.mesa_jantar_ext(x, y, 120)
    for u in (-76, 0, 76): TG.cadeira_ext(x + u, y - 57, 0); TG.cadeira_ext(x + u, y + 57, math.pi)
    for q in (-1, 1): TG.cadeira_ext(x + q * 143, y, q * math.pi / 2)
    bpy.context.view_layer.update(); poe(T(1195, 1000) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), GRUPOS['fora'][n0:])
    x, y = 1195, 1010; torno('jarraext', x, y, [(.001, .746), (.055, .746), (.085, .79), (.088, .85), (.055, .90), (.05, .92), (.044, .92), (.05, .89), (.001, .86)], 'salvia', 48); folhas('ramagem', (x / 100, -y / 100, 1.05), 260, .22, .22, .045, 'oliva')
    x, y = 830, -330; caixa('tapext', x - 115, x + 115, y - 108, y + 108, 0, .012, 'tapete_v', .005, 2); sofa_ext(x, y - 78, 0); A.poltrona_ext(x - 47, y + 82, math.radians(188)); A.poltrona_ext(x + 47, y + 82, math.radians(172)); mesa_ext(x, y, .34, .34); mesa_ext(x + 100, y - 80, .19, .46)
    torno('taca', x - 9, y - 4, [(.001, .341), (.05, .341), (.095, .372), (.10, .40), (.094, .40), (.085, .376), (.001, .352)], 'salvia', 40)
    for u in (-52, 52): TI_.espreguicadeira(1200 + u, 1370)
    mesa_ext(1200, 1332, .19, .40); A.oliveira(165, -440); A.oliveira(1275, -440); A.oliveira(1285, 690)
    for q in LANT: TG.lanterna(*q)
    for o in GRUPOS['fora'][n0:]:                                        # ramos das oliveiras: só se veem de dentro de casa, a mais de 4 m
        if o['mat'] == 'ramo': J.modif(o, 'DECIMATE', ratio=.35); J.aplicar(o)
    for o in GRUPOS['fora'][n0:]: o.data.transform(Matrix.Translation((0, 0, -.02)) @ o.matrix_world); o.matrix_world = I4.copy()
def exterior():
    """piso 1: terraço em lajetas 50 x 50 a norte e a nascente, com faixa de 55 cm a sul, fechado por floreiras em betão com 1,10 m, em peças de 2 m com junta de 10 mm. A varanda do piso de cima cobre os primeiros 1,35 m"""
    G[0] = 'fora'; X0 = -420; pol = TG.poligono
    caixa('lajes', X0, 1046, -62, 1678, 2.61, 2.86, 'betao'); caixa('lajes', X0, TE[2][0], TE[1][1], 1705, -.36, -.075, 'betao')
    bm = bmesh.new()                                                     # lajetas, a partir do canto nordeste do terraço
    for a, b, c, d in ((85.5, 1353.3, -517, NF), (EF, 1353.3, NF, SF), (-119, 1353.3, SF, 1640)):
        n, m = math.ceil((b - a) / 50), math.ceil((d - c) / 50)
        for i in range(n):
            for j in range(m):
                x1, y0 = b - i * 50, c + j * 50; x0, y1 = max(x1 - 49.5, a), min(y0 + 49.5, d)
                if x1 - x0 > 1 and y1 - y0 > 1: bm.faces.new([bm.verts.new((p / 100, -q / 100, -.02)) for p, q in ((x0, y1), (x1, y1), (x1, y0), (x0, y0))])
    novo('lajetas', bm, 'betao')
    n, s, l = (sorted((a, a + w) for f, a, w, _ in VAOS if f == k) for k in 'nse')
    def faixa(vs, ini, fim, cx):                                         # painéis de betão entre vãos
        b = [ini]
        for a, c in vs: b += [a + 5, c - 5]; caixa('fach', *cx(a + 5, c - 5), 2.13, 2.61, 'betao')
        for a, c in zip(b[::2], [*b[1::2], fim]): caixa('fach', *cx(a, c), -.075, 2.61, 'betao')
    faixa(n, X0, EF, lambda a, b: (a, b, NF, 89.3)); faixa(s, X0, EF, lambda a, b: (a, b, 1565.4, SF)); faixa(l, 89.3, 1565.4, lambda a, b: (895.6, EF, a, b)); K = range(4)
    for a, b in ((TE, ME), (MI, TI)):                                    # paredes de 12 cm, em peças
        for k in K:
            L = math.hypot(TE[k + 1][0] - TE[k][0], TE[k + 1][1] - TE[k][1]); q = max(1, round(L / 199)); I = lambda P, t: (P[k][0] + t * (P[k + 1][0] - P[k][0]), P[k][1] + t * (P[k + 1][1] - P[k][1])); j = .5 / L
            for i in range(q): t0, t1 = i / q + (j if i else 0), (i + 1) / q - (j if i < q - 1 else 0); pol('muro', [I(a, t0), I(a, t1), I(b, t1), I(b, t0)], -.35, TOPO, 'betao')
    caixa('muro', -139, -119, SF, 1693, -.35, 2.61, 'betao')             # separação para a fração vizinha, a sul
    d = lambda P, Q, u: (P[0] + u * (Q[0] - P[0]), P[1] + u * (Q[1] - P[1]))
    for k in K: e, f = -.01, 1.01; pol('solo', [d(ME[k], MI[k], e), d(ME[k + 1], MI[k + 1], e), d(ME[k + 1], MI[k + 1], f), d(ME[k], MI[k], f)], .3, SOLO, 'relva')
    r = random.Random(8); bm = bmesh.new()                               # relva
    for i in range(8200):
        k = r.choices(K, (645, 1360, 2215, 1520))[0]; t = r.random(); p, q = d(ME[k], ME[k + 1], t), d(MI[k], MI[k + 1], t); x, y = d(p, q, r.uniform(.03, .97)); h, g, w = r.uniform(.035, .085), r.uniform(0, 6.28), r.uniform(.0025, .004); v = Vector((r.gauss(0, .02), r.gauss(0, .02), h)); u = Vector((math.cos(g) * w, math.sin(g) * w, 0)); p = Vector((x / 100, -y / 100, SOLO - .003)); bm.faces.new([bm.verts.new(q) for q in (p - u, p + u, p + v)])
    novo('relvado', bm, 'folha'); plantas()
    for x, y in [(x, -44.8) for x in (93, 362.5, 631, 890)] + [(1030.5, y) for y in (101.7, 448, 820, 1190.5, 1553.7)] + [(x, 1658.7) for x in (93, 362.5, 631, 890)]: caixa('pilar', x - 7.5, x + 7.5, y - 7.5, y + 7.5, -.02 if y < 1600 else .8, 2.61, 'bronze', .003, 1)
    com(_vira('n', 565, NF - 63.3, 0), caixa_ac, 110, 2, {}, (0,), 62)    # caixa de ocultação da máquina exterior UE 1.3: proposta, no projeto está à vista
    mobiliario_exterior()
