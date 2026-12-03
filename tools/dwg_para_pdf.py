#!/usr/bin/env python3
"""
Desenha plantas exportadas do Revit/AutoCAD (DWG lido com libredwg-web e gravado em JSON)
em PDF vetorial à escala exata (por omissão 1:100), com carimbo e escala gráfica.

Uso:
  python3 tools/dwg_para_pdf.py <piso.json> <saida.pdf> --titulo "PISO 02" [--escala 100]

Unidades do desenho: metros (INSUNITS=6). Na escala 1:E, 1 m = 1000/E mm no papel.
"""
import argparse, json, math
import numpy as np
import matplotlib
matplotlib.use('pdf')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Rectangle

MM = 1 / 25.4                                  # mm -> polegadas
PT_MM = 72 / 25.4                              # espessura: mm -> pontos
ISO = {'A3': (420, 297), 'A2': (594, 420), 'A1': (841, 594), 'A0': (1189, 841)}

# espessuras de traço (mm) e cinzentos por camada (normas de desenho em planta)
ESPESSURA = {'A-WALL': 0.35, 'A-COLS': 0.35, 'S-COLS': 0.35, 'A-GLAZ': 0.18, 'A-DOOR': 0.18,
             'S-STRS': 0.18, 'A-FLOR-HRAL': 0.18, 'C-PROP-LINE': 0.25}
CINZA = {'A-FLOR-PATT': 0.62, 'Q-CASE': 0.25, 'P-SANR-FIXT': 0.2, 'E-ELEC-EQPM': 0.35, 'A-DETL-MBND': 0.15}
TRACEJADO = {'Dash': (0, (4, 2.5)), 'Overhead': (0, (6, 2, 1, 2)), 'Double dash': (0, (8, 2, 2, 2, 2, 2))}
ACI_CINZA = {8: 0.5, 9: 0.75, 250: 0.2, 251: 0.3, 252: 0.45, 253: 0.6, 254: 0.75, 255: 0.9}


def T_mul(A, B): return A @ B
def T_ins(e, base):
    sx, sy = e.get('xScale', 1) or 1, e.get('yScale', 1) or 1; r = e.get('rotation', 0) or 0
    c, s = math.cos(r), math.sin(r); p = e['insertionPoint']
    M = np.array([[c * sx, -s * sy, 0], [s * sx, c * sy, 0], [0, 0, 1]])
    M[:2, 2] = [p['x'], p['y']]
    B = np.array([[1, 0, -base['x']], [0, 1, -base['y']], [0, 0, 1]])
    return M @ B
def aplicar(T, pts):
    a = np.asarray(pts, float); return a @ T[:2, :2].T + T[:2, 2]


def arco_pts(c, r, a0, a1, ccw=True, n_min=8):
    if ccw:
        while a1 <= a0: a1 += 2 * math.pi
    else:
        while a1 >= a0: a1 -= 2 * math.pi
    n = max(n_min, int(abs(a1 - a0) / (2 * math.pi) * 72))
    t = np.linspace(a0, a1, n + 1)
    return np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]


def bulge_pts(p0, p1, b):
    if abs(b) < 1e-9: return [p0, p1]
    th = 4 * math.atan(b); d = math.dist(p0, p1); r = d / (2 * math.sin(th / 2))
    m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2); h = r * math.cos(th / 2)
    ux, uy = (p1[0] - p0[0]) / d, (p1[1] - p0[1]) / d
    c = (m[0] - uy * h, m[1] + ux * h)
    a0, a1 = math.atan2(p0[1] - c[1], p0[0] - c[0]), math.atan2(p1[1] - c[1], p1[0] - c[0])
    return list(arco_pts(c, abs(r), a0, a1, ccw=b > 0))


