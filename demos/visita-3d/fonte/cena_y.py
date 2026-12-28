#!/usr/bin/env python3
"""Fração Y (T3, piso 3; igual a S e AE nos pisos 2 e 4), a partir da planta 1:100 (paredes lidas dos vetores do PDF, em cm).
Usa os materiais, peças e regras de cena.py (fração J). x para nascente, y para sul; face interior da parede poente em x = 97,5."""
import bpy, bmesh, math, random
import cena as J
import pecas_y as P
from cena import caixa, cil, torno, tubo, almofada, macio, novo, cortina, ramos, folhas, perna, puxador, frentes, aplique_disco, maquina, uv_metros, _vira, GRUPOS, G, MATS, DEF, H
from mathutils import Vector, Matrix
I4 = Matrix.Identity(4)
# tons do mobiliário da Y, mais quentes, segundo a imagem do cliente (os acabamentos de projeto não mudam)
DEF['sofa'] = ((.70, .565, .42), *DEF['sofa'][1:]); DEF['madeira'] = ((.70, .645, .56), *DEF['madeira'][1:]); DEF['tapete'] = ((.80, .72, .62), *DEF['tapete'][1:]); DEF['veu'] = ((.74, .66, .55), *DEF['veu'][1:])
DEF['flowstone'] = (None, 'flowstone_y', (1.8, 1.8), .55, 0, None)     # Aleluia Flow Stone Sand 45x90, ref. P9176R: cozinha e lavandaria
DEF['abajur'] = ((.90, .82, .70), 'linho', (.3, .3), .92, 0, None); DEF['gravado'] = ((.42, .41, .39), None, 1, .6, 0, None); DEF['quadro2'] = (None, 'quadro_y', 'uv', .85, 0, None); DEF['pele'] = ((.020, .017, .015), None, 1, .42, 0, None); DEF['nogueira2'] = ((.40, .27, .19), 'carvalho', (.7, 1.1), .32, 0, None); DEF['latao2'] = ((.50, .36, .17), None, 1, .36, 1, None)
DEF['palha'] = ((.80, .62, .40), 'linho', (.16, .16), .9, 0, 'linho_n')          # assento entrançado das cadeiras de refeições
def base(o): return o.name.split('.')[0]
def com(M, f, *a, **k):
    """executa f em eixos locais (parede em y = 0, a sair para sul) e leva as peças novas para o sítio"""
    n = {q: len(v) for q, v in GRUPOS.items()}; r = f(*a, **k); poe(M, [o for q, v in GRUPOS.items() for o in v[n.get(q, 0):]]); return r
def poe(M, L):
    for o in L: o.data.transform(M @ o.matrix_world); o.matrix_world = I4.copy()
def T(x, y, z=0): return Matrix.Translation((x / 100, -y / 100, z))

# ---------------------------------------------------------------- paredes
PAR = ((-54.9,88,1285,1294.5),(-54.9,-45.4,1294.5,1565.4),(-45.4,85.5,1555.9,1565.4),(65,97.5,862.8,947),(65,97.5,1037,1045),(65,97.5,1045,1289.8),(85.5,97.5,1289.8,1442.6),(85.5,97.5,1530.6,1565.4),
 (88,97.5,89.3,644.3),(88,108,644.3,653.8),(88,117.5,853.3,862.8),(97.5,134.9,1530.9,1540.4),(97.5,168,114.3,123.8),(97.5,332.9,1074.4,1086.4),(108,117.5,656.3,853.3),(108,364.5,644.3,656.3),(117.5,355,850.8,862.8),
 (125.4,134.9,1540.4,1565.4),(158.5,168,89.3,114.3),(332.9,342.4,1530.9,1565.4),(342.4,382.4,1530.9,1540.4),(348,357.5,89.3,123.8),(352.5,364.5,547.8,552.3),(352.5,364.5,640.3,644.3),(352.5,364.5,656.3,706.8),(352.5,364.5,794.8,834.8),
 (352.5,391,535.8,547.8),(355,397.4,832.3,862.8),(357.5,384.5,114.3,123.8),(375,384.5,123.8,366.3),(375,387,375.8,535.8),(375,409,366.3,375.8),(382.4,391.9,1530.9,1565.4),(397.5,409,98.8,366.3),(397.5,572,89.3,98.8),
 (409,478.5,363.8,375.8),(479,895.6,535.8,547.8),(485.3,861.1,850.8,862.8),(485.4,497.4,547.8,552.3),(485.4,497.4,640.3,850.8),(566.5,572,363.8,375.8),(572,584,89.3,375.8),(584,681.1,104.3,113.8),(591.9,601.4,1540.4,1565.4),
 (591.9,662.3,1530.9,1540.4),(652.8,662.3,1540.4,1565.4),(671.6,681.1,89.3,104.3),(861.1,870.6,89.3,187.1),(861.1,870.6,417.1,535.8),(861.1,870.6,777.8,888.3),(861.1,870.6,1118.3,1237.8),(861.1,870.6,1467.8,1565.4),
 (870.6,895.6,177.6,187.1),(870.6,895.6,417.1,426.6),(870.6,895.6,777.8,787.3),(870.6,895.6,878.8,888.3),(870.6,895.6,1118.3,1127.8),(870.6,895.6,1228.3,1237.8),(870.6,895.6,1467.8,1477.3))
LIO = ((117.5,119,657.8,850.8),(117.5,351,656.3,657.8),(119,352.5,849.3,850.8),(351,352.5,656.3,706.8),(351,352.5,794.8,849.3),(409,410.5,98.8,363.8),(410.5,478.5,362.3,363.8),(410.5,572,98.8,100.3),(566.5,570.5,362.3,363.8),(570.5,572,100.3,363.8))   # cerâmico Specks
# portas interiores: eixo da parede, origem (x0, y0), vão, espessura, dobradiça (a: início, b: fim), lado para onde abre (-1 norte/nascente, 1 sul/poente)
PORTAS = (('y',352.5,552.3,88,12,'b',1),('x',391,535.8,88,12,'a',-1),('y',485.4,552.3,88,12,'a',-1),('y',351,706.8,88,13.5,'a',1),('x',478.5,362.3,88,13.5,'b',-1),('x',397.4,850.8,87.9,12,'b',-1),('y',85.5,1442.6,88,12,'b',1))
# vãos exteriores: fachada, início na planta, largura, folha de abrir (0 fixo; -1/1 lado da folha nos eixos locais), VE 01, 03, 04, 06 e 07
VAOS = (('n',168,180,1),('n',681.1,180,1),('e',187.1,230,0),('e',547.8,230,1),('e',888.3,230,1),('e',1237.8,230,0),('s',134.9,198,1),('s',391.9,200,-1),('s',662.3,198.8,0))
PADV = 2.16
def eixo_vao(f, a, l): return {'n': _vira('n', a + l, 89.3, 0), 'e': _vira('e', 895.6, a + l, 0), 's': _vira('s', a, 1565.4, 0)}[f]
def porta(L, e, dob, lado):
    q = dict(m='lacado', bisel=.002, seg=1); zt = 2.12
    for y in ((-1.5, 0), (e, e + 1.5)):
        caixa('guarn', -6, 0, *y, 0, zt + .06, **q); caixa('guarn', L, L + 6, *y, 0, zt + .06, **q); caixa('guarn', 0, L, *y, zt, zt + .06, **q)
    caixa('aro', 0, 3, 0, e, 0, zt, 'lacado'); caixa('aro', L - 3, L, 0, e, 0, zt, 'lacado'); caixa('aro', 3, L - 3, 0, e, zt - .03, zt, 'lacado')
    c = L - 7; x0 = 3.5 if dob == 'a' else L - 7.5; y0, y1 = (e + 2, e + 2 + c) if lado > 0 else (-2 - c, -2); caixa('folha', x0, x0 + 4, y0, y1, .008, 2.085, **q)
    yy = y1 - 6 if lado > 0 else y0 + 6; t = Vector((0, 1 if lado > 0 else -1, 0))
    for s, x in ((1, x0 + 4), (-1, x0)):
        p = Vector((x / 100, -yy / 100, 1.05)); n = Vector((s, 0, 0)); tubo('mac', [p, p + n * .006], .025, 'inox', suave=False); tubo('mac', [p, p + n * .035, p + n * .052 + t * .015, p + n * .052 + t * .06, p + n * .052 + t * .125], .0095, 'inox')
