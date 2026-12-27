#!/usr/bin/env python3
"""Vista exterior: tom de fim de tarde, ligeira bruma e desfoque (fundo ilustrativo). Uso: tratar_vista.py <pano bruto> <pano final>"""
import sys, numpy as np; from PIL import Image; from scipy import ndimage as ndi
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')) / 255.; l = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055)**2.4)
l = ndi.gaussian_filter(l, (1., 1., 0)); g = l.mean(2, keepdims=True); l = g + (l - g) * .72; l = l * np.array([1.03, .95, .83]); h = np.array([.115, .105, .09]); l = l * .80 + h * .20 * 1.2
l = np.clip(l * .80, 0, 1); e = np.where(l <= .0031308, l * 12.92, 1.055 * l**(1 / 2.4) - .055); Image.fromarray((e * 255).round().astype('uint8')).save(sys.argv[2], quality=90, method=6)
