#!/usr/bin/env python3
"""Laboratório da fração U: portas interiores e armários que abrem.
Separa as frentes (ficam com a luz já calculada), tira o miolo maciço dos armários e modela o interior e o avesso das frentes (grupo 'abre', com mapa de luz próprio).
Uso: abrir_u.py <pronta.blend> <pasta de trabalho> <pasta das texturas>   -> r/lab.blend e abrir.json
Conteúdo dos armários (loiça, roupa, máquinas) ilustrativo. A coluna da bomba de calor não abre: falta confirmar se o equipamento cabe."""
import sys, os, math, json, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np; from mathutils import Vector, Matrix
import cena as J, cena_u_lab as U; from cena import caixa, cil, torno, tubo, G, GRUPOS, _vira, uv_metros, novo; from cena_y import com
BL, W, TEX = sys.argv[1:4]; J.TEX = TEX; bpy.ops.wm.open_mainfile(filepath=BL); R = random.Random(11); GRUPOS['abre'] = []; G[0] = 'abre'
J.DEF['melamina'] = ((.80, .765, .70), None, 1, .5, 0, None)
DOB = .15

# ------------------------------------------------ conteúdos, em eixos locais (x ao longo da frente, y a sair da parede, cm; z em m)
TEC = ('linho', 'manta', 'salva', 'lencol', 'areia', 'linho', 'lencol')
def prat(x0, x1, y0, y1, z, m='melamina'): caixa('prat', x0, x1, y0, y1, z, z + .018, m, .001, 1)
def pilha(x, y, z, l, p, n, ms=TEC):
    for i in range(n):
        h = R.uniform(.035, .055); a, b = l / 2 - R.uniform(0, 1), p / 2 - R.uniform(0, 1); caixa('dobra', x - a, x + a, y - b, y + b, z, z + h, R.choice(ms), .014, 3); z += h + .001
    return z
def cesto(x0, x1, y0, y1, z, h): caixa('cesto', x0, x1, y0, y1, z, z + h, 'palha', .012, 3); caixa('cestot', x0 + 1.2, x1 - 1.2, y1 - .1, y1 + .25, z + h * .62, z + h * .80, 'nogueira', .002, 1)
def caixote(x0, x1, y0, y1, z, h, m='lencol'): caixa('cx', x0, x1, y0, y1, z, z + h, m, .003, 1); caixa('cxt', x0 - .3, x1 + .3, y0 - .3, y1 + .3, z + h - .03, z + h + .002, m, .003, 1)
def pratos(x, y, z, r, n, m='ceramica'):
    for i in range(n): torno('prato', x, y, [(0, .004), (r * .62, .004), (r * .97, .018), (r, .0185), (r * .97, .0155), (r * .6, 0), (0, 0)], m, 32, z + i * .0085)
def taca(x, y, z, r, h, m='ceramica'): torno('taca', x, y, [(0, .006), (r * .7, .012), (r * .96, h), (r, h), (r * .78, .008), (r * .45, 0), (0, 0)], m, 28, z)
def copo(x, y, z, r, h, m='branco'): torno('copo', x, y, [(0, .006), (r * .85, .008), (r * .96, h), (r, h), (r * .9, 0), (0, 0)], m, 20, z)
def frasco(x, y, z, r, h, m='ceramica', t='carvalho'): torno('frasco', x, y, [(0, 0), (r * .94, 0), (r, .006), (r, h * .84), (r * .9, h * .88), (0, h * .88)], m, 28, z); cil('tampa', x, y, z + h * .88, z + h, r * .92, t, seg=28, bisel=.002)
def garrafa(x, y, z, r, h, m, t='latao'): torno('garrafa', x, y, [(0, 0), (r, .002), (r, h * .62), (r * .36, h * .78), (r * .33, h * .96), (0, h * .96)], m, 22, z); cil('rolha', x, y, z + h * .95, z + h, r * .38, t, seg=16)
def tacho(x, y, z, r, h, m='inox'):
    torno('tacho', x, y, [(0, 0), (r * .97, 0), (r, .006), (r, h), (r * 1.03, h + .002), (r * 1.03, h + .006), (r * .6, h + .024), (0, h + .030)], m, 40, z); cil('pega', x, y, z + h + .03, z + h + .05, .014, 'preto', seg=18, bisel=.003)
    for s in (-1, 1): caixa('asa', x + s * (r * 100 + 1.6) - 1.8, x + s * (r * 100 + 1.6) + 1.8, y - 3.4, y + 3.4, z + h * .72, z + h * .72 + .010, m, .003, 1)