def janela(L, folha):
    """PVC W76 à cor bronze, 2,20 m; origem na face interior do painel de betão, a sair para fora"""
    y0, y1, zt, a = -10.5, -3, 2.20, 5.5; X = lambda p, q: (p, q) if folha <= 0 else (L - q, L - p); k = dict(m='bronze', bisel=.003, seg=1)
    def q(xa, xb, za, zb, y, l):
        caixa('caix', *X(xa, xa + l), *y, za, zb, **k); caixa('caix', *X(xb - l, xb), *y, za, zb, **k); caixa('caix', *X(xa + l, xb - l), *y, za, za + l / 100, **k); caixa('caix', *X(xa + l, xb - l), *y, zb - l / 100, zb, **k)
    g = G[0]; q(0, L, 0, zt, (y0, y1), a); caixa('soleira', 5, L - 5, -3, 14, -.03, .004, 'bronze')
    if not folha: G[0] = 'vidro'; caixa('vidro', a, L - a, -7, -6, .055, zt - .055, 'vidro'); G[0] = g; return
    xm = 100; caixa('caix', *X(xm - 3, xm + 3), y0, y1, .055, zt - .055, **k); q(3.5, xm - 1.5, .035, zt - .035, (y0 - 2, y1 - 2), 7.5)
    G[0] = 'vidro'; caixa('vidro', *X(xm + 3, L - a), -7, -6, .055, zt - .055, 'vidro'); caixa('vidro', *X(11, xm - 9), -9, -8, .11, zt - .11, 'vidro'); G[0] = g
    s = -1 if folha <= 0 else 1; cx = X(xm - 5.2, xm - 5.2)[0] / 100; c = Vector((cx, .125, 1.03)); n = Vector((0, 1, 0)); caixa('esc', cx * 100 - 1.5, cx * 100 + 1.5, -13.4, -12.4, .965, 1.095, 'inox', .003, 2); tubo('puxj', [c, c + n * .04, c + n * .05 + Vector((s * .02, 0, 0)), c + n * .05 + Vector((s * .13, 0, 0))], .009, 'inox')
def arquitetura():
    G[0] = 'casca'; p = lambda *a, z0=-.01, z1=H + .01, m='parede': caixa('parede', *a, z0, z1, m)
    for r in PAR: p(*r)
    for r in LIO: p(*r, m='specks')
    for e, x, y, l, es, *_ in PORTAS:                              # padieiras das portas; do lado da IS forra-se a cerâmico
        r = (x, x + l, y, y + es) if e == 'x' else (x, x + es, y, y + l); r = (352.5, *r[1:]) if x == 351 else (*r[:2], 363.8, r[3]) if x == 478.5 else r; p(*r, z0=2.12)
    p(351, 352.5, 706.8, 794.8, z0=2.12, m='specks'); p(478.5, 566.5, 362.29, 363.8, z0=2.12, m='specks'); p(65, 97.5, 947, 1037, z0=2.12)
    for f, a, l, _ in VAOS: p(*{'n': (a, a + l, 89.3, 98.8), 'e': (861.1, 895.6, a, a + l), 's': (a, a + l, 1530.9, 1565.4)}[f], z0=PADV)
    p(168, 348, 98.8, 123.8, z0=PADV); p(681.1, 861.1, 98.8, 113.8, z0=PADV)
    p(65, 88, 60, 862, z0=-.01)                                      # caixa de escadas e vizinho: só fecham a casca
    caixa('teto', -60, 910, 74, 1580, H, H + .12, 'teto')
    for r in ((85,397,76,541),(85,358,541,650),(358,900,541,857),(572,900,76,369),(397,900,369,541),(334,900,857,1577),(60,334,857,1080)): caixa('soalho', *r, -.1, 0, 'soalho')
    for r in ((397,572,76,369),(85,358,650,857)): caixa('flow', *r, -.1, 0, 'specks')
    for r in ((60,334,1080,1285),(-60,334,1285,1577)): caixa('grescoz', *r, -.1, 0, 'flowstone')
    G[0] = 'fixo'
    # rodapés 70 x 12 mm: (vira a, coordenada da face, início, fim)
    for v, c, a, b in (('e',97.5,364,414),('s',123.8,97.5,168),('s',123.8,348,375),('w',375,123.8,535.8),('n',535.8,352.5,375),('n',644.3,156,352.5),('s',113.8,584,681),('w',861.1,98.8,187),('w',861.1,417,475),('n',535.8,485,502),('e',387,375.8,535.8),('s',375.8,387,472),('s',375.8,573,584),
                       ('e',364.5,646.5,700.5),('e',364.5,801,832),('w',485.4,646.5,850.8),('e',497.4,646.5,671),('s',547.8,497.4,861),('n',850.8,557,620),('w',861.1,777.8,850.8),('s',862.8,337,391),('s',862.8,491.5,861),('w',861.1,862.8,888),('w',861.1,1118.3,1237.8),('w',861.1,1467.8,1530.9),
                       ('n',1530.9,97.5,134.9),('n',1530.9,332.9,391.9),('n',1530.9,591.9,662.3),('n',1074.4,97.5,332.9),('e',332.9,1074.4,1086.4),('s',1086.4,158,332.9),('e',97.5,1043,1074),('w',85.5,1366,1436),('e',-45.4,1366,1555.9),('n',1555.9,-45.4,85.5),
                       ('e',134.9,1531,1553),('w',332.9,1531,1553),('e',391.9,1531,1553),('w',591.9,1531,1553),('e',662.3,1531,1553)):
        t = 1.2; caixa('rodape', *{'e': (c, c + t, a, b), 'w': (c - t, c, a, b), 's': (a, b, c, c + t), 'n': (a, b, c - t, c)}[v], 0, .07, 'lacado', .002, 1)
    for e, x, y, l, es, d, s in PORTAS: com(T(x, y) if e == 'x' else Matrix.Translation(((x + es) / 100, -y / 100, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), porta, l, es, d, s)
    for f, a, l, k in VAOS: com(eixo_vao(f, a, l), janela, l, k)
    com(_vira('e', 97.5, 1037, 0), entrada)
def entrada():                                                      # porta de entrada, fechada; vão de 90 cm
    q = dict(m='lacado', bisel=.003, seg=1); caixa('pentrada', 3, 87, -8, -1.5, .006, 2.095, **q); caixa('junta', 0, 90, -16, -9, 0, 2.12, 'junta')
    for a in ((-6, 3.2), (86.8, 96)): caixa('guarn', *a, -7, 1.5, 0, 2.18, **q)
    caixa('guarn', 3.2, 86.8, -7, 1.5, 2.10, 2.18, **q); tubo('bola', [(.11, .014, 1.05), (.11, .008, 1.05)], .026, 'inox', suave=False); tubo('bola', [(.11, .01, 1.05), (.11, -.032, 1.05)], .009, 'inox')
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=.026, matrix=Matrix.Translation((.11, -.045, 1.05))); novo('bola', bm, 'inox', True); tubo('oculo', [(.45, .016, 1.52), (.45, .012, 1.52)], .008, 'inox', suave=False)

