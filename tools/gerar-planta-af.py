#!/usr/bin/env python3
"""Planta da fração AF (T1, piso 5) para a visita e para o site, no estilo das outras plantas (100 unidades por metro).
Paredes: medidas do modelo (cena_af.PAR). Mobiliário, louças, portas e tramas: linhas da folha MCL-161 do piso 5.
Uso: python3 gerar-planta-af.py <pdf do piso 5> <saida.svg>"""
import sys, os, re, ast, pymupdf as fitz
from shapely.geometry import box, LineString; from shapely.ops import unary_union
F = os.path.dirname(os.path.abspath(__file__)) + '/../demos/visita-3d/fonte/cena_af.py'; src = open(F).read()
v = {}; exec(re.search(r'^N0, N1.*?(?=;\s*HQ)', src, re.M).group(0), v); v = {k: q for k, q in v.items() if k[0] in 'NSW'}
def tupla(n):
    a = src.index(f'\n{n} = (') + len(n) + 4; d = 0
    for i in range(a, len(src)):
        d += (src[i] == '(') - (src[i] == ')')
        if d == 0: return eval(src[a:i + 1], dict(v))
PAR, PORTAS, VAOS = tupla('PAR'), tupla('PORTAS'), tupla('VAOS'); N0, N1, S0, S1 = v['N0'], v['N1'], v['S0'], v['S1']
A, B = v['W0'], 596; OX, OY = -21, -42; W, H = 620, 1010                      # do modelo (cm) para o desenho
P = lambda x, y: f'{x + OX:.1f} {y + OY:.1f}'
def fach(f, c0, c1, p, fim):
    L = []; q = lambda a, b: box(c0, a, c1, b) if f == 'w' else box(a, c0, b, c1)
    for g, a, l, *_ in VAOS:
        if g == f: L.append(q(p, a)); p = a + l
    return L + [q(p, fim)]
paredes = unary_union([box(a, c, b, d) for a, b, c, d in PAR] + fach('w', A, v['W1'], N0, S0) + fach('s', S1, S0, A, 576) + [box(A, N0, 565.3, N1)]).buffer(.6, join_style=2).buffer(-.6, join_style=2)
vaos = [box(x, y, x + l, y + e) if k == 'x' else box(x, y, x + e, y + l) for k, x, y, l, e, *_ in PORTAS] + [box(566.5, 634.8, 596, 724.8)]
casa = unary_union([box(A, N0, 565.3, 385.6), box(A, 380, 555.8, 625.6), box(A, 616.1, B, 731.6), box(A, 700, 576, S0)]).buffer(0)
def geo(g): return ''.join('M' + ' '.join(P(*q) for q in r.coords[:-1]) + 'Z' for p in getattr(g, 'geoms', [g]) for r in (p.exterior, *p.interiors))
molhada = box(390.8, 94, 556, 379).difference(paredes); coz = box(98, 545, 390.8, 678.7).difference(paredes)
C, k = 1.181102, 72 / 300; pg = fitz.open(sys.argv[1])[0]; X = lambda q: ((q.x / k - 7420) / C + 760, (q.y / k - 5420) / C)
cam = {'fl': [], 'fu': [], 'dr': []}; dentro = casa.difference(paredes.buffer(.4)); visto = set()
for d in pg.get_drawings():
    c = d.get('color')
    if not c or max(c) - min(c) > .02 or not .75 < c[0] < .97: continue                              # só arquitetura (cinzentos); AVAC fica de fora
    n = 'fl' if c[0] > .84 else 'fu'; w = d.get('width') or 0
    for it in d['items']:
        if it[0] == 'l': L = [X(it[1]), X(it[2])]
        elif it[0] == 'c':
            a, b, e, f = map(X, it[1:5]); L = [tuple((1 - t)**3 * a[i] + 3 * (1 - t)**2 * t * b[i] + 3 * (1 - t) * t * t * e[i] + t**3 * f[i] for i in (0, 1)) for t in (j / 6 for j in range(7))]
        elif it[0] == 're': r = it[1]; L = [X(r.tl), X(r.tr), X(r.br), X(r.bl), X(r.tl)]
        else: continue
        if max(q[0] for q in L) < 50 or min(q[0] for q in L) > 610 or max(q[1] for q in L) < 80 or min(q[1] for q in L) > 980: continue
        g = LineString(L).intersection(dentro)
        for s in getattr(g, 'geoms', [g]):
            if s.length < .3 or s.geom_type != 'LineString': continue
            t = 'M' + ' '.join(P(*q) for q in s.coords)
            if t not in visto: visto.add(t); cam[n].append(t)
vid = ''
for f, a, l, *_ in VAOS:
    c = A + 5 if f == 'w' else S1 + 3; R = (lambda u, w: P(w, u)) if f == 'w' else (lambda u, w: P(u, w))
    vid += f'M{R(a + 5, c)} {R(a + l - 5, c)}M{R(a + 5, c + 2.4)} {R(a + l - 5, c + 2.4)}M{R(a, c - 3)} {R(a, c + 5)}M{R(a + l, c - 3)} {R(a + l, c + 5)}'
NOMES = (('Sala comum', '17.4 m²', 494, 800, 23, 20), ('Cozinha', '3.5 m²', 320, 653, 22, 18), ('Quarto', '12.1 m²', 240, 382, 28, 22), ('I.S.', '4.3 m²', 445, 225, 22, 18))
css = re.search(r'<style>.*?</style>', open(os.path.dirname(F) + '/../../../site/assets/plantas/V.svg').read()).group(0)
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" class="fp fp5"><title>Planta da fração AF · T1 · Piso 5</title>{css}', f'<path class="pv" d="{geo(casa)}"/>', f'<path class="ch" fill="#ebe3d6" d="{geo(molhada)}{geo(coz)}"/>',
 f'<path class="fl" stroke="#e1d6c6" stroke-width="0.7" d="{"".join(cam["fl"])}"/>', f'<path class="fu" stroke="#9a8c7b" stroke-width="0.9" d="{"".join(cam["fu"])}"/>', f'<path class="gz" stroke="#5d6f78" stroke-width="1.1" d="{vid}"/>', f'<path class="pc" fill="#2b2520" fill-rule="evenodd" d="{geo(paredes)}"/>']
for n, a, x, y, t, u in NOMES: o.append(f'<text x="{x + OX}" y="{y + OY}" class="ln" font-size="{t}">{n}</text><text x="{x + OX}" y="{y + OY + u + 4}" class="la" font-size="{u}">{a}</text>')
o.append('<g class="sc" transform="translate(40 965)"><rect width="100" height="7"/><rect x="100" width="100" height="7" class="w"/><text x="0" y="30">0</text><text x="100" y="30" text-anchor="middle">1</text><text x="200" y="30" text-anchor="middle">2 m</text></g><g class="nn" transform="translate(585 972)"><path d="M0 -26 L10 4 L0 -2 L-10 4Z"/><text y="28" text-anchor="middle">N</text></g></svg>')
open(sys.argv[2], 'w').write(''.join(o)); print(os.path.getsize(sys.argv[2]), {a: len(b) for a, b in cam.items()})
