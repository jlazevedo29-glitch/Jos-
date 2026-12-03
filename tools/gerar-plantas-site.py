#!/usr/bin/env python3
"""
Plantas das frações para o site, com a definição do desenho de arquitetura (DWG).

Para cada fração do site (UNITS em site/index.html):
  1. converte o contorno da fração (coordenadas do modelo IFC) para as coordenadas do DWG do piso;
  2. recorta do DWG paredes, pilares, caixilharia, portas, mobiliário, louças, bancadas e tramas de pavimento;
  3. desenha um SVG autónomo com a paleta do site, nomes e áreas dos compartimentos (IFC),
     escala gráfica e norte.

Uso: python3 tools/gerar-plantas-site.py <pasta_json_dwg> <site/index.html> <pasta_saida> [fração ...]
Os JSON dos pisos (PISO_01.json ...) obtêm-se dos DWG com libredwg-web (ver tools/dwg_para_pdf.py).
"""
import json, math, os, re, sys
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import polylabel, unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dwg_para_pdf as dp

# IFC (x, z) -> DWG (x, y): translação medida por ajuste das paredes nos 5 pisos (desvio < 10 cm)
TX, TY = -53.91, -11.72
def ifc2dwg(p, d=(0.0, 0.0, 0.0, 0.0, 0.0)):
    """d = (dx, dy, ângulo, cx, cy): ajuste rígido da fração (rotação em torno de (cx, cy) e translação)."""
    x, y = p[0] + TX, -p[1] + TY
    if len(d) > 2 and d[2]:
        c, s = math.cos(d[2]), math.sin(d[2]); x, y = d[3] + c * (x - d[3]) - s * (y - d[4]), d[4] + s * (x - d[3]) + c * (y - d[4])
    return (x + d[0], y + d[1])


def afinar(u, linhas):
    """Afina a translação da fração alinhando os seus compartimentos com as paredes do DWG (ICP, só translação)."""
    from scipy.spatial import cKDTree
    def amostra(pts, passo):
        pts = np.asarray(pts); out = []
        for a, b in zip(pts[:-1], pts[1:]):
            n = max(1, int(np.linalg.norm(b - a) / passo)); out.append(a + (b - a) * np.linspace(0, 1, n + 1)[:, None])
        return np.vstack(out)
    R = np.vstack([amostra([ifc2dwg(q) for q in r['p']], 0.1) for r in u['rooms']])
    lo, hi = R.min(0) - 2, R.max(0) + 2
    W = [amostra(p, 0.04) for lay, dash, p in linhas if lay in ('A-WALL', 'A-COLS', 'S-COLS')
         and p.max(0)[0] > lo[0] and p.min(0)[0] < hi[0] and p.max(0)[1] > lo[1] and p.min(0)[1] < hi[1]]
    if not W: return (0.0, 0.0, 0.0, 0.0, 0.0)
    W = np.vstack(W); tree = cKDTree(W); melhor = (1e9, np.zeros(2))
    for dx in np.arange(-0.8, 0.81, 0.2):                 # procura grosseira antes do refinamento
        for dy in np.arange(-0.8, 0.81, 0.2):
            dd, _ = tree.query(R + [dx, dy]); sc = np.mean(np.minimum(dd, 0.5))
            if sc < melhor[0]: melhor = (sc, np.array([dx, dy]))
    c0 = R.mean(0); ang, t = 0.0, melhor[1]
    def mover(ang, t):
        c, s = math.cos(ang), math.sin(ang); Q = R - c0
        return np.c_[c * Q[:, 0] - s * Q[:, 1], s * Q[:, 0] + c * Q[:, 1]] + c0 + t
    for it in range(40):                                  # ICP rígido (Kabsch 2D), rotação limitada a ±3°
        A = mover(ang, t); dd, i = tree.query(A); ok = dd < (0.4 if it < 10 else 0.2)
        if ok.sum() < 10: break
        Pm, Qm = A[ok], W[i[ok]]; mp, mq = Pm.mean(0), Qm.mean(0)
        Hm = (Pm - mp).T @ (Qm - mq); da = math.atan2(Hm[0, 1] - Hm[1, 0], Hm[0, 0] + Hm[1, 1])
        ang = max(-0.05, min(0.05, ang + da))
        A = mover(ang, t); dd, i = tree.query(A); ok = dd < (0.4 if it < 10 else 0.2)
        t = t + np.median(W[i[ok]] - A[ok], axis=0)
    return (t[0], t[1], ang, c0[0], c0[1])

