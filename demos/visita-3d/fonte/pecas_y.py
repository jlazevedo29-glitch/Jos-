"""mobiliário próprio da fração Y: poltrona tipo Eames e mesas de cabeceira, segundo as imagens e a marcação do cliente"""
import math, bpy, bmesh
from mathutils import Vector, Matrix
from cena import _vira, novo, perna, torno, tubo, cil, caixa, GRUPOS

def _placa(nome, M, w, h, curva, frente, tras, m, exp=4.0, n=22, nh=18, almofada=0, botoes=()):
    """placa de contorno arredondado, curvada em u (w = largura, h = altura). espessura de 'tras' a 'frente'; almofada > 0 abaula e capitona a face"""
    bm = bmesh.new(); F = []
    for lado in (0, 1):
        L = []
        for i in range(n + 1):
            for j in range(nh + 1):
                a, b = 2 * i / n - 1, 2 * j / nh - 1; u, v = math.sin(a * math.pi / 2), math.sin(b * math.pi / 2)
                k = max(abs(u), abs(v)); s = k / ((abs(u)**exp + abs(v)**exp)**(1 / exp)) if k > 1e-6 else 1; x, y = u * s * w / 2, v * s * h / 2
                z = curva * (2 * x / w)**2; d = tras
                if lado:
                    d = frente
                    if almofada:
                        d = tras + (frente - tras) * (.86 + .14 * (1 - k**2)) * max(0, 1 - k**9)**.40
                        for bx, by in botoes: d -= almofada * math.exp(-((x - bx)**2 + (y - by)**2) / .0007)
                L.append(bm.verts.new((x, y, z + d)))
        F.append(L)
    q = nh + 1
    for l, L in enumerate(F):
        for i in range(n):
            for j in range(nh): c = (L[i * q + j], L[(i + 1) * q + j], L[(i + 1) * q + j + 1], L[i * q + j + 1]); bm.faces.new(c if l else c[::-1])
    borda = [i * q for i in range(n + 1)] + [n * q + j for j in range(1, q)] + [i * q + nh for i in range(n - 1, -1, -1)] + [j for j in range(nh - 1, 0, -1)]
    for a, b in zip(borda, borda[1:] + borda[:1]): bm.faces.new((F[0][a], F[0][b], F[1][b], F[1][a]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.transform(M); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = novo(nome, bm, m, True)
    o.data.set_sharp_from_angle(angle=math.radians(50)); return o

def _botoes(M, w, curva, frente, tras, L, m='pele'):
    for bx, by in L:
        o = cil('eamesd', 0, 0, -.004, .004, .011, m, seg=20, bisel=.002); o.matrix_world = M @ Matrix.Translation((bx, by, curva * (2 * bx / w)**2 + frente - .021))
def _assenta(n0, M):
    for o in GRUPOS['movel'][n0:]:
        if o.matrix_world.determinant() < 0: o.data.flip_normals()
        o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4); o.data.transform(M)
def _estrela(n, r, z, fase):
    """apoios em alumínio fundido, a afinar para a ponta, com sapata"""
    for k in range(n):
        t = fase + 2 * math.pi * k / n; c, s = math.cos(t), math.sin(t); perna((.012 * c, .012 * s, z), (r * c, r * s, .040), .023, .012, 'cromado'); cil('eamesd', 100 * r * c, -100 * r * s, 0, .036, .017, 'preto', bisel=.002)
    cil('eamesh', 0, 0, z - .03, z + .03, .030, 'cromado', bisel=.004)
def eames(x, y, ang, pes=.80):
    """poltrona lounge tipo Eames (84 x 85, altura 84 cm) e apoio de pés (66 x 56, altura 42 cm): conchas em nogueira, almofadas em pele preta, bases em alumínio. local: y para a frente"""
    n0 = len(GRUPOS['movel']); X = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); V = Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Scale(-1, 4, (1, 0, 0))
    Q = lambda cy, cz, a: Matrix.Translation((0, cy, cz)) @ X(a)
    A = Q(.035, .262, 10); B = Q(-.372, .462, 90 + 27) @ V; C = Q(-.482, .727, 90 + 18) @ V           # assento, costas, apoio de cabeça
    for M, w, h, cv, e, bt in ((A, .78, .60, .050, .125, [(-.17, -.07), (.17, -.07)]), (B, .82, .285, .095, .105, [(-.17, 0), (.17, 0)]), (C, .76, .27, .080, .105, [(-.17, 0), (.17, 0)])):
        _placa('eamesc', M, w, h, cv, .0, -.012, 'nogueira2', 5.0, 26, 20); _placa('eamesa', M, w * .935, h * .925, cv * .87, e, .003, 'pele', 5.0, 30, 24, .020, bt); _botoes(M, w * .935, cv * .87, e, 0, bt)
    for s in (-1, 1):
        _placa('eamesp', Matrix.Translation((s * .372, -.150, .492)) @ X(5) @ Matrix.Rotation(-s * .10, 4, 'Y'), .105, .35, -.004, .050, .0, 'pele', 4.5, 14, 18, .0001)                    # braços, presos aos lados das costas
        tubo('eamesb', [(s * .13, -.10, .232), (s * .13, -.30, .285), (s * .13, -.395, .43), (s * .13, -.455, .58), (s * .13, -.505, .735)], .0095, 'cromado')
        for cy, cz, a in ((-.383, .447, 27), (-.496, .722, 18)): o = cil('eamesd', 0, 0, -.012, .012, .026, 'preto', bisel=.002); o.matrix_world = Matrix.Translation((s * .13, cy + .010, cz + .004)) @ X(90 + a)
    cil('eamesh', 0, 0, .07, .235, .020, 'preto', bisel=.002); cil('eamesh', 0, 0, .222, .240, .10, 'preto', bisel=.004); _estrela(5, .33, .095, math.pi / 2)
    G_ = Matrix.Translation((x / 100, -y / 100, .032)) @ Matrix.Rotation(ang, 4, 'Z'); _assenta(n0, G_)
    n1 = len(GRUPOS['movel']); M = Q(0, .285, 3); bt = [(-.15, 0), (.15, 0)]
    _placa('eamesc', M, .66, .56, .045, .0, -.012, 'nogueira2', 5.0, 26, 20); _placa('eamesa', M, .62, .52, .039, .125, .003, 'pele', 5.0, 30, 24, .020, bt); _botoes(M, .62, .039, .125, 0, bt)
    cil('eamesh', 0, 0, .07, .262, .018, 'preto', bisel=.002); cil('eamesh', 0, 0, .252, .270, .09, 'preto', bisel=.004); _estrela(4, .27, .09, math.pi / 4); _assenta(n1, G_ @ Matrix.Translation((0, pes, 0)))