# ---------------------------------------------------------------- cozinha e roupeiros
def cozinha():
    """linha de armários na parede poente (local: x de sul para norte) e ilha"""
    G[0] = 'fixo'; g = 'greige'
    for a, b in ((0, 57), (299, 358.6)): caixa('corpo', a, b, 0, 56, .1, 2.392, g)
    caixa('fundo', 57, 299, 0, 55.5, .1, .868, 'junta'); caixa('rodacoz', 0, 359.4, 0, 51, 0, .1, g); L = 59
    frentes(0, 57, L, .1, .88, [], g); frentes(0, 57, L, .88, 2.392, [], g)
    for z in (.80, .97): puxador(50.5, L, z, 0, 1)
    frentes(299, 359.4, L, .1, .88, [], g); frentes(299, 359.4, L, 1.36, 2.392, [], g); puxador(306, L, .80, 0, 1); puxador(306, L, 1.44, 0, 1)      # coluna do micro-ondas
    def forno(a, b, z0, z1):
        caixa('forno', a + .3, b - .3, L - 2.2, L + .2, z0, z1, 'preto', .002, 1); caixa('fornob', a + .3, b - .3, L + .2, L + .4, z1 - .1, z1 - .003, 'inox', .001, 1); zz = z1 - .135
        tubo('fornop', [((a + 7) / 100, -(L + 3.6) / 100, zz), ((b - 7) / 100, -(L + 3.6) / 100, zz)], .006, 'inox', suave=False)
        for x in (a + 9, b - 9): tubo('fornop', [(x / 100, -L / 100, zz), (x / 100, -(L + 3.6) / 100, zz)], .005, 'inox', suave=False)
        cil('botao', 0, 0, 0, .018, .014, 'inox', seg=24, bisel=.002).matrix_world = Matrix.Translation(((a + b) / 200, -(L + .4) / 100, z1 - .054)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    forno(299, 359.4, .885, 1.355); cort = [119, 179, 239]
    frentes(57, 119, L, .1, .868, [], 'carvalho'); puxador(113, L, .80, 0, 1)
    frentes(119, 179, L, .1, .27, [], 'carvalho'); forno(119, 179, .275, .86)
    for z0, z1 in ((.1, .36), (.36, .62), (.62, .868)): frentes(179, 239, L, z0, z1, [], 'carvalho'); puxador(209, L, (z0 + z1) / 2, 0, 1)
    frentes(239, 299, L, .1, .868, [], 'carvalho'); puxador(245, L, .80, 0, 1)
    caixa('tampo', 57, 299, 0, 60.5, .868, .888, 'pedra'); caixa('backsplash', 57, 299, 0, 1.2, .888, 1.60, 'pedra'); caixa('placa', 120, 178, 5, 55.5, .888, .8925, 'preto', .002, 2)
    caixa('corpos', 57, 299, 0, 33, 1.60, 2.392, g); frentes(57, 299, 35, 1.60, 2.392, cort, g)
    for x in (113, 185, 233, 245): puxador(x, 35, 1.665, 0, 1)
    caixa('exaustor', 119.5, 178.5, 2.5, 37.5, 1.572, 1.60, 'inox', .002, 1); caixa('led', 59, 297, 27.5, 29, 1.594, 1.5995, 'luz')
def ilha():
    G[0] = 'fixo'; x0, x1, y0, y1 = 277.8, 368.4, 1205.7, 1447.8; e = 2; sx0, sx1, sy0, sy1 = 290, 330, 1332, 1381; z0, z1 = .848, .888
    for a in ((x0, sx0, y0, y1), (sx1, x1, y0, y1), (sx0, sx1, y0, sy0), (sx0, sx1, sy1, y1)): caixa('tampo', *a, z0, z1, 'pedra')
    for y in (y0, y1 - 4): caixa('tampo', x0, x1, y, y + 4, 0, z0, 'pedra')                            # topos em pedra até ao chão
    for a in ((x0 + 4.5, x0 + 6), (x1 - 8, x1 - 6.5)): caixa('fundo', *a, y0 + 4, y1 - 4, .1, z0, 'junta')
    caixa('rodacoz', x0 + 8, x1 - 10, y0 + 4, y1 - 4, 0, .1, 'greige'); ys = [y0 + 4 + (y1 - y0 - 8) * i / 4 for i in range(5)]
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        o = caixa('frente', x0 + 2, x0 + 4.1, a + .15, b - .15, .1, z0 - .003, 'carvalho', .0015, 1); o['desl'] = i * .7; puxador(x0 + 2, (a + b) / 2, .78, -1, 0)
    n = 6
    for i in range(n):                                                                                 # face da sala: painéis de carvalho
        a = y0 + 4 + (y1 - y0 - 8) * i / n; o = caixa('frente', x1 - 6.5, x1 - 4.4, a + .12, a + (y1 - y0 - 8) / n - .12, .02, z0 - .002, 'carvalho', .0015, 1); o['desl'] = i * .53
    for a in ((sx0, sx1, sy0, sy0 + .4), (sx0, sx1, sy1 - .4, sy1), (sx0, sx0 + .4, sy0, sy1), (sx1 - .4, sx1, sy0, sy1)): caixa('cuba', *a, .69, z1 - .002, 'inox')
    caixa('cuba', sx0, sx1, sy0, sy1, .686, .692, 'inox'); torno('ralo', 310, 1356.5, [(.001, .6935), (.035, .6935), (.042, .6925)], 'cromado', 32)
    def torneira():
        x, y = 0, 0; cil('tor', 0, 0, z1, z1 + .012, .026, 'cromado', bisel=.003); tubo('tor', [(x, y, .89), (x, y, 1.12), (x, y, 1.27), (x, y - .05, 1.315), (x, y - .13, 1.315), (x, y - .185, 1.27), (x, y - .19, 1.17)], .0115, 'cromado', res=16); tubo('tor', [(x + .02, y, .955), (x + .075, y, .985)], .007, 'cromado', suave=False)
    com(_vira('w', 338, 1356.5, 0), torneira)
def roupeiro(L, prof, cortes, pux, cor='inox'):
    G[0] = 'fixo'; caixa('roup', .1, L - .1, 0, prof - 4.5, 0, 2.392, 'greige'); [caixa('roup', a, a + 1.8, prof - 4.5, prof - 2.1, .068, 2.392, 'greige') for a in (.1, L - 1.9)]; caixa('fundo', 2, L - 2, prof - 4, prof - 2.6, .07, 2.388, 'junta'); caixa('roup', .1, L - .1, prof - 4.5, prof - 3, 0, .068, 'greige')
    frentes(0, L, prof, .07, 2.390, cortes, 'greige')
    for x in pux: puxador(x, prof, 1.05, 0, 1, cor)
def roupeiros():
    com(_vira('e', 97.5, 644.2, 0), roupeiro, 119.6, 58.5, [59.8], (54.8, 64.8))
    com(_vira('s', 157.5, 465, 0), roupeiro, 120.5, 59.5, [60.25], (55.2, 65.2)); caixa('roup', 97.6, 157, 465, 524, 0, 2.392, 'greige')      # quarto 1, em L; o canto é cego
    com(_vira('n', 861, 535.8, 0), roupeiro, 359, 60, [59.8, 119.7, 179.5, 239.3, 299.2], (54.8, 64.8, 174.5, 184.5, 294.2, 304.2))               # suite
    com(_vira('e', 497.4, 850.7, 0), roupeiro, 178.7, 59.5, [59.5, 119.1], (54.5, 114.1, 124.1))                                                     # quarto 2
    com(_vira('s', 97.6, 862.8, 0), roupeiro, 238.4, 59, [59.6, 119.2, 178.8], (54.6, 64.6, 173.8, 183.8))                                            # entrada
    com(_vira('s', -45.3, 1294.5, 0), roupeiro, 130.7, 69.5, [65.3], (60.3, 70.3))                                                                    # lavandaria

# ---------------------------------------------------------------- instalações sanitárias (peças da J, levadas para o sítio)
def copia(L):
    r = []
    for o in L:
        c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); GRUPOS[next(k for k, v in GRUPOS.items() if o in v)].append(c); r.append(c)
    return r
def tira(L):
    for o in L:
        for v in GRUPOS.values():
            if o in v: v.remove(o)
        bpy.data.objects.remove(o)
def pecas(f):
    """corre uma função da J e devolve as peças criadas, por nome"""
    n = {q: len(v) for q, v in GRUPOS.items()}; f(); L = [o for q, v in GRUPOS.items() for o in v[n.get(q, 0):]]
    for o in L: o.data.transform(o.matrix_world); o.matrix_world = I4.copy()
    return L
def meio(o): v = [Vector(b) for b in o.bound_box]; c = (v[0] + v[6]) / 2; return c.x * 100, -c.y * 100, c.z
def resguardo(L):
    """vidro de duche ao longo de x local, com porta de 82 cm no meio"""
    a = (L - 82) / 2; G[0] = 'vidro'
    for p, q in ((1, a), (a + .4, a + 81.6), (L - a, L - 1)): caixa('vduche', p, q, -.4, .4, .02, 2.10, 'vidro')
    G[0] = 'fixo'
    for r in ((0, 1.4, 0, 2.11), (L - 1.4, L, 0, 2.11), (1.4, L - 1.4, 2.095, 2.11), (1.4, a, .004, .02), (L - a, L - 1.4, .004, .02)): caixa('perfil', r[0], r[1], -1, 1, *r[2:], 'cromado')
    y = .04; x = (a + 74) / 100; tubo('puxd', [(x, 0, .95), (x, y, .95), (x, y, 1.25), (x, 0, 1.25)], .007, 'cromado', suave=False)
def movel_is(x0, x1, xl):
    """móvel suspenso em carvalho com tampo Estremoz; x locais, lavatório em 0"""
    G[0] = 'fixo'; caixa('movel', x0, x1, 0, 42.4, .30, .80, 'carvalho')['veio'] = 1
    for a, b in ((x0, xl), (xl, x1)):
        for z0, z1 in ((.30, .545), (.555, .785)): o = caixa('frente', a + .2, b - .2, 42.6, 44.4, z0, z1, 'carvalho', .0015, 1); o['veio'] = 1; o['desl'] = z0 * 2 + a
    caixa('tampois', x0, x1, 0, 45.4, .80, .82, 'estremoz', .0015, 1)
def sanitarias():
    L = pecas(J.sanitaria); N = lambda *n: [o for o in L if base(o) in n]; s = .776
    lav = N('lav', 'valv', 'torlav', 'espelho', 'esparo', 'aplq', 'aplql', 'frasco', 'frascot', 'copo'); wc = N('sanita', 'tampo_s', 'placac', 'placab'); rolo = N('rolo', 'rolop'); du = N('ralol', 'braco', 'chuv', 'term', 'mang', 'mchuv'); toa = [o for o in N('toalha')]
    Ml = Matrix.Translation((-5.75, s, 0)); Mw = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-6.365, 2.424, 0)); Md = Matrix.Translation((-7.30, s, 0))
    for v, x, y, x0, x1 in (('s', 261.7, 657.8, -44.5, 89.2), ('e', 410.5, 317.6, -44.6, 45.6)):
        M = _vira(v, x, y, 0); poe(M @ Ml, copia(lav)); com(M, movel_is, x0, x1, (x0 + x1) / 2); poe(M @ T(-6 if v == 's' else -56, 0) @ Ml, copia(toa))
    for v, x, y, dr in (('n', 308, 849.3, 82), ('e', 410.5, 227, 6)): M = _vira(v, x, y, 0); poe(M @ Mw, copia(wc)); poe(M @ T(dr, 0) @ Mw, copia(rolo))
    for v, x, y in (('s', 164.5, 657.8), ('e', 410.5, 145.4)): poe(_vira(v, x, y, 0) @ Md, copia(du))
    com(_vira('e', 210, 849.3, 0), resguardo, 191.5); com(T(410.5, 190.6), resguardo, 160); tira(L)
    for v, x, y in TOALHEIROS:
        M = _vira(v, x, y, 0); a = (M @ Vector((.2, 0, 0))) - (M @ Vector((0, 0, 0))); com(M, P.toalheiro, 1 if a.x - a.y > 0 else -1)
ESPELHOS = ((261.7, 657.8, 's'), (410.5, 317.6, 'e'))

