#!/usr/bin/env python3
"""Fração D (T1, moradia em banda, piso 1; igual à B, simétrica de C, E e F), a partir da planta de tetos ARQ-143-0A (paredes, vãos e tetos lidos do DWG, em cm).
Usa os materiais, peças e regras de cena.py (J) e cena_y.py (Y). x para nascente, y para sul; face interior da parede poente em x = 100, da nascente em x = 672,6."""
import bpy, bmesh, math, random
import cena as J
_t = {k: J.DEF[k] for k in ('sofa', 'madeira')}
import cena_y as Y, pecas_y as P
from cena import caixa, cil, torno, tubo, almofada, macio, novo, ramos, folhas, perna, puxador, frentes, aplique_disco, maquina, uv_metros, _vira, GRUPOS, G, MATS, DEF, H
from cena_y import com, poe, T, base, meio, pecas, copia, tira, porta, loc, area, I4, par, _c, _I, _E, _T, _t as _tom, PADV
from mathutils import Vector, Matrix
DEF.update(_t); DEF['relvado'] = (None, 'relva', (2.0, 2.0), 1, 0, None); DEF['sebe'] = ((.12, .15, .045), None, 1, .7, 0, None); DEF['tronco'] = ((.16, .12, .085), None, 1, .9, 0, None)                                                       # sofá e madeiras nos tons claros da J, como nas imagens do cliente para esta fração
HB = 2.20                                                            # tetos rebaixados: hall e faixa de 60 cm entre o escritório e a sala

# ---------------------------------------------------------------- paredes
XP, XN = 100, 672.6
PAR = ((60, 100, 88, 1068), (672.6, 712, 88, 1068), (100, 240.6, 90.5, 118), (420.6, 492.6, 90.5, 118), (480.6, 492.6, 118, 327), (420.6, 492.6, 327, 339), (612.6, 672.6, 90.5, 100),
 (100, 432.6, 427, 439), (420.6, 432.6, 439, 443), (420.6, 432.6, 531, 616), (100, 432.6, 616, 630), (100, 160, 1035, 1067.8), (340, 432.6, 1035, 1067.8), (612.6, 672.6, 1035, 1067.8))
LIO = ((100, 101.5, 439, 616), (101.5, 419.1, 439, 440.5), (101.5, 419.1, 614.5, 616), (419.1, 420.6, 439, 443), (419.1, 420.6, 531, 616))      # cerâmico Specks
PORTAS = (('y', 420.6, 339, 88, 12, 'b', 1), ('y', 419.1, 443, 88, 13.5, 'a', 1))       # quarto e instalação sanitária (VI 03)
# fachada, início, largura, folha de abrir (lado nos eixos locais), largura da folha: VE 03 no quarto e na sala, VE 02 na entrada (uma só folha)
VAOS = (('n', 240.6, 180, -1, 78), ('n', 492.6, 120, -1, 0), ('s', 160, 180, -1, 78), ('s', 432.6, 180, 1, 78))
CLA = (512.6, 592.6, 410, 490); ZV = 3.26                            # claraboia VE 12: abertura de 80 x 80 no teto; vidro 86 cm acima (folha 418)
SANCAS = ((492.6, 672.6, 100, 339), (432.6, 672.6, 570, 630))
def eixo_vao(f, a, l): return {'n': _vira('n', a + l, 90.5, 0), 's': _vira('s', a, 1067.8, 0)}[f]
Y.eixo_vao = eixo_vao
def janela(L, folha, xm):
    """PVC W76 à cor bronze, 2,20 m, igual às da Y; xm: largura da folha de abrir (0 = porta de entrada, uma só folha)"""
    y0, y1, zt, a = -10.5, -3, 2.20, 5.5; X = lambda p, q: (p, q) if folha <= 0 else (L - q, L - p); k = dict(m='bronze', bisel=.003, seg=1)
    def q(xa, xb, za, zb, y, l):
        caixa('caix', *X(xa, xa + l), *y, za, zb, **k); caixa('caix', *X(xb - l, xb), *y, za, zb, **k); caixa('caix', *X(xa + l, xb - l), *y, za, za + l / 100, **k); caixa('caix', *X(xa + l, xb - l), *y, zb - l / 100, zb, **k)
    g = G[0]; q(0, L, 0, zt, (y0, y1), a); caixa('soleira', 5, L - 5, -3, 14, -.03, .004, 'bronze'); F = xm - 1.5 if xm else L - 3.5
    if xm: caixa('caix', *X(xm - 3, xm + 3), y0, y1, .055, zt - .055, **k)
    q(3.5, F, .035, zt - .035, (y0 - 2, y1 - 2), 7.5)
    G[0] = 'vidro'; caixa('vidro', *X(11, F - 7.5), -9, -8, .11, zt - .11, 'vidro')
    if xm: caixa('vidro', *X(xm + 3, L - a), -7, -6, .055, zt - .055, 'vidro')
    G[0] = g; s = -1 if folha <= 0 else 1; cx = X(F - 3.7, F - 3.7)[0] / 100; c = Vector((cx, .125, 1.03)); n = Vector((0, 1, 0))
    caixa('esc', cx * 100 - 1.5, cx * 100 + 1.5, -13.4, -12.4, .965, 1.095, 'inox', .003, 2); tubo('puxj', [c, c + n * .04, c + n * .05 + Vector((s * .02, 0, 0)), c + n * .05 + Vector((s * .13, 0, 0))], .009, 'inox')
    if not xm: caixa('esc', cx * 100 - 1.5, cx * 100 + 1.5, -5.1, -4.2, .93, 1.13, 'inox', .003, 2); tubo('puxj', [(cx, .042, .72), (cx, -.02, .72), (cx, -.02, 1.32), (cx, .042, 1.32)], .011, 'inox', suave=False)      # puxador exterior