def nurbs(e, n=40):
    P = np.array([[q['x'], q['y']] for q in e['controlPoints']]); k = e['degree']; U = e['knots']
    w = np.array(e.get('weights') or [1] * len(P)); w = w if len(w) == len(P) else np.ones(len(P))
    if len(P) < 2 or len(U) != len(P) + k + 1:
        fp = e.get('fitPoints') or []; return np.array([[q['x'], q['y']] for q in fp]) if fp else P
    def N(i, p, u):
        if p == 0: return 1.0 if (U[i] <= u < U[i + 1]) or (u == U[-1] and U[i] < u <= U[i + 1]) else 0.0
        a = 0 if U[i + p] == U[i] else (u - U[i]) / (U[i + p] - U[i]) * N(i, p - 1, u)
        b = 0 if U[i + p + 1] == U[i + 1] else (U[i + p + 1] - u) / (U[i + p + 1] - U[i + 1]) * N(i + 1, p - 1, u)
        return a + b
    out = []
    for u in np.linspace(U[k], U[-k - 1], n):
        b = np.array([N(i, k, u) for i in range(len(P))]) * w; s = b.sum()
        if s > 0: out.append((b[:, None] * P).sum(0) / s)
    return np.array(out)


def elipse_pts(e):
    c = np.array([e['center']['x'], e['center']['y']]); M = np.array([e['majorAxisEndPoint']['x'], e['majorAxisEndPoint']['y']])
    m = np.array([-M[1], M[0]]) * e['axisRatio']; a0, a1 = e['startAngle'], e['endAngle']
    if a1 <= a0: a1 += 2 * math.pi
    t = np.linspace(a0, a1, max(12, int((a1 - a0) / (2 * math.pi) * 72)))
    return c + np.outer(np.cos(t), M) + np.outer(np.sin(t), m)


def contorno_hatch(h):
    """Lista de anéis (arrays Nx2) do contorno de uma trama."""
    aneis = []
    for bp in h.get('boundaryPaths', []):
        if bp.get('vertices'):
            v = bp['vertices']; pts = []
            for i, q in enumerate(v):
                q1 = v[(i + 1) % len(v)]
                pts += bulge_pts((q['x'], q['y']), (q1['x'], q1['y']), q.get('bulge', 0))[:-1]
            aneis.append(np.array(pts)); continue
        pts = []
        for ed in bp.get('edges', []):
            t = ed['type']
            if t == 1: seg = [(ed['start']['x'], ed['start']['y']), (ed['end']['x'], ed['end']['y'])]
            elif t == 2:
                c = (ed['center']['x'], ed['center']['y']); a0, a1 = ed['startAngle'], ed['endAngle']
                ccw = ed.get('isCCW', ed.get('counterClockWise', 1))
                if not ccw: a0, a1 = -a0, -a1
                seg = list(arco_pts(c, ed['radius'], a0, a1, ccw=bool(ccw)))
            elif t == 3: seg = list(elipse_pts({'center': ed['center'], 'majorAxisEndPoint': ed.get('end', ed.get('majorAxisEndPoint')),
                                                 'axisRatio': ed.get('lengthOfMinorAxis', ed.get('axisRatio', 1)), 'startAngle': ed['startAngle'], 'endAngle': ed['endAngle']}))
            elif t == 4: seg = list(nurbs(ed)) if ed.get('controlPoints') else []
            else: seg = []
            pts += seg if not pts else seg[1:]
        if len(pts) >= 3: aneis.append(np.array(pts))
    return aneis


def area(a): return 0.5 * float(np.dot(a[:, 0], np.roll(a[:, 1], -1)) - np.dot(a[:, 1], np.roll(a[:, 0], -1)))


def caminho(aneis):
    """Caminho composto com furos: anéis contidos noutros (profundidade ímpar) ficam com orientação inversa."""
    verts, codes = [], []
    paths = [Path(a) for a in aneis]
    for i, a in enumerate(aneis):
        prof = sum(1 for j, P in enumerate(paths) if j != i and abs(area(aneis[j])) > abs(area(a)) and P.contains_point(a[0]))
        a = a if (area(a) > 0) == (prof % 2 == 0) else a[::-1]
        verts += list(a) + [a[0]]; codes += [Path.MOVETO] + [Path.LINETO] * (len(a) - 1) + [Path.CLOSEPOLY]
    return verts, codes


