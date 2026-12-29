"""Gera a página da fração U (demos/visita-3d-u/index.html) a partir da página da fração A."""
import os, shutil
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-a/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração A</title>', '<title>Terrea, visita 3D à fração U</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T2 do empreendimento Terrea (fração U, 82,0 m², piso 3, a norte). A pessoa anda pela sala, cozinha em L, corredor, suite com closet, quarto e instalações sanitárias na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural e luz da noite realistas, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração A, T2</h1>', '<h1>Fração U, T2</h1>'); t('</span> · 77,4 m² · Piso 1</p>', '</span> · 82,0 m² · Piso 3</p>'); t('A preparar a visita à fração A', 'A preparar a visita à fração U'); t('planta-A.svg', 'planta-U.svg')
# mapa: 100 unidades do desenho por metro
VB, OX, OZ = 1508.5, .24, .236; MX, MZ, ML, MA = .50, .55, 14.55, 8.65
velho = 'width:106.94%;left:-3.65%;top:-4.18%'
t(velho, f'width:{VB / ML:.2f}%;left:{(OX - MX) / ML * 100:.2f}%;top:{(OZ - MZ) / MA * 100:.2f}%'); t('aspect-ratio:11.24/10.28', f'aspect-ratio:{ML}/{MA}')
bloco('/* planta: a caixa mostra', "$('mapaCx')", f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};\n')
t("['sala', 'cozinha', 'hall', 'hallq', 'suite', 'quarto', 'is1', 'is2', 'fora']", "['sala', 'cozinha', 'corredor', 'suite', 'quarto', 'is1', 'is2', 'fora']")
bloco("const SONDAS = {", "let MAT;", """const SONDAS = {
  sala:     { p: [6.9, 1.35, 4.9],   a: [3.7, 0, 1.0],     b: [8.74, 2.4, 8.02] },
  cozinha:  { p: [2.6, 1.35, 2.4],   a: [1.0, 0, .99],     b: [8.74, 2.4, 3.98] },
  corredor: { p: [10.4, 1.35, 5.6],  a: [8.86, 0, 4.98],   b: [11.66, 2.4, 6.3] },
  suite:    { p: [12.4, 1.35, 3.6],  a: [11.78, 0, 1.0],   b: [14.58, 2.4, 6.08] },
  quarto:   { p: [11.2, 1.35, 3.6],  a: [8.86, 0, 1.0],    b: [11.66, 2.4, 4.86] },
  is1:      { p: [10.6, 1.35, 7.2],  a: [8.88, 0, 6.44],   b: [11.64, 2.4, 8.02] },
  is2:      { p: [13.0, 1.35, 7.1],  a: [11.93, 0, 6.22],  b: [14.57, 2.4, 8.02] },
  fora:     { p: [0, 0, 0], a: [-1e4, -1e4, -1e4], b: [1e4, 1e4, 1e4] } };
""")
bloco("const DIV = {", "let nav, yaw", """const DIV = {
  'Sala': [8.42, 5.3, 4.2, 4.3, 1.12], 'Cozinha': [3.68, 2.95, 1.3, 1.65, 1.1], 'Entrada': [4.6, 8.1, 6.6, 4.0, 1.2], 'Corredor': [9.15, 5.42, 12.2, 5.62, 1.25], 'Suite': [12.3, 4.1, 13.7, 1.7, 1.0], 'IS da suite': [13.35, 6.55, 12.3, 7.95, 1.0], 'Quarto': [11.3, 3.95, 9.1, 1.9, .9], 'Inst. sanitária': [10.75, 6.72, 9.7, 8.0, 1.0] };
const nomeDe = (x, z) => x < 8.8 ? (x < 3.75 && z < 4 ? 'Cozinha' : z > 7.0 && x < 5.2 ? 'Entrada' : 'Sala') : z < 6.14 && x > 11.72 ? 'Suite' : x > 11.78 ? 'IS da suite' : z < 4.92 ? 'Quarto' : z < 6.36 ? 'Corredor' : 'Inst. sanitária';
""")
i = s.index("  const is1 = x > 10 "); j = s.index("  if (n === 'vidro' || n === 'cromado' && (is1", i)
s = s[:i] + """  const is1 = x > 8.85 && x < 11.68 && z > 6.4 && z < 8.05, is2 = x > 11.9 && z > 6.18 && z < 8.05, is = is1 || is2, coz = x < 3.72 && z < 4, altos = z > 3.3 || x > 3.08;
  const vao = !is && z < 1.12 && (y > .95 || x > 3.7);
  if (g === 'especial' && z < 5) return ['Espelho pousado', 'Espelho de 1,20 × 2,10 m com moldura em carvalho. Elemento ilustrativo, não incluído na fração.'];
  if (g === 'movel') return DECOR;
  if (g === 'fora') return n === 'bronze' ? ['Guarda e pilares da varanda', 'Aço lacado à cor bronze.'] : n === 'branco' ? ['Unidade exterior', 'Unidade exterior do ar condicionado, na posição do projeto de AVAC. Modelo ilustrativo.'] : z < -.62 ? ['Envolvente', 'Representação ilustrativa do espaço exterior.'] : y < .02 ? ['Pavimento da varanda', 'Lajetas de betão.'] : ['Betão', 'Painéis de fachada em betão pré-fabricado à vista, pigmentado à cor bege.'];
  if (x > 3.7 && x < 4.9 && z > 8.45 && ['lacado', 'inox', 'cromado', 'junta', 'preto'].includes(n) && y > .001) return ['Porta de entrada', 'Porta TRIA Invita S.1, em madeira lacada pelo interior.'];
  if (vao && ['bronze', 'vidro', 'inox'].includes(n)) return ['Janela', x < 3.2 ? 'Caixilho fixo em PVC Caixiave W76 com película à cor bronze e vidro duplo.' : 'Caixilho em PVC Caixiave W76 com película à cor bronze e vidro duplo.'];
""" + s[j:]
t("is1 && Math.abs(z - 2.4) < .06 && x > 10.1 || is2 && Math.abs(x - 13.337) < .06 && z > 6.1", "is1 && Math.abs(x - 9.782) < .06 || is2 && Math.abs(x - 13.66) < .06")
t("['Teto', y < 2.35 ? 'Teto falso em gesso cartonado, com pintura mate branca. Altura livre de 2,30 m nesta zona.' : 'Teto falso em gesso cartonado, com pintura mate branca. Altura livre de 2,40 m.']", "['Teto', 'Teto falso em gesso cartonado, com pintura mate branca. Altura livre de 2,40 m.']")
t("(y > 1.6 || torre)", "(y > 1.6 || altos)");
t("if (x < 5.77 && ['preto', 'inox'].includes(n)) return y > 1.5 ? ['Exaustor', 'Teka CNL 6415, 60 cm.'] : x < 4.56 ?", "if ((z > 1.75 || z > 1.62 && y < .88) && ['preto', 'inox'].includes(n)) return z > 3.3 ? ['Micro-ondas', 'Equipamento encastrado na coluna, à cor preta.'] : y > 1.5 ? ['Exaustor', 'Teka CNL 6415, 60 cm.'] : false ?")
t("wc = is1 ? z < 3.15 : x > 12.65, du = is1 ? z < 2.4 : x > 13.34;", "wc = z < 7.35 && (is1 ? x > 10.9 : x < 12.6), du = is1 ? x < 9.78 : x > 13.66;")
i = s.index("  if (x > 9.8 && x < 9.905"); j = s.index("  if (n === 'lacado' && y < .075)", i)
s = s[:i] + """  const ent = x > 5.1 && x < 6.7 && z > 7.95 && z < 8.65, roup = ent || x > 8.85 && x < 10.67 && z > 4.23 && z < 4.88 || x > 12.76 && z > 4.26 && z < 6.09;
  if (n === 'greige' || roup && ['inox', 'madeira', 'carvalho'].includes(n)) return ent ? ['Armário da entrada', 'Lacado mate bege/greige, com interior em melamina. Inclui o quadro elétrico e a máquina de lavar roupa. O aro em carvalho segue a imagem de conceito.'] : [x > 11.7 ? 'Closet da suite' : 'Roupeiro', 'Lacado mate bege/greige, com interior em melamina.'];
""" + s[j:]
t("const PAV = z => /^(Inst|IS)/.test(z) ?", "const PAV = z => z === 'Cozinha' ? 'cerâmico Aleluia Flow Stone Sand, 45 × 90 cm' : /^(Inst|IS)/.test(z) ?")
t("{ 'Entrada': 1.35, 'Hall dos quartos': 1.35, 'Quarto': 1.12, 'Suite': 1.12 } : { 'Inst. sanitária': 1.15, 'IS da suite': 1.1, 'Quarto': 1.15, 'Suite': 1.35, 'Entrada': 1.1, 'Hall dos quartos': 1.45 }", "{ 'Entrada': 1.2, 'Corredor': 1.35, 'Quarto': 1.12, 'Suite': 1.12 } : { 'Inst. sanitária': 1.15, 'IS da suite': 1.1, 'Quarto': 1.15, 'Suite': 1.2, 'Entrada': 1.25, 'Corredor': 1.5 }")
t("Os candeeiros de pé e o da mesa são proposta de decoração.", "Os candeeiros da mesa e de chão e os dois focos da cozinha são proposta de decoração.")
t("ve = [dv === 'IS da suite' || dv === 'Suite' && pos.x < 11.5, dv === 'Inst. sanitária' || dv === 'Hall dos quartos', dv === 'Suite' && pos.x >= 11.5]", "ve = [dv === 'Inst. sanitária' || dv === 'Corredor', dv === 'IS da suite' || dv === 'Suite' && pos.y > 5.3, dv === 'Suite' && pos.y <= 5.3]")
t("[[10.083, 3.555, Math.PI / 2], [12.217, 6.003, 0]]", "[[10.53, 7.980, Math.PI], [13.02, 7.980, Math.PI]]"); t("k.x < 11.4 ? 0 : 1", "k.x < 11.8 ? 0 : 1")
assert 'Hall dos' not in s and 'curva' not in s, 'sobras da A'
D = f'{R}/visita-3d-u'; open(f'{D}/index.html', 'w').write(s)
# na planta da visita a porta da suite abre para dentro, como indicado pelo cliente (no desenho original abre para o corredor)
v = open(f'{R}/../site/assets/plantas/U.svg').read()
for ini in ('M1151.1 577.3 1069.5 577.3', 'M1151.1 495.7 1144 496 '):
    assert v.count(ini) == 1, ini; i = v.index(ini); j = min(k for k in (v.find('M', i + 1), v.find('"', i)) if k > 0); n = v[i + 1:j].split()
    v = v[:i] + 'M' + ' '.join(f'{2306.2 - float(q):.1f}' if k % 2 == 0 else q for k, q in enumerate(n)) + v[j:]
open(f'{D}/planta-U.svg', 'w').write(v)
for q in ('sala', 'quarto', 'is'): shutil.copy(f'{R}/visita-3d-a/imagem_{q}.webp', D)
shutil.copy(f'{R}/visita-3d-a/tex/soalho_g.webp', f'{D}/tex/')