def arquitetura():
    G[0] = 'casca'; p = lambda *a, z0=-.01, z1=H + .01, m='parede': caixa('parede', *a, z0, z1, m)
    for r in PAR: p(*r)
    for r in LIO: p(*r, m='specks')
    for e, x, y, l, es, *_ in PORTAS: p(420.6, 432.6, y, y + l, z0=2.12)
    p(419.1, 420.6, 443, 531, z0=2.12, m='specks')
    for f, a, l, *_ in VAOS: p(a, a + l, *{'n': (90.5, 100), 's': (1058.3, 1067.8)}[f], z0=PADV)
    p(240.6, 420.6, 100, 118, z0=PADV); p(160, 340, 1035, 1058.3, z0=PADV); p(432.6, 612.6, 1035, 1058.3, z0=PADV)
    a, b, c, d = CLA; bm = bmesh.new(); v = {}
    for k, z in ((0, H), (1, H + .12)):                             # teto com a abertura da claraboia, numa só malha
        v[k] = [bm.verts.new((x / 100, -y / 100, z)) for x, y in ((60, 88), (712, 88), (712, 1068), (60, 1068), (a, c), (b, c), (b, d), (a, d))]
        for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([v[k][i] for i in (q if k == 0 else q[::-1])])
    novo('teto', bm, 'teto')
    for r in ((a - 3, a, c - 3, d + 3), (b, b + 3, c - 3, d + 3), (a, b, c - 3, c), (a, b, d, d + 3)): caixa('teto', *r, H + .004, ZV + .02, 'teto')
    for r in SANCAS: caixa('teto', *r, HB, H + .02, 'teto')
    for r in ((60, 432.6, 88, 433), (432.6, 712, 88, 623), (60, 712, 623, 1068)): caixa('soalho', *r, -.1, 0, 'soalho')
    caixa('flow', 100, 426, 433, 623, -.1, .0, 'specks')
    G[0] = 'fixo'
    # claraboia: aro branco isolado e vidro
    for r in ((a, a + 4, c, d), (b - 4, b, c, d), (a + 4, b - 4, c, c + 4), (a + 4, b - 4, d - 4, d)): caixa('claro', *r, ZV - .055, ZV + .03, 'branco', .003, 1)
    G[0] = 'vidro'; caixa('vidro', a + 4, b - 4, c + 4, d - 4, ZV - .02, ZV - .008, 'vidro'); G[0] = 'fixo'
    # rodapés 70 x 12 mm: (vira a, coordenada da face, início, fim)
    for v, c, a, b in (('e',100,118,427),('s',118,100,240.6),('n',427,100,420.6),('e',240.6,100,116),('w',420.6,100,118),('e',492.6,100,339),('s',339,432.6,492.6),('e',432.6,433,437),('e',432.6,537,570),
                       ('s',630,100,432.6),('e',100,630,1035),('n',1035,100,160),('n',1035,340,432.6),('e',160,1035,1056),('w',340,1035,1056),('w',612.6,1035,1056),('e',432.6,1035,1056)):
        t = 1.2; caixa('rodape', *{'e': (c, c + t, a, b), 'w': (c - t, c, a, b), 's': (a, b, c, c + t), 'n': (a, b, c - t, c)}[v], 0, .07, 'lacado', .002, 1)
    for e, x, y, l, es, d, s in PORTAS: com(Matrix.Translation(((x + es) / 100, -y / 100, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), porta, l, es, d, s)
    for o in [o for o in GRUPOS['fixo'] if base(o) == 'guarn' and (meio(o)[0] > 430 and meio(o)[1] < 339 or meio(o)[0] < 421 and 426 < meio(o)[1] < 434)]: tira([o])      # a porta do quarto encosta às paredes dos dois lados: aí não há guarnição
    for f, a, l, k, xm in VAOS: com(eixo_vao(f, a, l), janela, l, k, xm)

# ---------------------------------------------------------------- cozinha, roupeiros e secretária
def cozinha():
    """parede nascente; local: x de norte para sul, 0 no início da coluna do ventilador (y = 570)"""
    G[0] = 'fixo'; g = 'greige'; L = 59.5; T0 = HB - .008; TT = 2.392; a0, b0 = 119.7, 404.8
    for a, b, t in ((0, 59.9, T0), (60.1, 119.7, TT), (404.8, 465, TT)):
        caixa('corpo', a, b, 0, 57, .1, t, g); frentes(a, b, L, .1, .88, [], g); frentes(a, b, L, .88, t if t < TT else 2.02, [], g)
        if t == TT: frentes(a, b, L, 2.02, t, [], g)
        x = {0: 53.5, 60.1: 113.5, 404.8: 411}[a]
        for z in (.80, .97): puxador(x, L, z, 0, 1)
    caixa('fundo', a0, b0, 0, 55.5, .1, .868, 'junta'); caixa('rodacoz', 0, 465, 0, 51, 0, .1, g)
    cort = [179.7, 239.7, 284.8, 344.6]; xs = [a0, *cort, b0]
    for i, (a, b) in enumerate(zip(xs, xs[1:])):                    # lava-loiça (duas portas), máquina de loiça, forno, gavetas
        if i == 3:
            frentes(a, b, L, .1, .27, [], 'carvalho'); caixa('forno', a + .3, b - .3, L - 2.2, L + .2, .275, .86, 'preto', .002, 1); caixa('fornob', a + .3, b - .3, L + .2, L + .4, .755, .858, 'inox', .001, 1); zz = .725
            tubo('fornop', [((a + 7) / 100, -(L + 3.6) / 100, zz), ((b - 7) / 100, -(L + 3.6) / 100, zz)], .006, 'inox', suave=False)
            for x in (a + 9, b - 9): tubo('fornop', [(x / 100, -L / 100, zz), (x / 100, -(L + 3.6) / 100, zz)], .005, 'inox', suave=False)
            cil('botao', 0, 0, 0, .018, .014, 'inox', seg=24, bisel=.002).matrix_world = Matrix.Translation(((a + b) / 200, -(L + .4) / 100, .806)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
        elif i == 4:
            for z0, z1 in ((.1, .36), (.36, .62), (.62, .868)): frentes(a, b, L, z0, z1, [], 'carvalho'); puxador((a + b) / 2, L, (z0 + z1) / 2, 0, 1)
        else: frentes(a, b, L, .1, .868, [], 'carvalho'); puxador({0: b - 6, 1: a + 6, 2: (a + b) / 2}[i], L, .80, 0, 1)
    lx0, lx1, ly0, ly1 = 185, 235, 9, 49
    for a in ((a0, lx0, 0, 61), (lx1, b0, 0, 61), (lx0, lx1, 0, ly0), (lx0, lx1, ly1, 61)): caixa('tampo', *a, .868, .888, 'pedra')
    caixa('backsplash', a0, b0, 0, 1.2, .888, 1.60, 'pedra')
    for a in ((lx0, lx1, ly0, ly0 + .4), (lx0, lx1, ly1 - .4, ly1), (lx0, lx0 + .4, ly0, ly1), (lx1 - .4, lx1, ly0, ly1)): caixa('cuba', *a, .70, .886, 'inox')
    caixa('cuba', lx0, lx1, ly0, ly1, .696, .702, 'inox'); torno('ralo', 210, 29, [(.001, .7035), (.035, .7035), (.042, .7025)], 'cromado', 32)
    x, y = 2.10, -.05; cil('tor', 210, 5, .888, .90, .026, 'cromado', bisel=.003); tubo('tor', [(x, y, .89), (x, y, 1.12), (x, y, 1.27), (x, y - .05, 1.315), (x, y - .13, 1.315), (x, y - .185, 1.27), (x, y - .19, 1.17)], .0115, 'cromado', res=16); tubo('tor', [(x + .02, y, .955), (x + .075, y, .985)], .007, 'cromado', suave=False)
    caixa('placa', 285.6, 343.8, 5, 55.5, .888, .8925, 'preto', .002, 2)
    caixa('corpos', a0, b0, 0, 33, 1.60, TT, g); frentes(a0, b0, 35, 1.60, TT, cort, g)
    for x in (173.7, 185.7, 278.8, 338.6, 350.6): puxador(x, 35, 1.665, 0, 1)
    caixa('exaustor', 285.3, 344.1, 2.5, 37.5, 1.572, 1.60, 'inox', .002, 1); caixa('led', a0 + 2, b0 - 2, 27.5, 29, 1.594, 1.5995, 'luz')
def roupeiro(L, prof, cortes, pux, topo, cor='inox'):
    G[0] = 'fixo'; g = 'greige'; caixa('roup', .1, L - .1, 0, prof - 2.2, 0, topo, g); caixa('fundo', 1, L - 1, prof - 2.2, prof - 2.1, .07, topo - .004, 'junta'); frentes(0, L, prof, .07, topo - .002, cortes, g)
    for x in pux: puxador(x, prof, 1.05, 0, 1, cor)
SEC = (341, 568.5)                                                    # secretária do escritório, entre o roupeiro da entrada e a coluna do ventilador
def pendente(x, y, z, n, m='folha'):
    """planta de ramos caídos; m: material das folhas"""
    r = J.RN; bm = bmesh.new()
    for k in range(n):
        a = r.uniform(math.pi * .55, math.pi * 1.45); c, s = math.cos(a), math.sin(a) * 1.5; L = r.uniform(.18, .62); q = [Vector((x, y, z)), Vector((x + .07 * c, y + .07 * s, z + .05)), Vector((x + .15 * c, y + .12 * s, z - .04)), Vector((x + .165 * c, y + .13 * s, z - L * .55)), Vector((x + .15 * c, y + .135 * s, z - L))]
        tubo('ramo', q, .0018, 'folha', res=4)
        for i in range(int(16 + 46 * L)):
            t = r.uniform(.12, 1) * 4; j = min(3, int(t)); p = q[j].lerp(q[j + 1], t - j) + Vector(r.normal(0, .010, 3)); d = Vector((c * .5 + r.normal(0, .5), s * .5 + r.normal(0, .5), -r.uniform(.1, .9))).normalized(); w = d.cross(Vector((r.normal(), r.normal(), 1))).normalized(); l = r.uniform(.022, .040); f = d.cross(w) * .12 * l
            v = [bm.verts.new(p + u) for u in (Vector((0, 0, 0)), d * l * .4 + w * l * .38, d * l, d * l * .4 - w * l * .38)]; o = bm.verts.new(p + d * l * .45 + f)
            for i0 in range(4): bm.faces.new((v[i0], v[(i0 + 1) % 4], o))
    novo('ramagem', bm, m, True)
def escritorio():
    a, b = SEC; x0, x1 = 613.6, 672.6; G[0] = 'movel'; o = caixa('secr', x0, x1, a, b, .73, .755, 'madeira', .002, 1); o['veio'] = 1
    caixa('secr', x0 + 3, x1, a, b, .615, .73, 'madeira')['veio'] = 1; c = [a, a + 75.8, a + 151.6, b]
    for i, (p, q) in enumerate(zip(c, c[1:])): o = caixa('secrg', x0 + .8, x0 + 3, p + .2, q - .2, .618, .727, 'madeira', .0015, 1); o['veio'] = 1; o['desl'] = i * .9
    for z in (1.33, 1.68): caixa('prat', 647, x1, a, b - .2, z, z + .03, 'madeira', .002, 1)['veio'] = 1
    J.cadeira(590, 458, -math.pi / 2)
    n0 = len(GRUPOS['movel'])          # portátil aberto; local: ecrã para trás (+Y)
    caixa('port', -16, 16, -11, 11, .756, .768, 'inox', .003, 2); caixa('portt', -14, 14, -9, 2, .7685, .7697, 'preto'); caixa('port', -16, 16, -.4, .4, 0, .215, 'preto', .003, 2).data.transform(Matrix.Translation((0, .112, .768)) @ Matrix.Rotation(math.radians(-14), 4, 'X'))
    for o in GRUPOS['movel'][n0:]: poe(T(638, 458) @ Matrix.Rotation(math.radians(-90 + 5), 4, 'Z'), [o])
    for k, (m, d) in enumerate((('livro2', 0), ('papel', 2), ('livro1', 1))): caixa('liv', 640 + d, 662, 398, 426 - k * 2, .755 + k * .022, .776 + k * .022, m, .0015, 1)
    torno('lapis', 655, 517, [(.001, .755), (.036, .755), (.038, .76), (.038, .85), (.034, .85), (.034, .765), (.001, .765)], 'papel', 32)
    for k in range(4): a_ = k * 1.7; perna((6.55 + .012 * math.cos(a_), -5.17 + .012 * math.sin(a_), .77), (6.55 + .028 * math.cos(a_), -5.17 + .028 * math.sin(a_), .92), .0035, .0035, 'nogueira')
    # prateleiras: livros, taças e planta caída no canto norte
    y = 412
    for w, h, m in ((3.2, .22, 'livro2'), (2.4, .19, 'papel'), (4.0, .235, 'livro1'), (2.8, .205, 'papel'), (3.4, .22, 'livro2'), (2.2, .18, 'livro3'), (3.0, .21, 'papel')): caixa('liv', 652, 669, y, y + w - .15, 1.361, 1.361 + h, m, .0012, 1); y += w
    for k in range(3): caixa('liv', 650, 670, 492, 520 - 2 * k, 1.361 + .024 * k, 1.383 + .024 * k, ('livro2', 'papel', 'livro1')[k], .0015, 1)
    torno('taca', 660, 505, [(.001, 1.433), (.03, 1.433), (.058, 1.462), (.062, 1.485), (.058, 1.485), (.05, 1.465), (.001, 1.44)], 'areia', 40)
    torno('jarraq', 660, 548, [(.001, 1.361), (.04, 1.361), (.062, 1.40), (.064, 1.45), (.040, 1.50), (.024, 1.515), (.028, 1.535), (.022, 1.535), (.001, 1.51)], 'terracota', 48)
    for k in range(3): caixa('liv', 651, 670, 470, 497 - 2 * k, 1.711 + .024 * k, 1.733 + .024 * k, ('papel', 'livro1', 'livro2')[k], .0015, 1)
    torno('pratos', 661, 534, [(.001, 1.711), (.05, 1.711), (.085, 1.74), (.105, 1.80), (.100, 1.80), (.078, 1.745), (.001, 1.72)], 'papel', 48)
    torno('potep', 660, 372, [(.001, 1.711), (.058, 1.711), (.070, 1.74), (.072, 1.82), (.064, 1.82), (.060, 1.80), (.001, 1.80)], 'papel', 40); pendente(6.60, -3.72, 1.81, 26)
def roupeiros():
    com(_vira('w', 672.6, 100.3, 0), roupeiro, 238.5, 59.6, [59.6, 119.2, 178.9], (54.6, 64.6, 173.9, 183.9), HB - .008)                                # entrada, com o quadro elétrico dentro
    com(_vira('w', 480.6, 118, 0), roupeiro, 209, 60, [52.2, 104.5, 156.7], (47.2, 57.2, 151.7, 161.7), 2.392)                                            # quarto
    com(_vira('e', 432.6, 630, 0), roupeiro, 60, 60, [], (54,), HB - .008)                                                                                 # máquina de lavar roupa

# ---------------------------------------------------------------- instalação sanitária (peças da J)
LAV, WC, DU = 329.5, 235, 146
TOALHEIROS = (('s', 268, 440.5),); ESPELHOS = ((LAV, 614.5, 'n'),)
def sanitaria():
    L = pecas(J.sanitaria); N = lambda *n: [o for o in L if base(o) in n]; s = .776
    lav = N('lav', 'valv', 'torlav', 'espelho', 'esparo', 'aplq', 'aplql', 'frasco', 'frascot', 'copo'); wc = N('sanita', 'tampo_s', 'placac', 'placab'); rolo = N('rolo', 'rolop'); du = N('ralol', 'braco', 'chuv', 'term', 'mang', 'mchuv'); toa = N('toalha')
    Ml = Matrix.Translation((-5.75, s, 0)); Mw = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-6.365, 2.424, 0)); Md = Matrix.Translation((-7.30, s, 0)); V = lambda x: _vira('n', x, 614.5, 0)
    poe(V(LAV) @ Ml, copia(lav)); com(V(LAV), Y.movel_is, -55, 55, 0); poe(V(LAV) @ T(-6, 0) @ Ml, copia(toa)); poe(V(WC) @ Mw, copia(wc)); poe(V(WC) @ T(73, 0) @ Mw, copia(rolo)); poe(V(DU) @ Md, copia(du)); tira(L)
    com(_vira('e', 192, 614.5, 0), Y.resguardo, 174)
    for v, x, y in TOALHEIROS: com(_vira(v, x, y, 0), P.toalheiro, 1)

