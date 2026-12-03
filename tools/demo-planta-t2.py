#!/usr/bin/env python3
"""Demonstração do estilo de planta humanizada: T2 FICTÍCIO (não é o projeto Terrea)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from planta_humanizada import Planta
from PIL import Image

FD, OUT = sys.argv[1], sys.argv[2]
P = Planta(12, 10.2, ppm=200)
W_EXT, W_INT = 0.25, 0.12

# pavimentos
P.img.paste(P.pedra(), (0, 0))
mad = P.madeira(); cer = P.ceramico(); deck = P.madeira(base=(172, 128, 88), larg_tabua=0.14)
P.pavimento(mad, (0, 0, 12, 8.5))
for r in ((3.8, 0, 5.6, 2.6), (7.6, 0, 9.2, 2.6)): P.pavimento(cer, r)       # casas de banho
P.pavimento(P.ceramico(base=(212, 206, 196), lado=0.45), (7.9, 4.0, 12, 8.5))  # cozinha
P.pavimento(P.ceramico(base=(222, 214, 200), lado=0.6, junta=(200, 190, 174)), (0, 8.5, 12, 10.2))                                      # terraço

# paredes exteriores com vãos
P.parede_com_vaos(0, 0, 12, 0, W_EXT, [(0.9, 2.9), (6.0, 7.1), (10.0, 11.4)])
P.parede_com_vaos(0, 8.5, 12, 8.5, W_EXT, [(0.6, 7.0), (8.3, 11.4)])
P.parede_com_vaos(0, 0, 0, 8.5, W_EXT, [(5.0, 7.6)])
P.parede_com_vaos(12, 0, 12, 8.5, W_EXT, [])
# guarda do terraço
P.parede(0, 10.2, 12, 10.2, 0.08); P.parede(0, 8.5, 0, 10.2, 0.08); P.parede(12, 8.5, 12, 10.2, 0.08)
# paredes interiores
P.parede_com_vaos(3.8, 0, 3.8, 4.0, W_INT, [(0.9, 1.7), (3.0, 3.85)])
P.parede(5.6, 0, 5.6, 2.6, W_INT)
P.parede_com_vaos(3.8, 2.6, 5.6, 2.6, W_INT, [])
P.parede(7.6, 0, 7.6, 2.6, W_INT)
P.parede_com_vaos(7.6, 2.6, 9.2, 2.6, W_INT, [(7.85, 8.6)])
P.parede_com_vaos(9.2, 0, 9.2, 4.0, W_INT, [(3.0, 3.85)])
P.parede_com_vaos(0, 4.0, 12, 4.0, W_INT, [(5.7, 7.5)])
# janelas e portas
for v in ((0.9, 0, 2.9, 0), (10.0, 0, 11.4, 0), (0.6, 8.5, 7.0, 8.5), (8.3, 8.5, 11.4, 8.5)): P.janela(*v, W_EXT)
P.janela(0, 5.0, 0, 7.6, W_EXT)
P.porta(6.0, 0.12, 1.0, 0)          # entrada
P.porta(3.86, 0.9, 0.8, 0)          # suite -> wc
P.porta(3.86, 3.0, 0.8, 0)          # quarto 1
P.porta(7.85, 2.54, 0.75, 0)        # wc
P.porta(9.14, 3.0, 0.8, 90)         # quarto 2

# quarto 1 (suite)
P.cama(0.14, 1.2, 1.6, 2.0, 'esq'); P.mesa_cabeceira(0.18, 0.68); P.mesa_cabeceira(0.18, 2.92)
P.roupeiro(0.3, 3.36, 3.0, 3.93); P.planta_vaso(3.35, 0.45, 0.22)
# wc suite
P.duche(4.75, 0.1, 5.53, 1.3); P.sanita(4.2, 2.1, 'cima'); P.lavatorio(3.88, 0.1, 4.6, 0.6)
# entrada
P.planta_vaso(7.2, 0.55, 0.24); P._rr((5.7, 1.4, 6.05, 2.4), 0.02, (150, 110, 76), (110, 80, 54), alt=0.07)
# wc
P.duche(8.3, 0.1, 9.12, 1.0); P.sanita(7.95, 1.9, 'dir'); P.lavatorio(8.55, 2.0, 9.12, 2.52)
# quarto 2
P.cama(9.4, 0.4, 0.9, 1.95, 'cima'); P.cama(10.9, 0.4, 0.9, 1.95, 'cima'); P.mesa_cabeceira(10.37, 0.35, 0.45)
P.roupeiro(9.6, 3.36, 11.8, 3.93)
# sala
P.tapete(1.0, 5.0, 4.4, 7.6); P.movel_tv(0.14, 4.6, 0.55, 7.8) if False else P.movel_tv(1.0, 4.14, 4.4, 4.55)
P.sofa(1.1, 7.0, 3.2, 0.92, 'cima'); P.mesa_centro(2.0, 5.7, 1.4, 0.7); P.poltrona(4.5, 5.3)
P.planta_vaso(0.45, 7.95, 0.3); P.planta_vaso(4.9, 4.5, 0.25)
# jantar
P.mesa(5.4, 5.9, 1.0, 1.0, redonda=True)
# cozinha
P.bancada(11.35, 4.1, 11.88, 8.3); P.frigorifico(11.2, 4.1, 11.88, 4.85)
P.placa(11.6, 6.0); P.lava_loica(11.6, 7.3)
P.bancada(8.7, 5.5, 10.2, 6.5); [P._circ(8.95 + i * 0.5, 6.85, 0.18, (130, 98, 70), (100, 74, 52), alt=0.05) for i in range(3)]
# terraço
P.mesa(2.0, 9.1, 0.7, 0.7, cor=(200, 200, 196), redonda=True, cadeiras=2)
for x in (0.45, 6.2, 11.5): P.planta_vaso(x, 9.6, 0.32)
P.sofa(8.4, 9.15, 2.2, 0.8, 'cima', cor=(214, 208, 196))

# legendas
SF = FD + '/InstrumentSans500.ttf'
for x, y, t in ((1.9, 2.0, ''), (2.4, 6.3, ''),):
    pass
img = P.compor()
from PIL import ImageDraw, ImageFont
Fm = ImageFont.truetype(SF, int(P.s(0.17)))
d = ImageDraw.Draw(img)
for x, y, t in ((2.6, 0.55, 'QUARTO 1'), (4.7, 1.75, 'I.S.'), (10.5, 2.75, 'QUARTO 2'), (8.4, 1.4, 'I.S.'), (6.6, 1.9, 'HALL'),
                (2.7, 4.8, 'SALA'), (6.0, 7.6, 'JANTAR'), (9.4, 4.6, 'COZINHA'), (5.0, 9.8, 'TERRAÇO')):
    c = P.p(x, y); d.text(c, t, font=Fm, fill=(60, 48, 40), anchor='mm', stroke_width=5, stroke_fill=(250, 246, 238))
img = img.convert('RGB').resize((img.width // 2, img.height // 2), Image.LANCZOS)
img.save(OUT, quality=93); img.save(OUT[:-4] + '.png'); print(img.size)