def varao(x0, x1, y, z): tubo('varao', [(x0 / 100, -y / 100, z), (x1 / 100, -y / 100, z)], .0125, 'inox', suave=False)
def peca(x, y, z, larg, h, m):
    """peça de roupa no cabide, pendurada do varão à cota z"""
    bm = bmesh.new(); f1, f2, k = R.uniform(0, 6), R.uniform(0, 6), R.uniform(9, 14); ny, nz = 16, 9; z0 = z - .075; V = {}
    for s in (1, -1):
        for j in range(nz + 1):
            t = j / nz; a = larg * (.16 + .84 * min(1, t * nz / 1.15)**.55) * (1 + .05 * t); zz = z0 - .055 * min(1, t * nz / 1.15) - h * max(0, t - .13) / .87
            for i in range(ny + 1):
                u = 2 * i / ny - 1; e = (1 - abs(u)**4)**.5; d = (.013 + .012 * t) * e; o = (.010 * math.sin(k * u + f1) + .006 * math.sin(2.3 * k * u + f2)) * t
                if s == -1 and i in (0, ny): V[s, j, i] = V[1, j, i]; continue
                V[s, j, i] = bm.verts.new((x / 100 + s * d + o, -(y / 100 + u * a / 200), zz))
        for j in range(nz):
            for i in range(ny): q = [V[s, j, i], V[s, j, i + 1], V[s, j + 1, i + 1], V[s, j + 1, i]]; bm.faces.new(q if s == 1 else q[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); novo('roupa', bm, m, True); X, Y = x / 100, -y / 100
    tubo('gancho', [(X, Y, z - .065), (X, Y, z - .03), (X, Y + .012, z - .012), (X, Y + .016, z + .006), (X, Y, z + .0165), (X, Y - .014, z + .008)], .0018, 'inox', res=5); tubo('cabide', [(X, Y - larg / 215, z - .115), (X, Y, z - .066), (X, Y + larg / 215, z - .115)], .005, 'carvalho', suave=False)
def roupa(x0, x1, y, z, hs, passo=5.4, larg=43):
    x = x0 + 4
    while x < x1 - 3: peca(x, y, z, larg * R.uniform(.93, 1.03), R.uniform(*hs), R.choice(TEC)); x += passo * R.uniform(.85, 1.35)
def casco(x0, x1, y0, y1, z0, z1, X0=None, X1=None, Z0=None, Z1=None, m='melamina'):
    """interior visto de frente: cinco faces e o topo das ilhargas. Maiúsculas: limites da frente"""
    X0, X1, Z0, Z1 = x0 - 1.8 if X0 is None else X0, x1 + 1.8 if X1 is None else X1, z0 - .018 if Z0 is None else Z0, z1 + .018 if Z1 is None else Z1; bm = bmesh.new(); v = lambda x, y, z: bm.verts.new((x / 100, -y / 100, z))
    a, b = [[v(x, y, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))] for y in (y0, y1)]; c = [v(x, y1, z) for x, z in ((X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1))]; bm.faces.new(a)
    for i in range(4): j = (i + 1) % 4; bm.faces.new((a[j], a[i], b[i], b[j])); bm.faces.new((b[j], b[i], c[i], c[j]))
    bm.normal_update(); o = novo('casco', bm, m); assert o.data.polygons[0].normal.y < 0; return o

def louca(x0, x1, y0, y1, z0, z1):
    c, n = (x0 + x1) / 2, 2; zs = [z0, z0 + .27, z0 + .52]
    for z in zs[1:]: prat(x0, x1, y0, y1 - 2, z - .018)
    y = (y0 + y1) / 2 + .5; pratos(x0 + 15, y, zs[0], .135, 9); pratos(x1 - 14, y, zs[0], .105, 8, 'branco'); [taca(x0 + 11, y, zs[1] + i * .022, .078, .062) for i in range(4)]; [taca(x1 - 12, y, zs[1] + i * .024, .085, .070, 'terracota') for i in range(3)]; taca(c, y, zs[1], .06, .05)
    for i in range(5):
        for k in range(2): copo(x0 + 7 + i * (x1 - x0 - 14) / 4, y - 7 + 12 * k, zs[2], .036, .115, 'branco' if i < 3 else 'ceramica')
def secos(x0, x1, y0, y1, z0, z1, fila=3):
    n = max(2, round((z1 - z0) / .30)); d = (z1 - z0) / n; k = max(2, int((x1 - x0) / 13))
    for j in range(n):
        z = z0 + j * d
        if j: prat(x0, x1, y0, y1 - 2, z - .018)
        for i in range(k):
            x = x0 + (i + .5) * (x1 - x0) / k; q = R.random(); y = y1 - 11; h = min(d - .05, R.uniform(.13, .21))
            if q < .5: frasco(x, y, z, .045, h, R.choice(('ceramica', 'terracota', 'branco')))
            elif q < .75: garrafa(x, y, z, .036, min(d - .03, .27), R.choice(('oliva', 'livro1', 'salva')))
            else: caixote(x - 4.5, x + 4.5, y - 7, y + 4, z, h, R.choice(('lencol', 'livro2', 'areia')))
            if y1 - y0 > 40: frasco(x, y - 16, z, .045, min(d - .04, .20), 'ceramica')
def tachos(x0, x1, y0, y1, z0, z1):
    zm = z0 + .36; prat(x0, x1, y0, y1 - 5, zm - .018); c = (x0 + x1) / 2; y = y1 - 20; tacho(x0 + 17, y, z0, .115, .13); tacho(x1 - 15, y, z0, .095, .10, 'preto'); tacho(x0 + 15, y, zm, .09, .09); taca(x1 - 15, y, zm, .125, .085, 'branco'); taca(x1 - 15, y, zm + .022, .125, .085, 'branco')
def lava(x0, x1, y0, y1, z0, z1):
    c = (x0 + x1) / 2; tubo('sifao', [((c - 6) / 100, -.29, z1), ((c - 6) / 100, -.29, z1 - .14), ((c - 6) / 100, -.27, z1 - .22), ((c - 1) / 100, -.25, z1 - .22), ((c + 2) / 100, -.23, z1 - .14), ((c + 3) / 100, -y0 / 100, z1 - .13)], .018, 'branco', res=10)
    for i, m in enumerate(('salva', 'areia')): a = x0 + 1.5 + i * (x1 - x0 - 2) / 2; caixa('balde', a, a + (x1 - x0) / 2 - 2, y1 - 38, y1 - 5, z0 + .01, z0 + .34, m, .010, 3)
def loica_maq(x0, x1, y0, y1, z0, z1):
    for z in (z0 + .12, z0 + .42):
        for i in range(12): x = (x0 + 2 + i * (x1 - x0 - 4) / 11) / 100; tubo('grade', [(x, -(y0 + 3) / 100, z), (x, -(y1 - 5) / 100, z)], .0022, 'inox', suave=False)
        for y in (y0 + 3, (y0 + y1) / 2, y1 - 5): tubo('grade', [((x0 + 2) / 100, -y / 100, z), ((x1 - 2) / 100, -y / 100, z)], .003, 'inox', suave=False); tubo('grade', [((x0 + 2) / 100, -y / 100, z + .10), ((x1 - 2) / 100, -y / 100, z + .10)], .003, 'inox', suave=False)
    for i in range(7):
        o = cil('pr', 0, 0, -.004, .004, .125, 'ceramica', seg=32); o.matrix_world = Matrix.Translation(((x0 + 10 + i * 4) / 100, -(y1 - 20) / 100, z0 + .252)) @ Matrix.Rotation(math.radians(80), 4, 'Y')
    for i in range(4): copo(x0 + 8 + i * 11, y1 - 14, z0 + .425, .036, .11)