# ---------------------------------------------------------------- eletricidade e AVAC (projeto 1697, piso 1, fração 5 dos projetos de especialidade: ELE-401, 441, 501 e 601, MVE-131)
# pontos centrados com os objetos, a pedido do cliente. O foco do escritório está desenhado por baixo da claraboia: passou para o eixo dos focos do hall, entre a claraboia e a faixa rebaixada
FOCOS = ((552.6, 165, 20, HB), (552.6, 285, 20, HB), (552.6, 530, 22, H), (377, 170, 22, H), (377, 275, 22, H), (377, 383, 20, H), (WC, 527, 18, H), (LAV, 527, 18, H))
MESA = (320, 712); QUADRO = 279.5; DISCOS = ((QUADRO - 88, 630, 's', 1.75), (QUADRO + 88, 630, 's', 1.75)); CAMA = ('e', 100, 263); PE = (128, 1000)
PLP_EXT = ((386.3, 1079.8, 's'),); LE_N = ((456.6, 78.5, 'n'),); UIS = (('e', 100, 978, 'UI 5.2', 'CB1-09HRFN8-I'), ('s', 170, 118, 'UI 5.1', 'CB1-07HRFN8-I')); UI_Z = J.UI_Z
APARELHOS = [
    ('i1', 492.6, 141, 1.10, 'e', _I, 'Comutador: focos da entrada e do escritório.'), *par(492.6, 221, .30, 'e', 1, _tom, 'y'), ('i1', 672.6, 555, 1.10, 'w', _I, 'Comutador: focos da entrada e do escritório.'), *par(672.6, 440, .98, 'w', 2, 'Conjunto de duas tomadas à secretária.', 'y'),
    ('i2', 432.6, 549, 1.10, 'e', _I, 'Comutador de lustre: espelho e focos da instalação sanitária.'), *par(284, 614.5, 1.10, 'n', 1, 'Tomada Schuko junto ao lavatório.', 'x'), *par(268, 440.5, .30, 's', 1, 'Alimentação do toalheiro elétrico.', 'x'),
    ('i2', 325, 427, 1.10, 'n', _I, 'Comutador duplo: focos e apliques do quarto.'), ('e', 325, 427, 1.171, 'n', _E, 'Comando local do estore do quarto.'), *par(267, 427, .30, 'n', 1, _tom, 'x'), *par(218, 118, .30, 's', 2, 'Conjunto de duas tomadas Schuko, para a televisão.', 'x'), ('i2', 100, 136, 1.10, 'e', _I, 'Comutador duplo: focos e apliques do quarto.'),
    ('i2', 417, 630, 1.10, 's', _I, 'Comutador duplo: apliques da sala e candeeiro da mesa.'), ('i1', 409.9, 630, 1.10, 's', _I, 'Comutador: ponto de teto da zona de estar, deixado por equipar.'), ('e', 402.8, 630, 1.10, 's', _E, 'Comando local de estore da sala.'), ('e', 395.7, 630, 1.10, 's', _E, 'Comando local de estore da sala.'),
    *par(398, 630, .30, 's', 2, 'Conjunto de duas tomadas Schuko.', 'x'), *par(100, 674, .30, 'e', 1, _tom, 'y'), *par(100, 886, .62, 'e', 3, 'Conjunto de três tomadas Schuko, para a televisão.', 'y'), ('i2', 100, 1010, 1.10, 'e', _I, 'Comutador duplo: apliques da sala e candeeiro da mesa.'),
    ('i1', 366, 1035, 1.10, 'n', _I, 'Comutador: ponto de teto da zona de estar, deixado por equipar.'), ('i1', 409, 1035, 1.10, 'n', _I, 'Interruptor: luz da varanda.'),
    ('i1', 671.4, 700, 1.10, 'w', _I, 'Interruptor: luz da bancada.'), *par(671.4, 946, 1.10, 'w', 2, 'Conjunto de duas tomadas Schuko na bancada, IP21.', 'y')]