# ---------------------------------------------------------------- eletricidade e AVAC (projeto 1697, piso 2: ELE-401, 441, 501 e 601; UI: MVE-131 do piso 3)
# pontos de luz centrados com os objetos, a pedido do cliente (o projeto tem desvios até 45 cm)
FOCOS = ((189, 392, 24, 0), (326, 392, 24, 0), (218, 584, 20, 0), (326, 584, 20, 0),                                     # quarto 1: secretária, passagem e roupeiros
         (444.5, 425, 20, 0), (562, 425, 22, 0), (681.5, 425, 22, 0), (801, 425, 22, 0), (490.5, 227, 18, 0), (490.5, 317.6, 18, 0),   # suite (portas do roupeiro); IS da suite: sanita e lavatório
         (253, 753.5, 18, 0), (308, 753.5, 18, 0), (588, 596, 20, 0), (588, 732, 22, 0), (588, 820, 20, 0), (157, 998, 22, 0), (276.5, 998, 22, 0), (20, 1400, 18, 0), (20, 1490, 18, 0))
PLP = ((485.4, 745, 'w'),); CAIXA_L = (362.4, 1530.9, 'n'); MESA = (631, 1013)
LINHA = (323.1, 1326.8, 200, 1.70)                                   # candeeiro linear sobre a ilha (x, y, comprimento, altura): pedido do cliente, não está no projeto de eletricidade
CAMAS = (('e', 97.5, 249), ('e', 584, 261), ('n', 736, 850.8)); PLP_EXT = ((387.5, 77.3, 'n'), (639.5, 77.3, 'n'), (907.6, 482.5, 'e'), (907.6, 833, 'e'), (907.6, 1178, 'e'), (116, 1577.4, 's'), (362.4, 1577.4, 's'), (627, 1577.4, 's'))
_c = 'Efapel, série Siza (desenho de Álvaro Siza Vieira) com mecanismo Quadro 45, branco mate. Posição do projeto de eletricidade; altura ilustrativa.'; _I, _E, _T = 'Interruptor', 'Comando de estore', 'Tomada'; _t = 'Tomada Schuko com alvéolos protegidos.'
par = lambda x, y, z, v, n, tx, eixo: [('t', x + (k - (n - 1) / 2) * 7.1 * (eixo == 'x'), y + (k - (n - 1) / 2) * 7.1 * (eixo == 'y'), z, v, _T, tx) for k in range(n)]
APARELHOS = [
    ('i2', 318, 1074.4, 1.10, 'n', _I, 'Comutador duplo: mesa de refeições e ponto de parede.'), ('i2', 154, 1074.4, 1.10, 'n', _I, 'Comutador de lustre: focos da entrada e ponto de parede por equipar.'), ('i1', 311, 1086.4, 1.10, 's', _I, 'Interruptor: luz da bancada.'), *par(214, 1074.4, .30, 'n', 1, _t, 'x'),
    ('i2', 823, 862.8, 1.10, 's', _I, 'Comutador duplo: mesa de refeições e ponto de parede.'), ('i2', 861.1, 1146, 1.10, 'w', _I, 'Comutador duplo: apliques da sala e ponto de teto por equipar.'), ('e', 861.1, 1171, 1.10, 'w', _E, 'Comando local de estore da sala.'), ('e', 861.1, 1178.1, 1.10, 'w', _E, 'Comando local de estore da sala.'),
    ('i1', 636, 1530.9, 1.10, 'n', _I, 'Comutador: luzes da varanda.'), ('e', 620, 1530.9, 1.10, 'n', _E, 'Comando local de estore da sala.'), ('e', 612.9, 1530.9, 1.10, 'n', _E, 'Comando local de estore da sala.'), ('e', 346, 1530.9, 1.10, 'n', _E, 'Comando local do estore da cozinha.'), ('i2', 116, 1530.9, 1.10, 'n', _I, 'Comutador duplo: apliques da sala e ponto de teto por equipar.'),
    *par(507, 862.8, .30, 's', 1, _t, 'x'), *par(716, 862.8, .30, 's', 3, 'Conjunto de três tomadas Schuko, ao lado do quadro.', 'x'), *par(861.1, 1178, .30, 'w', 1, _t, 'y'), *par(861.1, 1499, .30, 'w', 2, 'Conjunto de duas tomadas Schuko.', 'y'), *par(627, 1530.9, .30, 'n', 1, _t, 'x'),
    *par(98.7, 1216, 1.10, 'e', 2, 'Conjunto de duas tomadas Schuko na bancada, IP21.', 'y'),
    ('i1', 375, 547.8, 1.10, 's', _I, 'Comutador: aplique do corredor.'), ('i2', 364.5, 678.8, 1.10, 'e', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), *par(485.4, 700, .30, 'w', 1, _t, 'y'), ('i1', 364.5, 817, 1.10, 'e', _I, 'Comutador: aplique do corredor.'),
    *par(351, 682, 1.10, 'w', 1, 'Tomada Schuko junto ao lavatório.', 'y'), *par(434, 362.3, 1.10, 'n', 1, 'Tomada Schuko junto ao lavatório.', 'x'),
    ('i1', 375, 431.5, 1.10, 'w', _I, 'Comutador: apliques do quarto.'), ('i1', 375, 510, 1.10, 'w', _I, 'Comutador: focos da secretária.'), ('i1', 375, 502.9, 1.10, 'w', _I, 'Interruptor: focos do roupeiro.'), ('e', 375, 517.1, 1.10, 'w', _E, 'Comando local do estore do quarto.'), *par(375, 292, .30, 'w', 2, 'Conjunto de duas tomadas Schuko, para a televisão.', 'y'),
    *par(97.5, 439.5, .98, 'e', 2, 'Conjunto de duas tomadas à secretária.', 'y'), ('i1', 97.5, 428.85, .98, 'e', _I, 'Interruptor: focos da secretária.'), ('i1', 361.5, 123.8, 1.10, 's', _I, 'Comutador: luzes da varanda.'),
    ('i2', 492.3, 535.8, 1.10, 'n', _I, 'Comutador duplo: focos e apliques da suite.'), *(('e', 492.3, 535.8, z, 'n', _E, 'Comando local de estore da suite.') for z in (1.171, 1.242)), ('i2', 466, 375.8, 1.10, 's', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), *par(492.3, 535.8, .30, 'n', 1, _t, 'x'), *par(861.1, 142, .30, 'w', 2, 'Conjunto de duas tomadas Schuko, para a televisão.', 'y'), ('i1', 861.1, 440, 1.10, 'w', _I, 'Comutador: focos da suite.'), ('i1', 861.1, 165, 1.10, 'w', _I, 'Comutador: luzes da varanda.'),
    # segunda leitura das folhas 401, 501 e 601: pontos que faltavam
    *par(323.5, 644.3, .30, 'n', 1, _t, 'x'), ('i1', 655, 113.8, 1.10, 's', _I, 'Comutador: focos da suite.'), ('i1', 861.1, 795, 1.10, 'w', _I, 'Comutador: luzes da varanda.'), ('i1', 85.5, 1429, 1.10, 'w', _I, 'Interruptor: focos da lavandaria.'),
    ('i1', 98.7, 1156, 1.10, 'e', _I, 'Comutador: luz da bancada.'), *par(116, 1530.9, .30, 'n', 1, _t, 'x'), *par(323.1, 1447.8, .62, 's', 2, 'Conjunto de duas tomadas montado no topo da ilha.', 'x'),
    *par(279, 849.3, .30, 'n', 1, 'Alimentação do toalheiro elétrico.', 'x'), *par(570.5, 262, .30, 'w', 1, 'Alimentação do toalheiro elétrico.', 'y'),
    ('i2', 497.4, 656, 1.10, 'e', _I, 'Comutador duplo: focos e apliques do quarto.'), ('e', 497.4, 656, 1.171, 'e', _E, 'Comando local do estore do quarto.'), *par(497.4, 656, .30, 'e', 1, _t, 'y'), *par(690, 547.8, .30, 's', 2, 'Conjunto de duas tomadas Schuko, para a televisão.', 'x'), ('i1', 846, 547.8, 1.10, 's', _I, 'Comutador: luzes da varanda.')]
PAVIM = (446.5, 1203)                                                # caixa de pavimento com duas tomadas: no projeto fica 50 cm a nascente, por baixo do sofá
def loc(v, x, y, u, d=0): p = _vira(v, x, y, 0) @ Vector((u / 100, -d / 100, 0)); return p.x * 100, -p.y * 100     # u ao longo da parede, d para fora
DISCOS = [(x, y, v, 1.75) for x, y, v in (*PLP, CAIXA_L, (526, 862.8, 's'), (736, 862.8, 's'), (861.1, 1178, 'w'))]                     # hall e pilar da sala: o disco escolhido pelo cliente; nos quartos ficam os cones em latão da J
PE = (828, 896)                                                       # segundo candeeiro de pé, no canto nascente da zona de refeições (marcado pelo cliente)
TOALHEIROS = (('n', 259, 849.3), ('w', 570.5, 242))                    # toalheiros elétricos: eixo na parede
ARCO = ((436, 1140), (580, 1250))                                      # candeeiro de pé: base e projeção do refletor
CAB = []
for _v, _x, _y in CAMAS:                                             # comandos e tomadas nas cabeceiras, junto às mesas
    for _u, _s in ((-93, 1), (95, -1)):
        for _k, _tp, _tt, _tx in ((0, 'i2', _I, 'Comutador duplo: focos e aplique de cabeceira.'), (1, 't', _T, 'Tomada Schuko à cabeceira.')): CAB.append((_tp, *loc(_v, _x, _y, _u + (_k - .5) * 7.1, 3.6), .78, _v, _tt, _tx))
