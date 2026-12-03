#!/usr/bin/env python3
"""
Divide uma planta humanizada de piso (imagem) em frações.

A imagem é registada no DWG do piso (escala e posição medidas pelas paredes; ver o relatório),
e cada fração é recortada com o seu contorno real (o mesmo das plantas do site).

Uso: python3 tools/recortar-humanizada.py <imagem> <pasta_json_dwg> <site/index.html> <piso> <pasta_saida> <s> <tx> <ty> <cx> <cy>
  s, tx, ty: px por metro e posição do centro (cx, cy) do DWG na imagem (y da imagem para baixo).
"""
import importlib.util, json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from shapely.geometry import Polygon

aqui = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('g', os.path.join(aqui, 'gerar-plantas-site.py'))
g = importlib.util.module_from_spec(spec); argv = sys.argv; sys.argv = ['x', 'a', 'b', 'c']; spec.loader.exec_module(g); sys.argv = argv

img_p, pasta, html, piso, out = sys.argv[1:6]; s, tx, ty, cx, cy = map(float, sys.argv[6:11]); piso = int(piso)
os.makedirs(out, exist_ok=True)
im = Image.open(img_p).convert('RGB'); W, H = im.size
def px(x, y): return (tx + s * (x - cx), ty - s * (y - cy))

U = [u for u in json.loads(re.search(r'const UNITS=(\[.*?\]);\n', open(html, encoding='utf-8').read(), re.S).group(1)) if u['piso'] == piso]
lin = g.carregar_piso(pasta, piso)[0]
F = ImageFont.truetype(os.path.join(aqui, '..', 'docs', 'fontes', 'InstrumentSans-Medium.ttf'), 22)
geral = im.copy().convert('RGBA'); cam = Image.new('RGBA', im.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(cam)
ESC = 3                                       # ampliação dos recortes (a imagem original tem ~22 px/m)
for u in U:
    d = g.afinar(u, lin)
    pol = Polygon([g.ifc2dwg(p, d) for p in u['poly']]).buffer(0).buffer(0.25, join_style=2)
    pts = [px(*q) for q in pol.exterior.coords]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; m = 12
    x0, y0, x1, y1 = max(0, int(min(xs)) - m), max(0, int(min(ys)) - m), min(W, int(max(xs)) + m), min(H, int(max(ys)) + m)
    # máscara suave à escala ampliada
    big = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * ESC, (y1 - y0) * ESC), Image.LANCZOS)
    mk = Image.new('L', big.size, 0)
    ImageDraw.Draw(mk).polygon([((x - x0) * ESC, (y - y0) * ESC) for x, y in pts], fill=255)
    mk = mk.filter(ImageFilter.GaussianBlur(1.2))
    rgba = big.convert('RGBA'); rgba.putalpha(mk)
    rgba.save(f'{out}/fracao-{u["id"]}.png', optimize=True)
    branco = Image.new('RGB', big.size, (255, 255, 255)); branco.paste(big, (0, 0), mk)
    branco.save(f'{out}/fracao-{u["id"]}.jpg', quality=92)
    # vista geral: contorno e letra
    dg.line(pts + [pts[0]], fill=(168, 97, 63, 255), width=3)
    c = pol.representative_point(); cxp, cyp = px(c.x, c.y)
    dg.ellipse((cxp - 17, cyp - 17, cxp + 17, cyp + 17), fill=(168, 97, 63, 235))
    dg.text((cxp, cyp), u['id'], font=F, fill='white', anchor='mm')
    print(u['id'], u['tipo'], f'{x1 - x0}x{y1 - y0}px original -> {big.size[0]}x{big.size[1]}px')
geral.alpha_composite(cam); geral.convert('RGB').save(f'{out}/piso-{piso:02d}-fracoes.jpg', quality=92)
