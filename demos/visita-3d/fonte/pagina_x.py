"""Gera a página da fração X (demos/visita-3d-x/index.html) a partir da página da fração U."""
import os, shutil
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-u/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração U</title>', '<title>Terrea, visita 3D à fração X</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T1 do empreendimento Terrea (fração X, 50,5 m², piso 3, a norte). A pessoa anda pela sala, cozinha em L, entrada, corredor, quarto e instalação sanitária na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural e luz da noite realistas, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração U, T2</h1>', '<h1>Fração X, T1</h1>'); t('</span> · 82,0 m² · Piso 3</p>', '</span> · 50,5 m² · Piso 3</p>'); t('A preparar a visita à fração U', 'A preparar a visita à fração X'); t('planta-U.svg', 'planta-X.svg')
# mapa: 100 unidades do desenho por metro
VB, OX, OZ = 1053.5, 14.216, .239; MX, MZ, ML, MA = 14.40, .55, 10.15, 8.55
UB, UX, UZ, U4 = 1508.5, .24, .236, (.50, .55, 14.55, 8.65)
t(f'width:{UB / U4[2]:.2f}%;left:{(UX - U4[0]) / U4[2] * 100:.2f}%;top:{(UZ - U4[1]) / U4[3] * 100:.2f}%', f'width:{VB / ML:.2f}%;left:{(OX - MX) / ML * 100:.2f}%;top:{(OZ - MZ) / MA * 100:.2f}%'); t(f'aspect-ratio:{U4[2]}/{U4[3]}', f'aspect-ratio:{ML}/{MA}')
bloco('/* planta: a caixa mostra', "$('mapaCx')", f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};\n')
t("['sala', 'cozinha', 'corredor', 'suite', 'quarto', 'is1', 'is2', 'fora']", "['sala', 'entrada', 'cozinha', 'corredor', 'quarto', 'is1', 'fora']")
bloco("const SONDAS = {", "let MAT;", """const SONDAS = {
  sala:     { p: [18.95, 1.35, 4.4],  a: [18.01, 0, 1.0],   b: [21.3, 2.4, 7.45] },
  entrada:  { p: [20.6, 1.35, 7.4],   a: [18.01, 0, 1.0],   b: [21.17, 2.4, 8.61] },
  cozinha:  { p: [22.4, 1.35, 2.4],   a: [18.01, 0, .99],   b: [24.0, 2.4, 3.98] },
  corredor: { p: [17.45, 1.35, 6.17], a: [16.89, 0, 5.72],  b: [21.3, 2.4, 6.63] },
  quarto:   { p: [17.3, 1.35, 3.4],   a: [14.97, 0, 1.0],   b: [17.89, 2.4, 5.59] },
  is1:      { p: [16.9, 1.35, 7.2],   a: [14.98, 0, 6.35],  b: [17.88, 2.4, 8.02] },
  fora:     { p: [0, 0, 0], a: [-1e4, -1e4, -1e4], b: [1e4, 1e4, 1e4] } };
""")
bloco("const DIV = {", "let nav, yaw", """const DIV = {
  'Sala': [20.95, 5.3, 18.7, 1.9, 1.0], 'Cozinha': [21.75, 2.9, 23.6, 1.7, 1.05], 'Entrada': [20.6, 8.05, 19.7, 3.0, 1.15], 'Corredor': [17.88, 6.38, 17.05, 5.45, 1.25], 'Quarto': [17.4, 5.2, 15.7, 2.2, .85], 'Inst. sanitária': [17.2, 7.02, 16.0, 7.95, 1.0] };
const nomeDe = (x, z) => x > 18.01 ? (x > 21.35 && z < 4 ? 'Cozinha' : z > 7.2 && x > 20.1 ? 'Entrada' : 'Sala') : z < 5.65 || x < 16.83 && z < 6.25 ? 'Quarto' : z < 6.7 && x > 16.83 ? 'Corredor' : 'Inst. sanitária';
""")
bloco("  const is1 = x > 8.85", "  if (g === 'especial' && z < 5)", """  const is1 = x > 14.9 && x < 17.92 && z < 8.05 && (z > 6.72 || x < 16.8 && z > 6.3), is = is1, coz = x > 21.28 && z < 4, altos = z > 3.3 || x < 21.92;
  const vao = !is && z < 1.12 && (y > .95 || x < 21.3);
""")
t("z < -.62 ? ['Envolvente'", "z < -.62 || x > 27 || x < 12 ? ['Envolvente'")
t("if (x > 3.7 && x < 4.9 && z > 8.45 &&", "if (x > 20.1 && x < 21.2 && z > 8.45 &&")
t("['Janela', x < 3.2 ?", "['Janela', x > 21.8 ?")
t("(is1 && Math.abs(x - 9.782) < .06 || is2 && Math.abs(x - 13.66) < .06)", "is1 && Math.abs(x - 15.89) < .06")
t("wc = z < 7.35 && (is1 ? x > 10.9 : x < 12.6), du = is1 ? x < 9.78 : x > 13.66;", "wc = z < 7.1 && x > 15.95 && x < 16.8, du = x < 15.89;")
t("const ent = x > 5.1 && x < 6.7 && z > 7.95 && z < 8.65, roup = ent || x > 8.85 && x < 10.67 && z > 4.23 && z < 4.88 || x > 12.76 && z > 4.26 && z < 6.09;", "const ent = x > 17.98 && x < 20.13 && z > 7.35 && z < 8.1, roup = ent || x > 14.9 && x < 15.62 && z > 4.38 && z < 5.65 || x > 15.5 && x < 16.8 && z > 5.52 && z < 6.25;")
t("[x > 11.7 ? 'Closet da suite' : 'Roupeiro',", "['Roupeiro',")
t("Os candeeiros da mesa e de chão e os dois focos da cozinha são proposta de decoração.", "O candeeiro da mesa e os dois focos da cozinha são proposta de decoração.")
t("ve = [dv === 'Inst. sanitária' || dv === 'Corredor', dv === 'IS da suite' || dv === 'Suite' && pos.y > 5.3, dv === 'Suite' && pos.y <= 5.3]", "ve = [dv === 'Inst. sanitária' || dv === 'Corredor', dv === 'Quarto']")
t("[[10.53, 7.980, Math.PI], [13.02, 7.980, Math.PI]]", "[[17.33, 7.980, Math.PI]]")
t("{ c = k; o.userData.i = 2; } else o.userData.i = k.x < 11.8 ? 0 : 1; }", "{ c = k; o.userData.i = 1; } else o.userData.i = 0; }")
t("new THREE.Vector3(Math.cos(f), Math.sin(f), 0)", "new THREE.Vector3(-Math.cos(f), Math.sin(f), 0)")
t("if ((z > 1.75 || z > 1.62 && y < .88) && ['preto', 'inox'].includes(n)) return z > 3.3 ? ['Micro-ondas', 'Equipamento encastrado na coluna, à cor preta.'] :", "if ((z > 1.75 || z > 1.62 && y < .88) && ['preto', 'inox'].includes(n)) return")      # T1: sem micro-ondas
t(": false ? ['Micro-ondas', 'Equipamento encastrado na coluna, à cor preta.']", "")
assert 'fração U' not in s and 'is2' not in s.replace("|| s === 'is2'", '') and 'Micro-ondas' not in s, 'sobras da U'
D = f'{R}/visita-3d-x'; open(f'{D}/index.html', 'w').write(s); shutil.copy(f'{R}/../site/assets/plantas/X.svg', f'{D}/planta-X.svg')
for q in ('sala', 'quarto', 'is'): shutil.copy(f'{R}/visita-3d-u/imagem_{q}.webp', D)