class Desenho:
    def __init__(self, db):
        self.db = db
        self.blocos = {b['name']: b for b in db['tables']['BLOCK_RECORD']['entries']}
        self.camadas = {L['name']: L for L in db['tables']['LAYER']['entries']}
        self.linhas = {}       # (cinza, esp, tracejado) -> lista de polilinhas
        self.solidos = {}      # cinza -> lista de anéis
        self.tramas = []       # (anéis, definitionLines, cinza)
        self.textos = []

    def visivel(self, lay):
        L = self.camadas.get(lay); return not L or not (L['off'] or L['frozen'] or not L.get('plotFlag', 1))

    def estilo(self, e, lay):
        cz = CINZA.get(lay, 0.0)
        ci = e.get('colorIndex', 256)
        if ci in ACI_CINZA: cz = max(cz, ACI_CINZA[ci])
        L = self.camadas.get(lay, {}); lt = e.get('lineType') or ''
        if lt in ('', 'ByLayer', 'BYLAYER'): lt = L.get('lineType', 'Continuous')
        return (round(cz, 2), ESPESSURA.get(lay, 0.13 if cz < 0.3 else 0.09), TRACEJADO.get(lt))

    def add_linha(self, st, pts):
        if len(pts) >= 2: self.linhas.setdefault(st, []).append(np.asarray(pts))

    def percorrer(self, ents, T, lay_pai=None, nivel=0):
        for e in ents:
            if not e.get('isVisible', True): continue
            lay = e.get('layer', '0')
            if lay == '0' and lay_pai: lay = lay_pai
            if not self.visivel(lay): continue
            t = e['type']; st = self.estilo(e, lay)
            if t == 'LINE':
                self.add_linha(st, aplicar(T, [(e['startPoint']['x'], e['startPoint']['y']), (e['endPoint']['x'], e['endPoint']['y'])]))
            elif t == 'ARC':
                self.add_linha(st, aplicar(T, arco_pts((e['center']['x'], e['center']['y']), e['radius'], e['startAngle'], e['endAngle'])))
            elif t == 'CIRCLE':
                self.add_linha(st, aplicar(T, arco_pts((e['center']['x'], e['center']['y']), e['radius'], 0, 2 * math.pi)))
            elif t == 'ELLIPSE': self.add_linha(st, aplicar(T, elipse_pts(e)))
            elif t == 'SPLINE': self.add_linha(st, aplicar(T, nurbs(e)))
            elif t in ('LWPOLYLINE', 'POLYLINE'):
                v = e.get('vertices', []); fech = bool(e.get('flag', 0) & 1); pts = []
                for i, q in enumerate(v):
                    if i == len(v) - 1 and not fech: pts.append((q['x'], q['y'])); break
                    q1 = v[(i + 1) % len(v)]; pts += bulge_pts((q['x'], q['y']), (q1['x'], q1['y']), q.get('bulge', 0))[:-1]
                    if i == len(v) - 1: pts.append((q1['x'], q1['y']))
                self.add_linha(st, aplicar(T, pts))
            elif t == 'HATCH':
                aneis = [aplicar(T, a) for a in contorno_hatch(e)]
                if not aneis: continue
                if e.get('solidFill') or e.get('patternName') == 'SOLID':
                    cz = 0.35 if lay == 'A-WALL-PATT' else (0.6 if lay in ('Q-CASE', 'P-SANR-FIXT') else 0.85)
                    self.solidos.setdefault(cz, []).append(aneis)
                elif len(e.get('definitionLines') or []) > 24:      # gravilha/relvado: ilegível a 1:100 -> mancha clara
                    self.solidos.setdefault(0.9, []).append(aneis)
                elif e.get('definitionLines'):
                    self.tramas.append((aneis, e['definitionLines'], T, max(st[0], 0.62)))
            elif t in ('MTEXT', 'TEXT'):
                p = aplicar(T, [(e['insertionPoint']['x'], e['insertionPoint']['y'])])[0]
                h = e.get('textHeight', 0.125) * math.hypot(T[0, 0], T[1, 0])
                txt = (e.get('text') or '').replace('\\P', '\n')
                import re; txt = re.sub(r'\\[A-Za-z][^;]*;|[{}]', '', txt)
                self.textos.append((p, h, txt, e.get('attachmentPoint', 1), e.get('rotation', 0)))
            elif t == 'INSERT' and nivel < 8:
                b = self.blocos.get(e['name'])
                if b: self.percorrer(b.get('entities') or [], T @ T_ins(e, b.get('basePoint') or {'x': 0, 'y': 0}), lay, nivel + 1)

    def extensao(self):
        pts = np.vstack([np.vstack(v) for v in self.linhas.values()])
        lo, hi = np.percentile(pts, 0.2, axis=0), np.percentile(pts, 99.8, axis=0)
        pad = (hi - lo) * 0.02
        ok = np.all((pts >= lo - pad * 10) & (pts <= hi + pad * 10), axis=1)
        return pts[ok].min(0), pts[ok].max(0)


