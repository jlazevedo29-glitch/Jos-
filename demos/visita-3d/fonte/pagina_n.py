#!/usr/bin/env python3
"""Página da N ainda nas coordenadas da Y, para espelho.py a espelhar. Uso: pagina_n.py <pasta com apartamento.json, circulacao.json, materiais.json, tex e mapas da N>"""
import sys, os, shutil; D = sys.argv[1]; Y = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../visita-3d-y')
s = open(Y + '/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
t('110,4', '112,1', 2); t('· Piso 3</p>', '· Piso 2</p>')
t('p: [.2, 1.35, 14.6],  a: [-.454, 0, 13.64], b: [.855, 2.4, 15.559]', 'p: [.1, 1.35, 14.3],  a: [-.299, 0, 12.945], b: [.855, 2.4, 15.559]')
t("'Lavandaria': [.35, 15.2, .1, 13.7, 1.3]", "'Lavandaria': [.5, 13.35, -.6, 15.2, 1.0]")
t('z < 1.15 && (x > 1.6 && x < 3.55 ||', 'z < 1.15 && (x > .97 && x < 2.8 ||')
t("  if (lav && n === 'inox' && z < 13.8) return", "  if (lav && x < -.25 && z > 14.78 && ['branco', 'preto', 'junta'].includes(n)) return ['Bomba de calor', 'Bomba de calor monobloco Midea, para água quente, prevista no projeto de AVAC. Desenho e altura ilustrativos.'];\n  if (lav && n === 'inox' && x < -.2 && z < 14.8) return")
for a in ('aspect-ratio:9.64/15.08',): t(a, 'aspect-ratio:10.16/15.08')
t('const MX = -0.6, MZ = 0.74, ML = 9.64, MA = 15.08;', 'const MX = -1.12, MZ = 0.74, ML = 10.16, MA = 15.08;')
# lavandaria de porta fechada: sem caminho a pé, o atalho muda de divisão com um escurecer breve
t("tela.focus({ preventScroll: true }); }\n", "tela.focus({ preventScroll: true }); if (!rota.length && Math.hypot(d[0] - pos.x, d[1] - pos.y) > .3) salta(d[0], d[1], a, b); }\nfunction salta(x, z, a, b) { tela.style.transition = 'opacity .25s'; tela.style.opacity = 0; setTimeout(() => { pos.set(x, z); yaw = a; pit = b; rota = []; olhar = null; tela.style.opacity = 1; }, 280); }\n")
open(D + '/index.html', 'w').write(s)
shutil.rmtree(D + '/tex', ignore_errors=True); shutil.copytree(Y + '/tex', D + '/tex'); shutil.copy(Y + '/materiais.json', D)      # os mesmos materiais e texturas da Y
for p in ('imagem_is.webp', 'imagem_quarto.webp', 'imagem_sala.webp', 'pano_fora.webp', 'pano_fora_n.webp'): shutil.copy(f'{Y}/{p}', D)
