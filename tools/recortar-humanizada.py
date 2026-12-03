#!/usr/bin/env python3
"""
Divide uma planta humanizada de piso (imagem) em frações, com paredes e varandas.

A imagem é registada no DWG do piso (escala e posição medidas pelas paredes).
Região de cada fração:
  - interior: o contorno real da fração (o mesmo das plantas do site) alargado até à face
    exterior das paredes; paredes partilhadas são divididas pelo eixo;
  - varandas/terraços: a laje fora da envolvente do edifício é atribuída à fração mais próxima,
    o que equivale a prolongar o eixo das paredes divisórias até à guarda; só ficam com cada
    fração as partes de varanda ligadas a ela (zonas junto às partes comuns ficam de fora).

Uso: python3 tools/recortar-humanizada.py <imagem> <pasta_json_dwg> <site/index.html> <piso> <pasta_saida> <s> <tx> <ty> <cx> <cy>
  s, tx, ty: px por metro e posição do centro (cx, cy) do DWG na imagem (y da imagem para baixo).
"""
import importlib.util, json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

aqui = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('g', os.path.join(aqui, 'gerar-plantas-site.py'))
g = importlib.util.module_from_spec(spec); argv = sys.argv; sys.argv = ['x', 'a', 'b', 'c']; spec.loader.exec_module(g); sys.argv = argv

img_p, pasta, html, piso, out = sys.argv[1:6]; s, tx, ty, cx, cy = map(float, sys.argv[6:11]); piso = int(piso)
os.makedirs(out, exist_ok=True)
K = 3                                           # trabalho a 3x (a imagem original tem ~22 px/m)
im0 = Image.open(img_p).convert('RGB'); W0, H0 = im0.size
im = im0.resize((W0 * K, H0 * K), Image.LANCZOS); W, H = im.size
S = s * K
def px(x, y): return (K * tx + S * (x - cx), K * ty - S * (y - cy))

PAREDE = 0.55       # m: da face interior até à face exterior da parede (inclui reboco/capoto)
MAX_VAR = 8.0       # m: profundidade máxima de varanda/terraço considerada

U = [u for u in json.loads(re.search(r'const UNITS=(\[.*?\]);\n', open(html, encoding='utf-8').read(), re.S).group(1)) if u['piso'] == piso]
lin = g.carregar_piso(pasta, piso)[0]
db = json.load(open(os.path.join(pasta, f'PISO_{piso:02d}.json')))

def raster(geom, val=1, base=None):
    m = base if base is not None else Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    for p in getattr(geom, 'geoms', [geom]):
        if p.is_empty: continue
        d.polygon([px(*q) for q in p.exterior.coords], fill=val)
        for h in p.interiors: d.polygon([px(*q) for q in h.coords], fill=0)
    return m

# 1. contornos das frações (alinhados às paredes do DWG)
polys = {}
for u in U:
    d = g.afinar(u, lin)
    polys[u['id']] = Polygon([g.ifc2dwg(p, d) for p in u['poly']]).buffer(0)

# 2. partes comuns do DWG: áreas "Espaço Comum"/"Entrada", escadas e elevadores
comuns = []; escadas_ext = []
for e in db['entities']:
    if e['layer'] == 'A-AREA-BNDY':
        nome = [v['value'] for v in e['xdata'][0]['value'] if v['code'] == 1000][2]
        if nome in ('Espaço Comum', 'Entrada', 'Corredor Comum', 'Hall Comum'):
            comuns.append(Polygon([(v['x'], v['y']) for v in e['vertices']]).buffer(0))
pts_esc = [(p['x'], p['y']) for e in db['entities'] if e['layer'].startswith('S-STRS') and e['type'] == 'LINE'
           for p in (e['startPoint'], e['endPoint'])]
if pts_esc:      # agrupar as linhas das escadas em núcleos (caixas)
    caixas = unary_union([box(x - 0.6, y - 0.6, x + 0.6, y + 0.6) for x, y in pts_esc])
    for c in getattr(caixas, 'geoms', [caixas]):
        c = c.envelope
        # escada interior = encostada a pelo menos duas frações; as exteriores (acesso ao jardim) saem da laje
        if sum(c.distance(p) < 1.0 for p in polys.values()) >= 2: comuns.append(c)
        else:   # só os degraus (não a caixa inteira), para não cortar o terraço à volta
            escadas_ext.append(unary_union([box(x - 0.3, y - 0.3, x + 0.3, y + 0.3) for x, y in pts_esc if c.contains(Point(x, y))]))
for e in db['entities']:
    if e['layer'] == 'Elevador_dwg':
        p = e['insertionPoint']; comuns.append(box(p['x'] - 1.2, p['y'] - 1.2, p['x'] + 1.2, p['y'] + 1.2))

