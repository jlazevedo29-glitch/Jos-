#!/usr/bin/env python3
"""
Motor de plantas humanizadas (vista de cima, estilo "render 2D"):
texturas procedimentais (madeira, cerâmico, pedra), paredes, vãos, portas,
mobiliário com sombras suaves e vegetação. Coordenadas em metros.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

class Planta:
    def __init__(self, larg_m, alt_m, ppm=240, margem=0.9, seed=7):
        self.ppm, self.mg = ppm, margem
        self.W, self.H = int((larg_m + 2 * margem) * ppm), int((alt_m + 2 * margem) * ppm)
        self.rng = random.Random(seed); self.nrng = np.random.default_rng(seed)
        self.img = Image.new('RGBA', (self.W, self.H), (0, 0, 0, 255))
        self.sombra = Image.new('L', (self.W, self.H), 0)        # sombras dos móveis
        self.mov = Image.new('RGBA', (self.W, self.H), (0, 0, 0, 0))
        self.paredes = Image.new('L', (self.W, self.H), 0)
        self.extra = Image.new('RGBA', (self.W, self.H), (0, 0, 0, 0))  # portas, janelas

    # --- conversões
    def p(self, x, y): return ((x + self.mg) * self.ppm, (y + self.mg) * self.ppm)
    def box(self, x0, y0, x1, y1):
        a, b = self.p(x0, y0), self.p(x1, y1); return (a[0], a[1], b[0], b[1])
    def s(self, m): return m * self.ppm

    # --- texturas
    def _ruido(self, w, h, escala_x, escala_y, forca):
        n = self.nrng.normal(0, 1, (max(2, int(h / escala_y)), max(2, int(w / escala_x)))).astype(np.float32)
        im = Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        return (np.asarray(im).astype(np.float32) - 128) / 40 * forca

    def madeira(self, base=(198, 150, 102), larg_tabua=0.19, horizontal=True):
        W, H = self.W, self.H
        if not horizontal: W, H = H, W
        a = np.zeros((H, W, 3), np.float32) + np.array(base, np.float32)
        th = self.s(larg_tabua); y = 0
        while y < H:
            x = -self.rng.uniform(0, self.s(1.5))
            while x < W:
                L = self.s(self.rng.uniform(1.1, 2.2)); d = self.rng.uniform(-9, 9)
                tint = np.array([d, d * 0.85, d * 0.7])
                y0, y1, x0, x1 = int(y), int(min(H, y + th)), int(max(0, x)), int(min(W, x + L))
                a[y0:y1, x0:x1] += tint
                a[y0:y0 + 2, x0:x1] -= 22; a[y0:y1, x0:x0 + 2] -= 18     # juntas
                x += L
            y += th
        grao = self._ruido(W, H, 90, 2.2, 6) + self._ruido(W, H, 14, 1.2, 3)
        a += grao[..., None] * np.array([1, 0.85, 0.7])
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        return im if horizontal else im.transpose(Image.ROTATE_90)

    def ceramico(self, base=(224, 221, 214), lado=0.6, junta=(196, 192, 184)):
        a = np.zeros((self.H, self.W, 3), np.float32) + np.array(base, np.float32)
        t = self.s(lado)
        for j in range(int(self.H / t) + 1):
            for i in range(int(self.W / t) + 1):
                a[int(j * t):int((j + 1) * t), int(i * t):int((i + 1) * t)] += self.rng.uniform(-5, 5)
        a += self._ruido(self.W, self.H, 6, 6, 3)[..., None]
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for j in range(int(self.H / t) + 1): d.line((0, j * t, self.W, j * t), fill=junta, width=3)
        for i in range(int(self.W / t) + 1): d.line((i * t, 0, i * t, self.H), fill=junta, width=3)
        return im

    def pedra(self, base=(226, 210, 186), lado=(0.9, 0.6)):
        a = np.zeros((self.H, self.W, 3), np.float32) + np.array(base, np.float32)
        a += self._ruido(self.W, self.H, 3, 3, 7)[..., None] + self._ruido(self.W, self.H, 60, 60, 6)[..., None]
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        tw, th = self.s(lado[0]), self.s(lado[1])
        for j in range(int(self.H / th) + 1):
            d.line((0, j * th, self.W, j * th), fill=(205, 186, 160), width=3); off = (j % 2) * tw / 2
            for i in range(int(self.W / tw) + 2): d.line((i * tw + off, j * th, i * tw + off, (j + 1) * th), fill=(205, 186, 160), width=3)
        return im

    def pavimento(self, textura, rect):
        m = Image.new('L', (self.W, self.H), 0); ImageDraw.Draw(m).rectangle(self.box(*rect), fill=255)
        self.img.paste(textura, (0, 0), m)

    # --- paredes e vãos
    def parede(self, x0, y0, x1, y1, esp):
        h = esp / 2; d = ImageDraw.Draw(self.paredes)
        if abs(y0 - y1) < 1e-6: d.rectangle(self.box(min(x0, x1) - h, y0 - h, max(x0, x1) + h, y0 + h), fill=255)
        else: d.rectangle(self.box(x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h), fill=255)

    def parede_com_vaos(self, x0, y0, x1, y1, esp, vaos=()):
        """vaos: lista de (inicio, fim) ao longo da parede."""
        hor = abs(y0 - y1) < 1e-6; a, b = (x0, x1) if hor else (y0, y1); cur = a
        for v0, v1 in sorted(vaos):
            if v0 > cur: self.parede(*((cur, y0, v0, y0) if hor else (x0, cur, x0, v0)), esp)
            cur = v1
        if cur < b: self.parede(*((cur, y0, b, y0) if hor else (x0, cur, x0, b)), esp)

    def janela(self, x0, y0, x1, y1, esp):
        d = ImageDraw.Draw(self.extra); h = esp / 2
        bx = self.box(x0, y0 - h, x1, y0 + h) if abs(y0 - y1) < 1e-6 else self.box(x0 - h, y0, x0 + h, y1)
        d.rectangle(bx, fill=(236, 240, 242, 255), outline=(70, 74, 78, 255), width=3)
        if abs(y0 - y1) < 1e-6: d.line((bx[0], (bx[1] + bx[3]) / 2, bx[2], (bx[1] + bx[3]) / 2), fill=(120, 140, 150, 255), width=3)
        else: d.line(((bx[0] + bx[2]) / 2, bx[1], (bx[0] + bx[2]) / 2, bx[3]), fill=(120, 140, 150, 255), width=3)

    def porta(self, cx, cy, larg, ang0):
        """Porta de batente: dobradiça em (cx,cy), folha a abrir a partir do ângulo ang0 (graus) 90º."""
        d = ImageDraw.Draw(self.extra); r = self.s(larg); c = self.p(cx, cy)
        d.arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), ang0, ang0 + 90, fill=(90, 90, 90, 200), width=3)
        a = math.radians(ang0 + 90)
        d.line((c[0], c[1], c[0] + r * math.cos(a), c[1] + r * math.sin(a)), fill=(60, 60, 60, 255), width=7)

    # --- mobiliário
    def _rr(self, rect, raio, fill, outline=None, w=3, sombra=True, alt=0.06):
        d = ImageDraw.Draw(self.mov); b = self.box(*rect)
        if sombra:
            o = self.s(alt); ImageDraw.Draw(self.sombra).rounded_rectangle((b[0] + o * .6, b[1] + o, b[2] + o * .6, b[3] + o), self.s(raio), fill=150)
        d.rounded_rectangle(b, self.s(raio), fill=fill, outline=outline, width=w)

    def _circ(self, cx, cy, r, fill, outline=None, w=3, sombra=True, alt=0.06):
        c = self.p(cx, cy); R = self.s(r)
        if sombra:
            o = self.s(alt); ImageDraw.Draw(self.sombra).ellipse((c[0] - R + o * .6, c[1] - R + o, c[0] + R + o * .6, c[1] + R + o), fill=150)
        ImageDraw.Draw(self.mov).ellipse((c[0] - R, c[1] - R, c[0] + R, c[1] + R), fill=fill, outline=outline, width=w)

    def cama(self, x, y, larg, comp, cabeceira='esq'):
        """Cama com cabeceira, almofadas e edredão dobrado."""
        if cabeceira in ('esq', 'dir'):
            r = (x, y, x + comp, y + larg); self._rr(r, 0.05, (244, 243, 240), (180, 178, 172), alt=0.1)
            hx = x if cabeceira == 'esq' else x + comp - 0.08
            self._rr((hx, y - 0.02, hx + 0.08, y + larg + 0.02), 0.02, (120, 96, 72), sombra=False)
            px = x + 0.12 if cabeceira == 'esq' else x + comp - 0.52
            n = 2 if larg > 1.2 else 1; pw = (larg - 0.15) / n
            for i in range(n): self._rr((px, y + 0.07 + i * pw, px + 0.4, y + 0.04 + (i + 1) * pw), 0.07, (255, 255, 255), (190, 188, 182), sombra=False)
            fx = x + comp * 0.55 if cabeceira == 'esq' else x
            fw = comp * 0.45
            self._rr((fx, y + 0.02, fx + fw, y + larg - 0.02), 0.04, (206, 200, 190), (170, 164, 154), sombra=False)
            self._rr((fx + (fw - 0.08 if cabeceira == 'esq' else 0), y + 0.02, fx + (fw if cabeceira == 'esq' else 0.08), y + larg - 0.02), 0.02, (182, 174, 162), sombra=False)
        else:
            r = (x, y, x + larg, y + comp); self._rr(r, 0.05, (244, 243, 240), (180, 178, 172), alt=0.1)
            n = 2 if larg > 1.2 else 1; pw = (larg - 0.15) / n
            for i in range(n): self._rr((x + 0.07 + i * pw, y + 0.12, x + 0.04 + (i + 1) * pw, y + 0.52), 0.07, (255, 255, 255), (190, 188, 182), sombra=False)
            self._rr((x + 0.02, y + comp * 0.55, x + larg - 0.02, y + comp), 0.04, (206, 200, 190), (170, 164, 154), sombra=False)

    def mesa_cabeceira(self, x, y, l=0.45): self._rr((x, y, x + l, y + 0.4), 0.03, (150, 110, 76), (110, 80, 54), alt=0.05); self._circ(x + l / 2, y + 0.2, 0.09, (250, 244, 225), (200, 190, 170), sombra=False)

    def roupeiro(self, x0, y0, x1, y1):
        self._rr((x0, y0, x1, y1), 0.02, (232, 228, 220), (150, 146, 140), alt=0.14)
        d = ImageDraw.Draw(self.mov); hor = (x1 - x0) > (y1 - y0); n = max(2, round(max(x1 - x0, y1 - y0) / 0.6))
        for i in range(1, n):
            if hor: X = self.p(x0 + i * (x1 - x0) / n, 0)[0]; d.line((X, self.p(0, y0)[1], X, self.p(0, y1)[1]), fill=(170, 166, 160), width=3)
            else: Y = self.p(0, y0 + i * (y1 - y0) / n)[1]; d.line((self.p(x0, 0)[0], Y, self.p(x1, 0)[0], Y), fill=(170, 166, 160), width=3)

    def sofa(self, x, y, comp, prof=0.92, frente='baixo', cor=(158, 156, 150)):
        esc = tuple(max(0, c - 22) for c in cor); clr = tuple(min(255, c + 18) for c in cor)
        if frente in ('baixo', 'cima'):
            self._rr((x, y, x + comp, y + prof), 0.1, esc, alt=0.1)
            ty = y if frente == 'baixo' else y + prof - 0.2
            n = max(2, round((comp - 0.4) / 0.75)); cw = (comp - 0.4) / n
            sy0, sy1 = (y + 0.22, y + prof - 0.04) if frente == 'baixo' else (y + 0.04, y + prof - 0.22)
            for i in range(n): self._rr((x + 0.2 + i * cw + 0.02, sy0, x + 0.2 + (i + 1) * cw - 0.02, sy1), 0.08, clr, esc, sombra=False)
        else:
            self._rr((x, y, x + prof, y + comp), 0.1, esc, alt=0.1)
            n = max(2, round((comp - 0.4) / 0.75)); cw = (comp - 0.4) / n
            sx0, sx1 = (x + 0.22, x + prof - 0.04) if frente == 'dir' else (x + 0.04, x + prof - 0.22)
            for i in range(n): self._rr((sx0, y + 0.2 + i * cw + 0.02, sx1, y + 0.2 + (i + 1) * cw - 0.02), 0.08, clr, esc, sombra=False)

    def poltrona(self, x, y, l=0.8, cor=(196, 172, 140)):
        esc = tuple(c - 25 for c in cor); self._rr((x, y, x + l, y + l), 0.12, esc, alt=0.09); self._rr((x + 0.15, y + 0.18, x + l - 0.15, y + l - 0.05), 0.1, cor, sombra=False)

    def tapete(self, x0, y0, x1, y1, cor=(214, 204, 186)):
        d = ImageDraw.Draw(self.mov); d.rounded_rectangle(self.box(x0, y0, x1, y1), self.s(0.04), fill=cor + (255,), outline=tuple(c - 18 for c in cor), width=4)

    def mesa(self, x, y, l, p, cor=(156, 112, 76), redonda=False, cadeiras=4):
        cx, cy = x + l / 2, y + p / 2
        if redonda:
            R = l / 2 + 0.28
            for i in range(cadeiras):
                a = 2 * math.pi * i / cadeiras + math.pi / 4; self._circ(cx + R * math.cos(a), cy + R * math.sin(a), 0.22, (120, 122, 124), (90, 92, 94), alt=0.05)
            self._circ(cx, cy, l / 2, cor, tuple(c - 35 for c in cor), alt=0.12)
        else:
            k = cadeiras // 2
            for i in range(k):
                xx = x + (i + 0.5) * l / k - 0.22
                self._rr((xx, y - 0.4, xx + 0.44, y - 0.02), 0.08, (120, 122, 124), (90, 92, 94), alt=0.05)
                self._rr((xx, y + p + 0.02, xx + 0.44, y + p + 0.4), 0.08, (120, 122, 124), (90, 92, 94), alt=0.05)
            self._rr((x, y, x + l, y + p), 0.03, cor, tuple(c - 35 for c in cor), alt=0.12)
        self._circ(cx, cy, 0.1, (238, 236, 230), (190, 186, 178), sombra=False)

    def mesa_centro(self, x, y, l, p): self._rr((x, y, x + l, y + p), 0.04, (178, 136, 98), (130, 96, 66), alt=0.07)

    def movel_tv(self, x0, y0, x1, y1):
        self._rr((x0, y0, x1, y1), 0.02, (140, 104, 72), (104, 76, 52), alt=0.08)
        hor = (x1 - x0) > (y1 - y0); c = ((x0 + x1) / 2, (y0 + y1) / 2)
        if hor: self._rr((c[0] - 0.6, c[1] - 0.03, c[0] + 0.6, c[1] + 0.03), 0.01, (30, 30, 32), sombra=False)
        else: self._rr((c[0] - 0.03, c[1] - 0.6, c[0] + 0.03, c[1] + 0.6), 0.01, (30, 30, 32), sombra=False)

    def bancada(self, x0, y0, x1, y1):
        self._rr((x0, y0, x1, y1), 0.01, (236, 234, 230), (160, 158, 154), alt=0.1)

    def placa(self, cx, cy):
        self._rr((cx - 0.3, cy - 0.26, cx + 0.3, cy + 0.26), 0.02, (34, 34, 36), sombra=False)
        for dx, dy, r in ((-0.14, -0.11, 0.08), (0.14, -0.11, 0.06), (-0.14, 0.11, 0.06), (0.14, 0.11, 0.08)):
            self._circ(cx + dx, cy + dy, r, None, (110, 110, 112), sombra=False)

    def lava_loica(self, cx, cy, vert=True):
        w, h = (0.4, 0.75) if vert else (0.75, 0.4)
        self._rr((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 0.05, (196, 200, 204), (140, 144, 148), sombra=False)
        self._circ(cx, cy, 0.03, (120, 124, 128), sombra=False)

    def frigorifico(self, x0, y0, x1, y1): self._rr((x0, y0, x1, y1), 0.02, (214, 216, 218), (150, 152, 154), alt=0.16)

    def sanita(self, cx, cy, para='baixo'):
        if para in ('baixo', 'cima'):
            ty = cy - 0.33 if para == 'baixo' else cy + 0.15
            self._rr((cx - 0.2, ty, cx + 0.2, ty + 0.18), 0.03, (250, 250, 250), (170, 170, 170), alt=0.05)
            oy = cy + 0.08 if para == 'baixo' else cy - 0.08
            c = self.p(cx, oy); rx, ry = self.s(0.18), self.s(0.24)
            ImageDraw.Draw(self.sombra).ellipse((c[0] - rx + 6, c[1] - ry + 10, c[0] + rx + 6, c[1] + ry + 10), fill=140)
            ImageDraw.Draw(self.mov).ellipse((c[0] - rx, c[1] - ry, c[0] + rx, c[1] + ry), fill=(252, 252, 252), outline=(170, 170, 170), width=3)
            ImageDraw.Draw(self.mov).ellipse((c[0] - rx * .6, c[1] - ry * .6, c[0] + rx * .6, c[1] + ry * .6), outline=(200, 200, 200), width=3)
        else:
            tx = cx - 0.33 if para == 'dir' else cx + 0.15
            self._rr((tx, cy - 0.2, tx + 0.18, cy + 0.2), 0.03, (250, 250, 250), (170, 170, 170), alt=0.05)
            ox = cx + 0.08 if para == 'dir' else cx - 0.08
            c = self.p(ox, cy); rx, ry = self.s(0.24), self.s(0.18)
            ImageDraw.Draw(self.sombra).ellipse((c[0] - rx + 6, c[1] - ry + 10, c[0] + rx + 6, c[1] + ry + 10), fill=140)
            ImageDraw.Draw(self.mov).ellipse((c[0] - rx, c[1] - ry, c[0] + rx, c[1] + ry), fill=(252, 252, 252), outline=(170, 170, 170), width=3)
            ImageDraw.Draw(self.mov).ellipse((c[0] - rx * .6, c[1] - ry * .6, c[0] + rx * .6, c[1] + ry * .6), outline=(200, 200, 200), width=3)

    def lavatorio(self, x0, y0, x1, y1):
        self._rr((x0, y0, x1, y1), 0.02, (156, 116, 82), (116, 84, 58), alt=0.08)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; w, h = min(x1 - x0, 0.5) * .8, min(y1 - y0, 0.5) * .8
        self._rr((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 0.1, (252, 252, 252), (180, 180, 180), sombra=False)

    def duche(self, x0, y0, x1, y1):
        self._rr((x0, y0, x1, y1), 0.02, (238, 240, 241), (176, 180, 184), sombra=False)
        d = ImageDraw.Draw(self.mov); b = self.box(x0, y0, x1, y1)
        d.line((b[0] + 6, b[1] + 6, b[2] - 6, b[3] - 6), fill=(196, 200, 204), width=2); d.line((b[0] + 6, b[3] - 6, b[2] - 6, b[1] + 6), fill=(196, 200, 204), width=2)
        self._circ((x0 + x1) / 2, (y0 + y1) / 2, 0.04, (150, 154, 158), sombra=False)
        d.rectangle((b[0], b[1], b[0] + 5, b[3]), fill=(170, 200, 214, 180))

    def planta_vaso(self, cx, cy, r=0.28):
        self._circ(cx, cy, r * 0.75, (176, 132, 100), (140, 100, 72), alt=0.1)
        for i in range(9):
            a = self.rng.uniform(0, 2 * math.pi); dd = self.rng.uniform(0, r * 0.5); rr = r * self.rng.uniform(0.35, 0.55)
            g = self.rng.choice([(74, 112, 58), (92, 132, 66), (62, 98, 52), (106, 146, 76)])
            self._circ(cx + dd * math.cos(a), cy + dd * math.sin(a), rr, g, tuple(c - 25 for c in g), w=2, sombra=False)

    def texto(self, x, y, txt, fonte, tam_m, cor=(60, 50, 44)):
        F = ImageFont.truetype(fonte, int(self.s(tam_m))); ImageDraw.Draw(self.extra).text(self.p(x, y), txt, font=F, fill=cor + (255,), anchor='mm')

    # --- composição final
    def compor(self, cor_parede=(58, 61, 66)):
        img = self.img.copy()
        def escurecer(mask, blur, forca, off):
            m = Image.new('L', mask.size, 0); m.paste(mask, (int(off[0]), int(off[1])))
            m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * forca))
            img.paste((30, 22, 16, 255), (0, 0), m)
        escurecer(self.sombra, self.s(0.09), 0.75, (0, 0))
        escurecer(self.paredes, self.s(0.10), 0.55, (self.s(0.04), self.s(0.07)))
        img.alpha_composite(self.mov)
        img.paste(cor_parede + (255,), (0, 0), self.paredes)
        img.alpha_composite(self.extra)
        return img
