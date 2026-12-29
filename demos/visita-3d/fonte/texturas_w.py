#!/usr/bin/env python3
"""Quadro abstrato da W, em aveia, tabaco e verde-azeitona (composição própria, gerada). Uso: texturas_w.py <pasta>"""
import sys, texturas_u as t
d = sys.argv[1]; C, T, O, A, S, E = (232, 222, 204), (128, 88, 58), (108, 106, 74), (210, 194, 164), (176, 150, 116), (62, 52, 42)
t.H = 1725; t.pinta(71, C, ((.36,-.1,1.1,.26,A,.8),(-.1,.02,.40,.34,(240,232,218),.9),(.22,.20,.98,.50,O,.86),(-.1,.36,.38,.70,S,.8),(.56,.46,1.1,.74,(238,229,213),.9),(.10,.62,.66,.92,T,.86),(.62,.78,1.1,1.1,A,.8),(-.1,.90,.44,1.1,O,.7),(.70,.52,.76,.80,E,.5)), d + '/quadro_w1.jpg')
