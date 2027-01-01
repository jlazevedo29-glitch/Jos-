#!/usr/bin/env python3
"""Fração L (T1 a norte, piso 1, com terraço de 51 m2; fração 1.2 do projeto).
Parte do texto de cena_x.py e muda só o que o projeto tem de diferente (ARQ-103 e folhas ELE-401, 441, 501 e 601 e MCL-161 do piso 1):
vão da sala com 2,00 m (VE 04) em vez de 2,20 m, máquina UE 1.2 e terraço fechado por floreiras em vez da varanda. Terraço e mobiliário exterior com as peças da G e da I."""
import os
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cena_x.py'); _s = open(_f).read()
def _t(a, b, n=1):
    global _s; assert _s.count(a) == n, (_s.count(a), a); _s = _s.replace(a, b)
# vão da sala: VE 04, 2,00 x 2,20 m, de 1929,9 a 2129,9
_t('(1801, 1910.2, 89.7, 114.3)', '(1801, 1929.9, 89.7, 114.3)'); _t("('n', 1910.2, 219.7, -1, 100)", "('n', 1929.9, 200, -1, 100)")
_t("('s',114.3,1801,1910.2),('e',1910.2,101,114.3)", "('s',114.3,1801,1929.9),('e',1929.9,101,114.3)")
_t('(114.3, 1910.2, ((24, 108), (120, 190)), ((-6, 22), (192, 215)))', '(114.3, 1929.9, ((24, 100), (108, 172)), ((-6, 22), (174, 196)))')
_t('(1458.1, 1497, 77.8, 816)', '(1458.1, 1497, 79, 816)')      # a fachada passa por fora: faces sobrepostas davam uma mancha preta
# aplique e máquina interior centrados no troço de parede, que ficou 20 cm maior
_t("(1855.6, 114.3, 's', 1.62)", "(1865.4, 114.3, 's', 1.62)"); _t("('s', 1855.6, 114.3, 'UI 1.8.2')", "('s', 1865.4, 114.3, 'UI 1.2.2')"); _t('UI 1.8.1', 'UI 1.2.1')
_t("PLP_EXT = ((1553, YN, 'n'), (1855.6, YN, 'n'))", "PLP_EXT = ((1565, YN, 'n'), (1859.5, YN, 'n'), (2160, YN, 'n'))")
_t("_V = 'Comutador: luzes da varanda.'", "_V = 'Comutador duplo: luzes do terraço, em dois circuitos.'")
for _k in ("1801, 150, 1.10, 'e'", "1789.1, 146, 1.10, 'w'"): _t(f"('i1', {_k}, _I, _V)", f"('i2', {_k}, _I, _V)")
exec(compile(_s, _f, 'exec'), globals())
_mat = dict(J.DEF)                                                       # as cenas importadas a seguir redefinem materiais: repõem-se os desta fração
import random
import cena_g as TG, cena_i as TI_, cena_a as A
from cena_ag import sofa_ext, mesa_ext, caixa_ac
TROCADOS = [k for k in _mat if J.DEF[k] is not _mat[k]]; J.DEF.update({k: _mat[k] for k in TROCADOS})

# ---------------------------------------------------------------- pontos de luz do terraço
PLP_MURO = ((1521.4, -215.6, 'e'), (2373.1, -215.6, 'w')); ZM = TG.ZM
_eletrico, _eletricidade, _noturno = eletrico, eletricidade, noturno
def eletrico():
    L = _eletrico(); dp = 'Posição do projeto de eletricidade, centrada com o objeto.'
    for q in L:
        if q[4] == 'Aplique da varanda':
            q[4] = 'Aplique do terraço'
            if abs(q[0] - 21.6) < .1: q[5] = 'Ponto de luz na fachada. No projeto de eletricidade calha por cima da janela da cozinha; passou para o troço de parede ao lado. Modelo de luminária ilustrativo.'
    for x, y, v in PLP_MURO: a, b = loc(v, x, y, 0, 4); L.append([a / 100, ZM, b / 100, .15, 'Aplique do terraço', 'Ponto de luz na floreira, a iluminar o chão. ' + dp + ' Modelo de luminária ilustrativo.'])
    return L
def eletricidade():
    _eletricidade(); G[0] = 'fora'
    for x, y, v in PLP_MURO: com(_vira(v, x, y, ZM), Y.caixilho, 9, 5, .06, 'bronze')
    G[0] = 'fixo'
