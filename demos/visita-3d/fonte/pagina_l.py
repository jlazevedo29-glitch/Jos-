"""Gera a página da fração L (demos/visita-3d-l/index.html) a partir da página da fração X. O terraço vê-se de dentro; por decisão do cliente, para já não se anda nele."""
import os, shutil
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-x/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração X</title>', '<title>Terrea, visita 3D à fração L</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T1 do empreendimento Terrea (fração L, 50,5 m², piso 1, a norte, com terraço de 51 m²). A pessoa anda pela sala, cozinha em L, entrada, corredor, quarto e instalação sanitária na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural e luz da noite realistas, terraço mobilado visto das janelas, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração X, T1</h1>', '<h1>Fração L, T1</h1>'); t('</span> · 50,5 m² · Piso 3</p>', '</span> · 50,5 m² + terraço · Piso 1</p>'); t('A preparar a visita à fração X', 'A preparar a visita à fração L'); t('planta-X.svg', 'planta-L.svg')
# mapa: 100 unidades do desenho por metro, com o terraço por cima
MX, MZ, ML, MA = 14.40, -5.95, 10.15, 15.05; OX, OZ = 1421.6, 23.9
t('width:103.79%;left:-1.81%;top:-3.64%', 'width:100%;left:0;top:0'); t('aspect-ratio:10.15/8.55', f'aspect-ratio:{ML}/{MA}')
bloco('/* planta: a caixa mostra', "$('mapaCx')", f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};\n')
# acabamentos do exterior
bloco("  if (g === 'fora') return n === 'bronze'", "  if (x > 20.1 && x < 21.2 && z > 8.45", """  if (g === 'fora' && z > 1.1) return acabamento('greige', 'fixo', { x, y, z });      // juntas entre portas de armário
  if (g === 'fora') {
    if (z > .1 && x > 22.42 && x < 23.58 && y < 1.1 && ['bronze', 'preto', 'junta'].includes(n)) return ['Caixa da máquina exterior', 'Lâminas horizontais e chapa lisa em aço galvanizado, lacado a pó à cor bronze. Oculta a unidade exterior do ar condicionado. Proposta: no projeto a máquina está à vista.'];
    if (['graminea', 'espiga', 'prata', 'alfazema'].includes(n) || n === 'folha') return ['Plantas do terraço', 'Sugestão ilustrativa: gramíneas, sálvia-russa e arbustos. O projeto prevê terra vegetal com relva.'];
    if (n === 'relva') return ['Floreira', 'Terra vegetal com relva.'];
    if (n === 'bronze' && Math.abs(z + .449) < .1 && [15.445, 18.395, 21.345, 24.345].some(p => Math.abs(x - p) < .1)) return ['Pilar', 'Aço lacado à cor bronze.'];
    if (n === 'betao') return y > 1.09 || z > .77 ? ['Betão', 'Painéis de fachada em betão pré-fabricado à vista, pigmentado à cor bege.'] : y < .02 ? ['Pavimento do terraço', 'Lajetas de betão, 50 × 50 cm.'] : ['Floreira', 'Betão pré-fabricado à vista, pigmentado à cor bege, com 1,10 m de altura.'];
    return z < -6 || x > 27 || x < 12 ? ['Envolvente', 'Representação ilustrativa do espaço exterior.'] : ['Mobiliário de exterior', 'Elemento ilustrativo, não incluído na fração.'];
  }
""")
t('O candeeiro da mesa e os dois focos da cozinha são proposta de decoração.', 'O candeeiro da mesa, os dois focos da cozinha e as lanternas do terraço são proposta de decoração.')
k = "k.distance < h.distance + 2) h = k; }   // através da janela: guarda da varanda"
t(k, k.replace('guarda da varanda', 'terraço') + "\n  if (h.object.userData.n === 'vidro' && h.point.z < 1.1) h = hs.find(k => k.object.userData.n !== 'vidro' && k.object.userData.g === 'fora' && k.point.z < .85) || h;   // de dentro toca-se no que está no terraço")
t('A disposição, a varanda e os acabamentos', 'A disposição, o exterior e os acabamentos')
# modelo comprimido com gzip (cópia exata, menos de metade do tamanho), aberto pelo próprio navegador
t("new GLTFLoader().parseAsync(Uint8Array.from(atob(dados['apartamento.json'].glb), c => c.charCodeAt(0)).buffer, '')", "new GLTFLoader().parseAsync(await new Response(new Blob([Uint8Array.from(atob(dados['apartamento.json'].gz), c => c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), '')")
assert 'fração X' not in s and 'planta-X' not in s and 'varanda' not in s, 'sobras da X'
D = f'{R}/visita-3d-l'; os.makedirs(f'{D}/tex', exist_ok=True); open(f'{D}/index.html', 'w').write(s)
# planta do sítio com o terraço por cima
p = open(f'{R}/../site/assets/plantas/L.svg').read(); u = lambda x0, x1, y: ' '.join(f'{x - OX:.1f},{b - OZ:.1f}' for x, b in ((x0, 77.8), (x0, y), (x1, y), (x1, 77.8)))
o = lambda x, y, w, h, r=4: f'<rect x="{x - w / 2 - OX:.1f}" y="{y - h / 2 - OZ:.1f}" width="{w}" height="{h}" rx="{r}" fill="#fff" stroke="#8a7d6e" stroke-width="3"/>'; c = lambda x, y, r: f'<circle cx="{x - OX:.1f}" cy="{y - OZ:.1f}" r="{r}" fill="#fff" stroke="#8a7d6e" stroke-width="3"/>'
T = f'<polygon points="{u(1467.4, 2427.1, -580)}" fill="#a9b394" stroke="#3b342c" stroke-width="5"/><polygon points="{u(1521.4, 2373.1, -515.8)}" fill="#f0eadf" stroke="#3b342c" stroke-width="3"/>'
T += ''.join(o(2240 + x, y, 50, 46, 9) for x in (-42, 42) for y in (-253, -139)) + o(2240, -196, 180, 90) + o(1955, -428, 154, 70, 9) + o(1908, -268, 72, 72, 9) + o(2002, -268, 72, 72, 9) + c(1955, -350, 34) + o(1620, -285, 66, 196, 9) + o(1724, -285, 66, 196, 9) + c(1672, -323, 19) + o(2300, 45.5, 110, 62, 1)
T += '<text x="520" y="-118" class="ln" font-size="38">Terraço</text><text x="520" y="-84" class="la" font-size="29">51 m²</text>'
J = ''.join(f'<rect x="{2190 - OX:.1f}" y="{y - OZ:.1f}" width="174.9" height="{h}" fill="#fff" stroke="#2b2520" stroke-width="1.6"/>' for y, h in ((78.5, 11), (89.5, 9.5)))      # VE 11 da cozinha: falta na planta do sítio
k = p.rindex('</svg>'); p = p[:k] + J + p[k:]; i = p.index('</defs>') + 7; p = p[:i] + T + p[i:]; assert p.count('viewBox="0 0 1053.4 972.4"') == 1
open(f'{D}/planta-L.svg', 'w').write(p.replace('viewBox="0 0 1053.4 972.4"', f'viewBox="{MX * 100 - OX:.1f} {MZ * 100 - OZ:.1f} {ML * 100:.1f} {MA * 100:.1f}"'))
for q in ('sala', 'quarto', 'is'): shutil.copy(f'{R}/visita-3d-u/imagem_{q}.webp', D)
shutil.copy(f'{R}/visita-3d-u/tex/soalho_g.webp', f'{D}/tex/')
