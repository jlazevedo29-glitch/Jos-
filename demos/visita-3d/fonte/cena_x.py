#!/usr/bin/env python3
"""Fração X (T1 a norte, piso 3; igual à L, à R e à AD), a partir da planta 1:100 (paredes lidas dos vetores do PDF, em cm).
Mesmo sistema de eixos da U, que lhe fica a poente: x para nascente, y para sul. A cozinha, a entrada e a janela da cozinha são o espelho exato das da U (x -> 2500 - x)."""
import bpy, bmesh, math
import cena as J, cena_y as Y, cena_u as U, cena_v as V, pecas_y as P
from cena import caixa, cil, torno, tubo, novo, ramos, folhas, uv_metros, _vira, GRUPOS, G, MATS, DEF, H
from cena_y import com, poe, T, base, meio, pecas, copia, tira, porta, I4, par, _c, _I, _E, _T, _t as _tom, PADV
from cena_d import janela, roupeiro
from cena_a import loc, pousado
from mathutils import Vector, Matrix
# paleta própria desta fração: linho greda, barro e creme
DEF['sofa_x'] = ((.62, .50, .385), *DEF['sofa_y'][1:]); DEF['barro'] = ((.50, .235, .135), *DEF['manta'][1:]); DEF['creme'] = ((.86, .78, .66), *DEF['manta'][1:]); DEF['quadro_x1'] = (None, 'quadro_x1', 'uv', .85, 0, None)

# ---------------------------------------------------------------- paredes
YN, YP = U.YN, U.YP; ES = Matrix.Translation((25, 0, 0)) @ Matrix.Diagonal((-1, 1, 1, 1))      # espelho da U
def espelha(f, *a):
    n = {q: len(v) for q, v in GRUPOS.items()}; f(*a)
    for q, v in GRUPOS.items():
        for o in v[n.get(q, 0):]: poe(ES, [o]); o.data.flip_normals()
PAR = ((1458.1, 1497, 77.8, 816), (1497, 1608.8, 89.7, 124.4), (1789.1, 1801, 89.7, 559.2), (1801, 1910.2, 89.7, 114.3), (2129.9, 2189.9, 89.7, 124.4), (2364.9, 2400, 89.7, 99.4), (2400, 2439, 89.7, 347), (2339.9, 2439, 347, 407.2), (2339.9, 2400, 337.8, 347),
 (2129.9, 2339.9, 397.5, 407.2), (2129.9, 2149, 407.2, 748.4), (2116.8, 2149, 748.4, 891), (1497, 1557.1, 559.2, 633.6), (1557.1, 1676.9, 619.4, 633.6), (1676.9, 1689.2, 559.2, 675.3), (1689.2, 1696.8, 559.2, 571.5), (1784.8, 1801, 559.2, 571.5),
 (1689.2, 1696.4, 663.3, 675.3), (1784.4, 1801, 663.3, 675.3), (1789.8, 1801, 675.3, 803.7), (1497, 2011.4, 803.7, 816), (1980, 2011.4, 816, 891), (2011.4, 2020.3, 861, 891), (2110.4, 2116.8, 861, 891))