def frigo(x0, x1, y0, y1, z0, z1):
    zs = [z0 + .27, z0 + .52, z0 + .78]
    for z in zs: prat(x0, x1, y0, y1 - 6, z, 'branco')
    for a, b in ((x0 + .5, (x0 + x1) / 2 - .5), ((x0 + x1) / 2 + .5, x1 - .5)): caixa('gaveta', a, b, y0, y1 - 6, z0 + .01, z0 + .22, 'branco', .006, 2); caixa('pega', a + 5, b - 5, y1 - 6, y1 - 5, z0 + .17, z0 + .19, 'inox', .002, 1)
    y = y1 - 15; z = zs[0] + .018
    for i, (r, m) in enumerate(((.040, 'terracota'), (.038, 'folha'), (.040, 'livro1'), (.037, 'folha'))): torno('fruta', x0 + 9 + i * 8.5, y, [(0, 0), (r * .7, r * .25), (r, r), (r * .7, r * 1.75), (0, r * 1.9)], m, 20, z)
    z = zs[1] + .018; caixote(x0 + 4, x0 + 20, y - 12, y + 3, z, .10, 'branco'); frasco(x1 - 20, y, z, .04, .12, 'terracota'); frasco(x1 - 9, y, z, .045, .14, 'livro2')
    z = zs[2] + .018; garrafa(x0 + 8, y, z, .037, .29, 'oliva'); garrafa(x0 + 17, y, z, .037, .30, 'branco'); caixa('leite', x1 - 20, x1 - 13, y - 4, y + 3, z, z + .22, 'branco', .003, 1); caixa('sumo', x1 - 11, x1 - 4, y - 4, y + 3, z, z + .22, 'terracota', .003, 1)
def congela(x0, x1, y0, y1, z0, z1):
    for i in range(3): a = z0 + .01 + i * (z1 - z0 - .01) / 3; caixa('gaveta', x0 + .5, x1 - .5, y0, y1 - 5, a, a + (z1 - z0) / 3 - .02, 'branco', .006, 2); caixa('pega', x0 + 14, x1 - 14, y1 - 5, y1 - 4, a + .16, a + .18, 'inox', .002, 1)
def caixas(x0, x1, y0, y1, z0, z1):
    c = (x0 + x1) / 2; n = max(1, round((z1 - z0) / .38)); d = (z1 - z0) / n
    for j in range(n):
        z = z0 + j * d
        if j: prat(x0, x1, y0, y1 - 2, z - .018)
        h = min(.24, d - .06); (cesto if (j % 2) == 0 else caixote)(x0 + 1.5, c - .8, y0 + 2, y1 - 6, z, h); pilha(c + (x1 - c) / 2, y1 - 20, z, x1 - c - 4, 26, 4)