CAB = [(tp, *loc(*CAMA, u + (k - .5) * 7.1, 3.6), .78, CAMA[0], tt, tx) for u in (-93, 95) for k, tp, tt, tx in ((0, 'i2', _I, 'Comutador duplo: focos e aplique de cabeceira.'), (1, 't', _T, 'Tomada Schuko à cabeceira.'))]
def eletrico():
    L = [[x / 100, z, y / 100, .055, t, f'{d} {_c}'] for _, x, y, z, _, t, d in [*APARELHOS, *CAB]]; l = lambda x, y, z, r, t, d: L.append([x / 100, z, y / 100, r, t, f'{d} Posição do projeto de eletricidade, centrada com o objeto. Modelo de luminária ilustrativo.'])
    for v, x, y in TOALHEIROS: a, b = loc(v, x, y, 0, 8); L.append([a / 100, 1.37, b / 100, .26, 'Toalheiro elétrico', 'Toalheiro elétrico cromado, 50 x 90 cm. Alimentação prevista no projeto de eletricidade; modelo, altura e posição ilustrativos.'])
    L.append([PE[0] / 100, 1.42, PE[1] / 100, .2, 'Candeeiro de pé', 'Candeeiro de pé em latão com abajur em linho. Proposta de decoração, ligado a tomada.'])
    for x, y, e, z in FOCOS:
        if y == 530: L.append([x / 100, z, y / 100, .075, 'Foco de teto', 'Foco encastrado no teto falso. No projeto de eletricidade está desenhado no lugar da claraboia; aqui foi chegado para sul.'])
        else: l(x, y, z, .075, 'Foco de teto', 'Foco encastrado no teto falso.')
    for x, y, v, z in DISCOS: l(*loc(v, x, y, 0, 4), z, .18, 'Aplique', 'Ponto de luz de parede, com disco em tecido e esfera em latão.')
    l(*MESA, 1.80, .40, 'Candeeiro da mesa', 'Candeeiro de papel sobre a mesa de refeições.')
    for u in (-93, 93): l(*loc(*CAMA, u, 15), 1.40, .2, 'Aplique de cabeceira', 'Ponto de luz de parede.')
    for x, y, v in ESPELHOS: l(*loc(v, x, y, 0, 4), 2.10, .32, 'Aplique do espelho', 'Ponto de luz de parede sobre o espelho.')
    for x, y, v in (*PLP_EXT, *LE_N): l(*loc(v, x, y, 0, 4), 2.0, .15, 'Aplique exterior', 'Ponto de luz de parede exterior.')
    for v, x, y, n, m in UIS:
        for k in (-27, 0, 27): a, b = loc(v, x, y, k, 12); L.append([a / 100, UI_Z + .15, b / 100, .23, 'Ar condicionado', f'Unidade interior mural Midea {m} ({n}). Posição do projeto de AVAC. Altura e dimensões ilustrativas.'])
    return L