def noturno(nova):
    """a noite da X, com o terraço nas intensidades da G"""
    R = lambda v, x, y, d, z: tuple(_vira(v, x, y, z) @ Vector((0, -d / 100, 0))); global PLP_EXT; k = PLP_EXT; PLP_EXT = (); _noturno(nova); PLP_EXT = k
    for x, y, v in PLP_EXT:
        for s, e in ((1, 26), (-1, 120)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    for x, y, v in PLP_MURO: q = nova('SPOT', 80, R(v, x, y, 6, ZM), spot_size=math.radians(140), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (0, 0, 0)
    for x, y, z, h in LANT: nova('POINT', 45 if h > .12 else 20, (x / 100, -y / 100, z + .022 + h / 2), (1, .80, .58), shadow_soft_size=.03)

# ---------------------------------------------------------------- terraço
SOLO, TOPO = TG.SOLO, TG.TOPO
_u4 = lambda x0, x1, y: ((x0, YN), (x0, y), (x1, y), (x1, YN))
TE, ME, MI, TI = _u4(1467.4, 2427.1, -580), _u4(1479.4, 2415.1, -567.9), _u4(1509.4, 2385.1, -528), _u4(1521.4, 2373.1, -515.8)      # faces das duas paredes das floreiras, de fora para dentro
LANT = ((1808, -440, 0, .15), (2120, -440, 0, .15), (2212, -196, .745, .10))
def plantas():
    r = random.Random(21); M = [((a + c) / 2, (b + d) / 2) for (a, b), (c, d) in zip(ME, MI)]; M[0] = (M[0][0], 60); M[-1] = (M[-1][0], 60)
    S = TG.ao_longo(M, 37, -8, 'BGBBGBGBBG', {'B': .74, 'G': 1.02}, r) + TG.ao_longo(M, 45, 8, 'LGLLBLG', {'B': .46, 'G': .80, 'L': .74}, r)
    TG.canteiro(S); TG.canteiro([('G', 1859.5, 32, .80, 0, .40), ('L', 1853, 38, .55, 0, .40), ('L', 1867, 24, .55, 0, .40)])
def mobiliario_exterior():
    """estar em frente à sala, refeições para quatro em frente à cozinha e duas espreguiçadeiras em frente ao quarto, com as peças da G e da I"""
    n0 = len(GRUPOS['fora']); x, y = 2240, -196; TG.mesa_jantar_ext(x, y, 90)
    for u in (-42, 42): TG.cadeira_ext(x + u, y - 57, 0); TG.cadeira_ext(x + u, y + 57, math.pi)
    torno('jarraext', x + 6, y, [(.001, .746), (.055, .746), (.085, .79), (.088, .85), (.055, .90), (.05, .92), (.044, .92), (.05, .89), (.001, .86)], 'salvia', 48); folhas('ramagem', ((x + 6) / 100, -y / 100, 1.05), 260, .22, .22, .045, 'oliva')
    x, y = 1955, -350; caixa('tapext', x - 115, x + 115, y - 108, y + 108, 0, .012, 'tapete_v', .005, 2); sofa_ext(x, y - 78, 0); A.poltrona_ext(x - 47, y + 82, math.radians(188)); A.poltrona_ext(x + 47, y + 82, math.radians(172)); mesa_ext(x, y, .34, .34); mesa_ext(x + 100, y - 80, .19, .46)
    torno('taca', x - 9, y - 4, [(.001, .341), (.05, .341), (.095, .372), (.10, .40), (.094, .40), (.085, .376), (.001, .352)], 'salvia', 40)
    for u in (-52, 52): TI_.espreguicadeira(1672 + u, -285)
    mesa_ext(1672, -323, .19, .40); A.oliveira(1572, -462); A.oliveira(2318, -455)
    for q in LANT: TG.lanterna(*q)
    torno('potoext', 1859.5, 32, [(.001, 0), (.17, 0), (.185, .012), (.225, .38), (.225, .44), (.205, .44), (.20, .405), (.001, .405)], 'ardosia', 64); torno('terra', 1859.5, 32, [(.001, .41), (.20, .408)], 'terra', 40)
    for o in GRUPOS['fora'][n0:]:                                        # ramos das oliveiras: só se veem de dentro de casa, a mais de 4 m
        if o['mat'] == 'ramo': J.modif(o, 'DECIMATE', ratio=.35); J.aplicar(o)
    for o in GRUPOS['fora'][n0:]: o.data.transform(Matrix.Translation((0, 0, -.02)) @ o.matrix_world); o.matrix_world = I4.copy()
def exterior():
    """piso 1, lado norte: terraço em lajetas 50 x 50 fechado nos três lados por floreiras em betão com 1,10 m, em peças de 2 m com junta de 10 mm, como na I, que lhe fica a poente. A varanda do piso de cima cobre os primeiros 1,35 m"""
    G[0] = 'fora'; X0, X1 = 1000, 2900; pol = TG.poligono
    caixa('lajes', X0, X1, -56, 92, 2.61, 2.86, 'betao'); caixa('lajes', TE[0][0], TE[-1][0], TE[1][1], 92, -.36, -.075, 'betao')
    bm = bmesh.new()                                                     # lajetas, a partir do canto nascente
    for i in range(18):
        for j in range(13):
            x, y = TI[-1][0] - i * 50, YN - j * 50; x0, y0 = max(x - 49.75, TI[0][0]), max(y - 49.75, TI[1][1])
            if x - x0 > 1 and y - y0 > 1: bm.faces.new([bm.verts.new((a / 100, -b / 100, -.02)) for a, b in ((x0, y - .25), (x - .25, y - .25), (x - .25, y0), (x0, y0))])
    novo('lajetas', bm, 'betao'); b = [X0]; c = (YN, YP)
    for a, l, z in sorted([(a, l, 0) for _, a, l, *_ in VAOS] + [VC]):
        b += [a + 5, a + l - 5]; caixa('fach', a + 5, a + l - 5, *c, 2.13, 2.61, 'betao')
        if z: caixa('fach', a + 5, a + l - 5, *c, -.075, z - .02, 'betao')
    for p, q in zip(b[::2], [*b[1::2], X1]): caixa('fach', p, q, *c, -.075, 2.61, 'betao')
    caixa('fach', X0, 1458.1, YP, 900, -.075, 2.61, 'betao'); caixa('fach', 2439, X1, YP, 900, -.075, 2.61, 'betao')
    for a, b in ((TE, ME), (MI, TI)):                                    # paredes de 12 cm, em peças
        for k in range(3):
            L = math.hypot(TE[k + 1][0] - TE[k][0], TE[k + 1][1] - TE[k][1]); n = max(1, round(L / 199)); I = lambda P, t: (P[k][0] + t * (P[k + 1][0] - P[k][0]), P[k][1] + t * (P[k + 1][1] - P[k][1])); j = .5 / L
            for i in range(n): t0, t1 = i / n + (j if i else 0), (i + 1) / n - (j if i < n - 1 else 0); pol('muro', [I(a, t0), I(a, t1), I(b, t1), I(b, t0)], -.35, TOPO, 'betao')
    d = lambda P, Q, u: (P[0] + u * (Q[0] - P[0]), P[1] + u * (Q[1] - P[1]))
    for k in range(3): e, f = -.01, 1.01; pol('solo', [d(ME[k], MI[k], e), d(ME[k + 1], MI[k + 1], e), d(ME[k + 1], MI[k + 1], f), d(ME[k], MI[k], f)], .3, SOLO, 'relva')
    r = random.Random(8); bm = bmesh.new()                               # relva
    for i in range(4000):
        k = r.choices(range(3), (645, 935, 645))[0]; t = r.random(); p, q = d(ME[k], ME[k + 1], t), d(MI[k], MI[k + 1], t); x, y = d(p, q, r.uniform(.03, .97)); h, g, w = r.uniform(.035, .085), r.uniform(0, 6.28), r.uniform(.0025, .004); v = Vector((r.gauss(0, .02), r.gauss(0, .02), h)); u = Vector((math.cos(g) * w, math.sin(g) * w, 0)); p = Vector((x / 100, -y / 100, SOLO - .003)); bm.faces.new([bm.verts.new(q) for q in (p - u, p + u, p + v)])
    novo('relvado', bm, 'folha'); plantas()
    for x in (1250, 1544.5, 1839.5, 2134.5, 2434.5, 2725): caixa('pilar', x - 7.5, x + 7.5, -52.4, -37.4, -.02, 2.61, 'bronze', .003, 1)
    com(_vira('n', 2355, 14.5, 0), caixa_ac, 110, 2, {}, (0,), 62)       # caixa de ocultação da máquina exterior UE 1.2: proposta, no projeto está à vista
    mobiliario_exterior()
