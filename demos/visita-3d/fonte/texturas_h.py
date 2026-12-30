#!/usr/bin/env python3
"""Quadro abstrato da H, em ameixa, rosa-seco e areia (composição própria, gerada). Uso: texturas_h.py <pasta>"""
import sys, texturas_u as t
d = sys.argv[1]; C, M, R, A, L, G = (236, 226, 210), (112, 58, 62), (200, 152, 134), (214, 194, 164), (242, 234, 220), (142, 122, 112)
t.H = 2130; t.pinta(83, C, ((-.1,-.1,1.1,.16,L,.9),(.22,.10,1.1,.36,A,.85),(-.1,.20,.44,.52,R,.85),(.36,.34,.86,.70,M,.88),(-.1,.56,.40,.80,L,.9),(.58,.64,1.1,.92,R,.8),(-.1,.78,.66,1.1,G,.75),(.10,.70,.34,.84,M,.6),(.70,.88,1.1,1.1,A,.85)), d + '/quadro_h1.jpg')