NOMES = [(r'^SAN', 'I.S.'), (r'^COZ', 'Cozinha'), (r'^Sala', 'Sala comum'), (r'^Hall', 'Hall'), (r'^Su[ií]te', 'Suite')]
def nome_comp(n):
    for pad, novo in NOMES:
        if re.match(pad, n): return novo
    return n

# estilo por camada: (classe, cor, espessura em cm, tracejado)
ESTILO = {
    'A-WALL': ('wl', '#2b2520', 1.5), 'A-COLS': ('wl', '#2b2520', 1.5), 'S-COLS': ('wl', '#2b2520', 1.5),
    'A-GLAZ': ('gz', '#5d6f78', 1.1), 'A-DOOR': ('dr', '#6f6355', 1.0), 'A-DOOR-HDLN': ('hd', '#b3a796', 0.8),
    'P-SANR-FIXT': ('sn', '#8f8170', 0.9), 'Q-CASE': ('fu', '#8f8170', 0.9), 'Q-CASE-HDLN': ('hd', '#b3a796', 0.8),
    'A-GENM': ('fu', '#a39686', 0.9), 'A-GENM-HDLN': ('hd', '#b3a796', 0.8), 'E-ELEC-EQPM': ('fu', '#a39686', 0.8),
    'A-FLOR': ('fl', '#b9ad9c', 0.8), 'A-FLOR-HRAL': ('gz', '#6f6355', 1.0), 'A-DETL-MBND': ('dt', '#8f8170', 0.8),
    'A-DETL-GENF': ('dt', '#9a8c7b', 0.8), 'A-DETL-THIN': ('dt', '#b9ad9c', 0.6), 'S-STRS': ('dr', '#6f6355', 1.0),
    'S-STRS-MBND': ('hd', '#b3a796', 0.8), 'Elevador_dwg': ('fu', '#a39686', 0.8),
}
OMITIR = {'G-ANNO-TEXT', 'S-STRS-ANNO', 'G-IMPT', 'C-PROP-LINE', 'S-GRID', 'S-GRID-IDEN', 'A-AREA', 'A-AREA-BNDY'}
CHEIO = {0.35: '#2b2520', 0.6: '#ebe3d6', 0.85: '#efe8dc', 0.9: '#efe8dc'}


class DesenhoCamadas(dp.Desenho):
    """Igual ao desenhador do PDF, mas guarda a camada de cada linha."""
    def estilo(self, e, lay):
        L = self.camadas.get(lay, {}); lt = e.get('lineType') or ''
        if lt in ('', 'ByLayer', 'BYLAYER'): lt = L.get('lineType', 'Continuous')
        return (0.0, lay, lt not in ('Continuous', '', 'ByBlock', 'BYBLOCK'))


def carregar_piso(pasta, piso):
    db = json.load(open(os.path.join(pasta, f'PISO_{piso:02d}.json')))
    D = DesenhoCamadas(db); D.percorrer(db['entities'], np.eye(3))
    linhas = [(lay, dash, np.asarray(p)) for (_, lay, dash), v in D.linhas.items() if lay not in OMITIR for p in v]
    solidos = [(cz, aneis) for cz, grupos in D.solidos.items() for aneis in grupos]
    tramas = D.tramas
    return linhas, solidos, tramas


def f(v): return f'{v:.1f}'.rstrip('0').rstrip('.')


