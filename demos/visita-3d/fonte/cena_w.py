#!/usr/bin/env python3
"""Fração W (T1 a sul, piso 3; igual à Q e à AC), a partir da planta 1:100 (paredes lidas dos vetores do PDF, em cm).
Mesmo sistema de eixos da V, que lhe fica a poente: x para nascente, y para sul. A instalação sanitária é o espelho da da X, que lhe fica nas costas."""
import bpy, bmesh, math
import cena as J, cena_y as Y, cena_u as U, cena_v as V, pecas_y as P
from cena import caixa, cil, torno, tubo, novo, ramos, folhas, puxador, frentes, uv_metros, _vira, GRUPOS, G, MATS, DEF, H
from cena_y import com, poe, T, base, meio, pecas, copia, tira, porta, I4, par, _c, _I, _E, _T, _t as _tom, PADV
from cena_d import janela, roupeiro
from cena_a import loc, pousado
from cena_u import forno
from mathutils import Vector, Matrix
# paleta própria desta fração: bouclé aveia, tabaco e verde-azeitona
DEF['sofa_w'] = ((.80, .70, .565), *DEF['sofa_y'][1:]); DEF['azeitona'] = ((.215, .215, .125), *DEF['manta'][1:]); DEF['tabaco'] = ((.33, .195, .11), *DEF['manta'][1:]); DEF['quadro_w1'] = (None, 'quadro_w1', 'uv', .85, 0, None)

# ---------------------------------------------------------------- paredes
YP, YN, YI = V.YP, V.YN, V.YI
PAR = ((1458.1, 1497, 60, YP), (1497, 1789.9, 60, 93.1), (1789.9, 1801.8, 60, 233.6), (1801.8, 2000.8, 60, 91.4), (1676.9, 1696.4, 221.4, 233.6), (1784.4, 1789.9, 221.4, 233.6),
 (1971.1, 1980.4, 91.4, 172.7), (1971.1, 1980.4, 278.5, 345.8), (1980.4, 2000.8, 91.4, 180.7), (1980.4, 2000.8, 270.9, 345.8), (2000.8, 2214, 320, 345.8), (2190, 2214, 345.8, 490), (2190, 2297, 490, 515.6), (2257.3, 2297, 515.6, YP),
 (1497, 1688.8, 263.7, 277.7), (1676.9, 1688.8, 233.6, 263.7), (1676.9, 1688.8, 277.7, 337.8), (1688.8, 1697.7, 325.5, 337.8), (1785.7, 1789.9, 325.5, 337.8), (1789.9, 1801.8, 325.5, YP),
 (1497, 1608.8, 772.1, YP), (1801.8, 1910.2, 772.1, YP), (2130.3, 2257.3, 772.1, YP))