# 3. envolvente do edifício (interior + paredes exteriores), sem buracos
env = unary_union([p.buffer(PAREDE, join_style=2) for p in list(polys.values()) + comuns])
env = unary_union([Polygon(p.exterior) for p in getattr(env, 'geoms', [env])])
ENV = np.array(raster(env)) > 0

# 4. laje (planta desenhada) = tudo o que não é fundo
arr = np.asarray(im)
LAJE = ndi.binary_fill_holes(arr.min(axis=2) < 242)
LAJE = ndi.binary_opening(LAJE, iterations=2)
for c in escadas_ext: LAJE &= ~(np.array(raster(c.buffer(0.05, join_style=2))) > 0)

# 5. sementes: frações (1..n) e partes comuns (n+1)
ids = [u['id'] for u in U]
sem = Image.new('L', (W, H), 0)
for c in comuns: raster(c, len(ids) + 1, sem)
for i, k in enumerate(ids, 1): raster(polys[k], i, sem)
SEM = np.array(sem)
dist, (iy, ix) = ndi.distance_transform_edt(SEM == 0, return_indices=True)
viz = SEM[iy, ix]                                    # semente mais próxima de cada pixel

interior = ENV & (dist <= (PAREDE + 0.05) * S)
# pavimento de madeira fora da envolvente = circulação comum (as varandas são em cerâmica clara)
a = arr.astype(np.int16); r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]
MADEIRA = ndi.binary_opening((r_ - b_ > 32) & (g_ - b_ < 30) & (r_ > 170), iterations=2 * K)
varanda = LAJE & ~ENV & ~MADEIRA & (dist <= MAX_VAR * S)
reg = {}
for i, k in enumerate(ids, 1):
    r_int = interior & (viz == i)
    cand = varanda & (viz == i)
    lab, n = ndi.label(cand)
    toca = np.unique(lab[ndi.binary_dilation(r_int, iterations=3) & (lab > 0)])
    areas = ndi.sum(cand, lab, toca) / S ** 2
    toca = [t for t, a in zip(toca, areas) if t > 0 and a >= 2.0]   # retalhos < 2 m² não são varandas
    r_var = np.isin(lab, toca)
    m = ndi.binary_fill_holes(r_int | r_var)
    m = ndi.binary_opening(m, iterations=K)          # tira fiapos de 1–2 px nas juntas
    reg[k] = (m, m & ~ENV)

# 6. recortes e vista geral
F = ImageFont.truetype(os.path.join(aqui, '..', 'docs', 'fontes', 'InstrumentSans-Medium.ttf'), 22 * K)
TERRA = (168, 97, 63)
geral = im.copy().convert('RGBA'); cam = Image.new('RGBA', im.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(cam)
tinta = np.zeros((H, W, 4), np.uint8)
for k in ids:
    m, mv = reg[k]
    ys, xs = np.nonzero(m); mg = 8 * K
    x0, y0, x1, y1 = max(0, xs.min() - mg), max(0, ys.min() - mg), min(W, xs.max() + mg), min(H, ys.max() + mg)
    mk = Image.fromarray((m[y0:y1, x0:x1] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))
    crop = im.crop((x0, y0, x1, y1)); rgba = crop.convert('RGBA'); rgba.putalpha(mk)
    rgba.save(f'{out}/fracao-{k}.png', optimize=True)
    branco = Image.new('RGB', crop.size, (255, 255, 255)); branco.paste(crop, (0, 0), mk)
    branco.save(f'{out}/fracao-{k}.jpg', quality=92)
    # contorno = borda da máscara
    borda = m & ~ndi.binary_erosion(m, iterations=3 * K // 2 + 1)
    tinta[borda] = (*TERRA, 255)
    # varanda levemente tingida, para se ver o que foi incluído
    tinta[mv & ~borda] = np.maximum(tinta[mv & ~borda], (*TERRA, 40))
    # ponto de etiqueta: o pixel mais interior da parte interior
    dt = ndi.distance_transform_edt(m & ~mv); yy, xx = np.unravel_index(dt.argmax(), dt.shape)
    r = 17 * K; dg.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(*TERRA, 235))
    dg.text((xx, yy), k, font=F, fill='white', anchor='mm')
    a_var = mv.sum() / S ** 2
    print(k, f'{x1 - x0}x{y1 - y0}px', f'varanda ≈ {a_var:.1f} m²')
geral.alpha_composite(Image.fromarray(tinta, 'RGBA')); geral.alpha_composite(cam)
geral.convert('RGB').save(f'{out}/piso-{piso:02d}-fracoes.jpg', quality=90)