def gerar_unidade(u, piso_dados, out):
    linhas, solidos, tramas = piso_dados
    dlt = afinar(u, linhas)
    poly = Polygon([ifc2dwg(p, dlt) for p in u['poly']]).buffer(0)
    dentro = poly.buffer(0.03, join_style=2)
    regiao = poly.buffer(0.30, join_style=2)                 # inclui as paredes que delimitam a fração
    teste = regiao.buffer(0.05)
    x0, y0, x1, y1 = regiao.bounds; M = 0.45
    vb_x, vb_y = x0 - M, y0 - M
    W, H = (x1 - x0 + 2 * M) * 100, (y1 - y0 + 2 * M) * 100 + 60      # +60 cm para escala e norte
    # transformação DWG (m) -> SVG (cm, y para baixo)
    def P(x, y): return (x - vb_x) * 100, (y1 + M - y) * 100
    def d_pts(pts, fechar=False):
        q = [P(*p) for p in pts]
        s = 'M' + ' '.join(f'{f(a)} {f(b)}' for a, b in q)
        return s + ('Z' if fechar else '')

    def d_poly(g):
        gs = getattr(g, 'geoms', [g])
        return ''.join(d_pts(list(q.exterior.coords), True) + ''.join(d_pts(list(i.coords), True) for i in q.interiors) for q in gs)
    clip, clip_in = d_poly(regiao), d_poly(dentro)
    partes, interior = [], []
    # pavimento da fração
    interior.append(f'<path class="pv" d="{d_poly(poly)}"/>')
    # tramas de pavimento (só as que tocam a fração)
    segs_tr = []
    for aneis, dls, T, cz in tramas:
        bb = np.vstack(aneis)
        if not box(*bb.min(0), *bb.max(0)).intersects(teste): continue
        sg = dp.segmentos_trama(aneis, dls, T)
        try: pol = Polygon(aneis[0], [a for a in aneis[1:]]).buffer(0)
        except Exception: continue
        area = pol.intersection(teste)
        for a, b in sg:
            ls = LineString([a, b]).intersection(area)
            for g in getattr(ls, 'geoms', [ls]):
                if g.length > 0.01 and g.geom_type == 'LineString': segs_tr.append(list(g.coords))
    if segs_tr: interior.append('<path class="tr" d="' + ''.join(d_pts(s) for s in segs_tr) + '"/>')
    # cheios: bancadas/louças (claros) e paredes (escuro) por cima
    for cz in (0.9, 0.85, 0.6, 0.35):
        ds = []
        for c, aneis in solidos:
            if c != cz: continue
            bb = np.vstack(aneis)
            if not box(*bb.min(0), *bb.max(0)).intersects(teste): continue
            ds.append(''.join(d_pts(a, True) for a in aneis))
        if ds: (partes if cz == 0.35 else interior).append(f'<path class="{"pc" if cz == 0.35 else "ch"}" fill="{CHEIO[cz]}" d="{"".join(ds)}"/>')
    # linhas por camada
    grupos = {}
    for lay, dash, p in linhas:
        if len(p) < 2: continue
        lo, hi = p.min(0), p.max(0)
        if hi[0] < x0 - .1 or lo[0] > x1 + .1 or hi[1] < y0 - .1 or lo[1] > y1 + .1: continue
        if not LineString(p).intersects(teste): continue
        cls, cor, esp = ESTILO.get(lay, ('ot', '#9a8c7b', 0.7))
        grupos.setdefault((cls, cor, esp, dash or cls == 'hd'), []).append(d_pts(p))
    ordem = ['fl', 'dt', 'ot', 'hd', 'fu', 'sn', 'dr', 'gz', 'wl']
    for (cls, cor, esp, dash), ds in sorted(grupos.items(), key=lambda kv: ordem.index(kv[0][0]) if kv[0][0] in ordem else 0):
        da = ' stroke-dasharray="6 5"' if dash else ''
        (partes if cls in ('wl', 'gz', 'dr') else interior).append(f'<path class="{cls}" stroke="{cor}" stroke-width="{esp}"{da} d="{"".join(ds)}"/>')
    # nomes e áreas dos compartimentos (IFC)
    rot = []
    for r in u['rooms']:
        rp = Polygon([ifc2dwg(p, dlt) for p in r['p']]).buffer(0)
        if rp.is_empty: continue
        c = polylabel(rp, tolerance=0.05) if rp.geom_type == 'Polygon' else rp.representative_point()
        cx, cy = P(c.x, c.y); grande = r['a'] >= 9
        fs1, fs2 = (34, 26) if grande else (25, 20)
        rot.append(f'<text x="{f(cx)}" y="{f(cy - 2)}" class="ln" font-size="{fs1}">{nome_comp(r["n"])}</text>'
                   f'<text x="{f(cx)}" y="{f(cy + fs2 + 2)}" class="la" font-size="{fs2}">{r["a"]:.1f} m²</text>')
    # escala gráfica 0–2 m e norte (norte = +y no DWG = -z no modelo)
    sy = H - 34
    esc = (f'<g class="sc" transform="translate(40 {f(sy)})"><rect width="100" height="7"/><rect x="100" width="100" height="7" class="w"/>'
           f'<text x="0" y="30">0</text><text x="100" y="30" text-anchor="middle">1</text><text x="200" y="30" text-anchor="middle">2 m</text></g>')
    nn = f'<g class="nn" transform="translate({f(W - 50)} {f(sy + 4)})"><path d="M0 -26 L10 4 L0 -2 L-10 4Z"/><text y="30" text-anchor="middle">N</text></g>'
    css = ('.pv{fill:#f6efe4}.tr{fill:none;stroke:#e1d6c6;stroke-width:.6}'
           'path[stroke]{fill:none;stroke-linecap:round;stroke-linejoin:round}.pc,.ch{stroke:none;fill-rule:nonzero}'
           '.ln{font-family:"Times New Roman",Times,serif;fill:#3b342c;text-anchor:middle;paint-order:stroke;stroke:#f6efe4;stroke-width:7px;stroke-linejoin:round}'
           '.la{font-family:"Instrument Sans",Arial,sans-serif;fill:#8a7d6e;text-anchor:middle;paint-order:stroke;stroke:#f6efe4;stroke-width:6px;stroke-linejoin:round}'
           '.sc rect{fill:#2b2520}.sc .w{fill:#fff;stroke:#2b2520;stroke-width:1.5}'
           '.sc text,.nn text{font:20px "Instrument Sans",Arial,sans-serif;fill:#7a6e60}.nn path{fill:#a8613f}')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(W)} {f(H)}" class="fp fp3">'
           f'<title>Planta da fração {u["id"]} · {u["tipo"]} · Piso {u["piso"]}</title><style>{css}</style>'
           f'<defs><clipPath id="c"><path d="{clip}"/></clipPath><clipPath id="ci"><path d="{clip_in}"/></clipPath></defs>'
           f'<g clip-path="url(#ci)">{"".join(interior)}</g><g clip-path="url(#c)">{"".join(partes)}</g>{"".join(rot)}{esc}{nn}</svg>')
    open(os.path.join(out, f'{u["id"]}.svg'), 'w').write(svg)
    return len(svg), dlt


if __name__ == '__main__':
    pasta, html, out = sys.argv[1:4]; so = set(sys.argv[4:])
    os.makedirs(out, exist_ok=True)
    s = open(html, encoding='utf-8').read()
    U = json.loads(re.search(r'const UNITS=(\[.*?\]);\n', s, re.S).group(1))
    cache = {}
    for u in U:
        if so and u['id'] not in so: continue
        if u['piso'] not in cache: cache[u['piso']] = carregar_piso(pasta, u['piso'])
        n, dlt = gerar_unidade(u, cache[u['piso']], out)
        print(f'{u["id"]:>3} piso {u["piso"]} {u["tipo"]}: {n / 1024:.0f} KB  ajuste {dlt[0]:+.2f} {dlt[1]:+.2f} m {math.degrees(dlt[2]):+.2f}°')