LIO = ((1497, 1498.5, 93.1, 263.7), (1498.5, 1788.4, 93.1, 94.6), (1788.4, 1789.9, 93.1, 221.4), (1498.5, 1675.4, 262.2, 263.7), (1675.4, 1676.9, 219.9, 263.7), (1676.9, 1696.4, 219.9, 221.4), (1784.4, 1788.4, 219.9, 221.4))      # cerâmico Specks
# eixo, origem, vão, espessura, dobradiça, lado (ver cena_y): quarto e SAN 01, ambas a abrir para dentro
PORTAS = (('x', 1697.7, 325.5, 88, 12.3, 'b', 1), ('x', 1696.4, 219.9, 88, 13.7, 'b', -1))
# fachada, início, largura, folha de abrir (a nascente), largura da folha: VE 03 no quarto, VE 04 na sala
VAOS = (('s', 1608.8, 181.1, 1, 78), ('s', 1910.2, 220.1, 1, 100))
eixo_vao = V.eixo_vao
def arquitetura():
    G[0] = 'casca'; p = lambda *a, z0=-.01, z1=H + .01, m='parede': caixa('parede', *a, z0, z1, m)
    for r in PAR: p(*r)
    for r in LIO: p(*r, m='specks')
    for r in ((1696.4, 1784.4, 221.4, 233.6), (1697.7, 1785.7, 325.5, 337.8), (1980.4, 2000.8, 180.7, 270.9)): p(*r, z0=2.12)
    p(1696.4, 1784.4, 219.9, 221.4, z0=2.12, m='specks')
    for _, a, l, *_ in VAOS: p(a, a + l, YI, YP, z0=PADV)
    caixa('teto', 1458, 2297, 60, 817, H, H + .12, 'teto')
    for r in ((1795, 2130.3, 60, 817), (2130.3, 2200, 320, 515.6), (1458, 1795, 332, 817), (1683, 1795, 227, 332), (1458, 1683, 270, 332)): caixa('soalho', *r, -.1, 0, 'soalho')
    for r in ((1458, 1683, 60, 270), (1683, 1795, 60, 227)): caixa('flow', *r, -.1, 0, 'specks')
    caixa('grescoz', 2130.3, 2297, 515.6, 817, -.1, 0, 'flowstone')      # faixa direita, até 60 cm à frente dos armários, como na planta do piso 3
    G[0] = 'fixo'
    # rodapés 70 x 12 mm: (vira a, coordenada da face, início, fim)
    for v, c, a, b in (('e',1801.8,152.1,233.6),('e',1801.8,325.5,772.1),('n',772.1,1801.8,1910.2),('e',1910.2,772.1,799),('w',2130.3,772.1,799),('n',772.1,2130.3,2195),('w',1971.1,152.1,172.7),('w',1971.1,278.5,345.8),('s',345.8,1971.1,2130.3),
                       ('e',1688.8,233.6,325.5),('n',325.5,1791.7,1801.8),('s',233.6,1790.4,1801.8),
                       ('w',1789.9,337.8,799),('s',337.8,1676.9,1691.7),('e',1497,457.7,772.1),('n',772.1,1497,1608.8),('e',1608.8,772.1,799)):
        t = 1.2; caixa('rodape', *{'e': (c, c + t, a, b), 'w': (c - t, c, a, b), 's': (a, b, c, c + t), 'n': (a, b, c - t, c)}[v], 0, .07, 'lacado', .002, 1)
    for e, x, y, l, es, d, s in PORTAS: com(T(x, y), porta, l, es, d, s)
    for f, a, l, k, xm in VAOS: com(eixo_vao(f, a, l), janela, l, k, xm)
    n = {q: len(v) for q, v in GRUPOS.items()}; com(_vira('w', 1980.4, 180.7, 0) @ Matrix.Translation((.902, 0, 0)) @ Matrix.Diagonal((-1, 1, 1, 1)), Y.entrada)      # porta de entrada em espelho: dobradiça a norte, puxador a sul
    for q, v in GRUPOS.items():
        for o in v[n.get(q, 0):]: o.data.flip_normals()

# ---------------------------------------------------------------- cozinha e roupeiros
TT = 2.392; XC = (60.1, 120.2, 180.3, 225.2); WB = 256.5
def bancada():
    """COZ 09, parede nascente, dentro do nicho; local: x de norte (y = 515,6) para sul: forno com placa, gavetas, lava-loiça, máquina de loiça de 45 e armário. Tampo com 67 cm de fundo"""
    G[0] = 'fixo'; g = 'greige'; W = WB; L = 65.5; F = 67.0; fo, ga, ll, ml = XC; a, b, c, d = 127, 173, 12, 52
    caixa('rodacoz', .05, W, 0, 57, 0, .1, g)
    for r in ((.1, a - 1, 0, 62, .1, .868), (b + 1, W - .1, 0, 62, .1, .868), (a - 1, b + 1, 0, 62, .1, .66), (a - 1, b + 1, 0, c - 1, .66, .868), (a - 1, b + 1, d + 1, 62, .66, .868)): caixa('fundo', *r, 'junta')
    frentes(0, fo, L, .1, .27, [], 'carvalho'); forno(0, fo, .275, .86, L)
    for z0, z1 in ((.1, .36), (.36, .62), (.62, .868)): frentes(fo, ga, L, z0, z1, [], 'carvalho'); puxador((fo + ga) / 2, L, (z0 + z1) / 2, 0, 1)
    for p, q, x in ((ga, ll, ga + 6), (ll, ml, (ll + ml) / 2), (ml, W, ml + 6)): frentes(p, q, L, .1, .868, [], 'carvalho'); puxador(x, L, .80, 0, 1)
    for r in ((0, a, 0, F), (b, W, 0, F), (a, b, 0, c), (a, b, d, F)): caixa('tampo', *r, .868, .888, 'pedra')
    caixa('backsplash', 0, W, 0, 1.2, .888, 1.60, 'pedra'); caixa('backsplash', 0, 1.2, 1.2, F, .888, 1.60, 'pedra'); caixa('backsplash', W - 1.2, W, 1.2, F, .888, 1.60, 'pedra'); caixa('placa', 2, 58.6, 7, 57.5, .888, .8925, 'preto', .002, 2)
    for r in ((a, b, c, c + .4), (a, b, d - .4, d), (a, a + .4, c, d), (b - .4, b, c, d)): caixa('cuba', *r, .70, .886, 'inox')
    e = (a + b) / 2; caixa('cuba', a, b, c, d, .696, .702, 'inox'); torno('ralo', e, 32, [(.001, .7035), (.035, .7035), (.042, .7025)], 'cromado', 32)
    x, y = e / 100, -.065; cil('tor', e, 6.5, .888, .90, .026, 'cromado', bisel=.003); tubo('tor', [(x, y, .89), (x, y, 1.12), (x, y, 1.27), (x, y - .05, 1.315), (x, y - .13, 1.315), (x, y - .185, 1.27), (x, y - .19, 1.17)], .0115, 'cromado', res=16); tubo('tor', [(x + .02, y, .955), (x + .075, y, .985)], .007, 'cromado', suave=False)
    caixa('corpos', .1, W - .1, 0, 32.8, 1.60, TT, g); frentes(0, W, 34.8, 1.60, TT, [fo, ga, ll, ml], g)
    for x in (fo - 6, fo + 6, ll - 6, ll + 6, ml + 6): puxador(x, 34.8, 1.665, 0, 1)
    caixa('exaustor', .4, fo - .4, 2.5, 37.3, 1.572, 1.60, 'inox', .002, 1); caixa('led', 3, W - 3, 27.5, 29, 1.594, 1.5995, 'luz')
