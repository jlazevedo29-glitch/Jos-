#!/usr/bin/env python3
"""Gera a página da fração M (demos/visita-3d-m/index.html) a partir da página da Y. O terraço vê-se de dentro; por decisão do cliente, para já não se anda nele."""
import os, shutil
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-y/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração Y</title>', '<title>Terrea, visita 3D à fração M</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T3 do empreendimento Terrea (fração M, 111,5 m², piso 1, com terraço a norte e a nascente). A pessoa anda pela sala, cozinha com ilha, suite, quartos, instalações sanitárias e lavandaria na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural e luz da noite realistas, terraço mobilado visto das janelas, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração Y, T3</h1>', '<h1>Fração M, T3</h1>'); t('</span> · 110,4 m² · Piso 3</p>', '</span> · 111,5 m² + terraço · Piso 1</p>'); t('A preparar a visita à fração Y', 'A preparar a visita à fração M'); t('planta-Y.svg', 'planta-M.svg')
# mapa: 100 unidades do desenho por metro, com o terraço em volta
MX, MZ, ML, MA = -1.45, -5.95, 15.75, 23.05; OX, OZ = -172.2, 23.6
t('width:112.37%;left:-6.43%;top:-3.42%', 'width:100%;left:0;top:0'); t('aspect-ratio:9.64/15.08', f'aspect-ratio:{ML}/{MA}')
bloco('/* planta: a caixa mostra', "$('mapaCx')", f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};\n')
# divisões
t('a: [3.87, 0, 1.138],  b: [8.611, 2.4, 5.358]', 'a: [3.87, 0, 1.238],  b: [8.611, 2.4, 5.253]'); t('a: [4.974, 0, 5.478]', 'a: [4.974, 0, 5.373]'); t('a: [3.645, 0, 5.478]', 'a: [3.645, 0, 5.373]'); t('p: [.2, 1.35, 14.6],  a: [-.454, 0, 13.64]', 'p: [.25, 1.35, 14.3],  a: [-.379, 0, 12.982]')
t("'Lavandaria': [.35, 15.2, .1, 13.7, 1.3]", "'Lavandaria': [.5, 13.4, -.6, 14.9, 1.0]"); t("z > 5.41 ? (x > 3.58", "z > 5.31 ? (x > 3.58")
t('x > 4.98 && z > 4.68 && z < 5.37', 'x > 4.98 && z > 4.58 && z < 5.26'); t("if (lav && n === 'inox' && z < 13.8)", "if (lav && n === 'inox' && x < -.2)")
# terraço
bloco("  if (g === 'fora') return n === 'bronze'", "  if (vao && ['bronze'", """  if (g === 'fora') {
    const casa = x < 9.1 && z > .76 && z < 15.79;
    if (x > 4.5 && x < 5.7 && z > .1 && z < .78 && y < 1.1 && ['bronze', 'preto', 'junta'].includes(n)) return ['Caixa da máquina exterior', 'Lâminas horizontais e chapa lisa em aço galvanizado, lacado a pó à cor bronze. Oculta a unidade exterior do ar condicionado. Proposta: no projeto a máquina está à vista.'];
    if (['graminea', 'espiga', 'prata', 'alfazema', 'folha'].includes(n)) return ['Plantas do terraço', 'Sugestão ilustrativa: gramíneas, sálvia-russa e arbustos. O projeto prevê terra vegetal com relva.'];
    if (n === 'relva') return ['Floreira', 'Terra vegetal com relva.'];
    if (n === 'bronze' && [[.93, -.448], [3.625, -.448], [6.31, -.448], [8.9, -.448], [10.305, 1.017], [10.305, 4.48], [10.305, 8.2], [10.305, 11.905], [10.305, 15.537], [.93, 16.587], [3.625, 16.587], [6.31, 16.587], [8.9, 16.587]].some(p => Math.hypot(x - p[0], z - p[1]) < .13)) return ['Pilar', 'Aço lacado à cor bronze.'];
    if (n === 'betao') return y > 1.09 || casa ? ['Betão', 'Painéis de fachada em betão pré-fabricado à vista, pigmentado à cor bege.'] : y < .02 ? ['Pavimento do terraço', 'Lajetas de betão, 50 × 50 cm.'] : ['Floreira', 'Betão pré-fabricado à vista, pigmentado à cor bege, com 1,10 m de altura.'];
    return ['Mobiliário de exterior', 'Elemento ilustrativo, não incluído na fração.'];
  }
""")
t("k.object.userData.g === 'fora' && k.distance < h.distance + 2) h = k; }   // através da janela: guarda da varanda", "k.object.userData.g === 'fora') h = k; }   // através da janela: de dentro toca-se no que está no terraço")
t('Os candeeiros de pé e o da ilha são proposta de decoração.', 'Os candeeiros de pé, o da ilha e as lanternas do terraço são proposta de decoração.'); t('A disposição, a varanda e os acabamentos', 'A disposição, o exterior e os acabamentos')
# modelo comprimido com gzip (cópia exata, menos de metade do tamanho), aberto pelo próprio navegador
t("new GLTFLoader().parseAsync(Uint8Array.from(atob(dados['apartamento.json'].glb), c => c.charCodeAt(0)).buffer, '')", "new GLTFLoader().parseAsync(await new Response(new Blob([Uint8Array.from(atob(dados['apartamento.json'].gz), c => c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), '')")
assert 'fração Y' not in s and 'planta-Y' not in s and 'varanda' not in s.lower(), 'sobras da Y'
D = f'{R}/visita-3d-m'; os.makedirs(D, exist_ok=True); open(f'{D}/index.html', 'w').write(s)
# planta do sítio com o terraço em volta; medidas de cena_m.py
import re
c_ = open(R + '/visita-3d/fonte/cena_m.py').read(); q = {k: tuple(map(float, v.split(','))) for k, v in zip(('TE', 'ME', 'MI', 'TI'), re.findall(r'_volta\(([\d., -]+)\)', c_)[:4])}
def anel(w, n, e, s_): return [(w, 77.3), (w, n), (e, n), (e, s_ + (e - 830) * .0067), (-119, s_ + (-119 - 830) * .0067), (-119, 1577.4), (907.6, 1577.4), (907.6, 77.3)]
def area(P): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, [*P[1:], P[0]]))) / 2e4
u = lambda P: ' '.join(f'{x - OX:.1f},{y - OZ:.1f}' for x, y in P); m2 = round(area(anel(*q['TI']))); print('terraço, por dentro das floreiras:', m2, 'm²')
p = open(f'{R}/../site/assets/plantas/M.svg').read()
o = lambda x, y, w, h, r=4: f'<rect x="{x - w / 2 - OX:.1f}" y="{y - h / 2 - OZ:.1f}" width="{w}" height="{h}" rx="{r}" fill="#fff" stroke="#8a7d6e" stroke-width="3"/>'; c = lambda x, y, r: f'<circle cx="{x - OX:.1f}" cy="{y - OZ:.1f}" r="{r}" fill="#fff" stroke="#8a7d6e" stroke-width="3"/>'
T = f'<polygon points="{u(anel(*q["TE"]))}" fill="#a9b394" stroke="#3b342c" stroke-width="5"/><polygon points="{u(anel(*q["TI"]))}" fill="#f0eadf" stroke="#3b342c" stroke-width="3"/>'
T += ''.join(o(1195 + d, 1000 + v, 46, 50, 9) for d in (-57, 57) for v in (-76, 0, 76)) + ''.join(o(1195, 1000 + v * 143, 50, 46, 9) for v in (-1, 1)) + o(1195, 1000, 90, 240)
T += o(830, -408, 154, 70, 9) + o(783, -248, 72, 72, 9) + o(877, -248, 72, 72, 9) + c(830, -330, 34) + o(1148, 1370, 66, 196, 9) + o(1252, 1370, 66, 196, 9) + c(1200, 1332, 19) + o(510, 45, 110, 62, 1)
T += ''.join(f'<rect x="{x - 7.5 - OX:.1f}" y="{y - 7.5 - OZ:.1f}" width="15" height="15" fill="#3b342c"/>' for x, y in [(x, -44.8) for x in (93, 362.5, 631, 890)] + [(1030.5, y) for y in (101.7, 448, 820, 1190.5, 1553.7)])
T += f'<text x="{1130 - OX}" y="{380 - OZ}" class="ln" font-size="38">Terraço</text><text x="{1130 - OX}" y="{414 - OZ}" class="la" font-size="29">{m2} m²</text>'     # área medida no ARQ-103, por dentro das floreiras; os 120,49 m² do site são da versão inicial
i = p.index('</defs>') + 7; p = p[:i] + T + p[i:]; a = 'viewBox="0 0 1134.3 1668.3"'; assert p.count(a) == 1
p = re.sub(r'<g class="(sc|nn)".*?</g>', '', p, flags=re.S)             # a escala e o norte do sítio ficariam em cima da floreira
open(f'{D}/planta-M.svg', 'w').write(p.replace(a, f'viewBox="{MX * 100 - OX:.1f} {MZ * 100 - OZ:.1f} {ML * 100:.1f} {MA * 100:.1f}"'))
for f in ('imagem_is.webp', 'imagem_quarto.webp', 'imagem_sala.webp'): shutil.copy(f'{R}/visita-3d-y/{f}', D)
os.makedirs(f'{D}/tex', exist_ok=True); shutil.copy(f'{R}/visita-3d-y/tex/soalho_g.webp', f'{D}/tex/')      # soalho em alta, para computador
