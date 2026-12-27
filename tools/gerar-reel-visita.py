#!/usr/bin/env python3
"""
Reel e Story "Visita virtual" do Terrea (1080x1920, 24 fps, sem som), a partir dos planos gravados com tools/gravar-visita.js.
Fecho igual ao "Brevemente": monte de terra + TERREA / ERMESINDE (tools/gerar-post-brevemente.py).

Uso: python3 tools/gerar-reel-visita.py <pasta_planos> <video_origem> <pasta_saida> [reel|story ...]
"""
import importlib.util, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
aqui = os.path.dirname(os.path.abspath(__file__)); FONTES = os.path.join(aqui, '../docs/fontes')
spec = importlib.util.spec_from_file_location('post', os.path.join(aqui, 'gerar-post-brevemente.py')); post = importlib.util.module_from_spec(spec); spec.loader.exec_module(post)
W, H, FPS, INK, CREME, ACC = 1080, 1920, 24, (59, 23, 8), (255, 246, 232), (168, 97, 63)
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, x)))
# plano, segundos, fusão com o anterior (s), texto, cor, toque (segundo, x, y)
REEL = [('entrada', 3.2, 0, ('Entre.', 'A casa ainda não existe.'), INK, None), ('sala', 3.4, .3, ('Ande por', 'cada divisão'), INK, None),
        ('cozinha', 3.4, .3, ('Toque e veja', 'os acabamentos'), INK, (1.0, .5, .5)), ('dia', 2.4, .3, ('De dia', ''), INK, (1.65, .5, .697)),
        ('noite', 3.0, .6, ('De dia', 'e de noite'), CREME, None), ('quarto', 2.2, .3, None, CREME, None), ('fecho', 3.4, .5, ('VISITA VIRTUAL', ('T1 em 3D', 'Link na bio')), INK, None)]
STORY = [('entrada', 3.2, 0, ('Entre.', 'A casa ainda não existe.'), INK, None), ('dia', 2.4, .3, ('De dia', ''), INK, (1.65, .5, .697)), ('noite', 3.0, .6, ('De dia', 'e de noite'), CREME, None),
         ('fecho', 5.0, .5, ('VISITA VIRTUAL', ('T1 em 3D', 'Toque no link')), INK, None)]
FN = ImageFont.truetype(FONTES + '/InstrumentSans-Medium.ttf', 28)


def texto(linhas, cor):
    """duas linhas centradas no teto da divisão, fora da zona ocupada pelo Instagram"""
    L = Image.new('RGBA', (W, 460), (0, 0, 0, 0)); som = Image.new('RGBA', L.size, (0, 0, 0, 0)); halo = (255, 244, 226) if cor == INK else (30, 14, 6)
    F = ImageFont.truetype(FONTES + '/Marcellus-Regular.ttf', next(z for z in range(100, 20, -2) if max(ImageFont.truetype(FONTES + '/Marcellus-Regular.ttf', z).getlength(t) for t in linhas) <= 850))
    for i, t in enumerate(linhas):
        for D, c in ((som, halo + (190,)), (L, cor + (255,))): ImageDraw.Draw(D).text((W / 2, 130 + i * 112), t, font=F, fill=c, anchor='ms')
    s = som.filter(ImageFilter.GaussianBlur(26)); s.alpha_composite(L); return s


def nota():
    L = Image.new('RGBA', (W, 80), (0, 0, 0, 0)); t = 'Imagens ilustrativas · Fração J, T1'
    ImageDraw.Draw(L).text((W / 2, 50), t, font=FN, fill=(40, 22, 10, 255), anchor='ms'); L = L.filter(ImageFilter.GaussianBlur(5)); L.alpha_composite(L.copy()); L.alpha_composite(L.copy())
    ImageDraw.Draw(L).text((W / 2, 50), t, font=FN, fill=(255, 250, 242, 255), anchor='ms'); return L


NOTA = nota()


def alfa(L, a):
    if a >= 1: return L
    A = np.asarray(L).copy(); A[..., 3] = (A[..., 3] * a).astype(np.uint8); return Image.fromarray(A)


def dedo(img, p, cx, cy):
    """toque: ponto que carrega e onda que abre"""
    if not -.35 < p < .55: return
    L = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    r = 58 - 14 * ease((p + .35) / .35) if p < 0 else 44; a = ease((p + .35) / .2) * (1 - ease((p - .15) / .3)); d.ellipse((200 - r, 200 - r, 200 + r, 200 + r), fill=(255, 255, 255, int(150 * a)), outline=(255, 255, 255, int(255 * a)), width=5)
    if p > 0: q = 44 + 110 * ease(p / .5); d.ellipse((200 - q, 200 - q, 200 + q, 200 + q), outline=ACC + (int(230 * (1 - p / .55)),), width=6)
    img.alpha_composite(L, (round(cx * W - 200), round(cy * H - 200)))


def gerar(planos, origem, saida, nome, ED):
    fundo = post.fotograma(origem, W, H); topo, info = ED[-1][3]
    with tempfile.TemporaryDirectory() as t:                       # nomes que o gerador do post espera
        for a, b in (('Marcellus.ttf', 'Marcellus-Regular.ttf'), ('InstrumentSans500.ttf', 'InstrumentSans-Medium.ttf')): os.symlink(os.path.abspath(f'{FONTES}/{b}'), f'{t}/{a}')
        C = post.camadas(W, H, .70, .26, t, topo, info)
    def quadro(k, s):
        """plano k no segundo s, já com textos"""
        n, dur, fus, tx, cor, tq = ED[k]
        if n == 'fecho':
            img = fundo.copy()
            for c, at in (('nome', .15), ('ermesinde', .5), ('brevemente', .7), ('info', 1.0)): img.alpha_composite(alfa(C[c], ease((s - at) / .6)))
            return img
        img = Image.open(f'{planos}/{n}_{min(round(s * FPS), cont[n] - 1):04d}.jpg').convert('RGBA')
        if tx:
            ent = 1 if n == 'noite' else ease((s - fus - .05) / .4); sai = 1 if n == 'dia' else 1 - ease((s - dur + .3) / .28); img.alpha_composite(alfa(T[k], ent * sai), (0, 290))
        if n != 'cozinha': img.alpha_composite(NOTA, (0, H - 470))
        if tq: dedo(img, s - tq[0], *tq[1:])
        return img
    cont = {n: len([f for f in os.listdir(planos) if f.startswith(n + '_')]) for n, *_ in ED}; T = {k: texto(e[3], e[4]) for k, e in enumerate(ED) if e[3] and e[0] != 'fecho'}
    ini, t = [], 0
    for n, dur, fus, *_ in ED: t -= fus; ini.append(t); t += dur
    out = f'{saida}/terrea-visita-virtual-{nome}-9x16.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(round(t * FPS)):
        s = i / FPS; k = max(j for j in range(len(ED)) if ini[j] <= s + 1e-6); img = quadro(k, s - ini[k])
        if k and s - ini[k] < ED[k][2]: img = Image.blend(quadro(k - 1, min(s - ini[k - 1], ED[k - 1][1] - 1 / FPS)), img, ease((s - ini[k]) / ED[k][2]))
        enc.stdin.write(img.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait(); print('ok', out, round(t, 2), 's')


if __name__ == '__main__':
    pl, org, sai = sys.argv[1:4]; os.makedirs(sai, exist_ok=True)
    for n in sys.argv[4:] or ['reel', 'story']: gerar(pl, org, sai, n, {'reel': REEL, 'story': STORY}[n])