UIS = ((375, 177, 'w', 'UI 1.9.1', 1), (632.5, 113.8, 's', 'UI 1.9.2', 1), (806, 547.8, 's', 'UI 1.9.3', 1), (631, 862.8, 's', 'UI 1.9.4', 1.19)); UI_Z = J.UI_Z
def eletrico():
    L = [[x / 100, z, y / 100, .055, t, f'{d} {_c}'] for _, x, y, z, _, t, d in [*APARELHOS, *CAB]]; l = lambda x, y, z, r, t, d: L.append([x / 100, z, y / 100, r, t, f'{d} Posição do projeto de eletricidade, centrada com o objeto. Modelo de luminária ilustrativo.'])
    L.append([PAVIM[0] / 100, .02, PAVIM[1] / 100, .09, _T, f'Caixa de pavimento com duas tomadas Schuko, por trás do sofá, 50 cm a poente da posição do projeto de eletricidade. Modelo ilustrativo.'])
    for v, x, y in TOALHEIROS: a, b = loc(v, x, y, 0, 8); L.append([a / 100, 1.37, b / 100, .26, 'Toalheiro elétrico', 'Toalheiro elétrico cromado, 50 x 90 cm. Alimentação prevista no projeto de eletricidade; modelo e altura ilustrativos.'])
    L.append([PE[0] / 100, 1.42, PE[1] / 100, .2, 'Candeeiro de pé', 'Candeeiro de pé em latão com abajur em linho. Proposta de decoração, ligado a tomada.'])
    for x, y, *_ in FOCOS: l(x, y, 2.40, .075, 'Foco de teto', 'Foco encastrado no teto falso.')
    for x, y, v, z in DISCOS: l(*loc(v, x, y, 0, 4), z, .18, 'Aplique', 'Ponto de luz de parede, com disco em tecido e esfera em latão.')
    l(*MESA, 1.72, .42, 'Candeeiro da mesa', 'Candeeiro de papel sobre a mesa de refeições.')
    for k in (-66, 0, 66): L.append([LINHA[0] / 100, LINHA[3] + .02, (LINHA[1] + k) / 100, .34, 'Candeeiro da ilha', 'Candeeiro linear suspenso, centrado com a ilha. Proposta de decoração: ponto de luz a acrescentar ao projeto de eletricidade. Modelo e altura ilustrativos.'])
    for v, x, y in CAMAS:
        for u in (-93, 93): l(*loc(v, x, y, u, 15), 1.40, .2, 'Aplique de cabeceira', 'Ponto de luz de parede.')
    for x, y, v in ESPELHOS: l(*loc(v, x, y, 0, 4), 2.10, .32, 'Aplique do espelho', 'Ponto de luz de parede sobre o espelho.')
    for x, y, v in PLP_EXT: l(*loc(v, x, y, 0, 4), 2.0, .15, 'Aplique da varanda', 'Ponto de luz de parede exterior.')
    for x, y, v, n, e in UIS:
        for k in (-27 * e, 0, 27 * e): a, b = loc(v, x, y, k, 12); L.append([a / 100, UI_Z + .15, b / 100, .23, 'Ar condicionado', f'Unidade interior mural Midea {"CB1-18HRFN8-I" if e > 1 else "CB1-07HRFN8-I"} ({n}). Posição do projeto de AVAC. Altura e dimensões ilustrativas.'])
    return L
def caixilho(l, p, h, m, n='plp'):
    caixa(n, -l, l, 0, p, -h, h, m, .003, 2)
    for s in (-1, 1): caixa(n + 'l', -l + 1, l - 1, 1, p - 1, s * h - .0006, s * h + .0006, 'luz')
def conjuntos(L):
    """junta no mesmo espelho os aparelhos vizinhos (71 mm) da mesma parede"""
    R = []
    for t, x, y, z, v, *_ in L:
        for c in R:
            if c[0] == v and any(6.9 < math.dist((x, y, z * 100), q[1:]) < 7.3 for q in c[1]): c[1].append((t, x, y, z * 100)); break
        else: R.append((v, [(t, x, y, z * 100)]))
    return R
def aparelhagem(L):
    for v, c in conjuntos(L):
        M = _vira(v, c[0][1], c[0][2], c[0][3] / 100); I = M.inverted(); q = sorted(((t, *(lambda p: (round(p.x * 100, 3), round(p.z * 100, 3)))(I @ Vector((x / 100, -y / 100, z / 100)))) for t, x, y, z in c), key=lambda a: a[1:]); P.siza(q, M)
def eletricidade():
    G[0] = 'fixo'
    aparelhagem(APARELHOS)
    a, b = PAVIM; caixa('cxpav', a - 6.4, a + 6.4, b - 8, b + 8, 0, .0035, 'inox', .0012, 2); caixa('cxpavt', a - 5.4, a + 5.4, b - 7, b + 7, .003, .0050, 'inox', .0008, 1); caixa('cxpavr', a - 2.2, a + 2.2, b + 5.0, b + 6.2, .0049, .0053, 'preto')
    G[0] = 'movel'
    aparelhagem(CAB)
    G[0] = 'fixo'
    for x, y, *_ in FOCOS:
        torno('foco', x, y, [(.001, H - .012), (.034, H - .012), (.036, H - .002), (.046, H - .003), (.048, H + .001)], 'branco', 32); torno('focol', x, y, [(.001, H - .0125), (.032, H - .0125)], 'luz', 24)
    for x, y, v, z in DISCOS: aplique_disco(x, y, z, v)
    x, y, c, z = LINHA; caixa('linha', x - 1.3, x + 1.3, y - c / 2, y + c / 2, z, z + .038, 'preto', .002, 2); caixa('linhal', x - .95, x + .95, y - c / 2 + 1.5, y + c / 2 - 1.5, z - .0012, z + .001, 'luz')
    for s in (-1, 1): q = y + s * (c / 2 - 12); tubo('cabo', [(x / 100, -q / 100, z + .036), (x / 100, -q / 100, H)], .0014, 'preto', suave=False); cil('floreta', x, q, H - .018, H, .028, 'preto', bisel=.003)
    for x, y, v, _, e in UIS:
        n = len(GRUPOS['fixo']); maquina(0, 0, 's'); poe(_vira(v, x, y, UI_Z) @ Matrix.Diagonal((e, 1 + (e - 1) * .6, 1 + (e - 1) * .4, 1)) @ Matrix.Translation((0, 0, -UI_Z)), GRUPOS['fixo'][n:])
    G[0] = 'fora'
    for x, y, v in PLP_EXT: com(_vira(v, x, y, 2.0), caixilho, 5, 8, .08, 'bronze')
    G[0] = 'fixo'

