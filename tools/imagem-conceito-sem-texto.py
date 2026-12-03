#!/usr/bin/env python3
"""
Imagem de conceito do Terrea sem letras, em alta resolução.

O fotograma com o nome (TERREA / ERMESINDE) é o último plano do vídeo de entrada; o mesmo plano
sem texto existe no site (site/assets/last-*.jpg, 1280x720). As letras estão sobre o fundo liso,
por isso a zona do texto (e as partículas a cair) é substituída pelo fundo limpo, com transição
suave e acerto de cor; a terra mantém-se da imagem de 1920x1080.

Uso: python3 tools/imagem-conceito-sem-texto.py <imagem_com_texto> <fundo_limpo> <saida_sem_extensao>
Gera <saida>-1920x1080.jpg, <saida>-2560x1440.jpg, <saida>-3840x2160.jpg e .webp (site).
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

src, limpo, out = sys.argv[1:4]
A = Image.open(src).convert('RGB'); W, H = A.size
a = np.asarray(A).astype(np.float32)
b = np.asarray(Image.open(limpo).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)

# 1. máscara: onde as duas imagens diferem acima do monte (letras, sombra das letras, partículas)
d = np.abs(a - b).mean(2)
ceu = np.zeros((H, W), bool); ceu[: int(H * 0.47)] = True          # o monte começa a ~47% da altura
m = (ndi.gaussian_filter(d, 1.5) > 6) & ceu
m = ndi.binary_dilation(m, iterations=10)
# zona do nome inteira (com sombra), mesmo onde a diferença é pequena
m[int(H * .22):int(H * .46), int(W * .24):int(W * .76)] = True
m &= ceu
alpha = ndi.gaussian_filter(m.astype(np.float32), 14)
alpha[int(H * .47):] = 0                                            # nunca mexer na terra
alpha = np.clip(alpha * 1.6, 0, 1)[..., None]

# 2. acerto de cor do fundo limpo (pequena diferença de grading entre os dois ficheiros)
anel = ndi.binary_dilation(m, iterations=25) & ~m & ceu
for c in range(3):
    b[..., c] += (a[..., c][anel].mean() - b[..., c][anel].mean())

# 3. o fundo limpo vem de 720p: ruído fino igual ao da imagem original para não parecer "liso demais"
rng = np.random.default_rng(7)
grao = a - ndi.gaussian_filter(a, (1.2, 1.2, 0))
sd = grao[anel].std()
b += rng.normal(0, sd, b.shape).astype(np.float32)

r = a * (1 - alpha) + b * alpha

# 4. fundo sem blocos de compressão: o fundo é um degradê liso, por isso alisa-se (fora da terra)
#    e repõe-se um grão fino uniforme
lum = ndi.gaussian_filter(r.mean(2), 3)
ref = np.median(lum[: int(H * .3)])
terra = ndi.binary_dilation(lum < ref - 12, iterations=6); terra[int(H * .5):] = True
fundo = ndi.gaussian_filter((~terra).astype(np.float32), 6)[..., None]
liso = ndi.gaussian_filter(r, (7, 7, 0)) + rng.normal(0, sd * 0.8, r.shape).astype(np.float32)
r = np.clip(r * (1 - fundo) + liso * fundo, 0, 255).astype(np.uint8)
R = Image.fromarray(r)
R.save(f'{out}-1920x1080.jpg', quality=95, subsampling=0)

# 5. ampliações: Lanczos + nitidez suave (só realça o detalhe existente)
for w, h in ((2560, 1440), (3840, 2160)):
    up = R.resize((w, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2.0 * w / 1920, percent=60, threshold=2))
    up.save(f'{out}-{w}x{h}.jpg', quality=93, subsampling=0)
    if w == 2560: up.save(f'{out}-{w}x{h}.webp', quality=88, method=6)
print('ok')