def eletricidade():
    G[0] = 'fixo'; P.aparelhagem(APARELHOS); G[0] = 'movel'; P.aparelhagem(CAB); G[0] = 'fixo'
    for x, y, _, z in FOCOS:
        torno('foco', x, y, [(.001, z - .012), (.034, z - .012), (.036, z - .002), (.046, z - .003), (.048, z + .001)], 'branco', 32); torno('focol', x, y, [(.001, z - .0125), (.032, z - .0125)], 'luz', 24)
    for x, y, v, z in DISCOS: aplique_disco(x, y, z, v)
    for v, x, y, *_ in UIS: maquina(x, y, v)
    G[0] = 'fora'
    for x, y, v in (*PLP_EXT, *LE_N): com(_vira(v, x, y, 2.0), Y.caixilho, 5, 8, .08, 'bronze')
    G[0] = 'fixo'

# ---------------------------------------------------------------- mobiliário
def mobiliario():
    L = pecas(J.mobiliario); N = lambda *n: [o for o in L if base(o) in n]; G[0] = 'movel'
    # quarto: cama da J, com mesas redondas
    cl = [o for o in L if meio(o)[0] > 500 and meio(o)[1] > 490 and base(o) not in ('cortina', 'calha', 'painel', 'painelt', 'ap', 'apa', 'apf', 'apt', 'apo')]
    Y.cama(cl, *CAMA, {}, (P.mesa_pedra, P.mesa_toro))
    # sala: sofá e mesa de centro da J, rodados para poente, sobre tapete em fibra
    sofa = [o for o in L if base(o) in ('sofab', 'sofae', 'sofabr', 'sofaas', 'sofaen', 'sofap', 'alm') and meio(o)[0] < 200]
    poe(T(417, 936) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Diagonal((1, .84, 1, 1)) @ T(-125.5, -632), copia(sofa))
    mc = [o for o in L if base(o) in ('mc', 'mcp', 'tabuleiro', 'vasinho', 'taca', 'liv', 'haste', 'botoes', 'ramo') and 180 < meio(o)[0] < 300 and 540 < meio(o)[1] < 700]
    poe(T(276 - 240, 932 - 620), copia(mc)); caixa('tapete', 172, 424, 830, 1031, 0, .018, 'tapete', .008, 3)
    # móvel baixo suspenso, por baixo das tomadas da televisão
    o = caixa('mbaixo', 100.2, 138, 812, 960, .20, .50, 'madeira', .002, 1); o['veio'] = 1
    for i, (a, b) in enumerate(((812, 861.3), (861.3, 910.6), (910.6, 960))): o = caixa('mbaixof', 138, 140, a + .15, b - .15, .202, .498, 'madeira', .0015, 1); o['veio'] = 1; o['desl'] = i * .8
    caixa('liv', 108, 130, 826, 856, .501, .52, 'livro2', .002, 1); caixa('liv', 110, 129, 828, 854, .52, .536, 'papel', .002, 1); torno('taca', 119, 841, [(.001, .537), (.03, .537), (.058, .566), (.062, .588), (.058, .588), (.05, .57), (.001, .545)], 'areia', 40)
    torno('jarraq', 118, 938, [(.001, .501), (.05, .501), (.082, .56), (.085, .63), (.055, .70), (.032, .72), (.037, .745), (.031, .745), (.026, .72), (.001, .70)], 'terracota', 48); ramos(1.18, -9.38, .73, 9, .42, .17, 'areia', .005)
    P.candeeiro_pe(*PE)
    # mesa redonda de 1,12 m, quatro cadeiras e candeeiro de papel
    x, y = MESA; torno('mj', x, y, [(.001, .712), (.51, .712), (.552, .724), (.56, .736), (.558, .746), (.55, .75), (.001, .75)], 'madeira', 96); torno('mjp', x, y, [(.001, 0), (.245, 0), (.25, .01), (.215, .30), (.165, .712)], 'madeira', 72)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): J.cadeira(x + sx * 45, y + sy * 45, math.atan2(sy, -sx) - math.pi / 2)
    mj = [o for o in L if base(o) in ('prato', 'fruta', 'jarra', 'haste', 'botoes', 'ramo', 'cand', 'cabo', 'floreta', 'lamp') and math.dist(meio(o)[:2], (358, 377)) < 60]; poe(T(x - 358, y - 377), copia(mj))
    # quadro alto pousado no chão, encostado à parede norte, entre os apliques
    poe(_vira('s', QUADRO, 630, 0) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation((-4.713, 5.34, 0)), copia(N('moldura', 'tela')))
    # cozinha: apontamentos da J
    K = _vira('w', 672.6, 570, 0); c = [o for o in L if meio(o)[1] < 110 and meio(o)[0] < 480 and meio(o)[2] > .8]
    for o in copia(c): q = meio(o)[0]; poe(K @ T(2 if q < 170 else -125 if q > 390 else -126 if q > 370 else -122, -76.5), [o])
    tira(L); G[0] = 'movel'; escritorio()
    for f, a, l, k, xm in VAOS:                                       # véus de teto a chão; a porta de entrada fica livre
        if not xm: continue
        M = _vira('s', a, 118, 0) if f == 'n' else _vira('n', a + l, 1035, 0); i, z = (-6, l + 4) if f == 'n' else (-6, l + 6); g = 46 if f == 'n' else 16; c = (i + z) / 2
        if f == 's' and a > 400: i = 2; c = (i + z) / 2
        for p, q in ((i, c - g / 2), (c + g / 2, z)): com(M, Y.veus, p, q, 8)
        com(M, lambda: caixa('calha', i - 1, z + 1, 5.5, 10.5, 2.385, 2.40, 'branco'))