def colunas():
    """três colunas altas a seguir à parede da entrada; local: x de norte para sul: bomba de calor, frigorífico encastrado e micro-ondas"""
    G[0] = 'fixo'; g = 'greige'; L = 59.5; a, b, W = 59.7, 119.8, 169.75; caixa('rodacoz', .1, W - 2, 0, 50, 0, .1, g); caixa('corpo', .1, W, 0, 57.2, .1, TT, g); caixa('corpo', W - 1.9, W, 0, 57.2, 0, .1, g)
    for p, q, x in ((0, a, a - 6), (a, b, a + 6)):
        frentes(p, q, L, .1, .88, [], g); frentes(p, q, L, .88, 2.02, [], g); frentes(p, q, L, 2.02, TT, [], g)
        for z in (.80, .97): puxador(x, L, z, 0, 1)
    frentes(b, W, L, .1, .88, [], g); frentes(b, W, L, 1.36, TT, [], g); forno(b, W, .885, 1.355, L); puxador(b + 6, L, .80, 0, 1); puxador(b + 6, L, 1.44, 0, 1)
def cozinha(): com(_vira('w', 2257.3, 515.6, 0), bancada); com(_vira('w', 2190, 345.8, 0), colunas)
def roupeiros():
    com(_vira('s', 1803.6, 91.4, 0), roupeiro, 165.7, 59.3, [41.4, 82.85, 124.3], (36.4, 46.4, 119.3, 129.3), 2.392)      # entrada: máquina de lavar roupa e quadro elétrico
    for r in ((1801.8, 1803.6, 148.3, 152.1, 0, 2.398), (1969.3, 1971.1, 148.3, 152.1, 0, 2.398), (1803.6, 1969.3, 148.3, 152.1, 2.392, 2.3985)): caixa('aroroup', *r, 'carvalho')
    com(_vira('e', 1497, 457.6, 0), roupeiro, 119.7, 60, [59.85], (54.8, 64.8), 2.392); com(_vira('s', 1557.2, 277.7, 0), roupeiro, 119.6, 60.1, [59.8], (54.8, 64.8), 2.392)      # quarto, em L

