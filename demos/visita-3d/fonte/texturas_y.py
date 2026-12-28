"""texturas próprias da fração Y: python3 texturas_y.py <imagem P9176R do fabricante> <pasta tex>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = np.random.default_rng(7); src, dst = sys.argv[1:3]
# Aleluia Flow Stone Sand 45 x 90, ref. P9176R (imagem do fabricante): 1,8 x 1,8 m, peças ao alto como na planta, juntas de 2 mm
N = 2048; a = Image.open(src).convert('RGB').rotate(90, expand=True); o = Image.new('RGB', (N, N), (176, 165, 147)); k = 0
for i in range(4):
    for j in range(2):
        x0, x1, y0, y1 = i * N // 4, (i + 1) * N // 4, j * N // 2, (j + 1) * N // 2; t = a.resize((x1 - x0 - 2, y1 - y0 - 2), Image.LANCZOS)
        if (i + j) % 2: t = t.transpose(Image.ROTATE_180)
        if i % 4 in (1, 2): t = t.transpose(Image.FLIP_LEFT_RIGHT)
        t = Image.fromarray(np.clip(np.asarray(t, float) * (1 + R.uniform(-.018, .018)), 0, 255).astype('uint8')); o.paste(t, (x0 + 1, y0 + 1))
o.save(dst + '/flowstone_y.jpg', quality=92)
# quadro alto da sala, pousado no chão: composição abstrata original em areia, terracota e castanho, 120 x 184
W, H = 1360, 2085; q = Image.new('RGB', (W, H), (232, 222, 205))
def forma(pts, cor, op=1.0, b=2.2):
    global q
    P = []; n = len(pts)
    for i in range(n):                                            # Catmull-Rom fechada
        p = [np.array(pts[(i + d) % n], float) for d in (-1, 0, 1, 2)]
        for t in np.linspace(0, 1, 24, endpoint=False): P.append(tuple(.5 * (2 * p[1] + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t**3)))
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(P, fill=int(255 * op)); q = Image.composite(Image.new('RGB', (W, H), cor), q, m.filter(ImageFilter.GaussianBlur(b)))
forma([(-90, 1560), (300, 1430), (760, 1580), (1450, 1450), (1460, 2200), (-100, 2200)], (205, 180, 146))
forma([(520, 200), (930, 130), (1190, 380), (1150, 800), (800, 960), (500, 700)], (178, 118, 90))
forma([(120, 640), (470, 500), (760, 720), (740, 1180), (400, 1330), (90, 1060)], (216, 197, 168))
forma([(560, 900), (900, 800), (1130, 1010), (1040, 1330), (690, 1420), (480, 1180)], (120, 84, 60), .93)
forma([(820, 1290), (1120, 1230), (1290, 1430), (1190, 1700), (880, 1730), (740, 1520)], (232, 214, 186), .95)
forma([(190, 1370), (450, 1300), (640, 1480), (520, 1690), (240, 1660)], (160, 128, 96), .9)
d = ImageDraw.Draw(q); d.line([(150 + 6 * i, 620 - 210 * np.sin(i / 55) + 30 * np.sin(i / 15)) for i in range(180)], fill=(96, 66, 48), width=7, joint='curve')
g = lambda s: np.asarray(Image.fromarray((R.random((H // s + 2, W // s + 2)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC), float) / 255 - .5
y, x = np.mgrid[0:H, 0:W]; r = np.asarray(q, float) * (1 + .05 * g(90) + .05 * g(14) + .03 * g(3))[..., None] + (np.sin(x * 1.25) + np.sin(y * 1.25))[..., None] * 1.6
Image.fromarray(np.clip(r, 0, 255).astype('uint8')).save(dst + '/quadro_y.jpg', quality=92)
