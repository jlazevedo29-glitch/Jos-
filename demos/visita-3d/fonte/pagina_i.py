"""Gera a página da fração I (demos/visita-3d-i/index.html) a partir da página da fração U. O terraço vê-se de dentro; por decisão do cliente, para já não se anda nele."""
import os, shutil
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-u/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração U</title>', '<title>Terrea, visita 3D à fração I</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T2 do empreendimento Terrea (fração I, 80,9 m², piso 1, a norte, com terraço de 79 m²). A pessoa anda pela sala, cozinha em L, corredor, suite com closet, quarto e instalações sanitárias na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural e luz da noite realistas, terraço mobilado visto das janelas, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração U, T2</h1>', '<h1>Fração I, T2</h1>'); t('</span> · 82,0 m² · Piso 3</p>', '</span> · 80,9 m² + terraço · Piso 1</p>'); t('A preparar a visita à fração U', 'A preparar a visita à fração I'); t('planta-U.svg', 'planta-I.svg')
# mapa: 100 unidades do desenho por metro, com o terraço por cima
MX, MZ, ML, MA = .50, -5.95, 14.95, 15.15; OX, OZ = 24, 23.6
t('width:103.68%;left:-1.79%;top:-3.63%', 'width:100%;left:0;top:0'); t('aspect-ratio:14.55/8.65', f'aspect-ratio:{ML}/{MA}')
bloco('/* planta: a caixa mostra', "$('mapaCx')", f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};\n')
t('a: [3.7, 0, 1.0],     b: [8.74, 2.4, 8.02]', 'a: [3.7, 0, 1.0],     b: [8.74, 2.4, 8.085]')
t('{ p: [10.6, 1.35, 7.2],  a: [8.88, 0, 6.44],   b: [11.64, 2.4, 8.02] }', '{ p: [10.85, 1.35, 7.2], a: [9.466, 0, 6.441], b: [11.741, 2.4, 8.022] }'); t('a: [11.93, 0, 6.22],  b: [14.57, 2.4, 8.02]', 'a: [12.027, 0, 6.216], b: [14.566, 2.4, 8.022]')
t("'Inst. sanitária': [10.75, 6.72, 9.7, 8.0, 1.0]", "'Inst. sanitária': [10.8, 6.72, 10.1, 8.0, 1.0]"); t("x > 11.78 ? 'IS da suite'", "x > 11.88 ? 'IS da suite'")
# acabamentos
t('const is1 = x > 8.85 && x < 11.68 && z > 6.4 && z < 8.05, is2 = x > 11.9 &&', 'const is1 = x > 9.44 && x < 11.77 && z > 6.4 && z < 8.05, is2 = x > 12.0 &&')
bloco("  if (g === 'fora') return n === 'bronze'", "  if (x > 3.7 && x < 4.9 && z > 8.45", """  if (g === 'fora' && z > 1.1) return acabamento('greige', 'fixo', { x, y, z });      // juntas entre portas de armário
  if (g === 'fora') {
    if (z > .1 && x > 1.68 && x < 2.84 && y < 1.1 && ['bronze', 'preto', 'junta'].includes(n)) return ['Caixa da máquina exterior', 'Lâminas horizontais e chapa lisa em aço galvanizado, lacado a pó à cor bronze. Oculta a unidade exterior do ar condicionado. Proposta: no projeto a máquina está à vista.'];
    if (['graminea', 'espiga', 'prata', 'alfazema'].includes(n) || n === 'folha') return ['Plantas do terraço', 'Sugestão ilustrativa: gramíneas, sálvia-russa e arbustos. O projeto prevê terra vegetal com relva.'];
    if (n === 'relva') return ['Floreira', 'Terra vegetal com relva.'];
    if (n === 'bronze' && Math.abs(z + .449) < .1 && [.66, 3.65, 6.61, 9.55, 12.5, 15.44].some(p => Math.abs(x - p) < .1)) return ['Pilar', 'Aço lacado à cor bronze.'];
    if (n === 'betao') return y > 1.09 || z > .77 ? ['Betão', 'Painéis de fachada em betão pré-fabricado à vista, pigmentado à cor bege.'] : y < .02 ? ['Pavimento do terraço', 'Lajetas de betão, 50 × 50 cm.'] : ['Floreira', 'Betão pré-fabricado à vista, pigmentado à cor bege, com 1,10 m de altura.'];
    return ['Mobiliário de exterior', 'Elemento ilustrativo, não incluído na fração.'];
  }
  if (x > 8.64 && x < 8.76 && z > 4.05 && z < 5.95 && ['lacado', 'inox', 'junta'].includes(n) && y > .001) return ['Porta de correr', 'Folha lacada à cor das paredes, do chão ao teto, com calha embutida e puxador entalhado.'];
""")
t('Math.abs(x - 9.782) < .06', 'Math.abs(x - 10.275) < .06'); t('du = is1 ? x < 9.78 :', 'du = is1 ? x < 10.27 :')
t('const ent = x > 5.1 && x < 6.7 && z > 7.95 && z < 8.65,', 'const ent = x > 8.6 && x < 9.36 && z > 6.38 && z < 8.12,')
t('Os candeeiros da mesa e de chão e os dois focos da cozinha são proposta de decoração.', 'Os candeeiros da mesa e de chão, os dois focos da cozinha e as lanternas do terraço são proposta de decoração.')
k = "k.distance < h.distance + 2) h = k; }   // através da janela: guarda da varanda"
t(k, k + "\n  if (h.object.userData.n === 'vidro' && h.point.z < 1.1) h = hs.find(k => k.object.userData.n !== 'vidro' && k.object.userData.g === 'fora' && k.point.z < .85) || h;   // de dentro toca-se no que está no terraço")
t('[[10.53, 7.980, Math.PI], [13.02, 7.980, Math.PI]]', '[[10.80, 7.980, Math.PI], [12.51, 7.980, Math.PI]]'); t('A disposição, a varanda e os acabamentos', 'A disposição, o exterior e os acabamentos')
# modelo comprimido com gzip (cópia exata, menos de metade do tamanho), aberto pelo próprio navegador
t("new GLTFLoader().parseAsync(Uint8Array.from(atob(dados['apartamento.json'].glb), c => c.charCodeAt(0)).buffer, '')", "new GLTFLoader().parseAsync(await new Response(new Blob([Uint8Array.from(atob(dados['apartamento.json'].gz), c => c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), '')")
assert 'fração U' not in s and 'planta-U' not in s and 'varanda' not in s.replace('guarda da varanda', ''), 'sobras da U'
D = f'{R}/visita-3d-i'; os.makedirs(f'{D}/tex', exist_ok=True); open(f'{D}/index.html', 'w').write(s)
# planta do sítio com o terraço por cima
p = open(f'{R}/../site/assets/plantas/I.svg').read(); u = lambda x0, x1, y: ' '.join(f'{x - OX:.1f},{b - OZ:.1f}' for x, b in ((x0, 77.8), (x0, y), (x1, y), (x1, 77.8)))
o = lambda x, y, w, h, r=4: f'<rect x="{x - w / 2 - OX:.1f}" y="{y - h / 2 - OZ:.1f}" width="{w}" height="{h}" rx="{r}" fill="#fff" stroke="#8a7d6e" stroke-width="3"/>'; c = lambda x, y, r: f'<circle cx="{x - OX}" cy="{y - OZ}" r="{r}" fill="#fff" stroke="#8a7d6e" stroke-width="3"/>'
T = f'<polygon points="{u(73.6, 1520, -580)}" fill="#a9b394" stroke="#3b342c" stroke-width="5"/><polygon points="{u(128.6, 1466.2, -515.8)}" fill="#f0eadf" stroke="#3b342c" stroke-width="3"/>'
T += ''.join(o(430 + x, y, 50, 46, 9) for x in (-76, 0, 76) for y in (-319, -205)) + ''.join(o(430 + q * 143, -262, 46, 50, 9) for q in (-1, 1)) + o(430, -262, 240, 90) + o(795, -444, 154, 70, 9) + o(748, -284, 72, 72, 9) + o(842, -284, 72, 72, 9) + c(795, -366, 34) + o(1170, -330, 66, 196, 9) + o(1274, -330, 66, 196, 9) + c(1222, -368, 19) + o(226, 45.5, 110, 62, 1)
T += '<text x="890" y="-140" class="ln" font-size="38">Terraço</text><text x="890" y="-106" class="la" font-size="29">79 m²</text>'
i = p.index('</defs>') + 7 if '</defs>' in p else p.index('>', p.index('<svg')) + 1; p = p[:i] + T + p[i:]; assert p.count('viewBox="0 0 1508.2 973.2"') == 1
open(f'{D}/planta-I.svg', 'w').write(p.replace('viewBox="0 0 1508.2 973.2"', f'viewBox="{MX * 100 - OX:.1f} {MZ * 100 - OZ:.1f} {ML * 100:.1f} {MA * 100:.1f}"'))
for q in ('sala', 'quarto', 'is'): shutil.copy(f'{R}/visita-3d-u/imagem_{q}.webp', D)
shutil.copy(f'{R}/visita-3d-u/tex/soalho_g.webp', f'{D}/tex/')
