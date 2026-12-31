#!/usr/bin/env python3
"""Fração N (T3, piso 2; igual a T e Z nos pisos 3 e 4), escrita nas coordenadas da Y e espelhada no fim por espelho.py.
Parte do texto de cena_y.py e muda só o que o projeto tem de diferente (vetores das folhas ELE-601 do piso 2 e planta de arquitetura):
janela do quarto 1 encostada à parede da entrada, parede norte da suite sem nicho, ar condicionado do quarto 1 na parede norte,
lavandaria mais larga com dois armários e bomba de calor à vista. Ficam por igualar desvios de paredes até 4 cm."""
import os
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cena_y.py'); _s = open(_f).read()
def _t(a, b, n=1):
    global _s; assert _s.count(a) == n, (_s.count(a), a); _s = _s.replace(a, b)
# paredes
_t('(-54.9,88,1285,1294.5),(-54.9,-45.4,1294.5,1565.4),(-45.4,85.5,1555.9,1565.4)', '(-107.4,88,1285,1294.5),(-107.4,-97.9,1294.5,1540.4),(-97.9,-77.6,1530.9,1540.4),(-87.1,-77.6,1540.4,1565.4),(-77.6,85.5,1555.9,1565.4)')
_t('(97.5,168,114.3,123.8),', ''); _t('(158.5,168,89.3,114.3),', ''); _t('(348,357.5,89.3,123.8)', '(277.1,286.9,89.3,123.8)'); _t('(357.5,384.5,114.3,123.8)', '(286.9,384.5,114.3,123.8)')
_t('(584,681.1,104.3,113.8)', '(584,681.1,89.3,98.8)'); _t('(671.6,681.1,89.3,104.3),', '')
_t("('n',168,180,1)", "('n',97.5,179.6,1)"); _t('p(168, 348, 98.8, 123.8, z0=PADV); p(681.1, 861.1, 98.8, 113.8, z0=PADV)', 'p(97.5, 277.1, 98.8, 123.8, z0=PADV)')
_t("caixa('teto', -60,", "caixa('teto', -112,"); _t('(-60,334,1285,1577)', '(-112,334,1285,1577)')
# rodapés
_t("('s',123.8,97.5,168),('s',123.8,348,375)", "('s',123.8,277.1,375)"); _t("('s',113.8,584,681)", "('s',98.8,584,681)"); _t("('w',861.1,98.8,187)", "('w',861.1,98.8,187)")
_t("('w',85.5,1366,1436),('e',-45.4,1366,1555.9),('n',1555.9,-45.4,85.5)", "('w',85.5,1294.5,1436),('e',-97.9,1477,1530.9),('n',1530.9,-97.9,-77.6),('e',-77.6,1530.9,1555.9),('n',1555.9,-77.6,85.5)")
# lavandaria: dois armários de 91 cm e bomba de calor no canto
_t("com(_vira('s', -45.3, 1294.5, 0), roupeiro, 130.7, 69.5, [65.3], (60.3, 70.3)) ", "com(_vira('e', -97.9, 1476.7, 0), roupeiro, 182.1, 68, [45.5, 91, 136.6], (40.5, 50.5, 131.6, 141.6)); bomba() ")
_t('def roupeiros():', '''BOMBA = (-60.5, 1507.5)
def bomba():
    """bomba de calor monobloco para águas quentes (projeto de AVAC, DAQS.02); diâmetro para o canto livre, altura e desenho ilustrativos"""
    G[0] = 'fixo'; x, y = BOMBA; r = .27
    for a in (45, 135, 225, 315): cil('bcpe', x + 19 * math.cos(math.radians(a)), y + 19 * math.sin(math.radians(a)), 0, .03, .022, 'preto', seg=16)
    torno('bc', x, y, [(.001, .03), (r - .015, .03), (r, .045), (r, 1.375), (r - .006, 1.38), (r - .006, 1.392), (r, 1.397), (r, 1.735), (r - .02, 1.755), (.001, 1.755)], 'branco', 72)
    for k in range(9): torno('bcg', x, y, [(r + .0002, 1.60 + k * .012), (r + .0012, 1.601 + k * .012), (r + .0012, 1.605 + k * .012), (r + .0002, 1.606 + k * .012)], 'junta', 72)
    com(_vira('e', x + 26.6, y, 0), lambda: caixa('bcv', -7, 7, 0, 1.2, 1.44, 1.53, 'preto', .002, 2))
    for dx in (-9, 9): tubo('bct', [((x + dx) / 100, -(y - 6) / 100, 1.75), ((x + dx) / 100, -(y - 6) / 100, H)], .013, 'branco', suave=False)
def roupeiros():''')
# eletricidade e AVAC
_t('(20, 1400, 18, 0), (20, 1490, 18, 0)', '(28, 1368, 18, 0), (28, 1492, 18, 0)'); _t('(20, 1440))', '(10, 1430))')
_t("('i1', 361.5, 123.8, 1.10, 's'", "('i1', 313, 123.8, 1.10, 's'"); _t("('i1', 655, 113.8, 1.10, 's'", "('i1', 655, 98.8, 1.10, 's'")
_t("(375, 177, 'w', 'UI 1.9.1', 1), (632.5, 113.8, 's', 'UI 1.9.2', 1)", "(333, 123.8, 's', 'UI 2.6.1', 1), (632.5, 98.8, 's', 'UI 2.6.2', 1)"); _t("'UI 1.9.3'", "'UI 2.6.3'"); _t("'UI 1.9.4'", "'UI 2.6.4'")
# sem caixa de pavimento na sala: nesta fração o projeto não a tem
_t("    L.append([PAVIM[0] / 100", "    if 0: L.append([PAVIM[0] / 100"); _t("    a, b = PAVIM; caixa('cxpav'", "    if 0: a, b = PAVIM; caixa('cxpav'")
# cortinados: no quarto 1 um só pano, para não bater na mesa de cabeceira
_t('123.8 if a < 600 else 113.8, 0)', '123.8 if a < 600 else 106, 0)'); _t('for p, q in ((i, c - g / 2), (c + g / 2, z)): com(M, veus, p, q, 8)', 'for p, q in ((i, c - g / 2), (c + g / 2, z)) if a != 97.5 else ((54, z),): com(M, veus, p, q, 8)'); _t("caixa('calha', i - 1, z + 1,", "caixa('calha', i - 1 if a != 97.5 else .3, z + 1,")
# fachada e envolvente do cálculo
_t('faixa(s, X0, e,', 'faixa(s, X0, e,'); _t('cx(-60, 906, 78, 1576, 2.425, 2.6); cx(-60, 906, 78, 1576, -.3, -.02)', 'cx(-112, 906, 78, 1576, 2.425, 2.6); cx(-112, 906, 78, 1576, -.3, -.02)')
_t('cx(-60, -56, 1284, 1576, -.3, 2.6); cx(-60, 66, 1280, 1284, -.3, 2.6)', 'cx(-112, -108, 1284, 1576, -.3, 2.6); cx(-112, 66, 1280, 1284, -.3, 2.6)'); _t("('s', (1566, 1576), -60, 906)", "('s', (1566, 1576), -112, 906)")
_t("'lav': (.2, -14.6, 1.35)}", "'lav': (.1, -14.3, 1.35)}"); _t('NAV = (-1.2,', 'NAV = (-1.4,')
# porta da lavandaria fechada (pedido do cliente): lá dentro só se chega pelo atalho, por isso é uma ilha no mapa de circulação
_t("'Z'), porta, l, es, d, s)", "'Z'), porta if x != 85.5 else porta_fechada, l, es, d, s)")
_t('def janela(L, folha):', '''def porta_fechada(L, e, dob, lado):
    q = dict(m='lacado', bisel=.002, seg=1); zt = 2.12
    for y in ((-1.5, 0), (e, e + 1.5)):
        caixa('guarn', -6, 0, *y, 0, zt + .06, **q); caixa('guarn', L, L + 6, *y, 0, zt + .06, **q); caixa('guarn', 0, L, *y, zt, zt + .06, **q)
    caixa('aro', 0, 3, 0, e, 0, zt, 'lacado'); caixa('aro', L - 3, L, 0, e, 0, zt, 'lacado'); caixa('aro', 3, L - 3, 0, e, zt - .03, zt, 'lacado')
    y0, y1 = (e - 4, e) if lado > 0 else (0, 4); caixa('folha', 3.3, L - 3.3, y0, y1, .008, 2.087, **q); xm = 3.3 + 6 if dob == 'b' else L - 9.3; t = Vector((1 if dob == 'b' else -1, 0, 0))
    for s, y in ((1, y0), (-1, y1)):
        p = Vector((xm / 100, -y / 100, 1.05)); n = Vector((0, s, 0)); tubo('mac', [p, p + n * .006], .025, 'inox', suave=False); tubo('mac', [p, p + n * .035, p + n * .052 + t * .015, p + n * .052 + t * .06, p + n * .052 + t * .125], .0095, 'inox')
def janela(L, folha):''')
exec(compile(_s, _f, 'exec'), globals())
ILHAS = ((.5, -13.35),)