# ---------------------------------------------------------------- instalação sanitária (peças da J)
LAVS = (('s', 1733, 94.6, -109.8, 55.2),); ESPELHOS = [(x, y, v) for v, x, y, *_ in LAVS]
WCS = (('n', 1636.9, 262.2, 31),); DUCHES = (('s', 1543.6, 94.6),)
TOALHEIROS = (('n', 1636.9, 262.2),); ZT = .40                       # por cima da sanita: no ponto do projeto (parede nascente) fica atrás da porta aberta
def sanitarias():
    L = pecas(J.sanitaria); N = lambda *n: [o for o in L if base(o) in n]; s = .776
    lav = N('lav', 'valv', 'torlav', 'espelho', 'esparo', 'aplq', 'aplql', 'frasco', 'frascot', 'copo'); wc = N('sanita', 'tampo_s', 'placac', 'placab'); rolo = N('rolo', 'rolop'); du = N('ralol', 'braco', 'chuv', 'term', 'mang', 'mchuv'); toa = N('toalha')
    Ml = Matrix.Translation((-5.75, s, 0)); Mw = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-6.365, 2.424, 0)); Md = Matrix.Translation((-7.30, s, 0)); prof = Matrix.Diagonal((1, .90, 1, 1))      # móvel com 41 cm: com 45 a porta aberta batia-lhe
    for v, x, y, x0, x1 in LAVS:
        M = _vira(v, x, y, 0); poe(M @ T(0, -1.5) @ Ml, copia([o for o in lav if base(o) in ('lav', 'valv', 'torlav')])); poe(M @ Ml, copia([o for o in lav if base(o) not in ('lav', 'valv', 'torlav')])); com(M @ prof, Y.movel_is, x0, x1, (x0 + x1) / 2); poe(M @ prof @ T(-52, 0) @ Ml, copia(toa))
    for v, x, y, dr in WCS: M = _vira(v, x, y, 0); poe(M @ Mw, copia(wc)); poe(M @ T(dr, 0) @ Mw, copia(rolo))
    for v, x, y in DUCHES: poe(_vira(v, x, y, 0) @ Md, copia(du))
    tira(L); com(_vira('w', 1589, 94.6, 0), Y.resguardo, 167.6)
    for v, x, y in TOALHEIROS: com(_vira(v, x, y, ZT), P.toalheiro, 1)

# ---------------------------------------------------------------- eletricidade e AVAC (projeto 1697, fração 1.4 do piso 2 (tipo): ELE-401, 441, 501 e 601; UI: MCL-161 do piso 3, fração 1.7)
# pontos centrados com os objetos, a pedido do cliente
FOCOS = ((1614.7, 394.6, 20, H), (1731.5, 394.6, 20, H), (1636.9, 171, 18, H), (1733, 171, 18, H), (1844, 190, 18, H), (1928.8, 190, 18, H), (2162, 585, 18, H), (2162, 700, 18, H))
MESA = (1974, 425); SOFA = (2066, 657); MC = (1904, 657); MOVEL = 657; QUADRO = 500; PAPEL = (0, 0); APT = (62, -190, -33)
DISCOS = [(1856, 772.1, 'n', 1.62), (1801.8, 395, 'e', 1.75), (2050, 345.8, 's', 1.75), (1688.8, 279.5, 'e', 1.75)]
CAMAS = (('e', 1497, 647),); ESPELHO = 492
PLP_EXT = ((1553, YN, 's'), (1856, YN, 's')); PAVIM = None
UIS = (('n', 1553, 772.1, 'UI 1.7.1'), ('n', 1856, 772.1, 'UI 1.7.2')); UI_Z = J.UI_Z
_V = 'Comutador: luzes da varanda.'; _A = 'Comutador duplo: apliques e candeeiro da mesa.'; _B = 'Comutador duplo: aplique e ponto de teto da zona de estar, este deixado por equipar.'
APARELHOS = [
    ('i1', 1971.1, 292, 1.10, 'w', _I, 'Interruptor: focos da entrada.'), ('i2', 1971.1, 299.1, 1.10, 'w', _I, _A), ('e', 1971.1, 306.2, 1.10, 'w', _E, 'Comando local do estore da sala.'), *par(1971.1, 299.1, .30, 'w', 1, _tom, 'y'),
    ('i2', 2086.3, 345.8, 1.10, 's', _I, _B), ('i2', 1801.8, 391.5, 1.10, 'e', _I, _A), ('i2', 1801.8, 398.6, 1.10, 'e', _I, _B), *par(1801.8, 395, .30, 'e', 1, _tom, 'y'), *par(1801.8, MOVEL, .62, 'e', 3, 'Conjunto de três tomadas Schuko, para a televisão.', 'y'), ('i1', 1816, 772.1, 1.10, 'n', _I, _V),
    ('i1', 2256.1, 627, 1.10, 'w', _I, 'Comutador: luz da bancada.'), *par(2256.1, 599, 1.10, 'w', 2, 'Conjunto de duas tomadas Schuko na bancada, IP21, ao lado da placa: no projeto calham por cima dela.', 'y'),
    ('i2', 1796.1, 233.6, 1.10, 's', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), *par(1688.8, 279.5, .30, 'e', 1, _tom, 'y'),
    ('i1', 1684.2, 337.8, 1.10, 's', _I, 'Comutador: apliques de cabeceira.'), ('i1', 1684.2, 337.8, 1.171, 's', _I, 'Interruptor: focos do quarto.'), ('e', 1684.2, 337.8, 1.242, 's', _E, 'Comando local do estore do quarto.'), *par(1684.2, 337.8, .30, 's', 1, _tom, 'x'),
    *par(1789.9, 647, .30, 'w', 2, 'Conjunto de duas tomadas Schuko, para a televisão.', 'y'), ('i1', 1597, 772.1, 1.10, 'n', _I, _V), *par(1497, 482, .90, 'e', 2, 'Conjunto de duas tomadas Schuko à secretária.', 'y'),
    *par(1788.4, 116, 1.10, 'w', 1, 'Tomada Schuko junto ao lavatório.', 'y')]
