#!/usr/bin/env python3
"""
Vídeo "Brevemente" do Terrea para Reels / TikTok / Stories (1080x1920).

Sequência: terra a cair (vídeo do site) -> TERREA aparece (desfocado -> nítido)
-> ERMESINDE -> BREVEMENTE (por cima) -> informação -> plano final parado e fade.
O texto é o mesmo do post (tools/gerar-post-brevemente.py).

Uso: python3 tools/gerar-video-brevemente.py <video_origem> <pasta_fontes> <pasta_saida> [formato ...]
Formatos: stories (9:16, por omissão), feed45, quadrado
"""
import importlib.util, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

aqui = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('post', os.path.join(aqui, 'gerar-post-brevemente.py'))
post = importlib.util.module_from_spec(spec); spec.loader.exec_module(post)

FPS, SPEED, DUR = 24, 1.15, 11.0
T0 = 3.9 / SPEED                     # igual ao site e ao vídeo de entrada
ATRASOS = {'ermesinde': 0.7, 'brevemente': 1.4, 'info': 2.1}
SAIDAS = {'stories': 'terrea-brevemente-reels-9x16.mp4', 'feed45': 'terrea-brevemente-4x5.mp4',
          'quadrado': 'terrea-brevemente-1x1.mp4'}

eo = lambda x: 1 - (1 - max(0, min(1, x))) ** 3
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, x)))


def recorte(L, pad):
    b = L.getbbox(); b = (max(0, b[0] - pad), max(0, b[1] - pad), min(L.width, b[2] + pad), min(L.height, b[3] + pad))
    return L.crop(b), b


def com_alfa(L, a):
    al = np.asarray(L).copy(); al[..., 3] = (al[..., 3] * a).astype(np.uint8); return Image.fromarray(al)


def gerar(src, FD, outdir, nome):
    _, W, H, tfrac, tcy = post.FORMATOS[nome]
    C = post.camadas(W, H, tfrac, tcy, FD); k = C['k']
    ncrop, nb = recorte(C['nome'], int(60 * k)); cen = ((nb[0] + nb[2]) / 2, (nb[1] + nb[3]) / 2)
    outras = {n: recorte(C[n], 4) for n in ATRASOS}
    out = os.path.join(outdir, SAIDAS[nome])
    vf = f'setpts=PTS/{SPEED},fps={FPS},scale=-2:{H}:flags=lanczos,crop={W}:{H}'
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-vf', f'noise=alls=3:allf=t,fade=t=in:st=0:d=0.4,fade=t=out:st={DUR - 1.0}:d=1.0',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out],
                           stdin=subprocess.PIPE)
    last = None
    for i in range(int(DUR * FPS)):
        t = i / FPS
        buf = dec.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        img = Image.fromarray(last).convert('RGBA')
        p = t - T0
        if p > 0:                                   # nome: desfocado -> nítido, ligeira redução de escala
            a = ease(p / 2.0); blur = 10 * k * (1 - a); sc = 1 + 0.035 * (1 - eo(p / 2.8)); L = ncrop
            if sc > 1.0005: L = L.resize((round(L.width * sc), round(L.height * sc)), Image.LANCZOS)
            if blur > 0.3: L = L.filter(ImageFilter.GaussianBlur(blur))
            if a < 1: L = com_alfa(L, a)
            img.alpha_composite(L, (round(cen[0] - L.width / 2), round(cen[1] - L.height / 2)))
        for n, atraso in ATRASOS.items():           # restantes linhas: fade e pequena subida
            ps = p - atraso
            if ps > 0:
                L, b = outras[n]; a = ease(ps / 1.6)
                img.alpha_composite(com_alfa(L, a) if a < 1 else L, (b[0], round(b[1] + 8 * k * (1 - eo(ps / 1.8)))))
        enc.stdin.write(np.asarray(img.convert('RGB')).tobytes())
    enc.stdin.close(); enc.wait(); dec.kill()
    return out


if __name__ == '__main__':
    src, FD, outdir = sys.argv[1:4]; os.makedirs(outdir, exist_ok=True)
    for n in (sys.argv[4:] or ['stories']): print('ok', gerar(src, FD, outdir, n))