# ---------------------------------------------------------------- galerias e envolvente
def exterior():
    """galerias norte e sul: lajetas de betão 50 x 50, pilares 15 x 15, guarda GUA 01 e tapa-vistas TP 04 entre frações, a sul"""
    G[0] = 'fora'; X0, X1 = -540, 1320; N0, S1 = -62, 1181
    caixa('lajes', X0, X1, N0 - 8, 88, 2.61, 2.86, 'betao'); caixa('lajes', X0, X1, 1070, S1 + 8, 2.61, 2.86, 'betao'); caixa('lajes', X0, X1, N0 - 8, 88, -.36, -.075, 'betao'); caixa('lajes', X0, X1, 1070, S1 + 8, -.36, -.075, 'betao')
    for a in ((X0, X1, N0, 78.5), (X0, X1, 1079.8, S1)):                # lajetas com junta aberta
        nx, ny = round((a[1] - a[0]) / 50), round((a[3] - a[2]) / 50); bm = bmesh.new(); w, h = (a[1] - a[0]) / nx, (a[3] - a[2]) / ny
        for i in range(nx):
            for j in range(ny): x, y = (a[0] + i * w + .25) / 100, -(a[2] + j * h + .25) / 100; bm.faces.new([bm.verts.new(p) for p in ((x, y, -.02), (x, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y - (h - .5) / 100, -.02), (x + (w - .5) / 100, y, -.02))])
        novo('lajetas', bm, 'betao')
    for f, c in (('n', (78.5, 90.5)), ('s', (1067.8, 1079.8))):          # painéis de betão entre vãos
        b = [X0]
        for a, w in sorted((a, w) for g, a, w, *_ in VAOS if g == f): b += [a + 5, a + w - 5]; caixa('fach', a + 5, a + w - 5, *c, 2.13, 2.61, 'betao')
        for p, q in zip(b[::2], [*b[1::2], X1]): caixa('fach', p, q, *c, -.075, 2.61, 'betao')
    for y in (-42.1, 1160.8):
        for x in (-538.2, -230, 78, 386.2, 694.6, 1003, 1311): caixa('pilar', x - 7.5, x + 7.5, y - 7.5, y + 7.5, -.02, 2.61, 'bronze', .003, 1)
    for c in (N0 + 2, S1 - 2):
        caixa('corrimao', X0, X1, c - 2.5, c + 2.5, 1.06, 1.08, 'bronze', .002, 1); caixa('corrimao', X0, X1, c - 1, c + 1, .06, .08, 'bronze'); k = X0 + 5
        while k < X1: caixa('balaustres', k - .75, k + .75, c - .75, c + .75, .08, 1.06, 'bronze'); k += 11
    for x in (78, 694.6): J.tapavista(x, 1081.3, 1153)