LIO = ((1497, 1498.5, 633.6, 803.7), (1498.5, 1675.4, 633.6, 635.1), (1675.4, 1676.9, 633.6, 676.8), (1676.9, 1696.4, 675.3, 676.8), (1784.4, 1788.3, 675.3, 676.8), (1788.3, 1789.8, 675.3, 803.7), (1498.5, 1788.3, 802.2, 803.7))      # cerâmico Specks
# eixo, origem, vão, espessura, dobradiça, lado (ver cena_y): quarto e SAN 01
PORTAS = (('x', 1696.8, 559.2, 88, 12.3, 'b', -1), ('x', 1696.4, 663.3, 88, 13.5, 'b', 1))
# fachada, início, largura, folha de abrir, largura da folha: VE 04 na sala (com o pano fixo mais largo), VE 03 no quarto; à parte, a VE 05 da cozinha, fixa
VAOS = (('n', 1910.2, 219.7, -1, 100), ('n', 1608.8, 180.3, -1, 78)); VC = (2190, 174.9, 1.0)
eixo_vao = U.eixo_vao
def arquitetura():
    G[0] = 'casca'; p = lambda *a, z0=-.01, z1=H + .01, m='parede': caixa('parede', *a, z0, z1, m)
    for r in PAR: p(*r)
    for r in LIO: p(*r, m='specks')
    for r in ((1696.8, 1784.8, 559.2, 571.5), (1696.4, 1784.4, 663.3, 675.3), (2020.3, 2110.4, 861, 891)): p(*r, z0=2.12)
    p(1696.4, 1784.4, 675.3, 676.8, z0=2.12, m='specks')
    for _, a, l, *_ in VAOS: p(a, a + l, YP, 99.4, z0=PADV)
    p(VC[0], VC[0] + VC[1], YP, 99.4, z0=PADV); p(VC[0], VC[0] + VC[1], YP, 99.4, z1=VC[2] - .02)
    caixa('teto', 1458, 2439, 79, 891, H, H + .12, 'teto')
    for r in ((1795, 2129.9, 80, 891), (1458, 1795, 80, 627), (1683, 1795, 627, 669)): caixa('soalho', *r, -.1, 0, 'soalho')
    for r in ((1458, 1683, 627, 816), (1683, 1795, 669, 816)): caixa('flow', *r, -.1, 0, 'specks')
    caixa('grescoz', 2129.9, 2439, 80, 402, -.1, 0, 'flowstone')
    G[0] = 'fixo'
    # rodapés 70 x 12 mm: (vira a, coordenada da face, início, fim)
    for v, c, a, b in (('s',114.3,1801,1910.2),('e',1910.2,101,114.3),('w',2129.9,101,159),('e',1801,114.3,571.5),('w',2129.9,398,748.4),('n',748.4,2116.8,2129.9),('w',2116.8,748.4,861),('e',2011.4,804,861),
                       ('n',663.3,1790.4,1801),('e',1801,663.3,741),('e',1689.2,571.5,663.3),('s',571.5,1790.8,1801),
                       ('s',124.4,1497,1608.8),('e',1608.8,101,124.4),('e',1497,124.4,442),('w',1789.1,99.4,559.2),('n',559.2,1677,1690.8)):
        t = 1.2; caixa('rodape', *{'e': (c, c + t, a, b), 'w': (c - t, c, a, b), 's': (a, b, c, c + t), 'n': (a, b, c - t, c)}[v], 0, .07, 'lacado', .002, 1)
    for e, x, y, l, es, d, s in PORTAS: com(T(x, y), porta, l, es, d, s)
    for f, a, l, k, xm in VAOS: com(eixo_vao(f, a, l), janela, l, k, xm)
    com(eixo_vao('n', *VC[:2]), U.janela_fixa, VC[1], VC[2]); espelha(lambda: com(_vira('n', 479.7, 861, 0), Y.entrada))

# ---------------------------------------------------------------- cozinha e roupeiros
def cozinha():
    """cozinha da U em espelho, com despenseiro no lugar do micro-ondas: este T1 não o tem"""
    U.MICRO = False; espelha(U.cozinha); U.MICRO = True
def roupeiros():
    com(_vira('n', 2008.4, 803.6, 0), roupeiro, 204.9, 58.2, [51.2, 102.45, 153.7], (46.2, 56.2, 148.7, 158.7), 2.392)      # entrada: quadro elétrico e máquina de lavar roupa
    caixa('roup', 2008.4, 2011.2, 745.4, 803.6, 0, 2.392, 'greige')
    for r in ((1801, 1803.5, 741.5, 745.4, 0, 2.398), (2008.4, 2011.2, 741.5, 745.4, 0, 2.398), (1803.5, 2008.4, 741.5, 745.4, 2.392, 2.3985)): caixa('aroroup', *r, 'carvalho')
    com(_vira('e', 1497, 559.1, 0), roupeiro, 116.8, 60, [58.4], (53.4, 63.4), 2.392); com(_vira('n', 1676.8, 619.3, 0), roupeiro, 119.6, 60.1, [59.8], (54.8, 64.8), 2.392)      # quarto