CAB = [(tp, *loc(*c, u + (k - .5) * 7.1, 3.6), .78, c[0], tt, tx) for c in CAMAS for u in (-93, 95) for k, tp, tt, tx in ((0, 'i2', _I, 'Comutador duplo: focos e aplique de cabeceira.'), (1, 't', _T, 'Tomada Schuko à cabeceira.'))]
def _u(): U.__dict__.update({k: globals()[k] for k in 'FOCOS DISCOS MESA CAMAS ESPELHOS TOALHEIROS PLP_EXT UIS UI_Z APARELHOS CAB PAPEL'.split()})      # as funções da U passam a ler os pontos desta fração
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
def sofa(x, y):
    """sofá de dois lugares e meio, 182 x 98 cm, da família do da V; encosto em x, y: eixo"""
    b = Y.bloco; b('sofab', x + 6, x + 92, y - 88, y + 88, .035, .25, raio=.05, barriga=.006)
    for s in (-1, 1): b('sofabr', x + 2, x + 96, *sorted((y + s * 91, y + s * 69)), .04, .60, raio=.10, barriga=.02)
    for i in range(2): p = y - 69 + 69 * i; b('sofae', x, x + 30, p + .3, p + 68.7, .20, .76, raio=.10, barriga=.022); b('sofaas', x + 26, x + 98, p + .3, p + 68.7, .22, .45, raio=.085, barriga=.028)
    for yy, xx, d, m, rz, inc in ((-48, 47, .50, 'tabaco', 10, 68), (-27, 60, .42, 'papel', -9, 62), (47, 47, .50, 'azeitona', -12, 68)): J.almofada('alm', Vector(((x + xx) / 100, -(y + yy) / 100, .44 + d * .44)), (d, d, .17), m, (0, math.radians(inc), math.radians(rz)), 2.5)