def envolvente():
    """rua a sul (casas, árvores e colinas da J, descidas um metro) e, a norte, o jardim com o muro curvo e árvores: ilustrativo"""
    J.envolvente(); L = GRUPOS['longe']; bpy.context.view_layer.update(); G[0] = 'longe'; r = random.Random(12)
    for o in list(L):
        n = base(o)
        if n in ('chao', 'rua', 'passeio'): o.matrix_world = Matrix.Translation((0, -2.6, -.95)) @ o.matrix_world
        elif n != 'colina': o.matrix_world = Matrix.Translation((0, -2.6, -.95)) @ o.matrix_world
    for o in {o.data.name: o for o in L if base(o) == 'arv'}.values():      # troncos à cor da casca
        o.data.materials.append(J.mat('tronco'))
        for f in o.data.polygons:
            if len(f.vertices) != 4 or f.area > .02: f.material_index = 1
    G[0] = 'fora'; bm = bmesh.new(); g = []                             # jardim: relvado em talude suave, até ao muro
    for i in range(37):
        c = []
        for j in range(14): x, y = -4 + i * .5, .72 + j * .44; c.append(bm.verts.new((x, y, -.30 + .055 * max(0, y - 1) + .05 * J.noise.noise(Vector((x * .35, y * .4, 2))) * min(1, y - .7))))
        g.append(c)
    for i in range(36):
        for j in range(13): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    novo('talude', bm, 'relvado', True); caixa('muroj', -400, 1400, -668, -645, -.4, .62, 'betao')
    for i, x in enumerate((-2.6, -.9, .4, 1.7, 2.9, 4.4, 6.9, 8.2, 9.6, 11.2)): folhas('arbusto', (x, 5.55 + r.uniform(-.3, .3), .02), 190, r.uniform(.28, .46), r.uniform(.30, .55), .085)
    G[0] = 'longe'; bm = bmesh.new()                                    # sebe por trás do muro e campo relvado
    for i in range(90000):
        x = r.uniform(-34, 44); y = 7.35 + r.uniform(-.55, .55); h = 1.75 + .22 * J.noise.noise(Vector((x * .7, 0, 5))); k = r.random(); p = Vector((x, 6.85 + r.uniform(-.06, .10), r.uniform(-.1, h))) if k < .72 else Vector((x, y, h + r.uniform(-.10, .07)))
        a = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); u = a.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized(); w = r.uniform(.035, .06); bm.faces.new([bm.verts.new(p + q) for q in (a * w, u * w * .6, -a * w, -u * w * .6)])
    novo('sebe', bm, 'sebe'); caixa('sebem', -3400, 4400, -780, -692, -.5, 1.55, 'sebe'); caixa('campo', -6000, 7000, -9000, -790, -.6, -.1, 'relva')
    arv = [o for o in L if base(o) == 'arv'][:3]
    for i in range(80):
        o = arv[i % 3].copy(); bpy.context.collection.objects.link(o); L.append(o); f = i < 14; x = -14 + i * 2.9 + r.uniform(-1, 1) if f else r.uniform(-48, 58); y = r.uniform(9.5, 12) if f else r.uniform(15, 40); s = r.uniform(.50, .72) if f else r.uniform(.8, 1.35); o.matrix_world = Matrix.Translation((x, y, -.1)) @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z') @ Matrix.Diagonal((s, s, s * r.uniform(.9, 1.15), 1))
    for o in [q for q in L if base(q) == 'colina'][:2]: c = o.copy(); bpy.context.collection.objects.link(c); L.append(c); c.matrix_world = Matrix.Rotation(math.pi, 4, 'Z') @ o.matrix_world
def construir(tex):
    J.TEX = tex; bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
    for k in GRUPOS: GRUPOS[k].clear()
    GRUPOS['longe'] = []; arquitetura(); com(_vira('w', 672.6, 570, 0), cozinha); roupeiros(); sanitaria(); eletricidade(); mobiliario(); exterior(); envolvente()
    bpy.context.view_layer.update()
    for n, g in GRUPOS.items():
        for o in g:
            o['grupo'] = n
            if n == 'longe': continue
            if o.matrix_world != I4: o.data.transform(o.matrix_world); o.matrix_world = I4.copy()
            uv_metros(o)
    return GRUPOS

# ---------------------------------------------------------------- luz
def luz(sc, sol=(17, 208)):
    n = J.mat('veu').node_tree.nodes; [setattr(q.inputs[0], 'default_value', (.62, .53, .41, 1)) for q in n if q.type == 'BSDF_TRANSLUCENT']; [setattr(q.inputs[0], 'default_value', .46) for q in n if q.type == 'MIX_SHADER' and any(k.from_node.type == 'BSDF_TRANSPARENT' for i in q.inputs for k in i.links)]
    V = J.VAOS; J.VAOS = (); J.luz(sc, sol); J.VAOS = V
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type != 'SUN']: bpy.data.objects.remove(o)
    bpy.data.lights['sol'].color = (1, .74, .47)
    def portal(M, l, h): p = bpy.data.lights.new('portal', 'AREA'); p.shape = 'RECTANGLE'; p.size = l; p.size_y = h; p.cycles.is_portal = True; o = bpy.data.objects.new('portal', p); sc.collection.objects.link(o); o.matrix_world = M
    for f, a, l, *_ in VAOS: portal(eixo_vao(f, a, l) @ Matrix.Translation((l / 200, -.14, 1.07)) @ Matrix.Rotation(math.radians(-90), 4, 'X'), l / 100 - .1, 2.12)
    portal(Matrix.Translation(((CLA[0] + CLA[1]) / 200, -(CLA[2] + CLA[3]) / 200, ZV + .02)), .8, .8)
DIA = dict(sol=3.6, ceu=2.4, tom=(1.24, .96, .68))
def reforcos():
    r = []
    for (f, a, l, *_), e in zip(VAOS, (15, 9, 13, 13)): r.append((eixo_vao(f, a, l) @ Matrix.Translation((l / 200, .50, 1.2)) @ Matrix.Rotation(math.radians(90), 4, 'X'), l / 100, e))
    return r
