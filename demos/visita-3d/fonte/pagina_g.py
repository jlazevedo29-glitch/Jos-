"""Gera a página da fração G (demos/visita-3d-g/index.html) a partir da página da fração H. O terraço é uma zona à parte: passa-se da sala ou do quarto para lá com um escurecer curto."""
import os, shutil
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-h/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração H</title>', '<title>Terrea, visita 3D à fração G</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T1 do empreendimento Terrea (fração G, 48,3 m², piso 1, a norte, com terraço de 41 m²). A pessoa anda pela sala com cozinha aberta, entrada, corredor, quarto, instalação sanitária e terraço na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural e luz da noite realistas, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração H, T1</h1>', '<h1>Fração G, T1</h1>'); t('</span> · 41,3 m² · Piso 1</p>', '</span> · 48,3 m² + terraço · Piso 1</p>'); t('A preparar a visita à fração H', 'A preparar a visita à fração G'); t('planta-H.svg', 'planta-G.svg')
MX, MZ, ML, MA = .353, -5.9, 9.15, 14.95
t('width:98.78%;left:0.58%;top:0.95%', 'width:100%;left:0;top:0'); t('aspect-ratio:11.3/7.36', f'aspect-ratio:{ML}/{MA}')
bloco('/* planta: a caixa mostra', "$('mapaCx')", f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};\n')
t("['sala', 'entrada', 'cozinha', 'quarto', 'is1', 'fora']", "['sala', 'cozinha', 'entrada', 'corredor', 'quarto', 'is1', 'fora']")
bloco("const SONDAS = {", "let MAT;", """const SONDAS = {
  sala:     { p: [4.55, 1.35, 5.4],   a: [2.504, 0, 1.01],  b: [5.594, 2.4, 8.628] },
  cozinha:  { p: [1.95, 1.35, 2.6],   a: [.804, 0, 1.01],   b: [5.594, 2.4, 4.208] },
  entrada:  { p: [4.9, 1.35, 7.3],    a: [2.504, 0, 1.01],  b: [5.594, 2.4, 8.628] },
  corredor: { p: [6.15, 1.35, 6.44],  a: [2.504, 0, 5.952], b: [6.695, 2.4, 6.922] },
  quarto:   { p: [7.0, 1.35, 4.6],    a: [5.909, 0, 1.01],  b: [8.709, 2.4, 5.832] },
  is1:      { p: [6.9, 1.35, 7.5],    a: [5.729, 0, 6.587], b: [8.494, 2.4, 8.311] },
  fora:     { p: [0, 0, 0], a: [-1e4, -1e4, -1e4], b: [1e4, 1e4, 1e4] } };
""")
bloco("const DIV = {", "let nav, yaw", """const DIV = {
  'Sala': [5.0, 6.3, 3.9, 1.6, .95], 'Cozinha': [2.35, 3.45, .9, 2.1, 1.1], 'Entrada': [5.05, 7.6, 3.2, 5.0, .95], 'Quarto': [6.35, 5.3, 8.1, 2.3, .85], 'Inst. sanitária': [6.35, 7.2, 7.6, 7.75, 1.0], 'Terraço': [5.0, .1, 4.6, -4.5, .95] };
const LAFORA = z => z < .85, nomeDe = (x, z) => LAFORA(z) ? 'Terraço' : x < 5.65 ? (x < 2.504 && z < 4.21 ? 'Cozinha' : z > 6.9 ? 'Entrada' : 'Sala') : z < 5.89 ? 'Quarto' : x < 6.755 && z < 6.98 ? 'Corredor' : 'Inst. sanitária';
""")
# passagem para o terraço e de volta
bloco("function irPara(nome) {", "\n", """function salta(x, z, ol) { if (salta.a) return; salta.a = 1; const p = perto(x, z) || [x, z], f = () => { pos.set(...p); rota = []; vel.set(0, 0); if (ol) { yaw = ol.yaw; pit = ol.pit; } olhar = null; brilhoAlvo = 1; salta.a = 0; }; if (matchMedia('(prefers-reduced-motion:reduce)').matches) return f(); brilhoAlvo = .04; setTimeout(f, 280); }
function vaiA(x, z) { const p = perto(x, z); if (p && LAFORA(p[1]) !== LAFORA(pos.y)) { rota = []; salta(...p); } else rota = caminho(x, z); }
function irPara(nome) { const d = DIV[nome], [a, b] = dirPara(d[0], d[1], d[2], d[3], d[4]); if (LAFORA(d[1]) !== LAFORA(pos.y)) salta(d[0], d[1], { yaw: a, pit: b }); else { rota = caminho(d[0], d[1]); olhar = { yaw: a, pit: b }; } tela.focus({ preventScroll: true }); }""")
t("if (q) { rota = caminho(q.x, q.z);", "if (q) { vaiA(q.x, q.z);"); t("rota = caminho(MX + (e.clientX - r.left) / r.width * ML, MZ + (e.clientY - r.top) / r.height * MA);", "vaiA(MX + (e.clientX - r.left) / r.width * ML, MZ + (e.clientY - r.top) / r.height * MA);")
t("'Quarto': 1.12, 'Suite': 1.12 }", "'Quarto': 1.12, 'Terraço': 1.5 }"); t("'Quarto': .98, 'Suite': 1.02,", "'Quarto': .98, 'Terraço': .45,")
t("const PAV = z => z === 'Cozinha' ? 'cerâmico Aleluia Flow Stone Sand, 45 × 90 cm, junto à bancada, e madeira na restante área'", "const PAV = z => z === 'Terraço' ? 'lajetas de betão, 50 × 50 cm' : z === 'Cozinha' ? 'cerâmico Aleluia Flow Stone Sand, 45 × 90 cm'")
bloco("  const is1 = x > 5.88", "  if (g === 'movel') return DECOR;", """  const is1 = x > 5.7 && x < 8.52 && z > 6.56 && z < 8.33 && (z > 7.03 || x > 6.81), is = is1, altos = x > 1.89, coz = x < 2.52 && z < 4.22 && z > 1;
  const vao = !is && z < 1.02 && z > .7;
""")
bloco("  if (g === 'fora' && z < 6.0)", "  if (x > 4.65 &&", """  if (g === 'fora' && z > 1) return acabamento('greige', 'fixo', { x, y, z });      // juntas entre portas de armário
  if (g === 'fora') {
    if (z > .1 && x > 1.55 && x < 2.78 && y < 1.1 && ['bronze', 'preto', 'junta'].includes(n)) return ['Caixa da máquina exterior', 'Lâminas horizontais e chapa lisa em aço galvanizado, lacado a pó à cor bronze. Oculta a unidade exterior do ar condicionado. Proposta: no projeto a máquina está à vista.'];
    if (['graminea', 'espiga', 'prata', 'alfazema'].includes(n) || n === 'folha') return ['Plantas do terraço', 'Sugestão ilustrativa: gramíneas, sálvia-russa e arbustos. O projeto prevê terra vegetal com relva.'];
    if (n === 'relva') return ['Floreira', 'Terra vegetal com relva.'];
    if (n === 'bronze' && Math.abs(z + .43) < .1 && [.814, 3.377, 6.064, 8.753].some(p => Math.abs(x - p) < .1)) return ['Pilar', 'Aço lacado à cor bronze.'];
    if (n === 'betao') return y > 1.09 || z > .79 ? ['Betão', 'Painéis de fachada em betão pré-fabricado à vista, pigmentado à cor bege.'] : y < .02 ? ['Pavimento do terraço', 'Lajetas de betão, 50 × 50 cm.'] : ['Floreira', 'Betão pré-fabricado à vista, pigmentado à cor bege, com 1,10 m de altura.'];
    return ['Mobiliário de exterior', 'Elemento ilustrativo, não incluído na fração.'];
  }
""")
t("if (x > 4.65 && x < 5.77 && z < 1.42 &&", "if (x > 4.55 && x < 5.6 && z > 8.45 &&")
t("Math.abs(x - 7.793) < .06", "Math.abs(x - 7.585) < .06")
t("if (z > 4.4 && ['preto', 'inox']", "if (z > 2.75 && ['preto', 'inox']")
t("wc = z < 2.1 && x > 6.55 && x < 7.4, du = x > 7.79;", "wc = z < 7.35 && x > 6.85 && x < 7.5, du = x > 7.585;")
bloco("    if (x < 6.55 && z < 1.96 &&", "  }\n", "")
t("const ent = x > 5.7 && x < 6.42 && z > 2.9 && z < 4.95, roup = ent || x > 9.95 && z > 3.35 && z < 5.9;", "const ent = x < 4.54 && z > 7.98, roup = ent || x > 6.8 && z > 4.62 && z < 6.45;")
t("Inclui o quadro elétrico. O aro em carvalho segue a imagem de conceito.", "Inclui o quadro elétrico e a máquina de lavar roupa.")
t("Os três focos da cozinha são proposta de decoração.", "Os dois focos da cozinha e as lanternas do terraço são proposta de decoração.")
t("h.point.z > 6.09) h = hs.find(k => k.object.userData.n !== 'vidro' && k.object.userData.g === 'fora' && k.point.z > 6.88 && k.point.z < 7.75) || h;   // através da janela", "!LAFORA(pos.y) && h.point.z < 1.02) h = hs.find(k => k.object.userData.n !== 'vidro' && k.object.userData.g === 'fora' && k.point.z < .85) || h;   // da sala e do quarto toca-se no que está no terraço")
t("ve = [dv === 'Inst. sanitária' || pos.x > 4 && pos.x < 5.83 && pos.y > 1.6 && pos.y < 3.2]", "ve = [dv === 'Inst. sanitária' || dv === 'Corredor' || dv === 'Quarto']")
t("[[7.054, 3.224, Math.PI]]", "[[6.17, 8.269, Math.PI]]")
assert 'fração H' not in s and 'planta-H' not in s, 'sobras da H'
D = f'{R}/visita-3d-g'; open(f'{D}/index.html', 'w').write(s)
# planta do sítio com o terraço por cima (100 unidades por metro; deslocamento da ARQ-103 para o desenho: 5,3 e 25)
p = open(f'{R}/../site/assets/plantas/G.svg').read(); q = lambda P: ' '.join(f'{x - 5.3:.1f},{y - 25:.1f}' for x, y in P)
TE = ((58.9, 79.5), (58.9, -402), (618, -578), (939, -578), (939, 79.5)); TI = ((122.9, 79.5), (122.9, -356), (628, -514), (885, -514), (885, 79.5))
o = lambda x, y, w, h, r=4: f'<rect x="{x - 5.3:.1f}" y="{y - 25:.1f}" width="{w}" height="{h}" rx="{r}" fill="#fff" stroke="#8a7d6e" stroke-width="3"/>'
T = f'<polygon points="{q(TE)}" fill="#a9b394" stroke="#3b342c" stroke-width="5"/><polygon points="{q(TI)}" fill="#f0eadf" stroke="#3b342c" stroke-width="3"/>' + o(200, -230, 180, 90) + ''.join(o(x - 25, y, 50, 40, 9) for x in (233, 290, 347) for y in (-268, -142 + 10)) + o(200, -230, 180, 90) + o(654, -480, 154, 70, 9) + o(650, -320, 72, 72, 9) + o(740, -320, 72, 72, 9) + f'<circle cx="725.7" cy="-391" r="34" fill="#fff" stroke="#8a7d6e" stroke-width="3"/>' + o(161, 15, 110, 62, 1) + '<text x="495" y="-150" class="ln" font-size="34">Terraço</text><text x="495" y="-120" class="la" font-size="26">41 m²</text>'
i = p.index('</defs>') + 7; p = p[:i] + T + p[i:]; assert p.count('viewBox="0 0 940.6 972.7"') == 1; p = p.replace('viewBox="0 0 940.6 972.7"', 'viewBox="30 -615 915 1495"')
open(f'{D}/planta-G.svg', 'w').write(p)
for n in ('sala', 'quarto', 'is'): shutil.copy(f'{R}/visita-3d-h/imagem_{n}.webp', D)
shutil.copy(f'{R}/visita-3d-h/tex/soalho_g.webp', f'{D}/tex/')
