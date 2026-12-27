#!/usr/bin/env python3
"""
Post "Brevemente" do Terrea: último fotograma do vídeo de entrada (monte de terra),
com BREVEMENTE por cima do nome, TERREA / ERMESINDE ao centro e a informação por baixo.

Uso: python3 tools/gerar-post-brevemente.py <video_origem> <pasta_fontes> <pasta_saida> [formato ...]
Formatos: quadrado (1080x1080), feed45 (1080x1350), stories (1080x1920)
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

INK, TERRACOTA = (59, 23, 8), (150, 92, 62)
LINHAS = ('Apartamentos T1 a T3', 'terrea.aslrealestate.pt')
# ficheiro, largura, altura, fração da largura do nome, centro vertical do nome
FORMATOS = {
    'quadrado': ('terrea-brevemente-1x1.jpg', 1080, 1080, 0.56, 0.235),
    'feed45':   ('terrea-brevemente-4x5.jpg', 1080, 1350, 0.62, 0.235),
    'stories':  ('terrea-brevemente-9x16.jpg', 1080, 1920, 0.70, 0.26),
}


def fotograma(src, W, H):
    vf = f'scale=-2:{H}:flags=lanczos,crop={W}:{H}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-sseof', '-0.05', '-i', src, '-frames:v', '1', '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3)).convert('RGBA')


def espacado(d, x, y, txt, font, ls, fill):
    for c in txt: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += font.getlength(c) + ls


def largura(txt, font, ls): return sum(font.getlength(c) for c in txt) + ls * (len(txt) - 1)


def camadas(W, H, tfrac, tcy, FD, topo='BREVEMENTE', linhas=LINHAS, einfo=1):
    """Devolve as camadas de texto (RGBA, tamanho total) — partilhadas pelo post e pelo vídeo."""
    MF, SF = FD + '/Marcellus.ttf', FD + '/InstrumentSans500.ttf'
    f100 = ImageFont.truetype(MF, 100); w100 = largura('TERREA', f100, 12)
    fs = int(W * tfrac / w100 * 100); F = ImageFont.truetype(MF, fs); ls = 0.12 * fs; k = fs / 173
    adv = [F.getlength(c) for c in 'TERREA']; tw = sum(adv) + ls * 5
    capH = F.getbbox('E')[3] - F.getbbox('E')[1]; base = H * tcy + capH / 2
    xs, x = [], (W - tw) / 2
    for a in adv: xs.append(x); x += a + ls
    novo_l = lambda: Image.new('RGBA', (W, H), (0, 0, 0, 0))

    def nome_l(cor, alfa, dy=0):
        L = novo_l(); d = ImageDraw.Draw(L)
        for c, xx in zip('TERREA', xs): d.text((xx, base + dy), c, font=F, fill=cor + (alfa,), anchor='ls')
        return L
    nome = nome_l(INK, 46, 18 * k).filter(ImageFilter.GaussianBlur(20 * k))
    nome.alpha_composite(nome_l((255, 236, 210), 89, 1 * k)); nome.alpha_composite(nome_l(INK, 255))
    # ERMESINDE com a largura dos dois R
    wR = xs[3] + adv[3] - xs[2]; s100 = ImageFont.truetype(SF, 100)
    sz = wR / (largura('ERMESINDE', s100, 0) / 100 + 0.32 * 8); SFn = ImageFont.truetype(SF, round(sz))
    scap = SFn.getbbox('E')[3] - SFn.getbbox('E')[1]; sb = base + 0.15 * fs + scap
    erm = novo_l(); espacado(ImageDraw.Draw(erm), xs[2], sb, 'ERMESINDE', SFn, 0.32 * sz, INK + (209,))
    # BREVEMENTE por cima do nome (mesma família, cor terracota)
    B = ImageFont.truetype(SF, round(sz * 1.32)); bls = 0.30 * sz * 1.32
    brev = novo_l(); espacado(ImageDraw.Draw(brev), (W - largura(topo, B, bls)) / 2, base - capH - 0.30 * fs, topo, B, bls, TERRACOTA + (255,))
    # informação por baixo de ERMESINDE, no mesmo estilo (maiúsculas espaçadas)
    isz = sz * 0.92 * einfo; I = ImageFont.truetype(SF, round(isz)); ils = 0.24 * isz; y = sb + 0.42 * fs * (1 + (einfo - 1) * .4)
    info = novo_l(); d = ImageDraw.Draw(info)
    for t in linhas:
        t = t.upper(); espacado(d, (W - largura(t, I, ils)) / 2, y, t, I, ils, INK + (220,)); y += fs * 0.24 * einfo
    return {'nome': nome, 'ermesinde': erm, 'brevemente': brev, 'info': info, 'k': k}


def gerar(src, FD, out, nome):
    fich, W, H, tfrac, tcy = FORMATOS[nome]
    img = fotograma(src, W, H); C = camadas(W, H, tfrac, tcy, FD)
    for n in ('nome', 'ermesinde', 'brevemente', 'info'): img.alpha_composite(C[n])
    p = os.path.join(out, fich); img.convert('RGB').save(p, quality=93); return p


if __name__ == '__main__':
    src, FD, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
    for n in (sys.argv[4:] or list(FORMATOS)): print('ok', gerar(src, FD, out, n))
