"""Gera a página da fração AG (demos/visita-3d-ag/index.html) a partir da página da fração V. A planta vem de tools/gerar-planta-ag.py (a do site está errada)."""
import os, shutil
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-v/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração V</title>', '<title>Terrea, visita 3D à fração AG</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T2 do empreendimento Terrea (fração AG, cerca de 66 m², piso 5, com terraço a norte e a sul). A pessoa anda pela sala com cozinha aberta, hall, suite, quarto e instalações sanitárias na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural e luz da noite realistas, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração V, T2</h1>', '<h1>Fração AG, T2</h1>'); t('</span> · 70,8 m² · Piso 3</p>', '</span> · 66 m² · Piso 5</p>'); t('A preparar a visita à fração V', 'A preparar a visita à fração AG'); t('planta-V.svg', 'planta-AG.svg')
# mapa: 100 unidades do desenho por metro
VB, OX, OZ = 1012, -.12, .42; MX, MZ, ML, MA = .15, .65, 9.9, 9.3
UB, UX, UZ, U4 = 1312.5, 2.205, .132, (2.45, .55, 12.65, 8.75)
t(f'width:{UB / U4[2]:.2f}%;left:{(UX - U4[0]) / U4[2] * 100:.2f}%;top:{(UZ - U4[1]) / U4[3] * 100:.2f}%', f'width:{VB / ML:.2f}%;left:{(OX - MX) / ML * 100:.2f}%;top:{(OZ - MZ) / MA * 100:.2f}%'); t(f'aspect-ratio:{U4[2]}/{U4[3]}', f'aspect-ratio:{ML}/{MA}')
bloco('/* planta: a caixa mostra', "$('mapaCx')", f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};\n')
t("['sala', 'entrada', 'cozinha', 'corredor', 'suite', 'quarto', 'is1', 'is2', 'fora']", "['sala', 'cozinha', 'hall', 'suite', 'quarto', 'is1', 'is2', 'fora']")
bloco("const SONDAS = {", "let MAT;", """const SONDAS = {
  sala:    { p: [4.6, 1.35, 7.0],   a: [1.82, 0, 6.08],  b: [9.75, 2.4, 9.56] },
  cozinha: { p: [8.6, 1.35, 7.1],   a: [1.82, 0, 5.49],  b: [9.75, 2.4, 9.56] },
  hall:    { p: [5.45, 1.35, 4.4],  a: [4.79, 0, 3.72],  b: [6.15, 2.4, 5.36] },
  suite:   { p: [3.6, 1.35, 3.9],   a: [1.17, 0, 1.2],   b: [4.66, 2.4, 4.48] },
  quarto:  { p: [7.4, 1.35, 4.1],   a: [6.3, 0, 1.2],    b: [9.75, 2.4, 5.08] },
  is1:     { p: [2.35, 1.35, 5.1],  a: [1.29, 0, 4.63],  b: [3.71, 2.4, 5.95] },
  is2:     { p: [5.6, 1.35, 2.7],   a: [4.79, 0, 1.05],  b: [6.55, 2.4, 3.57] },
  fora:    { p: [0, 0, 0], a: [-1e4, -1e4, -1e4], b: [1e4, 1e4, 1e4] } };
""")
bloco("const DIV = {", "let nav, yaw", """/* terraço, em coordenadas da AG: caixas PO 04 e PO 01, e tapa-vistas de separação */
const caixaAC = (x, z) => x > 9.6 && x < 10.29 && z > -2.2 && z < .75 || x > -3.85 && x < -2.47 && z > -.87 && z < -.02;
const tapaVistas = (x, z) => Math.abs(x - 9.947) < .04 || Math.abs(x + .45) < .04 && z < .5 || Math.abs(x + .82) < .04 && z > 9.7;
const DIV = {
  'Sala': [2.35, 6.75, 7.4, 8.6, .8], 'Cozinha': [7.0, 6.42, 9.7, 7.4, 1.1], 'Hall dos quartos': [5.3, 4.95, 5.75, 2.5, 1.2], 'Suite': [3.75, 4.2, 1.5, 2.0, .85], 'IS da suite': [2.7, 4.9, 1.9, 5.9, 1.0], 'Quarto': [7.2, 4.55, 9.2, 1.9, .85], 'Inst. sanitária': [5.1, 3.3, 6.3, 1.5, 1.0] };
const nomeDe = (x, z) => z > 5.43 && !(x < 3.8 && z < 6.02) ? (x > 8.45 || x > 6.8 && z < 6.75 ? 'Cozinha' : 'Sala') : x < 3.8 && z > 4.55 ? 'IS da suite' : x < 4.72 ? 'Suite' : x < 6.7 && z < 3.64 ? 'Inst. sanitária' : x < 6.22 ? 'Hall dos quartos' : 'Quarto';
""")
bloco("  const is1 = x > 8.85", "  if (g === 'movel') return DECOR;", """  const is1 = x > 1.25 && x < 3.75 && z > 4.52 && z < 5.98, is2 = x > 4.77 && x < 6.6 && z > 1.02 && z < 3.62, is = is1 || is2, col = z > 5.48 && z < 6.13 && x > 7.33 && x < 9.2, mic = col && x > 8.56, sul = x > 9.1 && z > 8.7, coz = col || x > 9.1 && z > 5.48;
  const vao = !is && (z < 1.03 || z > 9.5);
""")
bloco("  if (g === 'fora' && z < 7.7 && x < 3)", "  if (x < 5.4", """  if (g === 'fora' && x > 1.2 && x < 9.77 && z > 1.1 && z < 9.4) return acabamento('greige', 'fixo', { x, y, z });      // juntas entre portas de armário
  if (g === 'fora') { const est = z > 9.9 && z < 12.1 && x > 3.6 && x < 7.4 || z < .7 && z > -.6 && x > 4.4 && x < 6.8 || Math.hypot(x - 1.7, z - 11.9) < .7;
    return ['linho', 'estremoz', 'ardosia', 'oliva', 'terra', 'areia'].includes(n) || n === 'bronze' && est && y < .9 ? ['Mobiliário de exterior', 'Elemento ilustrativo, não incluído na fração.'] : ['bronze', 'preto', 'junta'].includes(n) && caixaAC(x + 0, z) && y < 1.09 ? ['Caixa das unidades exteriores', 'Lâminas horizontais e chapa lisa em aço galvanizado, lacado a pó à cor bronze. Oculta as unidades exteriores do ar condicionado.'] : n === 'bronze' && tapaVistas(x + 0, z) ? ['Tapa-vistas', 'Chapa lisa lacada à cor dos caixilhos, com 1,80 m de altura e ponta arredondada.'] : n === 'bronze' ? ['Guarda do terraço', 'Aço lacado à cor bronze. Desenho ilustrativo.'] : z > 13.9 || z < -3.9 || x < -11.6 || y < -.5 ? ['Envolvente', 'Representação ilustrativa do espaço exterior.'] : n === 'creme' ? ['Faixa de godo', 'Godo lavado, entre as lajetas e o bordo da cobertura.'] : y < .02 ? ['Pavimento do terraço', 'Lajetas de betão.'] : y > 2.55 ? ['Pala da cobertura', 'Betão à vista, pigmentado à cor bege.'] : ['Betão', 'Painéis de fachada em betão pré-fabricado à vista, pigmentado à cor bege.']; }
""")
t("if (x < 5.4 && z > 1.7 && z < 2.76 &&", "if (x < 1.95 && z > 6.05 && z < 7.12 &&")
t("  if (vao && ['bronze'", "  if (x > 1.8 && x < 3.75 && z > 4.35 && z < 4.66 && ['lacado', 'inox', 'junta'].includes(n) && y > .001) return ['Porta de correr', 'Folha lacada à cor das paredes, do chão ao teto, com calha embutida e puxador entalhado.'];\n  if (vao && ['bronze'")
t("(is1 && Math.abs(x - 9.782) < .06 || is2 && Math.abs(x - 13.66) < .06)", "(is1 && Math.abs(x - 2.81) < .06 || is2 && Math.abs(z - 1.958) < .06)")
t("(y > 1.6 || col || mic)", "(y > 1.6 || col || sul)")
t("if (z > 5.88 && ['preto', 'inox'].includes(n)) return mic ?", "if ((mic || z > 7.4 && z < 8.2) && ['preto', 'inox'].includes(n)) return mic ?")
t("wc = is1 ? x > 10.9 && z > 1.5 : x < 12.6 && z > 1.75, du = is1 ? x < 9.78 : x > 13.66;", "wc = is1 ? x < 1.9 && z < 5.46 : z < 2.66 && z > 1.96, du = is1 ? x > 2.81 : z < 1.958;")
t("const ent = x > 7.15 && x < 8.76 && z < 1.55, roup = ent || x > 8.85 && x < 10.7 && z > 3.94 && z < 4.62 || x > 12.74 && z > 4.02 && z < 4.7 || x > 13.93 && z > 2.86 && z < 4.7;", "const ent = x < 1.87 && z > 8.2, cas = x > 3.8 && x < 4.78 && z > 5.45 && z < 6.12, roup = ent || cas || x > 3.99 && x < 4.7 && z > 1.25 && z < 3.72 || x > 3.8 && x < 4.7 && z > 4.54 && z < 5.08 || x > 7.92 && x < 9.77 && z > 4.44 && z < 5.1;")
t("ent ? ['Armário da entrada', 'Lacado mate bege/greige, com interior em melamina. Inclui o quadro elétrico e a máquina de lavar roupa. O aro em carvalho segue a imagem de conceito.'] : [x > 11.7 ? 'Closet da suite' : 'Roupeiro',", "ent ? ['Armário da sala', 'Duas portas lacadas à face da parede da televisão, em bege/greige mate. Inclui o quadro elétrico. Solução proposta.'] : [cas ? 'Armário da entrada' : 'Roupeiro',")
t("A disposição, a varanda e os acabamentos", "A disposição, o terraço e os acabamentos")
t("dv === 'Corredor', dv === 'IS da suite' || dv === 'Suite' && pos.y < 3.7 && pos.x > 12.5, dv === 'Suite' && !(pos.y < 3.7 && pos.x > 12.5)]", "dv === 'Hall dos quartos', dv === 'IS da suite' || dv === 'Suite']")
t("{ 'Entrada': 1.2, 'Corredor': 1.35, 'Quarto': 1.12, 'Suite': 1.12 } : { 'Inst. sanitária': 1.15, 'IS da suite': 1.1, 'Quarto': .98, 'Suite': 1.02, 'Entrada': 1.15, 'Corredor': 1.5 }", "{ 'Hall dos quartos': 1.35, 'Quarto': 1.12, 'Suite': 1.12 } : { 'Inst. sanitária': 1.15, 'IS da suite': 1.15, 'Quarto': 1.15, 'Suite': 1.15, 'Hall dos quartos': 1.4 }")
t("a partir do projeto de eletricidade.'", "em posições propostas por analogia com os outros pisos.'"); t("O candeeiro da mesa e os três focos da cozinha são proposta de decoração.", "O candeeiro da mesa é proposta de decoração.")
t("[[10.53, .969, 0], [13.02, .969, 0]]", "[[6.511, 3.066, -Math.PI / 2], [2.27, 5.904, Math.PI]]")
bloco("    { const f = 2.7 * Math.PI / 180", "    const d = DIV.Sala;", "    for (const o of espFixo) o.userData.i = new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3()).x > 4.5 ? 0 : 1;\n")
assert 'fração V' not in s and 'varanda' not in s.replace('guarda da varanda', '') and 'Corredor' not in s, 'sobras da V'
D = f'{R}/visita-3d-ag'; open(f'{D}/index.html', 'w').write(s)
for q in ('sala', 'quarto', 'is'): shutil.copy(f'{R}/visita-3d-v/imagem_{q}.webp', D)