def mobiliario():
    L = pecas(J.mobiliario); N = lambda *n: [o for o in L if base(o) in n]; G[0] = 'movel'
    cl = [o for o in L if meio(o)[0] > 500 and meio(o)[1] > 490 and base(o) not in ('cortina', 'calha', 'painel', 'painelt', 'ap', 'apa', 'apf', 'apt', 'apo')]
    Y.cama(cl, *CAMAS[0], {'terracota': 'azeitona', 'manta': 'areia'}, (P.mesa_pedra, P.mesa_pedra))
    # zona de estar: sofá de dois lugares, como na planta, de costas para a cozinha, de frente para a televisão, e mesa de centro japandi
    n0 = len(GRUPOS['movel']); sofa(0, 0); s = GRUPOS['movel'][n0:]; poe(T(*SOFA) @ Matrix.Rotation(math.pi, 4, 'Z'), s); troca(s, {'sofa': 'sofa_w'})
    caixa('tapete', 1846, 2012, SOFA[1] - 118, SOFA[1] + 104, 0, .024, 'tapete_v', .011, 4); n0 = len(GRUPOS['movel']); V.mesa_japandi(*MC, 27, 55); troca(GRUPOS['movel'][n0:], {'salva': 'azeitona'})
    # móvel suspenso e televisão, na parede das três tomadas
    a0 = MOVEL - 82.5; w = 1801.8; o = caixa('mbaixo', w + .2, w + 37.9, a0, a0 + 165, .20, .50, 'madeira', .002, 1); o['veio'] = 1
    for i in range(3): o = caixa('mbaixof', w + 37.9, w + 39.9, a0 + 55 * i + .15, a0 + 55 * i + 54.85, .202, .498, 'madeira', .0015, 1); o['veio'] = 1; o['desl'] = i * .8
    caixa('tv', w + .3, w + 4.3, MOVEL - 40, MOVEL + 40, .85, 1.35, 'preto'); caixa('tv', w + 4.1, w + 6.5, MOVEL - 72.5, MOVEL + 72.5, .72, 1.535, 'preto', .002, 1); caixa('tve', w + 6.4, w + 6.7, MOVEL - 71.8, MOVEL + 71.8, .73, 1.528, 'ecra')
    caixa('liv', w + 8, w + 30, a0 + 10, a0 + 40, .501, .52, 'livro2', .002, 1); caixa('liv', w + 9, w + 28, a0 + 12, a0 + 38, .52, .536, 'papel', .002, 1); torno('taca', w + 19, a0 + 25, [(.001, .537), (.03, .537), (.058, .566), (.062, .588), (.058, .588), (.05, .57), (.001, .545)], 'areia', 40)
    # mesa redonda de 90 cm com quatro cadeiras, como na planta
    x, y = MESA; torno('mj', x, y, [(.001, .715), (.435, .715), (.447, .722), (.45, .733), (.447, .744), (.438, .75), (.001, .75)], 'madeira', 112); torno('mjp', x, y, [(.001, 0), (.215, 0), (.22, .006), (.16, .10), (.115, .30), (.115, .45), (.17, .64), (.24, .715), (.001, .715)], 'madeira', 80)
    for a in (45, 135, 225, 315): a = math.radians(a); Y.cadeira_m(x + 55 * math.sin(a), y + 55 * math.cos(a), a)
    torno('jarra', x - 6, y - 4, [(.001, .753), (.05, .753), (.070, .79), (.072, .85), (.048, .91), (.032, .93), (.036, .955), (.030, .955), (.027, .93), (.001, .92)], 'azeitona', 56); folhas('ramagem', ((x - 6) / 100, -(y - 4) / 100, 1.07), 330, .22, .32, .05)
    torno('prato', x + 17, y + 13, [(.001, .753), (.10, .753), (.14, .775), (.142, .781), (.10, .762), (.001, .76)], 'nogueira', 56)
    for a, d, h in ((.3, .042, 0), (2.4, .042, 0), (4.5, .042, 0), (1.2, .005, .055)): torno('fruta', x + 17 + 100 * d * math.cos(a), y + 13 + 100 * d * math.sin(a), [(.001, 0), (.02, .003), (.034, .018), (.038, .036), (.034, .055), (.02, .068), (.001, .071)], 'laranja', 28, .762 + h)
    p = []
    for i in range(73): t = math.pi * (i / 72 - .5) * .97; p.append((.28 * math.cos(t)**.72 + .045 - .0025 * (i % 2), 1.72 + .125 * math.sin(t)))
    torno('cand', x, y, p, 'papel', 80); tubo('cabo', [(x / 100, -y / 100, 1.53), (x / 100, -y / 100, 1.98)], .006, 'preto', suave=False); tubo('cabo', [(x / 100, -y / 100, 1.98), (x / 100, -y / 100, H)], .0028, 'preto', suave=False); cil('floreta', x, y, H - .03, H, .055, 'preto', bisel=.004); torno('lamp', x, y, [(.001, 1.67), (.03, 1.68), (.045, 1.72), (.03, 1.76), (.001, 1.77)], 'luz', 24)
    # quadro alto pousado no chão, entre a televisão e a passagem para o quarto; no quarto, espelho igual
    n0 = len(GRUPOS['movel']); pousado(_vira('e', 1803, QUADRO, 0)); troca(GRUPOS['movel'][n0:], {'quadro2': 'quadro_w1'}); pousado(_vira('w', 1788.7, ESPELHO, 0), True)
    # secretária do quarto, entre o roupeiro e a cama, como na planta
    caixa('secr', 1498.4, 1617, 458.4, 506, .715, .745, 'madeira', .004, 2)['veio'] = 1
    for sx in (1503, 1612):
        for sy in (463, 501): J.perna((sx / 100, -sy / 100, .715), (sx / 100, -sy / 100, 0), .017, .012)
    J.cadeira(1572, 446, math.pi); sec = [o for o in N('port', 'lapis') + [o for o in N('liv') if meio(o)[1] < 480 and meio(o)[0] > 590]]
    poe(T(1558, 482) @ T(-656, -440), copia(sec))
    # cozinha: apontamentos da J, ao longo da bancada
    K = _vira('w', 2257.3, 515.6, 0); c = [o for o in L if meio(o)[1] < 110 and meio(o)[0] < 480 and meio(o)[2] > .8]
    for o in copia(c): q = meio(o)[0]; poe(K @ (T(APT[0], -74) if q < 170 else T(APT[1], -74) if q > 370 else T(APT[2], -76.5)), [o])
    tira(L); G[0] = 'movel'
    # véus de teto a chão; na sala, com cortinado em linho nas pontas
    for y, a, F, C in ((772.1, 2130.3, ((24, 108), (120, 194)), ((-6, 22), (196, 219))), (772.1, 1789.9, ((2, 20), (84, 186)), ())):
        M = _vira('n', a, y, 0); n0 = len(GRUPOS['movel'])
        for p, q in C: com(M, Y.veus, p, q, 8)
        for o in GRUPOS['movel'][n0:]: o['mat'] = 'cortina'; o.data.materials.clear(); o.data.materials.append(J.mat('cortina'))
        for p, q in F: com(M, Y.veus, p, q, 8)
        com(M, lambda: caixa('calha', min(p for p, _ in (*F, *C)) - 1, max(q for _, q in (*F, *C)) + 1, 5.5, 10.5, 2.385, 2.40, 'branco'))