# ---------------------------------------------------------------- instalação sanitária (peças da J)
LAVS = (('n', 1733, 802.2, -55.2, 109.8),); ESPELHOS = [(x, y, v) for v, x, y, *_ in LAVS]
WCS = (('s', 1636.9, 635.1, -31),); DUCHES = (('n', 1543.6, 802.2),)
TOALHEIROS = (('s', 1636.9, 635.1),); ZT = .40                       # por cima da sanita: no ponto do projeto (parede nascente) fica atrás da porta aberta
def sanitarias():
    L = pecas(J.sanitaria); N = lambda *n: [o for o in L if base(o) in n]; s = .776
    lav = N('lav', 'valv', 'torlav', 'espelho', 'esparo', 'aplq', 'aplql', 'frasco', 'frascot', 'copo'); wc = N('sanita', 'tampo_s', 'placac', 'placab'); rolo = N('rolo', 'rolop'); du = N('ralol', 'braco', 'chuv', 'term', 'mang', 'mchuv'); toa = N('toalha')
    Ml = Matrix.Translation((-5.75, s, 0)); Mw = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-6.365, 2.424, 0)); Md = Matrix.Translation((-7.30, s, 0)); prof = Matrix.Diagonal((1, .90, 1, 1))      # móvel com 41 cm: com 45 a porta aberta batia-lhe
    for v, x, y, x0, x1 in LAVS:
        M = _vira(v, x, y, 0); poe(M @ T(0, -1.5) @ Ml, copia([o for o in lav if base(o) in ('lav', 'valv', 'torlav')])); poe(M @ Ml, copia([o for o in lav if base(o) not in ('lav', 'valv', 'torlav')])); com(M @ prof, Y.movel_is, x0, x1, (x0 + x1) / 2); poe(M @ prof @ T(-6, 0) @ Ml, copia(toa))
    for v, x, y, dr in WCS: M = _vira(v, x, y, 0); poe(M @ Mw, copia(wc)); poe(M @ T(dr, 0) @ Mw, copia(rolo))
    for v, x, y in DUCHES: poe(_vira(v, x, y, 0) @ Md, copia(du))
    tira(L); com(_vira('w', 1589, 635.1, 0), Y.resguardo, 167.1)
    for v, x, y in TOALHEIROS: com(_vira(v, x, y, ZT), P.toalheiro, 1)

# ---------------------------------------------------------------- eletricidade e AVAC (projeto 1697, fração 1.5 do piso 2 (tipo): ELE-401, 441, 501 e 601; UI: MCL-161 do piso 3, fração 1.8)
# pontos centrados com os objetos, a pedido do cliente
FOCOS = ((1614.7, 500.6, 20, H), (1730.7, 500.6, 20, H), (1636.9, 739.3, 18, H), (1733, 739.3, 18, H), (2288, 172, 18, H), (2288, 278, 18, H))
MESA = (1972, 581); SOFA = (2066, 312); MC = (1904, 312); MOVEL = 312; QUADRO = 493; PAPEL = (0, 0)
DISCOS = [(1855.6, 114.3, 's', 1.62), (2129.9, 480, 'w', 1.75), (2129.9, 681, 'w', 1.75), (1689.2, 617.4, 'e', 1.75)]
CAMAS = (('e', 1497, 312),); ESPELHO = 408
PLP_EXT = ((1553, YN, 'n'), (1855.6, YN, 'n')); PAVIM = None
UIS = (('s', 1553, 124.4, 'UI 1.8.1'), ('s', 1855.6, 114.3, 'UI 1.8.2')); UI_Z = J.UI_Z
_V = 'Comutador: luzes da varanda.'; _A = 'Comutador duplo: apliques e candeeiro da mesa.'; _B = 'Comutador duplo: aplique e ponto de teto da zona de estar, este deixado por equipar.'
APARELHOS = [
    ('i1', 2398.8, 192, 1.10, 'w', _I, 'Comutador: luz da bancada.'), *par(2398.8, 312, 1.10, 'w', 2, 'Conjunto de duas tomadas Schuko na bancada, IP21, ao lado da placa: no projeto calham por cima dela.', 'y'),
    ('i1', 2129.9, 416, 1.10, 'w', _I, 'Comutador: luz da bancada.'), ('i2', 2129.9, 423.1, 1.10, 'w', _I, _B), *par(2129.9, 419.5, .30, 'w', 1, _tom, 'y'),
    ('i2', 1801, 404, 1.10, 'e', _I, _B), ('i2', 1801, 411.1, 1.10, 'e', _I, _A), *par(1801, MOVEL, .62, 'e', 3, 'Conjunto de três tomadas Schuko, para a televisão.', 'y'), ('i1', 1801, 150, 1.10, 'e', _I, _V),
    ('i2', 2116.8, 768, 1.10, 'w', _I, _A), ('e', 2116.8, 775.1, 1.10, 'w', _E, 'Comando local do estore da sala.'), *par(2116.8, 820, .30, 'w', 1, _tom, 'y'),
    ('i2', 1795.6, 663.3, 1.10, 'n', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), *par(1689.2, 617.4, .30, 'e', 1, _tom, 'y'),
    ('i1', 1683.9, 559.2, 1.10, 'n', _I, 'Comutador: apliques de cabeceira.'), ('i1', 1683.9, 559.2, 1.171, 'n', _I, 'Interruptor: focos do quarto.'), ('e', 1683.9, 559.2, 1.242, 'n', _E, 'Comando local do estore do quarto.'), *par(1683.9, 559.2, .30, 'n', 1, _tom, 'x'),
    *par(1789.1, 312, .30, 'w', 2, 'Conjunto de duas tomadas Schuko, para a televisão.', 'y'), ('i1', 1789.1, 146, 1.10, 'w', _I, _V), *par(1497, 149, .90, 'e', 2, 'Conjunto de duas tomadas Schuko à secretária.', 'y'),
    *par(1788.3, 780, 1.10, 'w', 1, 'Tomada Schuko junto ao lavatório.', 'y')]