def maquina(x0, x1, y0, y1, z0, z1):
    a = x0 + 3; b = a + 59.6; yf = min(y1 - 1, 55); caixa('mlr', a, b, yf - 50, yf, z0 + .01, z0 + .85, 'branco', .006, 2); c, zc = (a + b) / 200, z0 + .42
    for r0, r1, d, m in ((.165, .205, .018, 'inox'), (0, .165, .010, 'preto')): o = torno('porta', 0, 0, [(r0, 0), (r0, d), (r1 * .97, d), (r1, d * .5), (r1, 0)] if r0 else [(0, d * 1.6), (r1 * .7, d * 1.3), (r1, d * .4), (r1, 0)], m, 48); o.matrix_world = Matrix.Translation((c, -yf / 100, zc)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    caixa('painel', a + 20, b - 12, yf, yf + .2, z0 + .755, z0 + .80, 'preto', .001, 1); o = cil('botao', 0, 0, 0, .018, .022, 'inox', seg=28, bisel=.002); o.matrix_world = Matrix.Translation((c - .20, -yf / 100, z0 + .777)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    z = z0 + .93; prat(x0, x1, y0, y1 - 2, z); z += .018; frasco(x0 + 10, y1 - 14, z, .05, .22, 'branco', 'salva'); frasco(x0 + 22, y1 - 14, z, .045, .20, 'salva', 'branco'); cesto(x0 + 32, x0 + 62, y0 + 12, y1 - 6, z, .22); pilha(x1 - 17, y1 - 22, z, 28, 30, 5)
    prat(x0, x1, y0, y1 - 2, z + .40); z += .418; pilha(x0 + 18, y1 - 22, z, 30, 30, 6); pilha(x0 + 52, y1 - 22, z, 30, 30, 4, ('lencol', 'linho')); cesto(x1 - 32, x1 - 2, y0 + 12, y1 - 6, z, .24); prat(x0, x1, y0, y1 - 2, z + .45); caixote(x0 + 3, x0 + 40, y0 + 8, y1 - 8, z + .468, .24, 'areia'); caixote(x0 + 46, x0 + 90, y0 + 8, y1 - 8, z + .468, .20, 'lencol')
    caixa('cestor', x1 - 31, x1 - 4, y1 - 46, y1 - 8, z0 + .005, z0 + .60, 'palha', .02, 3)
def quadroel(x0, x1, y0, y1, z0, z1):
    c = (x0 + x1) / 2; caixa('qe', c - 17, c + 17, y0, y0 + 9, 1.35, 1.95, 'branco', .004, 2); caixa('qep', c - 15, c + 15, y0 + 9, y0 + 9.6, 1.37, 1.93, 'branco', .003, 1); caixa('qev', c + 11.5, c + 13, y0 + 9.6, y0 + 10.1, 1.60, 1.70, 'inox', .001, 1)
    prat(x0, x1, y0, y1 - 2, 1.02); prat(x0, x1, y0, y1 - 2, 2.06); caixote(x0 + 3, x1 - 3, y0 + 8, y1 - 8, 2.078, .20, 'lencol'); cesto(x0 + 3, x1 - 3, y0 + 14, y1 - 6, 1.038, .20); tubo('vass', [((x0 + 9) / 100, -(y1 - 14) / 100, z0 + .10), ((x0 + 9) / 100, -(y1 - 14) / 100, .99)], .011, 'carvalho', suave=False); caixa('vassc', x0 + 2, x0 + 16, y1 - 17, y1 - 11, z0, z0 + .10, 'areia', .01, 2); caixa('aspi', x0 + 22, x1 - 4, y0 + 14, y1 - 12, z0, z0 + .30, 'salva', .05, 4)
LEDS = []
def led(x0, x1, y1, z0, z1):                     # roupeiros: luz linear nas duas ilhargas, acende com o contacto de porta (ELE-601); modelo ilustrativo
    for x, s in ((x0, 1), (x1, -1)):
        a, b = sorted((x, x + s * .5)); caixa('perfil', a, b, y1 - 4.4, y1 - 2.6, z0 + .03, z1 - .03, 'inox'); a, b = sorted((x + s * .5, x + s * .62)); caixa('fita', a, b, y1 - 4.1, y1 - 2.9, z0 + .035, z1 - .035, 'luz'); LEDS.append((x + s * .8, y1 - 3.5, s, z0 + .035, z1 - .035))
def guarda(h, sap=True):
    def f(x0, x1, y0, y1, z0, z1):
        led(x0, x1, y1, z0, z1); zp = 2.05; prat(x0, x1, y0, y1 - 5, zp); c = (x1 - x0) / 3
        for i in range(3): (cesto if i != 1 else caixote)(x0 + i * c + 2, x0 + (i + 1) * c - 2, y0 + 10, y1 - 7, zp + .018, .22)
        varao(x0, x1, y0 + 28, zp - .07); roupa(x0, x1, y0 + 28, zp - .07, h)
        if sap:
            for i in range(3): caixote(x0 + i * c + 3, x0 + i * c + 31, y0 + 16, y1 - 8, z0, .12, ('lencol', 'areia', 'livro2')[i]); caixote(x0 + i * c + 3.4, x0 + i * c + 30.6, y0 + 16, y1 - 8, z0 + .125, .11, ('areia', 'livro2', 'lencol')[i])
    return f
def prateleiras(x0, x1, y0, y1, z0, z1):
    led(x0, x1, y1, z0, z1); zs = [z0, .48, .84, 1.20, 1.56, 1.92]; c = (x0 + x1) / 2
    for z in zs[1:]: prat(x0, x1, y0, y1 - 5, z - .018)
    for i, z in enumerate(zs):
        if i in (0, 5): cesto(x0 + 2, c - 1, y0 + 12, y1 - 7, z, .24); cesto(c + 1, x1 - 2, y0 + 12, y1 - 7, z, .24)
        else: pilha(x0 + 15, y1 - 24, z, 25, 32, R.randint(3, 6)); pilha(x1 - 15, y1 - 24, z, 25, 32, R.randint(3, 6))

# ------------------------------------------------ corridas: nome, sonda, eixo local, frente
RUN = {'po': ('cozinha', _vira('e', 100, 337.8, 0), 59), 'pa': ('cozinha', _vira('e', 100, 337.8, 0), 34.8), 'no': ('cozinha', _vira('s', 100, 99.4, 0), 59.5), 'al': ('cozinha', _vira('n', 370.1, 397.5, 0), 58),
       'en': ('sala', _vira('n', 665.9, 861, 0), 59.3), 'qu': ('quarto', _vira('n', 1064.4, 485.9, 0), 59.7), 's1': ('suite', _vira('s', 1278.1, 427.9, 0), 60.2), 's2': ('suite', _vira('w', 1458, 489.8, 0), 60),
       'i1': ('is1', _vira('n', 1053, 802.2, 0), 44.4), 'i2': ('is2', _vira('n', 1302, 802.2, 0), 44.4)}
# compartimentos: id, corrida, x0, x1, z0, z1 (limites da frente), fundo y0, conteúdo, {ajustes do interior}
COMP = [('louca', 'pa', 0, 60.1, 1.60, 2.392, 1.5, louca, {}), ('secos1', 'pa', 120.2, 179.3, 1.60, 2.392, 1.5, secos, {}), ('secos2', 'pa', 179.3, 238.4, 1.60, 2.392, 1.5, louca, {}),
 ('tachos', 'po', 120.2, 178.4, .1, .868, 3, tachos, {}), ('canto', 'no', 60.1, 105.4, .1, .868, 3, secos, dict(x1=97)), ('lava', 'no', 105.4, 150.6, .1, .868, 3, lava, dict(z1=.68)), ('mloica', 'no', 150.6, 210.1, .1, .868, 3, loica_maq, dict(m='inox')),
 ('alto', 'no', 210.3, 270.05, .1, 2.392, 26.5, caixas, {}), ('desp', 'al', .1, 30, .1, 2.392, 2, secos, {}), ('baixo', 'al', 30, 90, .1, .88, 2, tachos, {}), ('sobre', 'al', 30, 90, 1.36, 2.392, 2, caixas, {}),
 ('cong', 'al', 90, 150, .1, .88, 2, congela, dict(m='branco')), ('frigo', 'al', 90, 150, .88, 2.02, 2, frigo, dict(m='branco')), ('topo', 'al', 90, 150, 2.02, 2.392, 2, caixas, {}),
 ('entm', 'en', 0, 101.8, .07, 2.39, 1, maquina, {}), ('entq', 'en', 101.8, 152.7, .07, 2.39, 1, quadroel, {}), ('qua1', 'qu', 0, 118.8, .07, 2.39, 1, guarda((.80, 1.12)), {}), ('qua2', 'qu', 118.8, 178.2, .07, 2.39, 1, prateleiras, {}),
 ('sui1', 's1', 0, 119.8, .07, 2.39, 1, guarda((.95, 1.30), False), {}), ('sui2', 's2', 0, 118, .07, 2.39, 1, guarda((.72, 1.0)), {})]
# folhas: id, compartimento, corrida, x0, x1, z0, z1, dobradiça (cm local) ou modo, graus, material, o que não pode estar aberto ao mesmo tempo
F = [('pa1', 'louca', 'pa', 0, 60.1, 1.60, 2.392, 0, 92, 'greige', ()), ('pa3', 'secos1', 'pa', 120.2, 179.3, 1.60, 2.392, 120.2, 92, 'greige', ()), ('pa4', 'secos2', 'pa', 179.3, 238.4, 1.60, 2.392, 238.4, 88, 'greige', ()),
 ('po4', 'tachos', 'po', 120.2, 178.4, .1, .868, 178.4, 76, 'carvalho', ('no1',)), ('no1', 'canto', 'no', 60.1, 105.4, .1, .868, 60.1, 76, 'carvalho', ('po4',)), ('no2', 'lava', 'no', 105.4, 150.6, .1, .868, 150.6, 90, 'carvalho', ('no3',)), ('no3', 'mloica', 'no', 150.6, 210.1, .1, .868, 'tomba', 88, 'carvalho', ('no2',)),
 ('no4', 'alto', 'no', 210.3, 270.05, .1, 1.93, 270.05, 88, 'greige', ()), ('no5', 'alto', 'no', 210.3, 270.05, 1.93, 2.392, 270.05, 88, 'greige', ()),
 ('al1', 'desp', 'al', .1, 30, .1, .88, .1, 88, 'greige', ()), ('al2', 'desp', 'al', .1, 30, .88, 2.392, .1, 88, 'greige', ()), ('al3', 'baixo', 'al', 30, 90, .1, .88, 90, 92, 'greige', ()), ('al4', 'sobre', 'al', 30, 90, 1.36, 2.392, 90, 92, 'greige', ()),
 ('al5', 'cong', 'al', 90, 150, .1, .88, 150, 92, 'greige', ()), ('al6', 'frigo', 'al', 90, 150, .88, 2.02, 150, 92, 'greige', ()), ('al7', 'topo', 'al', 90, 150, 2.02, 2.392, 150, 92, 'greige', ()),
 ('en1', 'entm', 'en', 0, 50.9, .07, 2.39, 0, 90, 'greige', ()), ('en2', 'entm', 'en', 50.9, 101.8, .07, 2.39, 101.8, 92, 'greige', ()), ('en3', 'entq', 'en', 101.8, 152.7, .07, 2.39, 152.7, 90, 'greige', ()),
 ('qu1', 'qua1', 'qu', 0, 59.4, .07, 2.39, 0, 92, 'greige', ()), ('qu2', 'qua1', 'qu', 59.4, 118.8, .07, 2.39, 118.8, 92, 'greige', ()), ('qu3', 'qua2', 'qu', 118.8, 178.2, .07, 2.39, 178.2, 88, 'greige', ()),
 ('s11', 'sui1', 's1', 0, 59.9, .07, 2.39, 0, 90, 'greige', ()), ('s12', 'sui1', 's1', 59.9, 119.8, .07, 2.39, 119.8, 80, 'greige', ('s21',)), ('s21', 'sui2', 's2', 0, 59, .07, 2.39, 0, 80, 'greige', ('s12',)), ('s22', 'sui2', 's2', 59, 118, .07, 2.39, 118, 90, 'greige', ()),
 *((f'po{i + 1}', None, 'po', 0, 60.1, a, b, 'gaveta', 42, 'carvalho', ()) for i, (a, b) in enumerate(((.1, .36), (.36, .62), (.62, .868)))),
 *((f'i1{k}{i}', None, 'i1', a, b, c, d, 'gaveta', 27, 'carvalho', ()) for k, (a, b) in enumerate(((-111.4, -29), (-29, 53.4))) for i, (c, d) in enumerate(((.30, .545), (.555, .785)))),
 *((f'i2{k}{i}', None, 'i2', a, b, c, d, 'gaveta', 27, 'carvalho', ()) for k, (a, b) in enumerate(((-55.8, 26.6), (26.6, 109))) for i, (c, d) in enumerate(((.30, .545), (.555, .785))))]
TXT = {'louca': 'Armário da loiça', 'secos1': 'Despensa', 'secos2': 'Armário da loiça', 'tachos': 'Tachos e panelas', 'canto': 'Despensa', 'lava': 'Armário do lava-loiça', 'mloica': 'Máquina de lavar loiça', 'alto': 'Armário de limpeza', 'desp': 'Despenseiro', 'baixo': 'Tachos e panelas', 'sobre': 'Arrumação alta',
       'cong': 'Congelador', 'frigo': 'Frigorífico', 'topo': 'Arrumação alta', 'entm': 'Máquina de lavar roupa', 'entq': 'Quadro elétrico', 'qua1': 'Roupeiro do quarto', 'qua2': 'Roupeiro do quarto', 'sui1': 'Closet da suite', 'sui2': 'Closet da suite'}

# ------------------------------------------------ separar do modelo
ob = bpy.data.objects['G_fixo']; me = ob.data; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def ilhas():
    n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
    K, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False); a = np.full((K, 3), 1e9); b = -a; [np.minimum.at(a[:, i], lab, co[:, i]) or np.maximum.at(b[:, i], lab, co[:, i]) for i in range(3)]
    ls, lv = np.empty(len(me.polygons), int), np.empty(len(me.loops), int); me.polygons.foreach_get('loop_start', ls); me.loops.foreach_get('vertex_index', lv); pm = np.empty(len(me.polygons), int); me.polygons.foreach_get('material_index', pm); pl = lab[lv[ls]]; mt = np.zeros(K, int); mt[pl] = pm; return a, b, mt, pl
A, B, MT, PL = ilhas(); NM = [m.name for m in me.materials]; marca = np.full(len(me.polygons), -1); ids = []
def dentro(q0, q1): return np.nonzero((A >= np.array(q0) - 1e-4).all(1) & (B <= np.array(q1) + 1e-4).all(1))[0]
folhas = []
def local(r):
    M = RUN[r][1].inverted(); return M, [M @ Vector((A[k] + B[k]) / 2) for k in range(len(A))]
LOC = {r: local(r)[1] for r in RUN}
for f in F:
    i, cp, r, x0, x1, z0, z1, h, gr, m, ex = f; s, M, L = RUN[r]; ks = [k for k, c in enumerate(LOC[r]) if x0 < c.x * 100 < x1 and L - 3 < -c.y * 100 < L + 3.6 and z0 < c.z < z1 and NM[MT[k]].split('@')[0] in ('greige', 'carvalho', 'madeira', 'inox') and max(B[k] - A[k]) > .03 and min(B[k] - A[k]) > 1e-4]
    ids.append('F_' + i); marca[np.isin(PL, ks)] = len(ids) - 1; print(i, 'ilhas', len(ks), 'faces', int((marca == len(ids) - 1).sum())); assert len(ks) in (1, 2), ks
# portas interiores: eixos da cena_y.porta
DIVP = ('Sala e corredor', 'Quarto', 'Suite', 'Instalação sanitária', 'Instalação sanitária da suite')
for n, (e, x, y, l, es, d, s) in enumerate(U.PORTAS):
    M = Matrix.Translation((x / 100, -y / 100, 0)) if e == 'x' else Matrix.Translation(((x + es) / 100, -y / 100, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'); c = l - 7; X0 = 3.5 if d == 'a' else l - 7.5; y0, y1 = (es + 2, es + 2 + c) if s > 0 else (-2 - c, -2)
    P = [M @ Vector((a / 100, -b / 100, 0)) for a in (X0 - 7, X0 + 11) for b in (y0 - .1, y1 + .1)]; ks = [k for k in dentro((min(p.x for p in P), min(p.y for p in P), 0), (max(p.x for p in P), max(p.y for p in P), 2.1)) if NM[MT[k]].split('@')[0] in ('lacado', 'inox')]
    ids.append(f'F_p{n}'); marca[np.isin(PL, ks)] = len(ids) - 1; assert sum(NM[MT[k]].startswith('lacado') for k in ks) == 1, (n, len(ks)); print('porta', n, 'ilhas', len(ks))
    px = 2.5 if d == 'a' else l - 2.5; py = es + 1 if s > 0 else -1; pv = M @ Vector((px / 100, -py / 100, 0)); livre = M @ Vector(((X0 + 2) / 100, -(y1 if s > 0 else y0) / 100, 0)) - pv; fecho = M @ Vector(((l - 3 if d == 'a' else 3) / 100, -py / 100, 0)) - pv
    th = math.atan2(livre.x * fecho.y - livre.y * fecho.x, livre.dot(fecho)); ce = M @ Vector((l / 200, -es / 200, 0)); folhas.append(dict(id=f'p{n}', tipo='porta', p=[round(pv.x, 4), 0, round(-pv.y, 4)], a=math.copysign(math.pi / 2, th), c=[round(ce.x, 3), 1.05, round(-ce.y, 3)], t='Porta interior', div=DIVP[n], comp=None, ex=[]))
# o que tapava o interior: fundos pretos e a face da frente dos corpos
NO = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', NO); NO = NO.reshape(-1, 3); fora = np.zeros(len(me.polygons), bool)
for k in range(len(A)):
    n = NM[MT[k]]; c = (A[k] + B[k]) / 2; d = B[k] - A[k]
    if n.startswith('junta@') and A[k][2] < .7 and d[2] > .12 and B[k][2] < 2.40 and max(d[:2]) > .3: fora |= PL == k; print('fundo', k, n)
for i, r, x0, x1, z0, z1, y0, f_, aj in COMP:          # qualquer face virada para a frente, mesmo atrás das folhas
    M = RUN[r][1]; L = RUN[r][2]; v = np.array(M.to_3x3() @ Vector((0, -1, 0))); q = M.inverted()
    for p in np.nonzero((NO @ v > .9) & ~fora & (marca < 0))[0]:
        g = me.polygons[p]; cs = [q @ me.vertices[k].co for k in g.vertices]; xs, zs, ys = [c.x * 100 for c in cs], [c.z for c in cs], -cs[0].y * 100
        if NM[g.material_index].split('@')[0] in ('greige', 'carvalho') and y0 + 3 < ys < L - 1.9 and g.area > .05 and min(max(xs), x1) - max(min(xs), x0) > 5 and min(max(zs), z1) - max(min(zs), z0) > .1: fora[p] = True; print('frente do corpo', i, NM[g.material_index], round(ys, 1), 'L', L, round(g.area, 2))
bpy.context.view_layer.objects.active = ob; bpy.context.tool_settings.mesh_select_mode = (False, False, True)
at = me.attributes.new('peca', 'INT', 'FACE'); at.data.foreach_set('value', np.where(fora, 999, marca).astype('int32'))
for n, nome in [*enumerate(ids), (999, 'X')]:
    v = np.empty(len(me.polygons), 'int32'); me.attributes['peca'].data.foreach_get('value', v); assert (v == n).any(), nome
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); me.polygons.foreach_set('select', v == n); ve = np.zeros(len(me.vertices), bool); me.vertices.foreach_set('select', ve); me.edges.foreach_set('select', np.zeros(len(me.edges), bool)); me.polygons.foreach_set('select', v == n)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); o = next(q for q in bpy.context.selected_objects if q != ob); o.name = nome; o['grupo'] = 'fixo'
    if nome == 'X': bpy.data.objects.remove(o)
me.attributes.remove(me.attributes['peca'])

# ------------------------------------------------ construir
dono = {}
def faz(nome, s, M, f):
    n = len(GRUPOS['abre']); com(M, f)
    for o in GRUPOS['abre'][n:]: o['dono'] = nome; o['div'] = s; uv_metros(o)
for i, r, x0, x1, z0, z1, y0, f, aj in COMP:
    s, M, L = RUN[r]; a, b, c, d = x0 + 1.8, aj.get('x1', x1 - 1.8), z0 + .018, aj.get('z1', z1 - .018); y1 = L - 2.25
    n_ = len(LEDS); faz('I_' + i, s, M, lambda: (casco(a, b, y0, y1, c, d, x0, x1, z0, z1, aj.get('m', 'melamina')), f(a, b, y0 + .2, y1, c + .0005, d)))
    for x, y, sg, u0, u1 in LEDS[n_:]:
        q = bpy.data.lights.new('LED_' + i, 'AREA'); q.shape = 'RECTANGLE'; q.size, q.size_y = .012, u1 - u0; q.color = (1, .80, .58); q.energy = 1; o = bpy.data.objects.new('LED_' + i, q); bpy.context.scene.collection.objects.link(o); d_ = (M.to_3x3() @ Vector((sg, .75, 0))).normalized(); o.matrix_world = Matrix.Translation(M @ Vector((x / 100, -y / 100, (u0 + u1) / 2))) @ d_.to_track_quat('-Z', 'Y').to_matrix().to_4x4()
for r, x0, x1, z0, z1 in (('al', 150, 209.9, .1, 2.392), ('al', 30, 90, .88, 1.36), ('po', 60.1, 120.2, .1, .868)):      # o que não abre continua tapado
    s, M, L = RUN[r]; faz('G_abre', s, M, lambda: caixa('tapa', x0, x1, L - 2.5, L - 2.3, z0, z1, 'junta'))
for i, cp, r, x0, x1, z0, z1, h, gr, m, ex in F:
    s, M, L = RUN[r]; esp = 1.8 if r[0] == 'i' else 2.1; a, b, c, d = x0 + .17, x1 - .17, z0 + .0017, z1 - .0017
    if r[0] == 'i': a, b, c, d = x0 + .22, x1 - .22, z0 + .0005, z1 - .0005
    def avesso():
        o = caixa('avesso', a, b, L - esp + .02, L - .2, c, d, m); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.normal.y < -.9], context='FACES'); bm.to_mesh(o.data); bm.free()
        caixa('forro', a + .05, b - .05, L - esp - .05, L - esp + .02, c + .0005, d - .0005, 'inox' if h == 'tomba' else 'branco' if cp in ('frigo', 'cong') else 'carvalho' if r == 'po' and h == 'gaveta' else 'melamina')
        if h == 'gaveta':
            p = 40 if r[0] == 'i' else 50; y1 = L - esp - .1; y0 = y1 - p; hh = c + (d - c) * .62; w = 1.3; q = (a + 2.2, b - 2.2); mm = 'melamina'
            caixa('gb', *q, y0, y1, c + .012, c + .024, mm); caixa('gl', q[0], q[0] + w, y0, y1, c + .012, hh, mm, .001, 1); caixa('gl', q[1] - w, q[1], y0, y1, c + .012, hh, mm, .001, 1); caixa('gt', q[0] + w, q[1] - w, y0, y0 + w, c + .024, hh, mm, .001, 1); z = c + .0245; u0, u1 = q[0] + w + 1, q[1] - w - 1
            if i == 'po3':
                caixa('tab', u0, u1, y0 + 3, y1 - 1, z, z + .006, 'carvalho')
                for k in range(5):
                    X = u0 + k * (u1 - u0) / 4; caixa('div', X - .4, X + .4, y0 + 3, y1 - 1, z, z + .045, 'carvalho', .001, 1)
                    if k < 4:
                        for t in range(3): xx = X + 2.6 + t * 3.1; tubo('talher', [(xx / 100, -(y1 - 6) / 100, z + .012), (xx / 100, -(y1 - 20) / 100, z + .010)], .0035, 'inox', suave=False); caixa('ponta', xx - .9, xx + .9, y1 - 27, y1 - 20, z + .008, z + .012, 'inox', .0015, 1)
            elif i == 'po2': [pratos(u0 + 13 + k * 26, y1 - 16, z, .12, 6, ('ceramica', 'branco')[k]) for k in (0, 1)]
            elif i == 'po1': tacho(u0 + 14, y1 - 18, z, .11, .09); tacho(u1 - 14, y1 - 18, z, .10, .08, 'preto')
            else:
                n = 4 if z0 < .5 else 5
                for k in range(n):
                    X = u0 + 6 + k * (u1 - u0 - 12) / (n - 1)
                    if z0 < .5: caixa('toalha', X - 7.5, X + 7.5, y1 - 32, y1 - 3, z, z + R.uniform(.07, .11), R.choice(('lencol', 'linho', 'areia')), .02, 3)
                    elif k % 2: caixa('cxi', X - 6, X + 6, y1 - 20, y1 - 3, z, z + .06, 'palha', .006, 2)
                    else: frasco(X, y1 - 10, z, .03, .10, R.choice(('ceramica', 'terracota', 'salva')))
        elif h != 'tomba':
            sg = 1 if h < (x0 + x1) / 2 else -1; alt = d - c; n = 4 if alt > 1.9 else 3 if alt > 1.3 else 2
            for k in range(n): zz = c + .09 + k * (alt - .18) / (n - 1); o = cil('copod', 0, 0, 0, .003, .0175, 'inox', seg=20); o.matrix_world = Matrix.Translation(((h + sg * 2.6) / 100, -(L - esp - .05) / 100, zz)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'); caixa('braco', h + sg * 2.6 - .9, h + sg * 2.6 + .9, L - esp - 1.1, L - esp - .05, zz - .007, zz + .007, 'inox', .001, 1)
            if cp == 'frigo':
                for zz in (c + .12, c + .45, c + .78): caixa('pp', a + 4, b - 4, L - esp - 10, L - esp - .1, zz, zz + .008, 'branco'); caixa('pp', a + 4, b - 4, L - esp - 10.4, L - esp - 10, zz, zz + .06, 'branco', .001, 1); [garrafa(a + 11 + k * 9.5, L - esp - 5.3, zz + .009, .034, .23, R.choice(('oliva', 'livro2', 'terracota', 'branco'))) for k in range(4)]
        else: caixa('cx_det', (a + b) / 2 - 8, (a + b) / 2 + 8, L - esp - 1.2, L - esp - .05, .40, .52, 'preto', .002, 1)
    faz('A_' + i, s, M, avesso)
    n = M.to_3x3() @ Vector((0, -1, 0)); u = M.to_3x3() @ Vector((1, 0, 0)); ce = M @ Vector(((x0 + x1) / 200, -L / 100, (z0 + z1) / 2)); q = dict(id=i, comp='I_' + cp if cp else None, c=[round(ce.x, 3), round(ce.z, 3), round(-ce.y, 3)], ex=list(ex), t=TXT.get(cp, 'Gavetas da cozinha' if r == 'po' else 'Gavetão do lavatório'), div=s, n=[round(n.x, 3), round(-n.y, 3)], l=round((x1 - x0) / 100, 3))
    if h == 'gaveta': q.update(tipo='gaveta', d=gr / 100)
    elif h == 'tomba': pv = M @ Vector(((x0 + x1) / 200, -L / 100, z0 + .0015)); q.update(tipo='tomba', p=[round(pv.x, 4), round(pv.z, 4), round(-pv.y, 4)], e=[round(u.x, 3), 0, round(-u.y, 3)], a=math.radians(gr))
    else:
        pv = M @ Vector((h / 100, -L / 100, 0)); w = u if h < (x0 + x1) / 2 else -u; q.update(tipo='folha', p=[round(pv.x, 4), 0, round(-pv.y, 4)], a=round(math.radians(gr) * (1 if w.x * n.y - w.y * n.x > 0 else -1), 5))      # rotação positiva em torno de y (página) = anti-horária em planta
    folhas.append(q)
# juntar por dono, com um só mapa de luz
L = GRUPOS['abre']; nomes = sorted({o['dono'] for o in L})
for o in L:
    m, s = o['mat'], o['div']; n = f'{m}@{s}'; mt = bpy.data.materials.get(n)
    if not mt: mt = J.mat(m).copy(); mt.name = n
    o.data.materials.clear(); o.data.materials.append(mt); a = o.data.attributes.new('dono', 'INT', 'FACE'); a.data.foreach_set('value', np.full(len(o.data.polygons), nomes.index(o['dono']), 'int32'))
    if not o.data.uv_layers.get('LM'): o.data.uv_layers.new(name='LM')
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = L[0]; o.name = 'ABRE'; o['grupo'] = 'abre'; me = o.data; me.uv_layers.active = me.uv_layers['LM']
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.0014, margin_method='FRACTION', shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
u = np.empty(len(me.loops) * 2); me.uv_layers['LM'].data.foreach_get('uv', u); u = u.reshape(-1, 2); print('uv', u.min(0), u.max(0), 'faces', len(me.polygons), 'área', round(sum(p.area for p in me.polygons), 1))
m = o.modifiers.new('n', 'WEIGHTED_NORMAL'); m.mode = 'FACE_AREA'; m.weight = 100; m.keep_sharp = True; bpy.ops.object.modifier_apply(modifier='n')
for n, nome in enumerate(nomes[:-1]):
    v = np.empty(len(me.polygons), 'int32'); me.attributes['dono'].data.foreach_get('value', v); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    me.vertices.foreach_set('select', np.zeros(len(me.vertices), bool)); me.edges.foreach_set('select', np.zeros(len(me.edges), bool)); me.polygons.foreach_set('select', v == n); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); q = next(k for k in bpy.context.selected_objects if k != o); q.name = nome; q['grupo'] = 'abre'
