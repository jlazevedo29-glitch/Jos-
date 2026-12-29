"""Gera a página da fração W (demos/visita-3d-w/index.html) a partir da página da fração U."""
import os, shutil
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-u/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração U</title>', '<title>Terrea, visita 3D à fração W</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T1 do empreendimento Terrea (fração W, 42,9 m², piso 3, a sul). A pessoa anda pela sala com cozinha aberta, entrada, corredor, quarto e instalação sanitária na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural e luz da noite realistas, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração U, T2</h1>', '<h1>Fração W, T1</h1>'); t('</span> · 82,0 m² · Piso 3</p>', '</span> · 42,9 m² · Piso 3</p>'); t('A preparar a visita à fração U', 'A preparar a visita à fração W'); t('planta-U.svg', 'planta-W.svg')
# mapa: 100 unidades do desenho por metro
VB, OX, OZ = 910.3, 14.218, .134; MX, MZ, ML, MA = 14.40, .50, 8.75, 8.75
UB, UX, UZ, U4 = 1508.5, .24, .236, (.50, .55, 14.55, 8.65)
t(f'width:{UB / U4[2]:.2f}%;left:{(UX - U4[0]) / U4[2] * 100:.2f}%;top:{(UZ - U4[1]) / U4[3] * 100:.2f}%', f'width:{VB / ML:.2f}%;left:{(OX - MX) / ML * 100:.2f}%;top:{(OZ - MZ) / MA * 100:.2f}%'); t(f'aspect-ratio:{U4[2]}/{U4[3]}', f'aspect-ratio:{ML}/{MA}')
bloco('/* planta: a caixa mostra', "$('mapaCx')", f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};\n')
t("['sala', 'cozinha', 'corredor', 'suite', 'quarto', 'is1', 'is2', 'fora']", "['sala', 'entrada', 'cozinha', 'corredor', 'quarto', 'is1', 'fora']")
bloco("const SONDAS = {", "let MAT;", """const SONDAS = {
  sala:     { p: [19.3, 1.35, 5.3],   a: [18.02, 0, 1.5],   b: [22.57, 2.4, 7.97] },
  entrada:  { p: [18.9, 1.35, 2.3],   a: [18.02, 0, 1.5],   b: [19.75, 2.4, 7.97] },
  cozinha:  { p: [21.6, 1.35, 6.4],   a: [18.02, 0, 3.46],  b: [22.57, 2.4, 7.97] },
  corredor: { p: [17.45, 1.35, 2.8],  a: [16.89, 0, 2.34],  b: [19.71, 2.4, 3.25] },
  quarto:   { p: [17.4, 1.35, 5.2],   a: [14.97, 0, 3.38],  b: [17.9, 2.4, 7.97] },
  is1:      { p: [16.9, 1.35, 1.75],  a: [14.98, 0, .946],  b: [17.88, 2.4, 2.62] },
  fora:     { p: [0, 0, 0], a: [-1e4, -1e4, -1e4], b: [1e4, 1e4, 1e4] } };
""")
bloco("const DIV = {", "let nav, yaw", """const DIV = {
  'Sala': [20.75, 4.55, 18.6, 7.2, .85], 'Cozinha': [20.95, 7.2, 22.3, 5.6, 1.05], 'Entrada': [18.85, 2.0, 19.7, 6.2, 1.1], 'Corredor': [17.88, 2.75, 17.05, 3.7, 1.25], 'Quarto': [17.4, 3.75, 15.7, 6.8, .85], 'Inst. sanitária': [17.2, 2.0, 16.0, 1.05, 1.0] };
const nomeDe = (x, z) => x > 17.95 ? (x > 20.72 && z > 5.1 ? 'Cozinha' : z < 3.2 ? 'Entrada' : 'Sala') : z > 3.3 || x < 16.83 && z > 2.7 ? 'Quarto' : z > 2.27 && x > 16.83 ? 'Corredor' : 'Inst. sanitária';
""")
bloco("  const is1 = x > 8.85", "  if (g === 'movel') return DECOR;", """  const is1 = x > 14.9 && x < 17.92 && z > .9 && (z < 2.23 || x < 16.8 && z < 2.65), is = is1, altos = z < 5.17, coz = x > 21.28 && z > 3.4;
  const vao = !is && z > 7.95;
  if (g === 'especial' && z > 3.5) return ['Espelho pousado', 'Espelho de 1,20 × 2,10 m com moldura em carvalho. Elemento ilustrativo, não incluído na fração.'];
""")
t("  if (g === 'fora') return n === 'bronze'", "  if (g === 'fora' && z < 7.7 && x > 22) return acabamento('greige', 'fixo', { x: 21.9, y, z });      // junta entre portas da cozinha\n  if (g === 'fora') return n === 'bronze'")
t("z < -.62 ? ['Envolvente'", "z > 9.25 ? ['Envolvente'")
t("if (x > 3.7 && x < 4.9 && z > 8.45 &&", "if (x > 19.6 && z > 1.74 && z < 2.78 &&")
bloco("  if (vao && ['bronze'", "  if (n === 'vidro' ||", "  if (vao && ['bronze', 'vidro', 'inox'].includes(n)) return ['Janela', 'Caixilho em PVC Caixiave W76 com película à cor bronze e vidro duplo.'];\n")
t("(is1 && Math.abs(x - 9.782) < .06 || is2 && Math.abs(x - 13.66) < .06)", "is1 && Math.abs(x - 15.89) < .06")
t("if ((z > 1.75 || z > 1.62 && y < .88) && ['preto', 'inox'].includes(n)) return z > 3.3 ? ['Micro-ondas', 'Equipamento encastrado na coluna, à cor preta.'] :", "if (z < 5.9 && ['preto', 'inox'].includes(n)) return")
t(": false ? ['Micro-ondas', 'Equipamento encastrado na coluna, à cor preta.']", "")
t("wc = z < 7.35 && (is1 ? x > 10.9 : x < 12.6), du = is1 ? x < 9.78 : x > 13.66;", "wc = z > 1.7 && x > 15.95 && x < 16.8, du = x < 15.89;")
t("const ent = x > 5.1 && x < 6.7 && z > 7.95 && z < 8.65, roup = ent || x > 8.85 && x < 10.67 && z > 4.23 && z < 4.88 || x > 12.76 && z > 4.26 && z < 6.09;", "const ent = x > 17.98 && x < 19.74 && z < 1.55, roup = ent || x > 14.9 && x < 15.62 && z > 3.3 && z < 4.6 || x > 15.5 && x < 16.8 && z > 2.7 && z < 3.42;")
t("[x > 11.7 ? 'Closet da suite' : 'Roupeiro',", "['Roupeiro',")
t("cerâmico Aleluia Flow Stone Sand, 45 × 90 cm", "cerâmico Aleluia Flow Stone Sand, 45 × 90 cm, junto à bancada, e madeira na restante área")
t("Os candeeiros da mesa e de chão e os dois focos da cozinha são proposta de decoração.", "O candeeiro da mesa e os dois focos da cozinha são proposta de decoração.")
t("ve = [dv === 'Inst. sanitária' || dv === 'Corredor', dv === 'IS da suite' || dv === 'Suite' && pos.y > 5.3, dv === 'Suite' && pos.y <= 5.3]", "ve = [dv === 'Inst. sanitária' || dv === 'Corredor', dv === 'Quarto']")
t("[[10.53, 7.980, Math.PI], [13.02, 7.980, Math.PI]]", "[[17.33, .969, 0]]")
t("{ c = k; o.userData.i = 2; } else o.userData.i = k.x < 11.8 ? 0 : 1; }", "{ c = k; o.userData.i = 1; } else o.userData.i = 0; }")
t("new THREE.Vector3(Math.cos(f), Math.sin(f), 0)", "new THREE.Vector3(-Math.cos(f), Math.sin(f), 0)")
t("'Quarto': 1.15, 'Suite': 1.2, 'Entrada': 1.25", "'Quarto': .98, 'Suite': 1.02, 'Entrada': 1.15")
assert 'fração U' not in s and 'is2' not in s.replace("|| s === 'is2'", '') and 'Micro-ondas' not in s, 'sobras da U'
D = f'{R}/visita-3d-w'; open(f'{D}/index.html', 'w').write(s); shutil.copy(f'{R}/../site/assets/plantas/W.svg', f'{D}/planta-W.svg')
for q in ('sala', 'quarto', 'is'): shutil.copy(f'{R}/visita-3d-u/imagem_{q}.webp', D)