CAB = [(tp, *loc(*c, u + (k - .5) * 7.1, 3.6), .78, c[0], tt, tx) for c in CAMAS for u in (-93, 95) for k, tp, tt, tx in ((0, 'i2', _I, 'Comutador duplo: focos e aplique de cabeceira.'), (1, 't', _T, 'Tomada Schuko à cabeceira.'))]
def _u(): U.__dict__.update({k: globals()[k] for k in 'FOCOS DISCOS MESA CAMAS ESPELHOS TOALHEIROS PLP_EXT UIS UI_Z APARELHOS CAB PAPEL VAOS VC'.split()})      # as funções da U passam a ler os pontos desta fração
def eletrico():
    _u(); L = [q for q in U.eletrico() if q[4] != 'Candeeiro de chão']
    for q in L:
        if q[4] == 'Foco de teto' and q[0] > 21.3: q[5] = 'Foco encastrado no teto falso. Proposta: ponto de luz a acrescentar ao projeto de eletricidade.'
        if q[4] == 'Toalheiro elétrico': q[1] += ZT; q[5] = 'Toalheiro elétrico cromado, 50 x 90 cm. Posição proposta: no ponto do projeto de eletricidade ficaria atrás da porta aberta. Modelo ilustrativo.'
    return L
def eletricidade(): _u(); U.eletricidade()

# ---------------------------------------------------------------- mobiliário
def troca(L, d):
    for o in L:
        if o['mat'] in d: o['mat'] = d[o['mat']]; o.data.materials.clear(); o.data.materials.append(J.mat(o['mat']))