o.name = nomes[-1]
# verificação: do centro de cada frente para dentro, a primeira coisa a aparecer tem de ser o interior desse armário
import mathutils; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); mal = 0
for f in F:
    i, cp, r, x0, x1, z0, z1 = f[:7]
    if not cp: continue
    M = RUN[r][1]; L = RUN[r][2]; dr = M.to_3x3() @ Vector((0, 1, 0)) * -1; dr = M.to_3x3() @ Vector((0, 1, 0))
    for a in (.15, .5, .85):
        for b in (.15, .5, .85):
            o_ = M @ Vector(((x0 + a * (x1 - x0)) / 100, -(L - 2.2) / 100, z0 + b * (z1 - z0))); h = bpy.context.scene.ray_cast(dg, o_, dr)
            if not h[0] or h[4].name not in ('I_' + cp, 'A_' + i): mal += 1; print('TAPADO', i, a, b, h[4].name if h[0] else None, round((h[1] - o_).length, 3) if h[0] else '')
print('pontos tapados:', mal); json.dump(folhas, open(f'{W}/abrir.json', 'w'), ensure_ascii=False); bpy.ops.wm.save_as_mainfile(filepath=f'{W}/r/lab.blend'); print('FIM', len(folhas), 'folhas'); sys.stdout.flush(); os._exit(0)