# ---------------------------------------------------------------- mobiliário
def cadeira_m(x, y, ang):
    """cadeira de braços em carvalho com assento entrançado, como na imagem do cliente"""
    n0 = len(GRUPOS['movel']); m = 'madeira'
    for s in (1, -1):
        perna((s * .235, .215, .665), (s * .245, .235, 0), .0165, .012, m); perna((s * .215, -.19, .66), (s * .235, -.255, 0), .0165, .012, m); perna((s * .238, .22, .40), (s * .228, -.21, .40), .013, .013, m); perna((s * .24, .225, .20), (s * .232, -.235, .20), .009, .009, m)
    for yy in (.218, -.21): perna((-.235, yy, .41), (.235, yy, .41), .013, .013, m)
    P = [(math.sin(t) * .275, -.055 - math.cos(t) * .215, .675 + .055 * max(0, math.cos(t))**1.5) for t in [math.radians(a) for a in range(-90, 91, 10)]]; P = [(-.262, .235, .672), (-.27, .10, .674)] + P + [(.27, .10, .674), (.262, .235, .672)]
    tubo('encosto', P, .0155, m, res=3); bm = bmesh.new(); A = []                                      # apoio curvo, mais alto ao meio
    for t in [math.radians(a) for a in range(-52, 53, 8)]:
        c = Vector((math.sin(t) * .277, -.055 - math.cos(t) * .218, 0)); n = Vector((math.sin(t), -math.cos(t), 0)); h = .02 + .032 * math.cos(t * 1.65); zc = .695 + .055 * math.cos(t); A.append([bm.verts.new(c + n * d + Vector((0, 0, zc + z))) for d, z in ((-.010, -h), (.012, -h), (.012, h), (-.010, h))])
    for p, q in zip(A, A[1:]):
        for k in range(4): bm.faces.new((p[k], p[(k + 1) % 4], q[(k + 1) % 4], q[k]))
    bm.faces.new(A[0][::-1]); bm.faces.new(A[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = novo('encosto', bm, m, True); o.data.set_sharp_from_angle(angle=math.radians(50))
    bm = bmesh.new(); n = 14; g = [[bm.verts.new(((i / n - .5) * .47, (j / n - .5) * .43, .428 - .016 * (1 - (2 * i / n - 1)**2) * (1 - (2 * j / n - 1)**2) + .006 * (i in (0, n) or j in (0, n)) * -1)) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    o = novo('palha', bm, 'palha', True); J.modif(o, 'SOLIDIFY', thickness=.022, offset=-1); J.aplicar(o)
    poe(T(x, y) @ Matrix.Rotation(ang, 4, 'Z'), GRUPOS['movel'][n0:])
def cama(L, v, x, y, tons, mesas=None):
    """cama da J (estrado, colchão, edredão caído por simulação), painel de cabeceira e mesas centradas com os apliques"""
    M0 = _vira('w', 776, 621, 0).inverted(); W = _vira(v, x, y, 0); r = copia(L)
    for o in r:
        a = base(o)
        if mesas and a in ('mesac', 'mesaa', 'perna'): tira([o]); continue
        u = (M0 @ Vector((meio(o)[0] / 100, -meio(o)[1] / 100, 0))).x * 100; d = 0
        if a in ('apl', 'aplc', 'lamp'): d = -2 if u < 0 else 2
        elif abs(u) > 78 and a not in ('tapeteq', 'edredao', 'manta'): d = 13 if u < 0 else -8
        if o['mat'] in tons: k = tons[o['mat']]; J.mat(k); o['mat'] = k; o.data.materials.clear(); o.data.materials.append(J.mat(k))
        poe(W @ T(d, 0) @ M0, [o])
    def painel():
        G[0] = 'movel'; c = [-115, -57.5, 0, 57.5, 115]
        for a, b in zip(c, c[1:]): o = caixa('painel', a + .15, b - .15, .2, 3.6, .07, 1.06, 'carvalho', .001, 1); o['veio'] = 1; o['desl'] = (a + x) * .017
        caixa('painelt', -115, 115, .2, 4.4, 1.06, 1.075, 'carvalho')['veio'] = 1
    com(W, painel)
    for f, u in zip(mesas or (), (-93, 93)): com(W, f, u, 26.5)
def bloco(n, *a, **k): return macio(n, *a, 'sofa', **k)
def sala():
    G[0] = 'movel'; caixa('tapete', 470, 842, 1128, 1514, 0, .032, 'tapete', .014, 4)
    # sofá em L em bouclé, de costas para a ilha, com a chaise a norte
    bloco('sofab', 462, 552, 1188, 1484, .035, .25, raio=.05, barriga=.006); bloco('sofab', 540, 640, 1218, 1306, .035, .25, raio=.05, barriga=.006)
    for a, b in ((1212, 1337), (1337.6, 1462)): bloco('sofae', 456, 486, a, b, .20, .72, raio=.10, barriga=.022)
    bloco('sofabr', 458, 560, 1184, 1214, .04, .58, raio=.10, barriga=.02); bloco('sofabr', 458, 562, 1460, 1490, .04, .58, raio=.10, barriga=.02)
    bloco('sofaas', 482, 645, 1214.5, 1308, .22, .45, raio=.085, barriga=.026)
    for a, b in ((1308.8, 1384.2), (1384.8, 1460)): bloco('sofaas', 482, 566, a, b, .22, .45, raio=.085, barriga=.028)
    for y, x, d, m, rz, inc in ((1236, 502, .50, 'areia', 12, 68), (1262, 516, .44, 'manta', -8, 63), (1296, 504, .50, 'areia', 4, 68), (1433, 502, .50, 'manta', -14, 68), (1404, 514, .46, 'areia', 9, 64)): almofada('alm', Vector((x / 100, -y / 100, .44 + d * .44)), (d, d, .17), m, (0, math.radians(inc), math.radians(rz)), 2.5)
    # mesas de centro: carvalho Ø110 e pedra Ø62
    x, y = 684, 1418; torno('mc', x, y, [(.001, .345), (.53, .345), (.545, .35), (.55, .362), (.548, .378), (.54, .385), (.001, .385)], 'madeira', 96); torno('mcp', x, y, [(.001, .02), (.262, .02), (.27, .03), (.27, .345)], 'madeira', 72)
    torno('mp', 636, 1346, [(.001, .29), (.295, .29), (.31, .298), (.31, .322), (.30, .33), (.001, .33)], 'estremoz', 88); torno('mpp', 636, 1346, [(.001, .02), (.195, .02), (.20, .03), (.165, .29)], 'estremoz', 64)
    torno('tabuleiro', x - 8, y - 6, [(.001, .393), (.175, .393), (.178, .418), (.188, .418), (.188, .387), (.18, .385), (.001, .385)], 'nogueira', 64)
    torno('vasinho', x - 13, y - 1, [(.001, .394), (.045, .394), (.058, .43), (.052, .48), (.030, .52), (.033, .535), (.028, .535), (.001, .51)], 'papel', 40); ramos((x - 13) / 100, -(y - 1) / 100, .52, 9, .20, .13, 'areia', .006)
    torno('jarro', x - 3, y - 14, [(.001, .394), (.044, .394), (.05, .41), (.048, .475), (.040, .488), (.001, .49)], 'papel', 40); torno('taca', x + 24, y + 14, [(.001, .386), (.03, .386), (.07, .41), (.078, .43), (.074, .43), (.06, .41), (.001, .394)], 'terracota', 40)
    P.candeeiro_pe(*PE)
    J.arco(*((p[0] / 100, -p[1] / 100) for p in ARCO))
    P.eames(774, 1162, math.atan2(-.89, -.46) - math.pi / 2)            # sítio marcado pelo cliente, virada para as mesas de centro
    # quadro alto pousado no chão e encostado à parede, por baixo do ar condicionado
    n0 = len(GRUPOS['movel']); a, h = .60, 1.84; caixa('moldura', -a * 100 - 1.6, a * 100 + 1.6, .2, 3.4, 0, h + .032, 'madeira', .002, 1); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((u, -.0346, z)) for u, z in ((-a, .016), (a, .016), (a, h + .016), (-a, h + .016))]); k = bm.loops.layers.uv.new('UVMap')
    for l, w in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[k].uv = w
    bm.normal_update(); novo('tela', bm, 'quadro2'); t = math.radians(2.7)
    for o in GRUPOS['movel'][n0:]: o.data.transform(_vira('s', MESA[0], 862.8, 0) @ Matrix.Translation((0, -.004 - (h + .032) * math.sin(t), .002)) @ Matrix.Rotation(-t, 4, 'X'))
    # mesa de refeições 220 x 95 e oito cadeiras
    x, y = MESA; caixa('mj', x - 110, x + 110, y - 47.5, y + 47.5, .715, .75, 'madeira', .008, 3)['veio'] = 1
    for s in (-1, 1):
        o = caixa('mjp', x + s * 78 - 5, x + s * 78 + 5, y - 32, y + 32, 0, .715, 'madeira', .012, 3)
    for dx in (-66, 0, 66): cadeira_m(x + dx, y - 57, math.pi); cadeira_m(x + dx, y + 57, 0)
    for q in (-1, 1): cadeira_m(x + q * 121, y, q * math.pi / 2)              # cabeceiras: oito lugares
    caixa('caminho', x - 62, x + 62, y - 17, y + 17, .7503, .7525, 'linho', .001, 1)
    torno('jarra', x - 6, y, [(.001, .753), (.06, .753), (.082, .80), (.082, .87), (.055, .935), (.036, .96), (.040, .985), (.034, .985), (.03, .96), (.001, .94)], 'papel', 56); folhas('ramagem', ((x - 6) / 100, -y / 100, 1.12), 420, .26, .36, .05)
    torno('prato', x + 30, y + 3, [(.001, .753), (.10, .753), (.14, .775), (.142, .781), (.10, .762), (.001, .76)], 'nogueira', 56)
    for a, d, h in ((.3, .042, 0), (2.4, .042, 0), (4.5, .042, 0), (1.2, .005, .055)): torno('fruta', x + 30 + 100 * d * math.cos(a), y + 3 + 100 * d * math.sin(a), [(.001, 0), (.02, .003), (.034, .018), (.038, .036), (.034, .055), (.02, .068), (.001, .071)], 'laranja', 28, .762 + h)
    # candeeiro de papel, canelado, ao centro da mesa
    p = []
    for i in range(73):
        t = math.pi * (i / 72 - .5) * .97; p.append((.33 * math.cos(t)**.72 + .045 - .0025 * (i % 2), 1.72 + .125 * math.sin(t)))
    torno('cand', x, y, p, 'papel', 80); tubo('cabo', [(x / 100, -y / 100, 1.53), (x / 100, -y / 100, 1.98)], .006, 'preto', suave=False); tubo('cabo', [(x / 100, -y / 100, 1.98), (x / 100, -y / 100, H)], .0028, 'preto', suave=False); cil('floreta', x, y, H - .03, H, .055, 'preto', bisel=.004); torno('lamp', x, y, [(.001, 1.67), (.03, 1.68), (.045, 1.72), (.03, 1.76), (.001, 1.77)], 'luz', 24)
def veus(x0, x1, y):
    """véu de teto a chão com pregas irregulares e queda suave; panos até 1,15 m por causa do mapa de luz"""
    k = math.ceil((x1 - x0) / 115); d = (x1 - x0) / k; s = J.RN.uniform(0, 40); no = lambda *v: J.noise.noise(Vector(v))
    for t in range(k):
        bm = bmesh.new(); n = int(d / 100 / .105 * 14); g = []
        for i in range(n + 1):
            u = (t * d + d * i / n) / 100; f = 2 * math.pi * (u / .105 + .55 * no(u * 3.1, s, 0)); col = []
            for j in range(15):
                v = j / 14; a = .024 * (1 + .55 * no(u * 4.3, s, 3)) * (1.25 - .55 * v); q = no(u * 2.1, v * 1.3, s)
                col.append(bm.verts.new((x0 / 100 + u + a * .30 * math.sin(2 * f), -y / 100 + a * math.sin(f + .8 * q * (1 - v)) + .014 * q * (1 - v), .012 + 2.373 * v)))
            g.append(col)
        for i in range(n):
            for j in range(14): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
        novo('cortina', bm, 'veu', True)
def mobiliario():
    L = pecas(J.mobiliario); N = lambda *n: [o for o in L if base(o) in n]; J.G[0] = 'movel'
    cl = [o for o in L if meio(o)[0] > 500 and meio(o)[1] > 490 and base(o) not in ('cortina', 'calha', 'painel', 'painelt', 'ap', 'apa', 'apf', 'apt')]
    for (v, x, y), t, m in zip(CAMAS, ({'manta': 'areia'}, {}, {'terracota': 'papel'}), (None, (P.mesa_toro, P.mesa_latao), (P.mesa_pedra, P.mesa_pedra))): cama(cl, v, x, y, t, m)
    # quarto 1: secretária ao longo da parede, sobre os roupeiros
    caixa('secr', 98, 277.5, 414, 464.8, .715, .745, 'madeira', .004, 2)['veio'] = 1
    for sx in (103, 272):
        for sy in (419, 460): perna((sx / 100, -sy / 100, .715), (sx / 100, -sy / 100, 0), .017, .012)
    J.cadeira(189, 394, math.pi); sec = [o for o in N('port', 'lapis') + [o for o in N('liv') if meio(o)[1] < 480 and meio(o)[0] > 590]]
    poe(T(189 - 656, 414 - 440), copia(sec))
    # cozinha: apontamentos da J, sobre a bancada poente
    K = _vira('e', 97.5, 1446, 0); c = [o for o in L if meio(o)[1] < 110 and meio(o)[0] < 480 and meio(o)[2] > .8]
    for o in copia(c): q = meio(o)[0]; poe(K @ T(130 if q < 170 else -300 if q > 370 else -52, -76.5), [o])
    tira(L); G[0] = 'movel'; sala()
    # cortinados leves de teto a chão, abertos ao meio; véus em todos os vãos
    for f, a, l, k in VAOS:
        M = {'n': _vira('s', a, 123.8 if a < 600 else 113.8, 0), 'e': _vira('w', 861.1, a, 0), 's': _vira('n', a + l, 1530.9, 0)}[f]; coz = f == 's' and a < 200
        i = 2 if f == 's' and a > 600 else -6; z = l - 2 if f == 'n' and a > 600 else l + 6        # nos cantos o pano não atravessa a parede
        g = 16 if f == 's' or a > 850 else 50; c = (i + z) / 2                                      # sala e cozinha quase fechadas; quartos com abertura maior
        for p, q in ((i, c - g / 2), (c + g / 2, z)): com(M, veus, p, q, 8)
        com(M, lambda: caixa('calha', i - 1, z + 1, 5.5, 10.5, 2.385, 2.40, 'branco'))

# ---------------------------------------------------------------- varanda, laje e envolvente
def exterior():
    """varanda corrida: lajetas de betão 50 x 50, guarda de 1,10 m em tubulares quadrados verticais e pilares, tudo em aço à cor bronze (mapa de quantidades 7.2.1.2 e 12.3)"""
    G[0] = 'fora'; X0, X1, Y0, Y1 = -420, 1040, -56, 1672; e = 907.6
    caixa('lajes', X0, X1 + 6, Y0 - 6, Y1 + 6, 2.61, 2.86, 'betao'); caixa('lajes', X0, X1 + 6, Y0 - 6, Y1 + 6, -.36, -.075, 'betao')
    for a in ((X0, X1, Y0, 77.3), (X0, X1, 1577.4, Y1), (e, X1, 77.3, 1577.4)):                          # lajetas com junta aberta
        nx, ny = max(1, round((a[1] - a[0]) / 50)), max(1, round((a[3] - a[2]) / 50)); bm = bmesh.new(); w, h = (a[1] - a[0]) / nx, (a[3] - a[2]) / ny
        for i in range(nx):
            for j in range(ny):
                x, y = (a[0] + i * w + .25) / 100, -(a[2] + j * h + .25) / 100; bm.faces.new([bm.verts.new(p) for p in ((x, y, -.02), (x, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y, -.02))])
        novo('lajetas', bm, 'betao')
    n, s, l = sorted((a, a + w) for f, a, w, _ in VAOS if f == 'n'), sorted((a, a + w) for f, a, w, _ in VAOS if f == 's'), sorted((a, a + w) for f, a, w, _ in VAOS if f == 'e')
    def faixa(vs, ini, fim, cx):                                                                        # painéis de betão entre vãos
        b = [ini]
        for a, c in vs: b += [a + 5, c - 5]; caixa('fach', *cx(a + 5, c - 5), 2.13, 2.61, 'betao')
        for a, c in zip(b[::2], [*b[1::2], fim]): caixa('fach', *cx(a, c), -.075, 2.61, 'betao')
    faixa(n, X0, e, lambda a, b: (a, b, 77.3, 89.3)); faixa(s, X0, e, lambda a, b: (a, b, 1565.4, 1577.4)); faixa(l, 89.3, 1565.4, lambda a, b: (895.6, e, a, b))
    P = [(x, -44.8) for x in (-176, 93, 362.5, 631, 890)] + [(1030.5, y) for y in (101.7, 448, 820, 1190.5, 1553.7)] + [(x, 1658.7) for x in (-176, 93, 362.5, 631, 890)]
    for x, y in P: caixa('pilar', x - 6, x + 6, y - 6, y + 6, -.02, 2.61, 'bronze', .003, 1)
    def guarda(a, b, c, eixo):
        r = lambda p, q, h: (p, q, c - h, c + h) if eixo == 'x' else (c - h, c + h, p, q)
        caixa('corrimao', *r(a, b, 2.5), 1.06, 1.08, 'bronze', .002, 1); caixa('corrimao', *r(a, b, 1), .06, .08, 'bronze'); k = a + 5
        while k < b: caixa('balaustres', *r(k - .75, k + .75, .75), .08, 1.06, 'bronze'); k += 11
    guarda(X0, 1037, Y0 + 3, 'x'); guarda(X0, 1037, Y1 - 3, 'x'); guarda(Y0 + 3, Y1 - 3, 1037, 'y')
    n0 = len(GRUPOS['fora']); J.tapavista(0, 1.5, 112); poe(_vira('n', 92.7, 77.3, 0), GRUPOS['fora'][n0:])   # divisória para a fração vizinha
def envolvente():
    """casas, árvores e colinas ilustrativas nos três lados abertos; piso 3, cerca de 5,8 m acima da J"""
    dz = -5.75; J.envolvente(); L = GRUPOS['longe']; bpy.context.view_layer.update(); arv = []
    for o in list(L):
        n = base(o); c = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
        fora = n in ('casa', 'telhado', 'jan', 'janm', 'arv', 'arvore') and abs(c.x - 5) > -c.y + 2
        if n in ('casa', 'telhado', 'jan', 'janm') or n.startswith('arv'): arv.append((o, fora))
        o.matrix_world = Matrix.Translation((0, 0, dz)) @ o.matrix_world
    bpy.context.view_layer.update(); C = Vector((5, -8, 0))
    for o, fora in arv:
        for k in ((180, 90) if not fora else ()):
            c = o.copy(); bpy.context.collection.objects.link(c); L.append(c); d = Matrix.Translation((5, 0, 0) if k == 180 else (6, -8, 0)); c.matrix_world = d @ Matrix.Rotation(math.radians(k), 4, 'Z') @ Matrix.Translation((-5, 2, 0)) @ o.matrix_world
    for o, fora in arv:
        if fora: L.remove(o); bpy.data.objects.remove(o)
    for i, (y, h) in enumerate(((260, 15), (380, 26))):                                                   # colinas a norte e nascente
        for ang in (180, 90):
            o = [q for q in L if base(q) == 'colina'][i]; c = o.copy(); bpy.context.collection.objects.link(c); L.append(c); c.matrix_world = Matrix.Rotation(math.radians(ang), 4, 'Z') @ o.matrix_world
def construir(tex):
    J.TEX = tex; bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
    for k in GRUPOS: GRUPOS[k].clear()
    GRUPOS['longe'] = []; arquitetura(); cozinha_(); roupeiros(); sanitarias(); eletricidade(); mobiliario(); exterior(); envolvente()
    bpy.context.view_layer.update()
    for n, g in GRUPOS.items():
        for o in g:
            o['grupo'] = n
            if n == 'longe': continue
            if o.matrix_world != I4: o.data.transform(o.matrix_world); o.matrix_world = I4.copy()
            uv_metros(o)
    return GRUPOS
def cozinha_(): com(_vira('e', 97.5, 1446, 0), cozinha); ilha()

# ---------------------------------------------------------------- luz
def luz(sc, sol=(19, 214)):
    # tecido mais aberto do que na J: menos brilho próprio e mais sol a passar
    n = J.mat('veu').node_tree.nodes; [setattr(q.inputs[0], 'default_value', (.62, .53, .41, 1)) for q in n if q.type == 'BSDF_TRANSLUCENT']; [setattr(q.inputs[0], 'default_value', .46) for q in n if q.type == 'MIX_SHADER' and any(k.from_node.type == 'BSDF_TRANSPARENT' for i in q.inputs for k in i.links)]
    J_V = J.VAOS; J.VAOS = (); J.luz(sc, sol); J.VAOS = J_V
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type != 'SUN']: bpy.data.objects.remove(o)
    bpy.data.lights['sol'].color = (1, .74, .47)                       # sol baixo de fim de tarde
    for f, a, l, _ in VAOS:
        p = bpy.data.lights.new('portal', 'AREA'); p.shape = 'RECTANGLE'; p.size = l / 100 - .1; p.size_y = 2.12; p.cycles.is_portal = True; o = bpy.data.objects.new('portal', p); sc.collection.objects.link(o); o.matrix_world = eixo_vao(f, a, l) @ Matrix.Translation((l / 200, -.14, 1.07)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
DIA = dict(sol=3.4, ceu=1.9, tom=(1.24, .96, .68))                   # nove vãos: menos céu do que na J, para os materiais não estourarem
def reforcos():
    """refletor de fotógrafo invisível em cada vão: matriz, largura, energia"""
    r = []
    for f, a, l, _ in VAOS:
        e = {'n': 17, 'e': 5 if a > 850 else 12, 's': 8}[f] * l / 200
        r.append((eixo_vao(f, a, l) @ Matrix.Translation((l / 200, .50, 1.2)) @ Matrix.Rotation(math.radians(90), 4, 'X'), l / 100, e))
    return r
IS_LUZ = ((261.7, 753), (490, 240), (20, 1440))                      # divisões sem janela: luz acesa também de dia
# ---------------------------------------------------------------- dados para cozer.py e para a página
SONDAS = {'sala': (6.6, -11.6, 1.35), 'cozinha': (2.2, -12.7, 1.35), 'quarto1': (2.9, -3.8, 1.35), 'suite': (7.4, -3.2, 1.35), 'quarto2': (5.9, -6.6, 1.35), 'is1': (2.8, -7.5, 1.35), 'is2': (5.0, -2.6, 1.35), 'corredor': (4.25, -7.0, 1.35), 'lav': (.2, -14.6, 1.35)}
NAV = (-1.2, -17.2, 12.0, 17.0); INI = (4.2, -11.0); FORA = (11.6, -8.0, 1.5)
CHEGADAS = {'Sala': (4.2, -11.0), 'Cozinha': (2.2, -13.3), 'Quarto 1': (3.2, -3.9), 'Suite': (7.3, -4.2), 'Quarto 2': (5.9, -6.2), 'IS': (2.8, -7.6), 'IS suite': (5.0, -2.7), 'Corredor': (4.2, -7.0), 'Lavandaria': (.2, -14.6), 'Entrada': (2.2, -10.0)}
def tapar():
    """envolvente opaca só para o cálculo: caixa exterior menos os vãos, e o miolo dos caixilhos"""
    bm = bmesh.new()
    def cx(x0, x1, y0, y1, z0, z1, M=I4):
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = M @ Vector(((x0 + (v.co.x + .5) * (x1 - x0)) / 100, -(y0 + (v.co.y + .5) * (y1 - y0)) / 100, z0 + (v.co.z + .5) * (z1 - z0)))
    cx(-60, 906, 78, 1576, 2.425, 2.6); cx(-60, 906, 78, 1576, -.3, -.02); cx(66, 86, 80, 1284, -.3, 2.6); cx(-60, -56, 1284, 1576, -.3, 2.6); cx(-60, 66, 1280, 1284, -.3, 2.6)
    for f, eixo, ini, fim in (('n', (79, 88.8), 66, 906), ('s', (1566, 1576), -60, 906), ('e', (896.2, 906), 79, 1576)):
        p = ini
        for a, l in [*sorted((a + 5, l - 10) for g, a, l, _ in VAOS if g == f), (fim, 0)]:
            r = lambda u, v: (u, v, *eixo) if f != 'e' else (*eixo, u, v)
            cx(*r(p, a), -.3, 2.6)
            if l: cx(*r(a, a + l), 2.14, 2.6); cx(*r(a, a + l), -.3, -.03)
            p = a + l
    for f, a, l, k in VAOS:
        M = eixo_vao(f, a, l); X = (lambda p, q: (p, q)) if k <= 0 else (lambda p, q: (l - q, l - p)); y = (-7.5, -5.5)
        L = [(0, 5.2, -.02, 2.19), (l - 5.2, l, -.02, 2.19), (0, l, 2.148, 2.19), (0, l, -.02, .052)]
        if k: L += [(0, 10.7, -.02, 2.19), (91.3, 102.7, -.02, 2.19), (0, 100, 2.093, 2.19), (0, 100, -.02, .107)]
        for p, q, z0, z1 in L: cx(*X(p, q), *y, z0, z1, M)
    me = bpy.data.meshes.new('tapa'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('tapa', me); bpy.context.scene.collection.objects.link(o)
def area(sc, n, t, e, cor, **k):
    l = bpy.data.lights.new(n, t); l.energy = e; l.color = cor; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); return o
def amanhecer(sc, fora=False):
    """dia só com luz natural; as divisões sem janela ficam com a luz acesa"""
    if fora: return
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy *= DIA['sol']
    for M, l, e in reforcos(): o = area(sc, 'reforco', 'AREA', e, (1, .95, .87), shape='RECTANGLE', size=l, size_y=1.9); o.matrix_world = M; o.visible_camera = o.visible_glossy = False
    for x, y in IS_LUZ: o = area(sc, 'is', 'AREA', 13, (1, .92, .83), size=.9); o.location = (x / 100, -y / 100, 2.37); o.visible_camera = o.visible_glossy = False
    nt = sc.world.node_tree; n = nt.nodes['Background']; n.inputs[1].default_value *= DIA['ceu']; de = n.inputs[0].links[0].from_socket; mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = DIA['tom']; nt.links.new(de, mx.inputs[0]); nt.links.new(mx.outputs[0], n.inputs[0])
    for m in bpy.data.materials:
        if m.name.split('@')[0] == 'luz' and m.name not in ('luz@is1', 'luz@is2', 'luz@lav') and m.use_nodes:
            for b in m.node_tree.nodes:
                if b.type == 'BSDF_PRINCIPLED': b.inputs['Emission Strength'].default_value = 0
def noturno(nova):
    """focos, apliques, candeeiro da mesa e fita da bancada, com as intensidades da J"""
    R = lambda v, x, y, d, z, u=0: tuple(_vira(v, x, y, z) @ Vector((u / 100, -d / 100, 0)))
    for x, y, e, _ in FOCOS: nova('SPOT', e, (x / 100, -y / 100, 2.37), spot_size=math.radians(105), spot_blend=.75, shadow_soft_size=.035)
    q = nova('AREA', 8, (1.26, -12.68, 1.592), shape='RECTANGLE', size=.02, size_y=2.36)
    x, y, c, z = LINHA; q = nova('AREA', 22, (x / 100, -y / 100, z - .004), (1, .85, .68), shape='RECTANGLE', size=.019, size_y=c / 100 - .03); q.visible_camera = False
    for x, y, v, z in DISCOS:
        nova('POINT', .28, R(v, x, y, 5, z), (1, .80, .58), shadow_soft_size=.012); q = nova('AREA', 4.5 if x == PLP[0][0] else 7, R(v, x, y, 5.6, z), shape='DISK', size=.33); q.matrix_world = _vira(v, x, y, z) @ T(0, 5.6) @ Matrix.Rotation(math.radians(-90), 4, 'X'); q.visible_camera = False
    for x, y, v in PLP_EXT:
        for s, e in ((1, 8), (-1, 22)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    nova('POINT', 62, (MESA[0] / 100, -MESA[1] / 100, 1.72), (1, .85, .68), shadow_soft_size=.15)
    for v, x, y in CAMAS:
        for u in (-93, 93): q = nova('SPOT', 15, R(v, x, y, 23.5, 1.33, u), (1, .85, .68), spot_size=math.radians(150), spot_blend=.35, shadow_soft_size=.03)
    a, b = (Vector((p[0] / 100, -p[1] / 100)) for p in ARCO); p = a + (b - a).normalized() * 1.80; nova('POINT', 70, (p.x, p.y, 1.875), shadow_soft_size=.03)      # candeeiro de pé, dentro do refletor
    nova('POINT', 26, (PE[0] / 100, -PE[1] / 100, 1.45), (1, .82, .62), shadow_soft_size=.03)
    for x, y, v in ESPELHOS: nova('POINT', 7, R(v, x, y, 9, 2.06), (1, .85, .68), shadow_soft_size=.05)
def interior(x, y):                                                   # divisão de um ponto (cm), para sondas e luz de dia
    if x < 92 and y > 1285: return 'lav'
    if y > 856: return 'cozinha' if x < 420 and y > 1080 else 'sala'
    if x < 358 and y > 650: return 'is1'
    if 403 < x < 578 and y < 369: return 'is2'
    if 358 < x < 491 and y > 541: return 'corredor'
    if x > 491 and y > 541: return 'quarto2'
    return 'quarto1' if x < 381 else 'suite'