def mobiliario():
    L = pecas(J.mobiliario); N = lambda *n: [o for o in L if base(o) in n]; G[0] = 'movel'
    cl = [o for o in L if meio(o)[0] > 500 and meio(o)[1] > 490 and base(o) not in ('cortina', 'calha', 'painel', 'painelt', 'ap', 'apa', 'apf', 'apt', 'apo')]
    Y.cama(cl, *CAMAS[0], {'terracota': 'barro', 'manta': 'creme'}, (P.mesa_toro, P.mesa_latao))
    # zona de estar: sofá de costas para a cozinha, de frente para a televisão, e mesa de centro japandi
    n0 = len(GRUPOS['movel']); V.sofa(0, 0); s = GRUPOS['movel'][n0:]; poe(T(*SOFA) @ Matrix.Rotation(math.pi, 4, 'Z'), s); troca(s, {'sofa': 'sofa_x', 'salva': 'barro', 'areia': 'creme'})
    caixa('tapete', 1846, 2012, 186, 438, 0, .024, 'tapete_v', .011, 4); n0 = len(GRUPOS['movel']); V.mesa_japandi(*MC, 27, 55); troca(GRUPOS['movel'][n0:], {'salva': 'terracota'})
    # móvel suspenso e televisão, na parede das três tomadas
    a0 = MOVEL - 82.5; w = 1801; o = caixa('mbaixo', w + .2, w + 37.9, a0, a0 + 165, .20, .50, 'madeira', .002, 1); o['veio'] = 1
    for i in range(3): o = caixa('mbaixof', w + 37.9, w + 39.9, a0 + 55 * i + .15, a0 + 55 * i + 54.85, .202, .498, 'madeira', .0015, 1); o['veio'] = 1; o['desl'] = i * .8
    caixa('tv', w + .3, w + 4.3, MOVEL - 40, MOVEL + 40, .85, 1.35, 'preto'); caixa('tv', w + 4.1, w + 6.5, MOVEL - 72.5, MOVEL + 72.5, .72, 1.535, 'preto', .002, 1); caixa('tve', w + 6.4, w + 6.7, MOVEL - 71.8, MOVEL + 71.8, .73, 1.528, 'ecra')
    caixa('liv', w + 8, w + 30, a0 + 10, a0 + 40, .501, .52, 'livro2', .002, 1); caixa('liv', w + 9, w + 28, a0 + 12, a0 + 38, .52, .536, 'papel', .002, 1); torno('taca', w + 19, a0 + 25, [(.001, .537), (.03, .537), (.058, .566), (.062, .588), (.058, .588), (.05, .57), (.001, .545)], 'areia', 40)
    # mesa redonda de 100 cm com quatro cadeiras, como na planta
    x, y = MESA; torno('mj', x, y, [(.001, .715), (.485, .715), (.497, .722), (.50, .733), (.497, .744), (.488, .75), (.001, .75)], 'madeira', 112); torno('mjp', x, y, [(.001, 0), (.215, 0), (.22, .006), (.16, .10), (.115, .30), (.115, .45), (.17, .64), (.24, .715), (.001, .715)], 'madeira', 80)
    for a in (45, 135, 225, 315): a = math.radians(a); Y.cadeira_m(x + 64 * math.sin(a), y + 64 * math.cos(a), a)
    torno('jarra', x - 6, y - 4, [(.001, .753), (.05, .753), (.070, .79), (.072, .85), (.048, .91), (.032, .93), (.036, .955), (.030, .955), (.027, .93), (.001, .92)], 'terracota', 56); folhas('ramagem', ((x - 6) / 100, -(y - 4) / 100, 1.07), 330, .22, .32, .05)
    torno('prato', x + 17, y + 13, [(.001, .753), (.10, .753), (.14, .775), (.142, .781), (.10, .762), (.001, .76)], 'nogueira', 56)
    for a, d, h in ((.3, .042, 0), (2.4, .042, 0), (4.5, .042, 0), (1.2, .005, .055)): torno('fruta', x + 17 + 100 * d * math.cos(a), y + 13 + 100 * d * math.sin(a), [(.001, 0), (.02, .003), (.034, .018), (.038, .036), (.034, .055), (.02, .068), (.001, .071)], 'laranja', 28, .762 + h)
    p = []
    for i in range(73): t = math.pi * (i / 72 - .5) * .97; p.append((.28 * math.cos(t)**.72 + .045 - .0025 * (i % 2), 1.72 + .125 * math.sin(t)))
    torno('cand', x, y, p, 'papel', 80); tubo('cabo', [(x / 100, -y / 100, 1.53), (x / 100, -y / 100, 1.98)], .006, 'preto', suave=False); tubo('cabo', [(x / 100, -y / 100, 1.98), (x / 100, -y / 100, H)], .0028, 'preto', suave=False); cil('floreta', x, y, H - .03, H, .055, 'preto', bisel=.004); torno('lamp', x, y, [(.001, 1.67), (.03, 1.68), (.045, 1.72), (.03, 1.76), (.001, 1.77)], 'luz', 24)
    # quadro alto pousado no chão, entre a televisão e a passagem para o quarto; no quarto, espelho igual
    n0 = len(GRUPOS['movel']); pousado(_vira('e', 1802.2, QUADRO, 0)); troca(GRUPOS['movel'][n0:], {'quadro2': 'quadro_x1'}); pousado(_vira('w', 1787.9, ESPELHO, 0), True)
    # secretária do quarto, junto à janela
    caixa('secr', 1498.4, 1617, 126, 175, .715, .745, 'madeira', .004, 2)['veio'] = 1
    for sx in (1503, 1612):
        for sy in (131, 170): J.perna((sx / 100, -sy / 100, .715), (sx / 100, -sy / 100, 0), .017, .012)
    J.cadeira(1566, 184, 0); sec = [o for o in N('port', 'lapis') + [o for o in N('liv') if meio(o)[1] < 480 and meio(o)[0] > 590]]
    poe(T(1558, 150) @ Matrix.Rotation(math.pi, 4, 'Z') @ T(-656, -440), copia(sec))
    # cozinha: apontamentos da J, nas posições da U em espelho
    K = _vira('e', 100, 337.8, 0); c = [o for o in L if meio(o)[1] < 110 and meio(o)[0] < 480 and meio(o)[2] > .8]
    for o in copia(c): q = meio(o)[0]; poe(ES @ K @ (T(80, -76.5) if q < 170 else T(-215, -76.5) if q > 370 else T(-62, -76.5)), [o]); o.data.flip_normals()
    tira(L); G[0] = 'movel'
    # véus de teto a chão; na sala, com cortinado em linho nas pontas
    for y, a, F, C in ((114.3, 1910.2, ((24, 108), (120, 190)), ((-6, 22), (192, 215))), (124.4, 1608.8, ((-6, 98), (158, 178)), ())):
        M = _vira('s', a, y, 0); n0 = len(GRUPOS['movel'])
        for p, q in C: com(M, Y.veus, p, q, 8)
        for o in GRUPOS['movel'][n0:]: o['mat'] = 'cortina'; o.data.materials.clear(); o.data.materials.append(J.mat('cortina'))
        for p, q in F: com(M, Y.veus, p, q, 8)
        com(M, lambda: caixa('calha', min(p for p, _ in (*F, *C)) - 1, max(q for _, q in (*F, *C)) + 1, 5.5, 10.5, 2.385, 2.40, 'branco'))