# ---------------------------------------------------------------- varanda e envolvente
def exterior():
    """varanda corrida a sul, com cerca de 1 m: lajetas 50 x 50, guarda de 1,10 m e pilares em aço à cor bronze, tapa-vistas nas duas pontas e máquina exterior em frente à cozinha"""
    G[0] = 'fora'; X0, X1, Y1 = 400, 3400, 920
    caixa('lajes', X0, X1, 0, Y1 + 6, 2.61, 2.86, 'betao'); caixa('lajes', X0, X1, 0, Y1 + 6, -.36, -.075, 'betao')
    bm = bmesh.new(); nx, ny = 60, 2; w, h = (X1 - X0) / nx, (Y1 - YN) / ny
    for i in range(nx):
        for j in range(ny): x, y = (X0 + i * w + .25) / 100, -(YN + j * h + .25) / 100; bm.faces.new([bm.verts.new(p) for p in ((x, y, -.02), (x, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y, -.02))])
    novo('lajetas', bm, 'betao'); b = [X0]; c = (YP, YN)
    for _, a, l, *_ in VAOS: b += [a + 5, a + l - 5]; caixa('fach', a + 5, a + l - 5, *c, 2.13, 2.61, 'betao')
    for p, q in zip(b[::2], [*b[1::2], X1]): caixa('fach', p, q, *c, -.075, 2.61, 'betao')
    caixa('fach', X0, 1458.1, 0, YP, -.075, 2.61, 'betao'); caixa('fach', 2297, X1, 0, YP, -.075, 2.61, 'betao')
    for x in (661, 955, 1250, 1544, 1840, 2135, 2430, 2725, 3020, 3315): caixa('pilar', x - 6, x + 6, 893, 905, -.02, 2.61, 'bronze', .003, 1)
    y = 912; caixa('corrimao', X0, X1, y - 2.5, y + 2.5, 1.06, 1.08, 'bronze', .002, 1); caixa('corrimao', X0, X1, y - 1, y + 1, .06, .08, 'bronze'); k = X0 + 5
    while k < X1: caixa('balaustres', k - .75, k + .75, y - .75, y + .75, .08, 1.06, 'bronze'); k += 11
    for x in (1478, 2280): n0 = len(GRUPOS['fora']); J.tapavista(0, 1.5, 88); poe(_vira('s', x, YN, 0), GRUPOS['fora'][n0:])
    # unidade exterior UE 1.7
    caixa('ue', 2139, 2235, 832, 866, .06, .78, 'branco', .012, 3); caixa('uep', 2145, 2151, 835, 863, -.02, .06, 'junta'); caixa('uep', 2223, 2229, 835, 863, -.02, .06, 'junta')
    com(_vira('s', 2179, 866, 0), lambda: [tubo('ueg', [(r * math.cos(t * math.pi / 16), -.006, .42 + r * math.sin(t * math.pi / 16)) for t in range(33)], .003, 'junta', suave=False) for r in (.06, .12, .18, .24, .29)])