def mesa_toro(u, d):
    """mesa de cabeceira em madeira maciça torneada, dois volumes (imagem do cliente, lado esquerdo)"""
    torno('mesat', u, d, [(.001, 0), (.135, 0), (.155, .012), (.172, .06), (.176, .11), (.166, .17), (.140, .212), (.118, .226), (.118, .234), (.150, .246), (.186, .285), (.203, .34), (.207, .40), (.206, .455), (.198, .478), (.186, .485), (.001, .485)], 'madeira', 64)
def mesa_latao(u, d):
    """mesa oval em latão escovado com gaveta e nicho aberto (imagem do cliente, lado direito)"""
    n0 = len(GRUPOS['movel']); torno('mesal', 0, 0, [(.001, .466), (.216, .466), (.221, .469), (.221, .481), (.216, .485), (.001, .485)], 'latao2', 72); torno('mesal', 0, 0, [(.001, .315), (.207, .315), (.21, .318), (.21, .4655), (.001, .4655)], 'latao2', 72); torno('mesal', 0, 0, [(.001, 0), (.207, 0), (.21, .003), (.21, .045), (.205, .048), (.001, .048)], 'latao2', 72)
    bm = bmesh.new(); L = []                                                                           # costas curvas do nicho
    for i in range(41):
        t = math.radians(-12 + 204 * i / 40); L.append([bm.verts.new((r * math.cos(t), r * math.sin(t), z)) for r, z in ((.2095, .047), (.2095, .316), (.203, .316), (.203, .047))])
    for a, b in zip(L, L[1:]):
        for k in range(4): bm.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]))
    bm.faces.new(L[0]); bm.faces.new(L[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = novo('mesal', bm, 'latao2', True); o.data.set_sharp_from_angle(angle=math.radians(50))
    cil('mesalp', 0, 0, -.012, .012, .011, 'latao', bisel=.003).matrix_world = Matrix.Translation((0, -.222, .395)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    caixa('liv', -9, 9, -7, 6, .048, .070, 'livro1', .0015, 1); caixa('liv', -8, 8, -7, 5, .070, .088, 'papel', .0015, 1)
    M = Matrix.Translation((u / 100, -d / 100, 0)) @ Matrix.Diagonal((1.06, .92, 1, 1))
    for o in GRUPOS['movel'][n0:]: o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4); o.data.transform(M)
def mesa_pedra(u, d):
    """mesa redonda em pedra clara com pé cónico, da família da mesa de centro"""
    torno('mesap', u, d, [(.001, .450), (.202, .450), (.212, .456), (.212, .479), (.206, .485), (.001, .485)], 'estremoz', 72); torno('mesapp', u, d, [(.001, 0), (.136, 0), (.142, .008), (.128, .06), (.075, .30), (.092, .45)], 'estremoz', 56)

# ---------------------------------------------------------------- aparelhagem Efapel, série Siza (espelho redondo) com mecanismos Quadro 45
# mecanismo 45 x 45; diâmetro 95 e entre-eixo 71 medidos nas fotografias do produto a partir dos 45 mm do mecanismo; espessura estimada
R_S, PASSO, ESP = 4.75, 7.1, .72
def _face(bm, aneis, y, m_y=1):
    """preenche a face plana à profundidade y (cm) entre anéis [(x, z) em cm]: contorno e furos"""
    E, V = [], []
    for a in aneis:
        v = [bm.verts.new((p / 100, -y / 100, q / 100)) for p, q in a]; V.append(v); E += [bm.edges.new((v[i], v[(i + 1) % len(v)])) for i in range(len(v))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, edges=E, normal=(0, -1, 0)); return V
def _lado(bm, v, a, y):
    w = [bm.verts.new((p / 100, -y / 100, q / 100)) for p, q in a]
    for i in range(len(v)): j = (i + 1) % len(v); bm.faces.new((v[i], v[j], w[j], w[i]))
    return w
def _quad(cx, cz, h): return [(cx - h, cz - h), (cx + h, cz - h), (cx + h, cz + h), (cx - h, cz + h)]
def _circ(cx, cz, r, n=40): return [(cx + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
def _contorno(C, r):
    """contorno da união de discos em linha"""
    if len(C) == 1: return _circ(*C[0], r, 72)
    ver = abs(C[1][1] - C[0][1]) > abs(C[1][0] - C[0][0]); c0 = C[0]; a = math.acos(PASSO / 2 / r); n = len(C); P = []; k = 40
    for i in range(n): t0, t1 = -math.pi / 2 if i == 0 else -math.pi + a, -a if i < n - 1 else math.pi / 2; P += [(i * PASSO + r * math.cos(t0 + (t1 - t0) * j / k), r * math.sin(t0 + (t1 - t0) * j / k)) for j in range(k + 1)][0 if i == 0 else 1:]
    for i in range(n - 1, -1, -1): t0, t1 = math.pi / 2 if i == n - 1 else a, math.pi - a if i else 3 * math.pi / 2; P += [(i * PASSO + r * math.cos(t0 + (t1 - t0) * j / k), r * math.sin(t0 + (t1 - t0) * j / k)) for j in range(1, k + 1)]
    P = P[:-1]
    return [(c0[0] - q, c0[1] + p) for p, q in P] if ver else [(c0[0] + p, c0[1] + q) for p, q in P]
def _fecha(nome, bm, m, ang=35):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(-f.normal.y * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    o = novo(nome, bm, m, True); o.data.set_sharp_from_angle(angle=math.radians(ang)); return o
_STOP = []
def _stop(cx, cz, y):
    if not _STOP:
        c = bpy.data.curves.new('stop', 'FONT'); c.body = 'STOP'; c.size = .0040; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 2; o = bpy.data.objects.new('stop', c); d = o.to_mesh(); _STOP.append(([v.co.copy() for v in d.vertices], [tuple(p.vertices) for p in d.polygons])); o.to_mesh_clear(); bpy.data.objects.remove(o)
    bm = bmesh.new(); v = [bm.verts.new((p.x + cx / 100, -y / 100, p.y + cz / 100)) for p in _STOP[0][0]]; [bm.faces.new([v[i] for i in f]) for f in _STOP[0][1]]; novo('apf', bm, 'gravado')
def siza(L, M):
    """conjunto de aparelhos [(tipo, x, z em cm)] em linha, num só espelho; M coloca a origem na parede, a sair para sul"""
    g = GRUPOS[__import__('cena').G[0]]; n0 = len(g); C = [(x, z) for _, x, z in L]; h = 2.27
    bm = bmesh.new(); ext, bis = _contorno(C, R_S), _contorno(C, R_S - .05); V = _face(bm, [bis, *[_quad(x, z, h) for x, z in C]], ESP); w = _lado(bm, V[0], ext, ESP - .05); _lado(bm, w, ext, 0)
    for v, (x, z) in zip(V[1:], C): _lado(bm, v, _quad(x, z, h), .05)
    _fecha('ap', bm, 'aparelho')
    for t, x, z in L:
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((p / 100, -.0006, q / 100)) for p, q in _quad(x, z, h)]); novo('apo', bm, 'junta'); k = 2.235
        if t == 't':
            bm = bmesh.new(); V = _face(bm, [_quad(x, z, k), _circ(x, z, 1.98)], ESP + .13); _lado(bm, V[0], _quad(x, z, k), .1); w = _lado(bm, V[1], _circ(x, z, 1.90), .16); bm.faces.new(w); _fecha('apa', bm, 'aparelho')
            for s in (-1, 1):
                bm = bmesh.new(); bm.faces.new([bm.verts.new((p / 100, -.0017, q / 100)) for p, q in _circ(x + s * .95, z, .25, 16)]); novo('apf', bm, 'preto')
                caixa('apt', x - .19, x + .19, .16, .62, (z + s * 1.74) / 100 - .0013, (z + s * 1.74) / 100 + .0013, 'latao')
        else:
            for a, b in ((-k, k),) if t == 'i1' else ((-k, -.018), (.018, k)):
                o = caixa('apt', x + a, x + b, .1, ESP + .42, (z - k) / 100, (z + k) / 100, 'aparelho', .0005, 2)
                if t != 'e':                                                                       # tecla basculante, ligeiramente inclinada
                    for v in o.data.vertices:
                        if v.co.y < -.006: v.co.y += .0013 * (v.co.z - z / 100) / (k / 100)
                else:
                    c = x + (a + b) / 2; y = ESP + .425; _stop(c, z + 1.55, y); bm = bmesh.new(); s = 1 if a < 0 else -1; q = z - 1.35
                    for u in (-1, 1): bm.faces.new([bm.verts.new((p / 100, -y / 100, r / 100)) for p, r in ((c, q + s * .22), (c + u * .30, q - s * .08), (c + u * .30, q - s * .15), (c, q + s * .15))])
                    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); [f.normal_flip() for f in bm.faces if f.normal.y > 0]; novo('apf', bm, 'gravado')
    for o in g[n0:]: o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4); o.data.transform(M)

# ---------------------------------------------------------------- toalheiro elétrico e candeeiro de pé (marcados pelo cliente na planta)
def toalheiro(lado=1, z0=.92, h=.90, l=.50):
    """toalheiro elétrico cromado, em escada, 50 x 90 cm; local: centro na parede, a sair para sul; lado: ponta da resistência e da ficha"""
    a, y = l / 2, -.075
    for s in (-1, 1):
        tubo('toat', [(s * (a - .015), y, z0), (s * (a - .015), y, z0 + h)], .015, 'cromado', suave=False)
        for z in (z0 + .10, z0 + h - .10): tubo('toas', [(s * (a - .015), 0, z), (s * (a - .015), y, z)], .009, 'cromado', suave=False); o = cil('toas', 0, 0, 0, .008, .019, 'cromado', seg=28, bisel=.002); o.matrix_world = Matrix.Translation((s * (a - .015), 0, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    zs = [z0 + d for d in (.05, .095, .14, .185, .30, .345, .39, .435, .56, .605, .65, .77, .815, .86)]
    for z in zs: tubo('toab', [(-a + .015, y - .012, z), (a - .015, y - .012, z)], .011, 'cromado', suave=False)
    x = lado * (a - .015); cil('toar', 100 * x, 7.5, z0 - .075, z0 - .002, .019, 'cromado', seg=32, bisel=.003); cil('toar', 100 * x, 7.5, z0 - .097, z0 - .077, .016, 'aparelho', seg=28, bisel=.003)      # resistência com termóstato
    tubo('toaf', [(x, y, z0 - .095), (x, y + .004, z0 - .20), (x, y + .03, z0 - .36), (x, -.036, .42), (x - lado * .012, -.040, .34), (x - lado * .035, -.030, .30)], .0032, 'aparelho')
    o = cil('toaf', 0, 0, .0, .030, .0185, 'aparelho', seg=28, bisel=.004); o.matrix_world = Matrix.Translation((x - lado * .035, -.006, .30)) @ Matrix.Rotation(math.pi / 2, 4, 'X')                              # ficha
    # toalha dobrada sobre a barra do meio
    zb = z0 + .65; r = .019; yc = y - .012; n = 14; per = [(yc + r, zb - .24 + .24 * i / 8) for i in range(8)] + [(yc + r * math.cos(t), zb + r * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)]] + [(yc - r, zb - .36 * i / 12) for i in range(1, 13)]
    bm = bmesh.new(); V = [[bm.verts.new((-.185 + .30 * i / n, p + (.0022 * math.sin(i * 1.3 + q * 5) if q < zb - .02 else 0), q)) for p, q in per] for i in range(n + 1)]
    for A_, B_ in zip(V, V[1:]):
        for j in range(len(per) - 1): bm.faces.new((A_[j], B_[j], B_[j + 1], A_[j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = novo('toalha', bm, 'lencol', True); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .009; m.offset = 0; __import__('cena').aplicar(o)

def candeeiro_pe(x, y, luz=True):
    """candeeiro de pé esguio, haste em latão e abajur em linho, 158 cm"""
    torno('cpb', x, y, [(.001, 0), (.138, 0), (.142, .004), (.142, .016), (.138, .020), (.02, .022), (.001, .022)], 'latao2', 64); cil('cph', x, y, .02, 1.40, .0085, 'latao2', seg=24)
    torno('cpa', x, y, [(.205, 1.28), (.165, 1.58), (.162, 1.58), (.202, 1.28), (.205, 1.28)], 'abajur', 72)
    for k in range(3): t = 2 * math.pi * k / 3; perna((x / 100, -y / 100, 1.40), (x / 100 + .183 * math.cos(t), -y / 100 + .183 * math.sin(t), 1.43), .002, .002, 'latao2')
    torno('cpl', x, y, [(.001, 1.40), (.016, 1.405), (.03, 1.44), (.03, 1.46), (.018, 1.485), (.001, 1.49)], 'luz', 28)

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
        M = _vira(v, c[0][1], c[0][2], c[0][3] / 100); I = M.inverted(); q = sorted(((t, *(lambda p: (round(p.x * 100, 3), round(p.z * 100, 3)))(I @ Vector((x / 100, -y / 100, z / 100)))) for t, x, y, z in c), key=lambda a: a[1:]); siza(q, M)