# ---------------------------------------------------------------- varanda e envolvente
def exterior():
    """varanda corrida a norte, igual à da U: lajetas 50 x 50, guarda de 1,10 m e pilares em aço à cor bronze, tapa-vistas nas duas pontas e máquina exterior em frente à cozinha"""
    G[0] = 'fora'; X0, X1, Y0 = 500, 3500, -56
    caixa('lajes', X0, X1, Y0 - 6, 900, 2.61, 2.86, 'betao'); caixa('lajes', X0, X1, Y0 - 6, 900, -.36, -.075, 'betao')
    bm = bmesh.new(); nx, ny = 60, 3; w, h = (X1 - X0) / nx, (YN - Y0) / ny
    for i in range(nx):
        for j in range(ny): x, y = (X0 + i * w + .25) / 100, -(Y0 + j * h + .25) / 100; bm.faces.new([bm.verts.new(p) for p in ((x, y, -.02), (x, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y, -.02))])
    novo('lajetas', bm, 'betao'); b = [X0]; c = (YN, YP)
    for a, l, z in sorted([(a, l, 0) for _, a, l, *_ in VAOS] + [VC]):
        b += [a + 5, a + l - 5]; caixa('fach', a + 5, a + l - 5, *c, 2.13, 2.61, 'betao')
        if z: caixa('fach', a + 5, a + l - 5, *c, -.075, z - .02, 'betao')
    for p, q in zip(b[::2], [*b[1::2], X1]): caixa('fach', p, q, *c, -.075, 2.61, 'betao')
    caixa('fach', X0, 1458.1, YP, 900, -.075, 2.61, 'betao'); caixa('fach', 2439, X1, YP, 900, -.075, 2.61, 'betao')
    for x in (661, 955, 1250, 1544, 1840, 2135, 2430, 2725, 3020, 3315): caixa('pilar', x - 6, x + 6, -50.8, -38.8, -.02, 2.61, 'bronze', .003, 1)
    y = Y0 + 3; caixa('corrimao', X0, X1, y - 2.5, y + 2.5, 1.06, 1.08, 'bronze', .002, 1); caixa('corrimao', X0, X1, y - 1, y + 1, .06, .08, 'bronze'); k = X0 + 5
    while k < X1: caixa('balaustres', k - .75, k + .75, y - .75, y + .75, .08, 1.06, 'bronze'); k += 11
    for x in (1544, 2434): n0 = len(GRUPOS['fora']); J.tapavista(0, 1.5, 112); poe(_vira('n', x, YN, 0), GRUPOS['fora'][n0:])
    # unidade exterior UE 1.8
    caixa('ue', 2228, 2324, 27, 61, .06, .78, 'branco', .012, 3); caixa('uep', 2234, 2240, 30, 58, -.02, .06, 'junta'); caixa('uep', 2312, 2318, 30, 58, -.02, .06, 'junta')
    com(_vira('n', 2267, 27, 0), lambda: [tubo('ueg', [(r * math.cos(t * math.pi / 16), .006, .42 + r * math.sin(t * math.pi / 16)) for t in range(33)], .003, 'junta', suave=False) for r in (.06, .12, .18, .24, .29)])