def envolvente():
    V.envolvente()
    for o in GRUPOS['longe']: o.matrix_world = Matrix.Translation((10, 0, 0)) @ o.matrix_world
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
def luz(sc, sol=(24, 212)): _u(); V.VAOS = VAOS; V.luz(sc, sol)       # fachada a sul, como a V
DIA = V.DIA
def reforcos(): return [(eixo_vao(f, a, l) @ Matrix.Translation((l / 200, .50, 1.2)) @ Matrix.Rotation(math.radians(90), 4, 'X'), l / 100, e) for (f, a, l, *_), e in zip(VAOS, (14, 27))]
IS_LUZ = ((1690, 165),)
SONDAS = {'sala': (19.3, -5.3, 1.35), 'cozinha': (21.6, -6.4, 1.35), 'entrada': (18.9, -2.3, 1.35), 'corredor': (17.45, -2.8, 1.35), 'quarto': (17.4, -5.2, 1.35), 'is1': (16.9, -1.75, 1.35)}
NAV = (14.4, -9.4, 9.0, 9.0); INI = (18.9, -2.3); FORA = (19.8, -6.0, 1.5)
CAMS_EXTRA = [(17.73, -ESPELHO / 100 + u, z) for u in (-.55, 0, .55) for z in (.12, .7, 1.3, 1.95)]      # pontos junto ao espelho do quarto
CHEGADAS = {'Sala': (19.0, -5.3), 'Cozinha': (21.25, -6.5), 'Entrada': (18.9, -2.3), 'Corredor': (17.45, -2.8), 'Quarto': (17.45, -5.2), 'IS': (16.6, -1.8)}
def tapar():
    """envolvente opaca só para o cálculo: caixa exterior menos os vãos, e o miolo dos caixilhos"""
    bm = bmesh.new()
    def cx(x0, x1, y0, y1, z0, z1, M=I4):
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = M @ Vector(((x0 + (v.co.x + .5) * (x1 - x0)) / 100, -(y0 + (v.co.y + .5) * (y1 - y0)) / 100, z0 + (v.co.z + .5) * (z1 - z0)))
    A, B = 1457, 2298; cx(A, B, 58, 818, 2.425, 2.6); cx(A, B, 58, 818, -.3, -.02); cx(A, 1490, 58, 807, -.3, 2.6); cx(A, 2010, 56, 85, -.3, 2.6); cx(2001.5, B, 58, 335, -.3, 2.6); cx(2200, B, 335, 508, -.3, 2.6); cx(2266, B, 500, 807, -.3, 2.6); p = A
    for a, l in (*((a + 5, l - 10) for _, a, l, *_ in VAOS), (B, 0)):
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
    nova('AREA', 10, R('w', 2257.3, 515.6, 28.2, 1.592, 128), shape='RECTANGLE', size=.02, size_y=2.48)
    for x, y, v, z in DISCOS:
        nova('POINT', .28, R(v, x, y, 5, z), (1, .80, .58), shadow_soft_size=.012); q = nova('AREA', 6, R(v, x, y, 5.6, z), shape='DISK', size=.33); q.matrix_world = _vira(v, x, y, z) @ T(0, 5.6) @ Matrix.Rotation(math.radians(-90), 4, 'X'); q.visible_camera = False
    for x, y, v in PLP_EXT:
        for s, e in ((1, 8), (-1, 22)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    nova('POINT', 58, (MESA[0] / 100, -MESA[1] / 100, 1.72), (1, .85, .68), shadow_soft_size=.15)
    for v, x, y in CAMAS:
        for u in (-93, 93): nova('SPOT', 15, R(v, x, y, 23.5, 1.33, u), (1, .85, .68), spot_size=math.radians(150), spot_blend=.35, shadow_soft_size=.03)
    for x, y, v in ESPELHOS: nova('POINT', 7, R(v, x, y, 9, 2.06), (1, .85, .68), shadow_soft_size=.05)
def interior(x, y):                                                   # divisão de um ponto (cm), para sondas e luz de dia
    if x > 2128 and y > 344: return 'cozinha'
    if x > 1795: return 'entrada' if y < 330 else 'sala'
    if y > 332 or x < 1683 and y > 270: return 'quarto'
    return 'corredor' if x > 1683 and y > 227 else 'is1'
