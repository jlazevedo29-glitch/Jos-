#!/usr/bin/env python3
"""
Gera a foto de perfil do Terrea para redes sociais: "TERREA" (Marcellus) e
"ERMESINDE" (Instrument Sans Medium) com a largura dos dois R, como no site e no vídeo.

Uso: python3 tools/gerar-foto-perfil.py <pasta_fontes> <pasta_saida> [variante ...]
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
AREIA, TERRA = (220, 195, 169), (59, 23, 8)
CASTANHO_CLARO = (140, 88, 56)     # tom da terra do vídeo (topo do monte)
CREME = (241, 228, 208)
VARIANTES = {'areia': (AREIA, TERRA, 0.82), 'terra': (TERRA, CREME, 0.88),
             'castanho-claro': (CASTANHO_CLARO, CREME, 0.90)}
# tamanhos: 2160/1080 (máximo/Instagram), 800 (Facebook), 400 (LinkedIn/X), 320, 180 (favicon/app), 110 (miniatura)
TAMANHOS = (2160, 1080, 800, 400, 320, 180, 110)
S = 2160            # desenho a 2x e redução final para máxima nitidez
TFRAC = 0.74        # largura do nome em relação ao lado (cabe no círculo do perfil)


def grao(img, forca):
    rng = np.random.default_rng(29)
    a = np.asarray(img).astype(np.float32)
    n = rng.normal(0, 1, (img.height // 2, img.width // 2)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize(img.size, Image.BILINEAR)).astype(np.float32) - 128
    return Image.fromarray((a + n[..., None] * forca).clip(0, 255).astype(np.uint8))


def desenhar(bg, ink, sub_alpha):
    img = Image.new('RGB', (S, S), bg)
    # vinheta muito suave para dar profundidade
    yy, xx = np.mgrid[0:S, 0:S] / S - 0.5
    v = 1 - 0.10 * np.clip((np.sqrt(xx ** 2 + yy ** 2) / 0.7) ** 2, 0, 1)
    img = Image.fromarray((np.asarray(img).astype(np.float32) * v[..., None]).clip(0, 255).astype(np.uint8))
    img = grao(img, 0.05 if bg == AREIA else 0.07)

    txt, ls_em = 'TERREA', 0.12
    f100 = ImageFont.truetype(FD + '/Marcellus.ttf', 100)
    w100 = sum(f100.getlength(c) for c in txt) + ls_em * 100 * 5
    fs = int(S * TFRAC / w100 * 100); F = ImageFont.truetype(FD + '/Marcellus.ttf', fs); ls = ls_em * fs
    adv = [F.getlength(c) for c in txt]; tw = sum(adv) + ls * 5
    capH = F.getbbox('E')[3] - F.getbbox('E')[1]
    # ERMESINDE com a largura dos dois R
    SF, sub_txt, SLS = FD + '/InstrumentSans500.ttf', 'ERMESINDE', 0.32
    xs, x = [], (S - tw) / 2
    for a in adv: xs.append(x); x += a + ls
    wR = xs[3] + adv[3] - xs[2]
    s100 = ImageFont.truetype(SF, 100)
    sz = wR / (sum(s100.getlength(c) for c in sub_txt) / 100 + SLS * 8)
    SFn = ImageFont.truetype(SF, round(sz)); scap = SFn.getbbox('E')[3] - SFn.getbbox('E')[1]
    gap = 0.121 * fs
    bloco = capH + gap + scap                      # centra o conjunto nome + local
    base = (S - bloco) / 2 + capH
    L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for c, xx_ in zip(txt, xs): d.text((xx_, base), c, font=F, fill=ink + (255,), anchor='ls')
    x = xs[2]; sb = base + gap + scap
    for c in sub_txt: d.text((x, sb), c, font=SFn, fill=ink + (int(255 * sub_alpha),), anchor='ls'); x += SFn.getlength(c) + SLS * sz
    img = img.convert('RGBA'); img.alpha_composite(L)
    return img.convert('RGB')


escolha = sys.argv[3:] or list(VARIANTES)
for nome in escolha:
    bg, ink, sa = VARIANTES[nome]
    im = desenhar(bg, ink, sa)
    for t in TAMANHOS:
        (im if t == S else im.resize((t, t), Image.LANCZOS)).save(f'{OUT}/terrea-perfil-{nome}-{t}.png', optimize=True)
    print('ok', nome)
