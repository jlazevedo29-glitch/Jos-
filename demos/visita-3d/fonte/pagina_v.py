"""Gera a página da fração V (demos/visita-3d-v/index.html) a partir da página da fração U."""
import os, shutil
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-u/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração U</title>', '<title>Terrea, visita 3D à fração V</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T2 do empreendimento Terrea (fração V, 70,8 m², piso 3, a sul). A pessoa anda pela sala com cozinha aberta, entrada, corredor, suite com closet, quarto e instalações sanitárias na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural e luz da noite realistas, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração U, T2</h1>', '<h1>Fração V, T2</h1>'); t('</span> · 82,0 m² · Piso 3</p>', '</span> · 70,8 m² · Piso 3</p>'); t('A preparar a visita à fração U', 'A preparar a visita à fração V'); t('planta-U.svg', 'planta-V.svg')
# mapa: 100 unidades do desenho por metro
VB, OX, OZ = 1312.5, 2.205, .132; MX, MZ, ML, MA = 2.45, .55, 12.65, 8.75
UB, UX, UZ, U4 = 1508.5, .24, .236, (.50, .55, 14.55, 8.65)
t(f'width:{UB / U4[2]:.2f}%;left:{(UX - U4[0]) / U4[2] * 100:.2f}%;top:{(UZ - U4[1]) / U4[3] * 100:.2f}%', f'width:{VB / ML:.2f}%;left:{(OX - MX) / ML * 100:.2f}%;top:{(OZ - MZ) / MA * 100:.2f}%'); t(f'aspect-ratio:{U4[2]}/{U4[3]}', f'aspect-ratio:{ML}/{MA}')
bloco('/* planta: a caixa mostra', "$('mapaCx')", f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};\n')
t("['sala', 'cozinha', 'corredor', 'suite', 'quarto', 'is1', 'is2', 'fora']", "['sala', 'entrada', 'cozinha', 'corredor', 'suite', 'quarto', 'is1', 'is2', 'fora']")
bloco("const SONDAS = {", "let MAT;", """const SONDAS = {
  sala:     { p: [6.6, 1.35, 5.4],   a: [2.96, 0, 1.5],     b: [8.74, 2.4, 8.06] },
  entrada:  { p: [6.9, 1.35, 2.5],   a: [5.31, 0, 1.5],     b: [8.74, 2.4, 8.06] },
  cozinha:  { p: [4.1, 1.35, 5.6],   a: [2.96, 0, 3.61],    b: [8.74, 2.4, 8.06] },
  corredor: { p: [10.3, 1.35, 3.25], a: [8.86, 0, 2.66],    b: [11.66, 2.4, 3.85] },
  suite:    { p: [12.4, 1.35, 5.4],  a: [11.78, 0, 2.88],   b: [14.58, 2.4, 8.06] },
  quarto:   { p: [11.2, 1.35, 5.4],  a: [8.86, 0, 4.57],    b: [11.66, 2.4, 8.06] },
  is1:      { p: [10.6, 1.35, 1.8],  a: [8.88, 0, .93],     b: [11.64, 2.4, 2.5] },
  is2:      { p: [13.0, 1.35, 1.9],  a: [11.93, 0, .93],    b: [14.57, 2.4, 2.73] },
  fora:     { p: [0, 0, 0], a: [-1e4, -1e4, -1e4], b: [1e4, 1e4, 1e4] } };
""")
bloco("const DIV = {", "let nav, yaw", """const DIV = {
  'Sala': [5.02, 4.7, 7.9, 6.6, .8], 'Cozinha': [4.7, 7.15, 3.4, 4.4, 1.1], 'Entrada': [5.95, 1.95, 7.5, 5.6, 1.0], 'Corredor': [9.1, 3.1, 12.2, 3.3, 1.25], 'Suite': [12.3, 4.95, 14.1, 6.9, .85], 'IS da suite': [13.3, 2.3, 12.5, 1.0, 1.0], 'Quarto': [11.2, 5.0, 9.4, 7.0, .9], 'Inst. sanitária': [10.9, 2.15, 9.8, .95, 1.0] };
const nomeDe = (x, z) => x < 8.8 ? (x < 4.9 && z > 3.6 ? 'Cozinha' : z < 2.7 ? 'Entrada' : 'Sala') : x > 11.72 ? (z < 2.82 ? 'IS da suite' : 'Suite') : z < 2.6 ? 'Inst. sanitária' : z < 3.92 ? 'Corredor' : 'Quarto';
""")
bloco("  const is1 = x > 8.85", "  if (g === 'movel') return DECOR;", """  const is1 = x > 8.85 && x < 11.68 && z > .9 && z < 2.53, is2 = x > 11.9 && z > .9 && z < 2.76, is = is1 || is2, col = z > 3.6 && z < 4.25 && x > 3.5, mic = x < 3.6 && z > 7.1, coz = col && x < 5.32 || x < 3.6 && z > 3.6;
  const vao = !is && z > 7.95;
  if (g === 'especial' && z > 3.5) return ['Espelho pousado', 'Espelho de 1,20 × 2,10 m com moldura em carvalho. Elemento ilustrativo, não incluído na fração.'];
""")
t("  if (g === 'fora') return n === 'bronze'", "  if (g === 'fora' && z < 7.7 && x < 3) return acabamento('greige', 'fixo', { x: 3.2, y, z });      // junta entre portas da cozinha\n  if (g === 'fora') return n === 'bronze'")
t("z < -.62 ? ['Envolvente'", "z > 9.25 ? ['Envolvente'")
t("if (x > 3.7 && x < 4.9 && z > 8.45 &&", "if (x < 5.4 && z > 1.7 && z < 2.76 &&")
bloco("  if (vao && ['bronze'", "  if (n === 'vidro' ||", "  if (vao && ['bronze', 'vidro', 'inox'].includes(n)) return ['Janela', 'Caixilho em PVC Caixiave W76 com película à cor bronze e vidro duplo.'];\n")
t("(y > 1.6 || altos)", "(y > 1.6 || col || mic)")
t("if ((z > 1.75 || z > 1.62 && y < .88) && ['preto', 'inox'].includes(n)) return z > 3.3 ?", "if (z > 5.88 && ['preto', 'inox'].includes(n)) return mic ?")
t(": false ? ['Micro-ondas', 'Equipamento encastrado na coluna, à cor preta.']", "")
t("wc = z < 7.35 && (is1 ? x > 10.9 : x < 12.6)", "wc = is1 ? x > 10.9 && z > 1.5 : x < 12.6 && z > 1.75")
t("const ent = x > 5.1 && x < 6.7 && z > 7.95 && z < 8.65, roup = ent || x > 8.85 && x < 10.67 && z > 4.23 && z < 4.88 || x > 12.76 && z > 4.26 && z < 6.09;", "const ent = x > 7.15 && x < 8.76 && z < 1.55, roup = ent || x > 8.85 && x < 10.7 && z > 3.94 && z < 4.62 || x > 12.74 && z > 4.02 && z < 4.7 || x > 13.93 && z > 2.86 && z < 4.7;")
t("cerâmico Aleluia Flow Stone Sand, 45 × 90 cm", "cerâmico Aleluia Flow Stone Sand, 45 × 90 cm, junto à bancada, e madeira na restante área")
t("Os candeeiros da mesa e de chão e os dois focos da cozinha são proposta de decoração.", "O candeeiro da mesa e os três focos da cozinha são proposta de decoração.")
t("dv === 'IS da suite' || dv === 'Suite' && pos.y > 5.3, dv === 'Suite' && pos.y <= 5.3]", "dv === 'IS da suite' || dv === 'Suite' && pos.y < 3.7 && pos.x > 12.5, dv === 'Suite' && !(pos.y < 3.7 && pos.x > 12.5)]")
t("[[10.53, 7.980, Math.PI], [13.02, 7.980, Math.PI]]", "[[10.53, .969, 0], [13.02, .969, 0]]")
t("'IS da suite': 1.1, 'Quarto': 1.15, 'Suite': 1.2, 'Entrada': 1.25", "'IS da suite': 1.1, 'Quarto': .98, 'Suite': 1.02, 'Entrada': 1.15")
assert 'fração U' not in s, 'sobras da U'
t("let MAT;  ", "const refl = (n, s) => n === 'soalho' && s === 'entrada' ? 'sala' : s;      // soalho contínuo: uma só sonda, sem corte do brilho na fronteira sala/entrada\nlet MAT;  ")
t("z = SONDAS[s] || SONDAS.sala;", "z = SONDAS[refl(n, s)] || SONDAS.sala;"); t("envMap: env[s],", "envMap: env[refl(n, s)],"); t("o.material.envMap = LUZ[m][s];", "o.material.envMap = LUZ[m][refl(n, s)];")
D = f'{R}/visita-3d-v'; open(f'{D}/index.html', 'w').write(s); shutil.copy(f'{R}/../site/assets/plantas/V.svg', f'{D}/planta-V.svg')
for q in ('sala', 'quarto', 'is'): shutil.copy(f'{R}/visita-3d-u/imagem_{q}.webp', D)
