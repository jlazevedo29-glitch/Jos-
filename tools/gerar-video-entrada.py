#!/usr/bin/env python3
"""
Gera o vídeo de apresentação da entrada do Terrea em vários formatos.

Sequência: terra a cair (vídeo do site) -> "TERREA" (Marcellus) aparece ao centro
com fade suave (desfocado -> nítido) -> "ERMESINDE" (Instrument Sans) por baixo,
com a largura dos dois R -> plano final parado.

Uso:
  python3 tools/gerar-video-entrada.py <video_origem> <pasta_fontes> <pasta_saida> [formato ...]

Formatos: horizontal, horizontal-loop, vertical, feed45, quadrado (por omissão: todos)
Fontes necessárias na pasta: Marcellus.ttf, InstrumentSans500.ttf (Google Fonts)
Requer: ffmpeg (libx264), Pillow, numpy.
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, SPEED, DUR = 24, 1.15, 10.0
T0 = 3.9 / SPEED            # momento em que o nome começa a aparecer (igual ao site)

# nome, largura, altura, fração da largura ocupada pelo nome, centro vertical do nome, fade final
FORMATOS = {
    'horizontal':      ('terrea-entrada-1080p.mp4',      1920, 1080, 0.484, 0.32, True),
    'horizontal-loop': ('terrea-entrada-1080p-loop.mp4', 1920, 1080, 0.484, 0.32, False),
    'vertical':        ('terrea-reels-9x16.mp4',         1080, 1920, 0.80, 0.335, True),
    'feed45':          ('terrea-feed-4x5.mp4',           1080, 1350, 0.72, 0.30, True),
    'quadrado':        ('terrea-feed-1x1.mp4',           1080, 1080, 0.66, 0.29, True),
}
INK = (59, 23, 8)


def camadas(W, H, tfrac, tcy, FD):
    k = W / 1440
    txt, ls_em = 'TERREA', 0.12
    f100 = ImageFont.truetype(FD + '/Marcellus.ttf', 100)
    w100 = sum(f100.getlength(c) for c in txt) + ls_em * 100 * (len(txt) - 1)
    fs = int(W * tfrac / w100 * 100)
    k = max(k, fs / 173)                  # escala de sombras/deslocações relativa ao site
    F = ImageFont.truetype(FD + '/Marcellus.ttf', fs); ls = ls_em * fs
    adv = [F.getlength(c) for c in txt]; tw = sum(adv) + ls * (len(txt) - 1)
    asc, desc = F.getmetrics(); top = H * tcy - fs / 2; base = top + (fs - (asc + desc)) / 2 + asc
    xs, x = [], (W - tw) / 2
    for a in adv: xs.append(x); x += a + ls

    def texto(cor, alfa, dy=0):
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for c, xx in zip(txt, xs): d.text((xx, base + dy), c, font=F, fill=cor + (alfa,), anchor='ls')
        return L
    title = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    title = Image.alpha_composite(title, texto(INK, int(255 * .18), 18 * k).filter(ImageFilter.GaussianBlur(20 * k)))
    title = Image.alpha_composite(title, texto((255, 236, 210), int(255 * .35), 1 * k))
    title = Image.alpha_composite(title, texto(INK, 255))
    # ERMESINDE com a largura exata dos dois R
    SF, sub_txt, SLS = FD + '/InstrumentSans500.ttf', 'ERMESINDE', 0.32
    rx0 = xs[2]; wR = xs[3] + adv[3] - rx0
    s100 = ImageFont.truetype(SF, 100)
    sz = wR / (sum(s100.getlength(c) for c in sub_txt) / 100 + SLS * (len(sub_txt) - 1))
    SFn = ImageFont.truetype(SF, max(8, round(sz)))
    bb = SFn.getbbox('E'); sbase = base + 0.121 * fs + (bb[3] - bb[1])
    sub = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sub); x = rx0
    for c in sub_txt: d.text((x, sbase), c, font=SFn, fill=INK + (255,), anchor='ls'); x += SFn.getlength(c) + SLS * sz
    tb = title.getbbox(); pad = int(60 * k)
    box = (max(0, tb[0] - pad), max(0, tb[1] - pad), min(W, tb[2] + pad), min(H, tb[3] + pad))
    sbb = sub.getbbox()
    return title.crop(box), ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), sub.crop(sbb), sbb, k


eo = lambda x: 1 - (1 - max(0, min(1, x))) ** 3
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, x)))


def com_alfa(L, a):
    al = np.asarray(L).copy(); al[..., 3] = (al[..., 3] * a).astype(np.uint8); return Image.fromarray(al)


def compor(frame, t, tcrop, cen, scrop, sbb, k):
    img = Image.fromarray(frame).convert('RGBA')
    p = t - T0
    if p > 0:
        a = ease(p / 2.0); blur = 10 * k * (1 - ease(p / 2.0)); sc = 1 + 0.035 * (1 - eo(p / 2.8))
        L = tcrop
        if sc > 1.0005: L = L.resize((round(L.width * sc), round(L.height * sc)), Image.LANCZOS)
        if blur > 0.3: L = L.filter(ImageFilter.GaussianBlur(blur))
        if a < 1: L = com_alfa(L, a)
        img.alpha_composite(L, (round(cen[0] - L.width / 2), round(cen[1] - L.height / 2)))
    ps = t - (T0 + 0.7)
    if ps > 0:
        img.alpha_composite(com_alfa(scrop, 0.82 * ease(ps / 1.6)), (sbb[0], round(sbb[1] + 8 * k * (1 - eo(ps / 1.8)))))
    return np.asarray(img.convert('RGB'))


def gerar(src, FD, outdir, nome):
    fich, W, H, tfrac, tcy, fade = FORMATOS[nome]
    out = os.path.join(outdir, fich)
    tcrop, cen, scrop, sbb, k = camadas(W, H, tfrac, tcy, FD)
    # reenquadramento: escala pela altura e recorte central (o monte fica ao centro)
    vf = f'setpts=PTS/{SPEED},fps={FPS},scale=-2:{H}:flags=lanczos,crop={W}:{H}'
    if W / H > 16 / 9: vf = f'setpts=PTS/{SPEED},fps={FPS},scale={W}:-2:flags=lanczos,crop={W}:{H}'
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    filtros = 'noise=alls=3:allf=t' + (f',fade=t=in:st=0:d=0.4,fade=t=out:st={DUR - 1.0}:d=1.0' if fade else '')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-vf', filtros, '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p',
                            '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    last, capa = None, None
    for i in range(int(DUR * FPS)):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        fr = compor(last, i / FPS, tcrop, cen, scrop, sbb, k)
        if i == int(7.5 * FPS): capa = fr
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait(); dec.kill()
    if not fich.endswith('-loop.mp4'):
        Image.fromarray(capa).save(out[:-4] + '-capa.jpg', quality=92)
    return out


if __name__ == '__main__':
    src, FD, outdir = sys.argv[1:4]
    os.makedirs(outdir, exist_ok=True)
    for n in (sys.argv[4:] or list(FORMATOS)):
        print('ok', gerar(src, FD, outdir, n))