IS_LUZ = ((275, 527),)
SONDAS = {'sala': (3.9, -8.6, 1.35), 'cozinha': (5.6, -8.0, 1.35), 'escritorio': (5.3, -4.5, 1.35), 'hall': (5.5, -2.2, 1.35), 'quarto': (3.3, -3.0, 1.35), 'is': (2.9, -5.2, 1.35)}
NAV = (0.0, -12.0, 7.6, 12.4); INI = (5.2, -8.4); FORA = (5.3, -4.5, 1.5)
CHEGADAS = {'Sala': (5.0, -8.6), 'Cozinha': (5.5, -8.8), 'Escritório': (5.2, -4.4), 'Hall': (5.5, -2.0), 'Quarto': (3.6, -3.0), 'IS': (3.1, -5.3)}
def tapar():
    """envolvente opaca só para o cálculo: caixa exterior menos os vãos e a claraboia, e o miolo dos caixilhos"""
    bm = bmesh.new()
    def cx(x0, x1, y0, y1, z0, z1, M=I4):
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = M @ Vector(((x0 + (v.co.x + .5) * (x1 - x0)) / 100, -(y0 + (v.co.y + .5) * (y1 - y0)) / 100, z0 + (v.co.z + .5) * (z1 - z0)))
    a, b, c, d = CLA; a, b, c, d = a - 1.5, b + 1.5, c - 1.5, d + 1.5
    for r in ((62, a, 90, 1066), (b, 710, 90, 1066), (a, b, 90, c), (a, b, d, 1066)): cx(*r, 2.53, 2.6)
    for r in ((a - 2, a, c, d), (b, b + 2, c, d), (a, b, c - 2, c), (a, b, d, d + 2)): cx(*r, 2.42, ZV + .02)
    cx(62, 710, 90, 1066, -.3, -.11); cx(62, 80, 90, 1066, -.3, 2.6); cx(692, 710, 90, 1066, -.3, 2.6)
    for f, eixo in (('n', (79.5, 90)), ('s', (1068.3, 1079))):
        p = 62
        for a, l in [*sorted((a + 5, l - 10) for g, a, l, *_ in VAOS if g == f), (710, 0)]:
            cx(p, a, *eixo, -.3, 2.6)
            if l: cx(a, a + l, *eixo, 2.14, 2.6); cx(a, a + l, *eixo, -.3, -.03)
            p = a + l
    for f, a, l, k, xm in VAOS:
        M = eixo_vao(f, a, l); X = (lambda p, q: (p, q)) if k <= 0 else (lambda p, q: (l - q, l - p)); y = (-7.5, -5.5); F = xm - 1.5 if xm else l - 3.5
        L = [(0, 5.2, -.02, 2.19), (l - 5.2, l, -.02, 2.19), (0, l, 2.148, 2.19), (0, l, -.02, .052), (0, 10.7, -.02, 2.19), (F - 7.2, F + 4.2, -.02, 2.19), (0, F, 2.093, 2.19), (0, F, -.02, .107)]
        for p, q, z0, z1 in L: cx(*X(p, q), *y, z0, z1, M)
    me = bpy.data.meshes.new('tapa'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('tapa', me); bpy.context.scene.collection.objects.link(o)
def amanhecer(sc, fora=False):
    """dia só com luz natural; a instalação sanitária, sem janela, fica com a luz acesa"""
    if fora: return
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy *= DIA['sol']
    for M, l, e in reforcos(): o = area(sc, 'reforco', 'AREA', e, (1, .95, .87), shape='RECTANGLE', size=l, size_y=1.9); o.matrix_world = M; o.visible_camera = o.visible_glossy = False
    o = area(sc, 'reforco', 'AREA', 9, (1, .97, .92), shape='RECTANGLE', size=.74, size_y=.74); o.location = ((CLA[0] + CLA[1]) / 200, -(CLA[2] + CLA[3]) / 200, ZV - .07); o.visible_camera = o.visible_glossy = False
    for x, y in IS_LUZ: o = area(sc, 'is', 'AREA', 13, (1, .92, .83), size=.9); o.location = (x / 100, -y / 100, 2.37); o.visible_camera = o.visible_glossy = False
    nt = sc.world.node_tree; n = nt.nodes['Background']; n.inputs[1].default_value *= DIA['ceu']; de = n.inputs[0].links[0].from_socket; mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = DIA['tom']; nt.links.new(de, mx.inputs[0]); nt.links.new(mx.outputs[0], n.inputs[0])
    for m in bpy.data.materials:
        if m.name.split('@')[0] == 'luz' and m.name != 'luz@is' and m.use_nodes:
            for b in m.node_tree.nodes:
                if b.type == 'BSDF_PRINCIPLED': b.inputs['Emission Strength'].default_value = 0
def noturno(nova):
    """focos, apliques, candeeiros e fita da bancada, com as intensidades da J e da Y"""
    R = lambda v, x, y, d, z, u=0: tuple(_vira(v, x, y, z) @ Vector((u / 100, -d / 100, 0)))
    for x, y, e, z in FOCOS: nova('SPOT', e, (x / 100, -y / 100, z - .03), spot_size=math.radians(105), spot_blend=.75, shadow_soft_size=.035)
    nova('AREA', 9, R('w', 672.6, 570, 28.2, 1.592, 262), shape='RECTANGLE', size=.02, size_y=2.78)
    for x, y, v, z in DISCOS:
        nova('POINT', .28, R(v, x, y, 5, z), (1, .80, .58), shadow_soft_size=.012); q = nova('AREA', 6, R(v, x, y, 5.6, z), shape='DISK', size=.33); q.matrix_world = _vira(v, x, y, z) @ T(0, 5.6) @ Matrix.Rotation(math.radians(-90), 4, 'X'); q.visible_camera = False
    for x, y, v in (*PLP_EXT, *LE_N):
        for s, e in ((1, 8), (-1, 22)): q = nova('SPOT', e, R(v, x, y, 4, 2.0 + s * .085), spot_size=math.radians(115), spot_blend=.8, shadow_soft_size=.03); q.rotation_euler = (math.pi * (s > 0), 0, 0)
    nova('POINT', 54, (MESA[0] / 100, -MESA[1] / 100, 1.80), (1, .85, .68), shadow_soft_size=.15); nova('POINT', 34, (PE[0] / 100, -PE[1] / 100, 1.45), (1, .82, .62), shadow_soft_size=.03)
    v, x, y = CAMA
    for u in (-93, 93): nova('SPOT', 15, R(v, x, y, 23.5, 1.33, u), (1, .85, .68), spot_size=math.radians(150), spot_blend=.35, shadow_soft_size=.03)
    for x, y, v in ESPELHOS: nova('POINT', 7, R(v, x, y, 9, 2.06), (1, .85, .68), shadow_soft_size=.05)
def interior(x, y):                                                   # divisão de um ponto (cm), para sondas e luz de dia
    if x < 426 and 433 < y < 623: return 'is'
    if y > 600: return 'cozinha' if x > 560 else 'sala'
    if x < 486 and y < 433: return 'quarto'
    return 'hall' if y < 339 else 'escritorio'
