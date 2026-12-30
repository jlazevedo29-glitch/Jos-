"""Gera a página da fração AF (demos/visita-3d-af/index.html) a partir da página da fração AG. A planta vem de tools/gerar-planta-af.py."""
import os, shutil, re
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-ag/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração AG</title>', '<title>Terrea, visita 3D à fração AF</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T1 do empreendimento Terrea (fração AF, 37,8 m², piso 5, com terraço a norte, a poente e a sul). A pessoa anda pela sala com cozinha aberta, corredor, quarto e instalação sanitária na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural e luz da noite realistas, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração AG, T2</h1>', '<h1>Fração AF, T1</h1>'); t('</span> · 66 m² · Piso 5</p>', '</span> · 37,8 m² · Piso 5</p>'); t('A preparar a visita à fração AG', 'A preparar a visita à fração AF'); t('planta-AG.svg', 'planta-AF.svg')
VB, OX, OZ = 620, .21, .42; MX, MZ, ML, MA = .35, .65, 5.95, 9.3      # mapa: 100 unidades do desenho por metro
i = s.index('#mapa img{'); j = s.index('\n', i); s = s[:i] + f'#mapa img{{position:absolute;width:{VB / ML:.2f}%;left:{(OX - MX) / ML * 100:.2f}%;top:{(OZ - MZ) / MA * 100:.2f}%;pointer-events:none}}' + s[j:]
t('aspect-ratio:9.9/9.3', f'aspect-ratio:{ML}/{MA}')
bloco('/* planta: a caixa mostra', "$('mapaCx')", f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};\n')
t("['sala', 'cozinha', 'hall', 'suite', 'quarto', 'is1', 'is2', 'fora']", "['sala', 'cozinha', 'hall', 'quarto', 'is1', 'fora']")
bloco("const SONDAS = {", "let MAT;", """const SONDAS = {
  sala:    { p: [4.5, 1.35, 7.2],   a: [.98, 0, 5.59],   b: [5.665, 2.4, 9.3] },
  cozinha: { p: [2.6, 1.35, 6.6],   a: [.98, 0, 5.59],   b: [5.665, 2.4, 9.3] },
  hall:    { p: [4.4, 1.35, 4.9],   a: [3.91, 0, 3.86],  b: [5.0, 2.4, 6.2] },
  quarto:  { p: [2.3, 1.35, 4.2],   a: [.98, 0, 1.04],   b: [3.79, 2.4, 5.29] },
  is1:     { p: [4.7, 1.35, 2.7],   a: [3.92, 0, 1.05],  b: [5.52, 2.4, 3.72] },
  fora:    { p: [0, 0, 0], a: [-1e4, -1e4, -1e4], b: [1e4, 1e4, 1e4] } };
""")
bloco("const DIV = {", "let nav, yaw", """const DIV = {
  'Sala': [4.75, 6.75, 2.0, 8.5, .9], 'Cozinha': [2.95, 7.05, 1.9, 5.6, 1.1], 'Corredor': [4.45, 6.1, 4.45, 2.0, 1.2], 'Quarto': [3.2, 4.35, 1.4, 2.0, .85], 'Inst. sanitária': [4.35, 3.3, 5.3, 2.0, 1.0] };
const nomeDe = (x, z) => x < 3.85 && z < 5.43 ? 'Quarto' : z < 3.79 ? 'Inst. sanitária' : z < 6.15 && x > 3.85 ? 'Corredor' : z < 7.15 && x < 3.7 ? 'Cozinha' : 'Sala';
""")
bloco("  const is1 = x > 1.25", "  if (g === 'movel') return DECOR;", """  const is1 = x > 3.9 && x < 5.54 && z > 1.02 && z < 3.75, is = is1, col = z > 5.57 && z < 6.2 && x > 1.07 && x < 3.95, coz = col;
  const vao = !is && (x < .98 || z > 9.3);
""")
t("x > 1.2 && x < 9.77 && z > 1.1 && z < 9.4", "x > 1 && x < 5.7 && z > 1.1 && z < 9.2")
bloco("const est = z > 9.9", "\n", "const est = x < .6 && x > -1.8 && z > 3.4 && z < 6.8 || Math.hypot(x + 1.7, z - 11.9) < .7;")
t("caixaAC(x + 0, z)", "caixaAC(x - 7.6, z)"); t("tapaVistas(x + 0, z)", "tapaVistas(x - 7.6, z)"); t("x < -11.6", "x < -4")
t("if (x < 1.95 && z > 6.05 && z < 7.12 &&", "if (x > 5.6 && z > 6.28 && z < 7.32 &&")
bloco("  if (x > 1.8 && x < 3.75 && z > 4.35", "  if (vao && ['bronze'", "")
t("(is1 && Math.abs(x - 2.81) < .06 || is2 && Math.abs(z - 1.958) < .06)", "is1 && Math.abs(z - 1.958) < .06")
t("(y > 1.6 || col || sul)", "(y > 1.6 || col)")
t("wc = is1 ? x < 1.9 && z < 5.46 : z < 2.66 && z > 1.96, du = is1 ? x > 2.81 : z < 1.958;", "wc = z < 2.8 && z > 1.96, du = z < 1.958;")
bloco("  const ent = x < 1.87", "  if (n === 'greige' || roup", "  const ent = x > 4.82 && z > 3.84 && z < 6.3, roup = ent || x < 2.9 && z > 4.65 && z < 5.32;\n")
t("ent ? ['Armário da sala', 'Duas portas lacadas à face da parede da televisão, em bege/greige mate. Inclui o quadro elétrico. Solução proposta.'] : [cas ? 'Armário da entrada' : 'Roupeiro', 'Lacado mate bege/greige, com interior em melamina.']", "ent ? ['Armário do corredor', 'Lacado mate bege/greige, com interior em melamina. Inclui a bomba de calor, o quadro elétrico e a máquina de lavar roupa.'] : ['Roupeiro', 'Lacado mate bege/greige, com interior em melamina.']")
t("ve = [dv === 'Inst. sanitária' || dv === 'Hall dos quartos', dv === 'IS da suite' || dv === 'Suite']", "ve = [dv === 'Inst. sanitária' || dv === 'Corredor', dv === 'Quarto']")
t("{ 'Hall dos quartos': 1.35, 'Quarto': 1.12, 'Suite': 1.12 } : { 'Inst. sanitária': 1.15, 'IS da suite': 1.15, 'Quarto': 1.15, 'Suite': 1.15, 'Hall dos quartos': 1.4 }", "{ 'Corredor': 1.35, 'Quarto': 1.12 } : { 'Inst. sanitária': 1.15, 'Quarto': .92, 'Sala': .88, 'Cozinha': .9, 'Corredor': 1.4 }")
t("[[6.511, 3.066, -Math.PI / 2], [2.27, 5.904, Math.PI]]", "[[5.479, 3.225, -Math.PI / 2]]")
# espelho pousado do quarto: 60 x 174 cm, encostado à parede poente
bloco("    for (const o of espFixo) o.userData.i", "    const d = DIV.Sala;", """    { const f = 3.21 * Math.PI / 180, q = esp(new THREE.PlaneGeometry(.60, 1.741), 1536); let c; for (const o of espFixo) { const b = new THREE.Box3().setFromObject(o), k = b.getCenter(new THREE.Vector3()); if (k.x < 3) { c = k; o.userData.i = 1; } else o.userData.i = 0; }
      const nv = new THREE.Vector3(Math.cos(f), Math.sin(f), 0); q.position.copy(c).addScaledVector(nv, .002); q.lookAt(q.position.clone().add(nv)); }
""")
t('e os três focos da cozinha são proposta', 'e os dois focos da cozinha são proposta')
t("if ((mic || z > 7.4 && z < 8.2) && ['preto', 'inox'].includes(n)) return mic ? ['Micro-ondas', 'Equipamento encastrado na coluna, à cor preta.'] : y > 1.5", "if (x < 1.7 && ['preto', 'inox'].includes(n)) return y > 1.5")
s = re.sub(r" 'Suite': \['quarto'[^\]]*\],", '', s); s = re.sub(r" 'IS da suite': \['is'[^\]]*\],", '', s)
assert 'fração AG' not in s and 'uite' not in s and 'is2 ' not in s and 'Hall' not in s, 'sobras da AG'
D = f'{R}/visita-3d-af'; open(f'{D}/index.html', 'w').write(s)
for q in ('sala', 'quarto', 'is'): shutil.copy(f'{R}/visita-3d-ag/imagem_{q}.webp', D)
