#!/usr/bin/env python3
"""Dois quadros abstratos da sala da U, em tons de barro e areia (composição própria, gerada). Uso: texturas_u.py <pasta>"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
W, H = 1000, 1450
def ruido(r, sy, sx): n = ndi.gaussian_filter(r.standard_normal((H, W)), (sy, sx)); return n / n.std()
def pinta(sem, fundo, blocos, saida):
    r = np.random.default_rng(sem); im = np.ones((H, W, 3)) * np.array(fundo, float); rel = ruido(r, 2.5, 14) * .5; Y, X = np.mgrid[0:H, 0:W]
    im += (ruido(r, 60, 80) * 5)[..., None]
    for x0, y0, x1, y1, cor, op in blocos:
        x0, x1 = x0 * W, x1 * W; y0, y1 = y0 * H, y1 * H; dx, dy = ruido(r, 26, 5) * 13, ruido(r, 5, 34) * 11; d = np.minimum.reduce([X - x0 + dx, x1 - X + dx, Y - y0 + dy, y1 - Y + dy])
        v = r.random() < .5; tr = ruido(r, *((40, 1.6) if v else (1.6, 40))); m = np.clip(d / 9, 0, 1) * np.clip(op + .10 * tr + .16 * ruido(r, 30, 40), 0, 1); m = ndi.gaussian_filter(m, .8)
        im = im * (1 - m[..., None]) + (np.array(cor, float) + (tr * 2.6 + ruido(r, 45, 60) * 5)[..., None]) * m[..., None]; rel = rel * (1 - m * .6) + m * tr * .55 + np.exp(-(d / 5)**2) * .9      # relevo da espátula, com rebordo
    g = ndi.gaussian_filter(rel, 1.0); luz = np.clip((np.roll(g, 2, 0) - g) + (np.roll(g, 2, 1) - g), -1.2, 1.2); im += (luz * 12)[..., None] + r.standard_normal((H, W, 1)) * 1.6
    Image.fromarray(np.clip(im, 0, 255).astype('uint8')).save(saida, quality=93)
if __name__ == '__main__':
    B, A_, R, C, P, T, E = (226, 208, 188), (208, 184, 160), (190, 140, 112), (212, 168, 142), (222, 192, 172), (172, 122, 96), (92, 78, 68); d = sys.argv[1]
    pinta(5, B, ((-.1,-.1,.52,.30,A_,.8),(.48,-.1,1.1,.46,C,.85),(.60,.05,1.1,.33,R,.75),(.08,.22,.62,.55,(236,224,208),.9),(-.1,.46,.30,.86,P,.85),(.26,.50,.80,.78,A_,.8),(.62,.44,1.1,.70,T,.7),(.34,.66,1.1,1.1,(232,214,194),.9),(-.1,.80,.46,1.1,R,.7),(.36,.72,.44,.92,E,.55)), d + '/quadro_u1.jpg')
    pinta(12, (222, 200, 178), ((-.1,-.1,.36,.40,P,.85),(.30,-.1,1.1,.24,(234,220,202),.9),(.58,.16,1.1,.44,A_,.8),(.10,.28,.66,.60,(238,226,210),.9),(.64,.46,.97,.52,E,.75),(-.1,.54,.42,.80,R,.75),(.36,.56,1.1,.86,C,.8),(-.1,.76,.60,1.1,T,.65),(.52,.80,1.1,1.1,(230,208,186),.9)), d + '/quadro_u2.jpg')
