"""Gera a página da fração H (demos/visita-3d-h/index.html) a partir da página da fração W."""
import os, shutil
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-w/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração W</title>', '<title>Terrea, visita 3D à fração H</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T1 do empreendimento Terrea (fração H, 41,3 m², piso 1, a sul e poente). A pessoa anda pela sala com cozinha aberta, entrada, quarto e instalação sanitária na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural e luz da noite realistas, floreira exterior, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração W, T1</h1>', '<h1>Fração H, T1</h1>'); t('</span> · 42,9 m² · Piso 3</p>', '</span> · 41,3 m² · Piso 1</p>'); t('A preparar a visita à fração W', 'A preparar a visita à fração H'); t('planta-W.svg', 'planta-H.svg')
# mapa: 100 unidades do desenho por metro
VB, OX, OZ = 1116.2, .235, .24; MX, MZ, ML, MA = .17, .17, 11.3, 7.36
W4 = (14.40, .50, 8.75, 8.75)
t(f'width:{910.3 / W4[2]:.2f}%;left:{(14.218 - W4[0]) / W4[2] * 100:.2f}%;top:{(.134 - W4[1]) / W4[3] * 100:.2f}%', f'width:{VB / ML:.2f}%;left:{(OX - MX) / ML * 100:.2f}%;top:{(OZ - MZ) / MA * 100:.2f}%'); t(f'aspect-ratio:{W4[2]}/{W4[3]}', f'aspect-ratio:{ML}/{MA}')
bloco('/* planta: a caixa mostra', "$('mapaCx')", f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};\n')
t("['sala', 'entrada', 'cozinha', 'corredor', 'quarto', 'is1', 'fora']", "['sala', 'entrada', 'cozinha', 'quarto', 'is1', 'fora']")
bloco("const SONDAS = {", "let MAT;", """const SONDAS = {
  sala:     { p: [3.9, 1.35, 4.1],    a: [1.0, 0, 1.0],     b: [5.77, 2.4, 6.11] },
  entrada:  { p: [5.1, 1.35, 2.2],    a: [1.0, 0, 1.3],     b: [5.77, 2.4, 6.11] },
  cozinha:  { p: [1.95, 1.35, 4.1],   a: [1.0, 0, 1.0],     b: [5.77, 2.4, 6.11] },
  quarto:   { p: [7.25, 1.35, 5.3],   a: [6.49, 0, 3.4],    b: [10.05, 2.4, 6.11] },
  is1:      { p: [7.2, 1.35, 2.25],   a: [5.9, 0, 1.336],   b: [8.693, 2.4, 3.266] },
  fora:     { p: [0, 0, 0], a: [-1e4, -1e4, -1e4], b: [1e4, 1e4, 1e4] } };
""")
bloco("const DIV = {", "let nav, yaw", """const DIV = {
  'Sala': [5.35, 2.98, 2.7, 5.0, .85], 'Cozinha': [2.15, 5.7, 1.35, 3.0, 1.0], 'Entrada': [5.2, 1.8, 2.7, 3.0, .95], 'Quarto': [6.7, 5.5, 9.4, 3.7, .85], 'Inst. sanitária': [6.2, 2.35, 8.4, 2.6, 1.0] };
const nomeDe = (x, z) => x < 5.83 ? (x < 2.5 ? 'Cozinha' : x > 4.3 && z < 2.9 ? 'Entrada' : 'Sala') : z < 2.95 || x > 6.49 && z < 3.34 ? 'Inst. sanitária' : 'Quarto';
""")
bloco("  const is1 = x > 14.9", "  if (g === 'movel') return DECOR;", """  const is1 = x > 5.88 && x < 8.72 && z > 1.3 && (z < 2.83 || x > 6.49 && z < 3.28), is = is1, altos = z < 2.82, coz = x < 1.72 && z < 5.85;
  const vao = !is && z > 6.09;
""")
bloco("  if (g === 'fora' && z < 7.7 && x > 22)", "  if (x > 19.6 &&", """  if (g === 'fora' && z < 6.0) return acabamento('greige', 'fixo', { x: 1.6, y, z });      // junta entre portas da cozinha
  if (g === 'fora' && ['folha', 'graminea', 'espiga', 'prata', 'alfazema'].includes(n)) return ['Plantas da floreira', 'Sugestão ilustrativa: gramíneas, sálvia-russa e arbustos. O projeto prevê terra vegetal com relva.'];
  if (g === 'fora') return n === 'relva' ? ['Floreira', 'Terra vegetal com relva.'] : n === 'bronze' ? x > 9.3 && x < 10.7 && y < .97 ? ['Caixa da máquina exterior', 'Caixa de ocultação do ar condicionado, em chapa de aço lacada à cor bronze.'] : ['Pilar', 'Aço lacado à cor bronze.'] : z > 6.88 && z < 7.75 && y < 1 && x < 8.9 ? ['Floreira', 'Betão pré-fabricado à vista, pigmentado à cor bege.'] : z > 7.3 && z < 7.75 && y < 1 && x > 8.8 && x < 10.7 ? ['Muro exterior', 'Betão pré-fabricado à vista, em continuidade com a floreira.'] : y < .02 ? ['Pavimento exterior', 'Lajetas de betão, 50 × 50 cm.'] : ['Betão', 'Painéis de fachada em betão pré-fabricado à vista, pigmentado à cor bege.'];
""")
t("if (x > 19.6 && z > 1.74 && z < 2.78 &&", "if (x > 4.65 && x < 5.77 && z < 1.42 &&")
t("Math.abs(x - 15.89) < .06", "Math.abs(x - 7.793) < .06")
t("if (z < 5.9 && ['preto', 'inox']", "if (z > 4.4 && ['preto', 'inox']")
t("wc = z > 1.7 && x > 15.95 && x < 16.8, du = x < 15.89;", "wc = z < 2.1 && x > 6.55 && x < 7.4, du = x > 7.79;")
t("    if (n === 'lencol') return DECOR;\n", "    if (n === 'lencol') return DECOR;\n    if (x < 6.55 && z < 1.96 && ['greige', 'madeira', 'lacado'].includes(n) && y > .075) return ['Coluna de lavandaria', 'Lacado mate bege/greige, com abertura por toque.'];\n")
t("const ent = x > 17.98 && x < 19.74 && z < 1.55, roup = ent || x > 14.9 && x < 15.62 && z > 3.3 && z < 4.6 || x > 15.5 && x < 16.8 && z > 2.7 && z < 3.42;", "const ent = x > 5.7 && x < 6.42 && z > 2.9 && z < 4.95, roup = ent || x > 9.95 && z > 3.35 && z < 5.9;")
t("Inclui o quadro elétrico e a máquina de lavar roupa.", "Inclui o quadro elétrico.")
t("O candeeiro da mesa e os dois focos da cozinha são proposta de decoração.", "Os três focos da cozinha são proposta de decoração.")
# através da janela identifica-se a floreira e não o vidro
i = s.index("  const nv = h.face.normal.clone()"); s = s[:i] + "  if (h.object.userData.n === 'vidro' && h.point.z > 6.09) h = hs.find(k => k.object.userData.n !== 'vidro' && k.object.userData.g === 'fora' && k.point.z > 6.88 && k.point.z < 7.75) || h;   // através da janela\n" + s[i:]
t("ve = [dv === 'Inst. sanitária' || dv === 'Corredor', dv === 'Quarto']", "ve = [dv === 'Inst. sanitária' || pos.x > 4 && pos.x < 5.83 && pos.y > 1.6 && pos.y < 3.2]")
t("[[17.33, .988, 0]]", "[[7.054, 3.224, Math.PI]]")
bloco("    { const f = 2.7 * Math.PI / 180", "    const d = DIV.Sala;", "    for (const o of espFixo) o.userData.i = 0;\n")
assert 'fração W' not in s and 'orredor\': [' not in s, 'sobras da W'
D = f'{R}/visita-3d-h'; open(f'{D}/index.html', 'w').write(s); shutil.copy(f'{R}/../site/assets/plantas/H.svg', f'{D}/planta-H.svg')
for q in ('sala', 'quarto', 'is'): shutil.copy(f'{R}/visita-3d-w/imagem_{q}.webp', D)
shutil.copy(f'{R}/visita-3d-w/tex/soalho_g.webp', f'{D}/tex/')