def envolvente():
    U.envolvente()
    for o in GRUPOS['longe']: o.matrix_world = Matrix.Translation((11.5, 0, 0)) @ o.matrix_world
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
def luz(sc, sol=(24, 232)): _u(); U.luz(sc, sol)                     # fachada a norte: o sol ilumina a paisagem e não entra em casa
DIA = dict(sol=3.2, ceu=4.0, tom=(1.17, .97, .77))
def reforcos():
    r = [(eixo_vao(f, a, l) @ Matrix.Translation((l / 200, .50, 1.2)) @ Matrix.Rotation(math.radians(90), 4, 'X'), l / 100, e) for (f, a, l, *_), e in zip(VAOS, (48, 24))]
    return [*r, (eixo_vao('n', *VC[:2]) @ Matrix.Translation((VC[1] / 200, .50, 1.6)) @ Matrix.Rotation(math.radians(90), 4, 'X'), VC[1] / 100, 18)]
IS_LUZ = ((1690, 735),)
SONDAS = {'sala': (18.95, -4.4, 1.35), 'cozinha': (22.4, -2.4, 1.35), 'entrada': (20.6, -7.4, 1.35), 'corredor': (17.45, -6.17, 1.35), 'quarto': (17.3, -3.4, 1.35), 'is1': (16.9, -7.2, 1.35)}
NAV = (14.4, -9.2, 10.2, 10.0); INI = (20.6, -7.9); FORA = (19.5, -2.6, 1.5)
CAMS_EXTRA = [(17.73, -ESPELHO / 100 + u, z) for u in (-.55, 0, .55) for z in (.12, .7, 1.3, 1.95)]      # pontos junto ao espelho do quarto
def _rx(x, y0, y1, z0, z1): return [(x, -y0, z0), (x, -y1, z0), (x, -y1, z1), (x, -y0, z1)]      # retângulo vertical virado a nascente ou a poente
REMATES = (('fixo', 'carvalho@cozinha', (-1, 0, 0), _rx(23.414, 1.580, 1.645, .10, .868)), ('casca', 'parede@cozinha', (-1, 0, 0), _rx(21.2982, 1.236, 1.250, 0, 2.40), (21.299, -1.232, 1.2)), ('fixo', 'greige@cozinha', (-1, 0, 0), _rx(21.2984, 1.244, 1.568, .06, .106)), ('casca', 'parede@entrada', (1, 0, 0), _rx(20.1146, 8.022, 8.040, 0, 2.40), (20.114, -8.05, 1.2)))
LUZ_IGUAL = {33: 32, 34: 32, 23: 21, 27: 21}                                         # tiras de parede ao lado dos aros das portas
CHEGADAS = {'Sala': (18.95, -4.7), 'Cozinha': (22.4, -2.5), 'Entrada': (20.6, -7.9), 'Corredor': (17.45, -6.17), 'Quarto': (17.35, -3.2), 'IS': (16.6, -7.2)}
def tapar():
    """envolvente opaca só para o cálculo: caixa exterior menos os vãos, e o miolo dos caixilhos"""
    bm = bmesh.new()
    def cx(x0, x1, y0, y1, z0, z1, M=I4):
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = M @ Vector(((x0 + (v.co.x + .5) * (x1 - x0)) / 100, -(y0 + (v.co.y + .5) * (y1 - y0)) / 100, z0 + (v.co.z + .5) * (z1 - z0)))
    A, B = 1457, 2440; cx(A, B, 78.5, 896, 2.425, 2.6); cx(A, B, 78.5, 896, -.3, -.02); cx(A, 1485, 80, 896, -.3, 2.6); cx(2410, B, 80, 896, -.3, 2.6); cx(A, B, 892, 899, -.3, 2.6); cx(2135, B, 402, 896, -.3, 2.6); cx(A, 1985, 808, 896, -.3, 2.6); p = A
    for a, l, z in (*sorted([(a + 5, l - 10, 0) for _, a, l, *_ in VAOS] + [(VC[0] + 5, VC[1] - 10, VC[2])]), (B, 0, 0)):
        cx(p, a, 78.8, 89.2, -.3, 2.6)
        if l: cx(a, a + l, 78.8, 89.2, 2.14, 2.6); cx(a, a + l, 78.8, 89.2, -.3, z - .03)
        p = a + l
    for f, a, l, k, xm in VAOS:
        M = eixo_vao(f, a, l); X = (lambda p, q: (p, q)) if k <= 0 else (lambda p, q: (l - q, l - p)); y = (-7.5, -5.5); F = xm - 1.5
        for p, q, z0, z1 in ((0, 5.2, -.02, 2.19), (l - 5.2, l, -.02, 2.19), (0, l, 2.148, 2.19), (0, l, -.02, .052), (0, 10.7, -.02, 2.19), (F - 7.2, F + 4.2, -.02, 2.19), (0, F, 2.093, 2.19), (0, F, -.02, .107)): cx(*X(p, q), *y, z0, z1, M)
    M = eixo_vao('n', *VC[:2]); l, z = VC[1:]
    for p, q, z0, z1 in ((0, 5.2, z, 2.19), (l - 5.2, l, z, 2.19), (0, l, 2.148, 2.19), (0, l, z - .015, z + .052)): cx(p, q, -7.5, -5.5, z0, z1, M)
    me = bpy.data.meshes.new('tapa'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('tapa', me); bpy.context.scene.collection.objects.link(o)
def amanhecer(sc, fora=False): U.DIA, U.IS_LUZ, U.reforcos = DIA, IS_LUZ, reforcos; U.amanhecer(sc, fora)
def noturno(nova):
    """focos, apliques, candeeiros e fita da bancada, com as intensidades da J, da Y e da U"""
    R = lambda v, x, y, d, z, u=0: tuple(_vira(v, x, y, z) @ Vector((u / 100, -d / 100, 0)))
    for x, y, e, z in FOCOS: nova('SPOT', e, (x / 100, -y / 100, z - .03), spot_size=math.radians(105), spot_blend=.75, shadow_soft_size=.035)
    nova('AREA', 10, (24 - .282, -2.186, 1.592), shape='RECTANGLE', size=.02, size_y=2.30)
    for x, y, v, z in DISCOS:
        nova('POINT', .28, R(v, x, y, 5, z), (1, .80, .58), shadow_soft_size=.012); q = nova('AREA', 6, R(v, x, y, 5.6, z), shape='DISK', size=.33); q.matrix_world = _vira(v, x, y, z) @ T(0, 5.6) @ Matrix.Rotation(math.radians(-90), 4, 'X'); q.visible_camera = False
    for x, y, v in PLP_EXT:
        for s, e in ((1, 8), (-1, 22)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    nova('POINT', 58, (MESA[0] / 100, -MESA[1] / 100, 1.72), (1, .85, .68), shadow_soft_size=.15)
    for v, x, y in CAMAS:
        for u in (-93, 93): nova('SPOT', 15, R(v, x, y, 23.5, 1.33, u), (1, .85, .68), spot_size=math.radians(150), spot_blend=.35, shadow_soft_size=.03)
    for x, y, v in ESPELHOS: nova('POINT', 7, R(v, x, y, 9, 2.06), (1, .85, .68), shadow_soft_size=.05)
def interior(x, y):                                                   # divisão de um ponto (cm), para sondas e luz de dia
    if x > 2130 and y < 402: return 'cozinha'
    if x > 1795: return 'entrada' if y > 690 else 'sala'
    if y < 565 or x < 1683 and y < 627: return 'quarto'
    return 'corredor' if x > 1683 and y < 669 else 'is1'