def segmentos_trama(aneis, dls, T):
    """Segmentos de uma trama de linhas (padrão AutoCAD), limitados ao retângulo envolvente do contorno."""
    bb = np.vstack(aneis); x0, y0 = bb.min(0); x1, y1 = bb.max(0)
    segs = []
    for dl in dls:
        ang = dl['angle']; base = aplicar(T, [(dl['base']['x'], dl['base']['y'])])[0]
        off = np.array([dl['offset']['x'], dl['offset']['y']]) @ T[:2, :2].T
        d = np.array([math.cos(ang), math.sin(ang)]) @ T[:2, :2].T; d /= np.linalg.norm(d)
        nrm = np.array([-d[1], d[0]]); esp = abs(off @ nrm)
        if esp < 0.02: continue                      # padrões demasiado densos para 1:100
        cs = [(np.array(c) - base) @ nrm for c in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
        on = off @ nrm; ks = sorted((min(cs) / on, max(cs) / on))
        k0, k1 = int(math.floor(ks[0])) - 1, int(math.ceil(ks[1])) + 1
        if k1 - k0 > 4000: continue
        dash = [abs(x) for x in dl.get('dashLengths') or []]; per = sum(dash)
        cantos = np.array([(x0, y0), (x1, y0), (x0, y1), (x1, y1)])
        for kk in range(k0, k1 + 1):
            o = base + off * kk                    # cada linha da família desloca-se pelo vetor offset
            tt = (cantos - o) @ d; tmin, tmax = tt.min(), tt.max()      # só dentro do retângulo da trama
            if not dash or per <= 0:
                segs.append([o + d * tmin, o + d * tmax]); continue
            if (tmax - tmin) / per > 400: segs.append([o + d * tmin, o + d * tmax]); continue
            pos = math.floor(tmin / per) * per
            while pos < tmax:
                t = pos
                for dd in dl['dashLengths']:
                    if dd > 0 and t + dd > tmin and t < tmax: segs.append([o + d * max(t, tmin), o + d * min(t + dd, tmax)])
                    t += abs(dd)
                pos += per
    return segs


def desenhar_tramas(ax, tramas, lo, hi):
    for aneis, dls, T, cz in tramas:
        segs = segmentos_trama(aneis, dls, T)
        if not segs: continue
        clip = Path(*caminho(aneis))
        lc = LineCollection(segs, colors=[(cz, cz, cz)], linewidths=0.07 * PT_MM)
        ax.add_collection(lc); patch = PathPatch(clip, fc='none', ec='none'); ax.add_patch(patch); lc.set_clip_path(patch)


def escolher_folha(w_mm, h_mm, margem=20, carimbo=40):
    for nome in ('A3', 'A2', 'A1', 'A0'):
        W, H = ISO[nome]
        if w_mm + 2 * margem <= W and h_mm + 2 * margem + carimbo <= H: return nome, W, H
    return 'A0+', w_mm + 2 * margem, h_mm + 2 * margem + carimbo


def gerar(json_path, pdf, titulo, E=100, projeto='TERREA · Rua da Igreja, Ermesinde', fonte=None):
    db = json.load(open(json_path)); D = Desenho(db)
    D.percorrer(db['entities'], np.eye(3))
    lo, hi = D.extensao(); k = 1000 / E                           # mm de papel por metro
    w, h = (hi - lo) * k
    folha, W, H = escolher_folha(w, h)
    fig = plt.figure(figsize=(W * MM, H * MM))
    mg, cb = 20, 40
    # área de desenho centrada acima do carimbo, à escala exata
    ox = (W - w) / 2; oy = cb + (H - cb - h) / 2
    ax = fig.add_axes([ox / W, oy / H, w / W, h / H]); ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.axis('off')
    for cz, grupos in sorted(D.solidos.items(), reverse=True):
        V, C = [], []
        for g in grupos: v, c = caminho(g); V += v; C += c
        ax.add_patch(PathPatch(Path(V, C), fc=(cz, cz, cz), ec='none', lw=0))
    desenhar_tramas(ax, D.tramas, lo, hi)
    for (cz, esp, ls), segs in sorted(D.linhas.items(), key=lambda kv: -kv[0][0]):
        ax.add_collection(LineCollection(segs, colors=[(cz, cz, cz)], linewidths=esp * PT_MM, linestyles=ls or 'solid', capstyle='round', joinstyle='round'))
    fam = {'family': 'sans-serif'}
    for p, hh, txt, att, rot in D.textos:
        ha = {1: 'left', 2: 'center', 3: 'right'}[(att - 1) % 3 + 1]; va = {0: 'top', 1: 'center', 2: 'bottom'}[(att - 1) // 3]
        ax.text(p[0], p[1], txt, fontsize=hh * k * PT_MM * 1.25, ha=ha, va=va, rotation=math.degrees(rot), **fam)
    # moldura, carimbo e escala gráfica (em mm de folha)
    fa = fig.add_axes([0, 0, 1, 1], facecolor='none'); fa.set_xlim(0, W); fa.set_ylim(0, H); fa.axis('off')
    fa.add_patch(Rectangle((10, 10), W - 20, H - 20, fill=False, lw=0.5 * PT_MM))
    fa.plot([10, W - 10], [cb, cb], color='k', lw=0.35 * PT_MM)
    fa.text(18, cb - 11, projeto, fontsize=11, weight='bold', va='center', **fam)
    fa.text(18, cb - 21, titulo, fontsize=16, weight='bold', va='center', **fam)
    fa.text(18, cb - 30, 'Arquitetura: ASL & Associados  ·  Promoção: Gomes & Lessa', fontsize=8, va='center', **fam)
    fa.text(W - 18, cb - 11, f'ESCALA 1:{E}', fontsize=14, weight='bold', ha='right', va='center', **fam)
    fa.text(W - 18, cb - 30, f'Folha {folha} · Imprimir a 100% (sem "ajustar à página") · Medidas em metros',
            fontsize=7, ha='right', va='center', **fam)
    # escala gráfica 0–10 m
    sx, sy = W / 2 - 50, cb - 22; seg = k
    for i in range(10):
        fa.add_patch(Rectangle((sx + i * seg, sy), seg, 2.5, fc='k' if i % 2 == 0 else 'w', ec='k', lw=0.25 * PT_MM))
    for m in (0, 1, 2, 5, 10): fa.text(sx + m * seg, sy + 4.5, f'{m}', fontsize=6.5, ha='center', **fam)
    fa.text(sx + 10 * seg + 4, sy + 1.25, 'm', fontsize=6.5, va='center', **fam)
    fig.savefig(pdf)
    plt.close(fig)
    return folha, (hi - lo)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('json'); ap.add_argument('pdf'); ap.add_argument('--titulo', required=True)
    ap.add_argument('--escala', type=int, default=100); a = ap.parse_args()
    folha, dim = gerar(a.json, a.pdf, a.titulo, a.escala)
    print(f'{a.pdf}: folha {folha}, desenho {dim[0]:.2f} x {dim[1]:.2f} m')
