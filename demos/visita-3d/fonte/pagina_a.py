"""Gera a página da fração A (demos/visita-3d-a/index.html) a partir da página da fração D."""
import os, shutil
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-d/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração D</title>', '<title>Terrea, visita 3D à fração A</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T2 do empreendimento Terrea (fração A, 77,4 m², piso 1). A pessoa anda pela sala com parede curva, cozinha, entrada, suite, quarto e instalações sanitárias na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural e luz da noite realistas, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração D, T1</h1>', '<h1>Fração A, T2</h1>'); t('</span> · 52,3 m² · Piso 1</p>', '</span> · 77,4 m² · Piso 1</p>'); t('A preparar a visita à fração D', 'A preparar a visita à fração A'); t('planta-D.svg', 'planta-A.svg')
# mapa: 100 unidades do desenho por metro
VB, OX, OZ = 1202, -2.99, -.73; MX, MZ, ML, MA = 3.40, 1.16, 11.24, 10.28; W = ML * 100
i = s.index('aspect-ratio:6.62/10.18'); t('aspect-ratio:6.62/10.18', f'aspect-ratio:{ML}/{MA}')
W0 = 662; velho = f'width:{723.2 / W0 * 100:.2f}%;left:{-(-.247 + .58) / 6.62 * 100:.2f}%;top:{-(-.248 + .68) / 10.18 * 100:.2f}%'
t(velho, f'width:{VB / W * 100:.2f}%;left:{-(OX + MX) / ML * 100:.2f}%;top:{-(OZ + MZ) / MA * 100:.2f}%')
bloco('/* planta: a caixa mostra', "$('mapaCx')", f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};\n')
t("['sala', 'cozinha', 'escritorio', 'hall', 'quarto', 'is', 'fora']", "['sala', 'cozinha', 'hall', 'hallq', 'suite', 'quarto', 'is1', 'is2', 'fora']")
bloco("const SONDAS = {", "let MAT;", """const SONDAS = {
  sala:    { p: [7.0, 1.35, 7.6],   a: [3.95, 0, 4.75],  b: [9.9, 2.4, 10.9] },
  cozinha: { p: [6.6, 1.35, 6.1],   a: [3.95, 0, 4.75],  b: [9.9, 2.4, 10.9] },
  hall:    { p: [9.3, 1.35, 3.0],   a: [8.75, 0, 1.4],   b: [9.9, 2.4, 6.5] },
  hallq:   { p: [10.8, 1.35, 6.9],  a: [10.02, 0, 5.94], b: [11.59, 2.3, 7.75] },
  suite:   { p: [11.9, 1.35, 3.6],  a: [11.49, 0, 1.67], b: [14.26, 2.4, 5.2] },
  quarto:  { p: [11.6, 1.35, 9.3],  a: [10.62, 0, 7.87], b: [14.26, 2.4, 10.84] },
  is1:     { p: [10.8, 1.35, 3.0],  a: [10.04, 0, 1.5],  b: [11.37, 2.4, 4.08] },
  is2:     { p: [12.5, 1.35, 7.0],  a: [11.7, 0, 5.96],  b: [14.26, 2.4, 7.75] },
  fora:    { p: [0, 0, 0], a: [-1e4, -1e4, -1e4], b: [1e4, 1e4, 1e4] } };
""")
bloco("const DIV = {", "let nav, yaw", """const DIV = {
  'Sala': [9.42, 5.65, 7.3, 9.6, .62], 'Cozinha': [8.05, 6.3, 5.0, 5.0, 1.1], 'Entrada': [9.35, 1.95, 9.15, 9.0, 1.2], 'Hall dos quartos': [10.35, 7.5, 11.5, 6.2, 1.25], 'Suite': [12.05, 4.85, 13.7, 2.2, .95], 'IS da suite': [11.12, 3.9, 10.3, 2.2, 1.0], 'Quarto': [11.0, 8.2, 13.8, 10.0, .9], 'Inst. sanitária': [11.95, 7.42, 13.4, 6.2, 1.0] };
const nomeDe = (x, z) => x < 9.96 || x < 10.56 && z > 10.11 || x < 10.36 && z > 4.18 && z < 5.84 ? (z < 5.3 && x > 8.6 ? 'Entrada' : z < 6.45 && x < 9 ? 'Cozinha' : 'Sala') : z < 5.88 ? (x < 11.43 && z < 4.12 ? 'IS da suite' : 'Suite') : z < 7.81 ? (x < 11.64 ? 'Hall dos quartos' : 'Inst. sanitária') : 'Quarto';
""")
bloco("const PAV = z =>", "const marca =", """const PAV = z => /^(Inst|IS)/.test(z) ? 'cerâmico Aleluia Specks' : 'multicamada LICO Wood Longus, Cortina Oak Alabaster';
const DECOR = ['Mobiliário e decoração', 'Elemento ilustrativo, não incluído na fração.'];
function acabamento(n, g, { x, y, z }) {
  // aparelhagem, luminárias e ar condicionado: o mais próximo do ponto tocado (posições vindas dos projetos de especialidade)
  let e = null, m = 1; for (const q of nav.ele || []) { const d = Math.hypot(x - q[0], y - q[1], z - q[2]) / q[3]; if (d < m) { m = d; e = q; } } if (e) return [e[4], e[5]];
  const is1 = x > 10 && x < 11.4 && z > 1.48 && z < 4.1, is2 = x > 11.67 && z > 5.94 && z < 7.77, is = is1 || is2, coz = x > 3.94 && x < 8.77 && z > 4.73 && z < 5.42, torre = x < 4.56 || x > 7.55;
  const vao = !is && (z < 1.7 || z > 10.83 || x < 3.96 && z > 5.5 && z < 8.6);
  if (g === 'movel' && x > 6.7 && x < 9 && z > 7.3 && z < 9 && (['carrara', 'cromado'].includes(n) || y > 1.6)) return ['Candeeiro de pé Arco', 'Flos, com base em pedra branca. Elemento ilustrativo, não incluído na fração.'];
  if (g === 'movel' && (/^pele/.test(n) || n === 'nogueira2')) return ['Poltrona com apoio de pés', 'Eames Lounge Chair, em pele clara e nogueira. Elemento ilustrativo, não incluído na fração.'];
  if (g === 'especial' && x > 11.4 && z < 4) return ['Espelho pousado', 'Espelho de 1,20 × 2,10 m com moldura em carvalho. Elemento ilustrativo, não incluído na fração.'];
  if (g === 'movel') return DECOR;
  if (g === 'fora') return n === 'bronze' ? ['Guarda e pilares da varanda', 'Aço lacado à cor bronze.'] : ['relvado', 'folha', 'sebe'].includes(n) || z < -.7 ? ['Jardim', 'Representação ilustrativa do espaço exterior.'] : y < .02 ? ['Pavimento da varanda', 'Lajetas de betão.'] : ['Betão', 'Painéis de fachada em betão pré-fabricado à vista, pigmentado à cor bege.'];
  if (vao && ['bronze', 'vidro', 'inox'].includes(n)) return z < 1.7 && x < 10 ? ['Porta de entrada', 'Porta envidraçada em PVC Caixiave W76 com película à cor bronze e vidro duplo.'] : ['Janela', 'Caixilho em PVC Caixiave W76 com película à cor bronze e vidro duplo.'];
  if (n === 'vidro' || n === 'cromado' && (is1 && Math.abs(z - 2.4) < .06 && x > 10.1 || is2 && Math.abs(x - 13.337) < .06 && z > 6.1)) return ['Resguardo de duche', 'Vidro temperado, com perfis cromados.'];
  if (n === 'espelho' || n === 'bronze' && is) return ['Espelho', 'Espelho circular com 80 cm de diâmetro.'];
  if (n === 'parede') return ['Parede', 'Gesso cartonado com pintura acrílica mate.'];
  if (n === 'teto') return ['Teto', y < 2.35 ? 'Teto falso em gesso cartonado, com pintura mate branca. Altura livre de 2,30 m nesta zona.' : 'Teto falso em gesso cartonado, com pintura mate branca. Altura livre de 2,40 m.'];
  if (n === 'specks') return ['Parede da instalação sanitária', 'Revestimento cerâmico Aleluia Specks.'];
  if (n === 'pedra') return ['Bancada e parede da cozinha', 'Pedra sinterizada Neolith Dorset Mist, com 12 mm de espessura.'];
  if (coz) {
    if (n === 'greige' || n === 'madeira' && (y > 1.6 || torre)) return y < .1 ? ['Rodapé da cozinha', 'Lacado mate bege/greige.'] : ['Móveis altos da cozinha', 'Colunas e módulos superiores em lacado mate bege/greige, com puxador circular em carvalho.'];
    if (n === 'carvalho' || n === 'madeira') return ['Móveis inferiores da cozinha', 'Folheado de carvalho natural, com puxador circular e fecho amortecido.'];
    if (x < 5.77 && ['preto', 'inox'].includes(n)) return y > 1.5 ? ['Exaustor', 'Teka CNL 6415, 60 cm.'] : x < 4.56 ? ['Micro-ondas', 'Equipamento encastrado na coluna, à cor preta.'] : y > .87 ? ['Placa de indução', 'Teka IBC 64000 TTC, 60 cm, 4 zonas.'] : ['Forno', 'Equipamento encastrado sob a bancada, à cor preta.'];
    if (['cromado', 'inox'].includes(n)) return n === 'cromado' && y > .885 ? ['Torneira da cozinha', 'Bruma Ginger, com chuveiro extraível, cromada.'] : ['Lava-loiça', 'Rodi Laguna, em aço inoxidável.'];
  }
  if (is) {
    const wc = is1 ? z < 3.15 : x > 12.65, du = is1 ? z < 2.4 : x > 13.34;
    if (n === 'carvalho') return ['Móvel de lavatório', 'Móvel suspenso em termolaminado a imitar madeira de carvalho.'];
    if (n === 'ceramica') return wc ? ['Sanita', 'Sanita suspensa Sanitana Nexo.'] : ['Lavatório', 'Lavatório cerâmico de pousar Sanitana Halo, 38 cm.'];
    if (n === 'estremoz') return ['Tampo do lavatório', 'Mármore Estremoz, acabamento amaciado, 20 mm.'];
    if (n === 'cromado') return du ? ['Duche', 'Sistema termostático embutido Bruma Lusitano, com chuveiro de parede de 23 cm.'] : wc ? ['Placa de comando', 'OLI Slim, cromado polido.'] : ['Torneira do lavatório', 'Bruma Lusitano, cromada.'];
    if (n === 'inox' && y < .1) return ['Ralo de duche', 'Ralo linear Geberit CleanLine20.'];
    if (n === 'lencol') return DECOR;
  }
  if (x > 9.8 && x < 9.905 && z > 5 && z < 6.88 && ['lacado', 'inox', 'junta'].includes(n)) return ['Porta de correr', 'Folha lacada à cor das paredes, do chão ao teto, com calha embutida e puxador entalhado.'];
  const ent = x > 9.88 && x < 10.3 && z > 4.15 && z < 5.84, mlr = x > 9.88 && x < 10.52 && z > 10.1, roup = ent || mlr || x > 11.5 && z > 5.15 && z < 5.84 || x > 10 && x < 10.66 && z > 7.85 && z < 10.08;
  if (n === 'greige' || roup && ['inox', 'madeira'].includes(n)) return mlr ? ['Armário da máquina de lavar roupa', 'Lacado mate bege/greige, com interior em melamina.'] : ent ? ['Armário da entrada', 'Lacado mate bege/greige, com interior em melamina. Inclui o quadro elétrico.'] : ['Roupeiro', 'Lacado mate bege/greige, com interior em melamina.'];
  if (n === 'lacado' && y < .075) return ['Rodapé', 'MDF lacado à cor das paredes, 70 × 12 mm.'];
  if (n === 'lacado' || n === 'inox') return ['Porta interior', 'Madeira revestida a MDF, lacada, com guarnições à mesma cor.'];
  return null;
}
""")
bloco("const IMG = {", "\n", "const IMG = { 'Sala': ['sala', 'Ver imagem da sala'], 'Cozinha': ['sala', 'Ver imagem da cozinha'], 'Suite': ['quarto', 'Ver imagem do quarto'], 'Quarto': ['quarto', 'Ver imagem do quarto'], 'IS da suite': ['is', 'Ver imagem da casa de banho'], 'Inst. sanitária': ['is', 'Ver imagem da casa de banho'] };")
t("m === 'noite' || s === 'is' ? 1", "m === 'noite' || s === 'is1' || s === 'is2' ? 1")
t("{ 'Entrada': 1.45, 'Escritório': 1.4, 'Quarto': 1.12 } : { 'Inst. sanitária': .92, 'Quarto': 1.2, 'Entrada': 1.15, 'Escritório': 1.2 }", "{ 'Entrada': 1.35, 'Hall dos quartos': 1.35, 'Quarto': 1.12, 'Suite': 1.12 } : { 'Inst. sanitária': 1.15, 'IS da suite': 1.1, 'Quarto': 1.15, 'Suite': 1.35, 'Entrada': 1.1, 'Hall dos quartos': 1.45 }")
t("O candeeiro de pé é proposta de decoração.", "Os candeeiros de pé e o da mesa são proposta de decoração.")
# espelhos: os dois redondos e o grande, pousado na suite (refletido a sério; só um de cada vez, para não pesar)
t("ve = [dv === 'Inst. sanitária' || dv === 'Escritório']", "ve = [dv === 'IS da suite' || dv === 'Suite' && pos.x < 11.5, dv === 'Inst. sanitária' || dv === 'Hall dos quartos', dv === 'Suite' && pos.x >= 11.5]")
t("new THREE.Box3().setFromObject(o), o.userData.i = 0; espFixo.push(o);", "espFixo.push(o);")
bloco("    for (const [x, z, r] of [[3.295, 6.103, Math.PI]])", "\n", """    const esp = (geo, h) => { const q = new Reflector(geo, { textureWidth: 1024, textureHeight: h, multisample: 4, color: 0xf2f2f0, shader: sombra }); cena.add(q); espelhos.push(q); return q; };
    for (const [x, z, r] of [[10.083, 3.555, Math.PI / 2], [12.217, 6.003, 0]]) { const q = esp(new THREE.CircleGeometry(.392, 96), 1024); q.position.set(x, 1.55, z); q.rotation.y = r; }
    { const f = 2.7 * Math.PI / 180, q = esp(new THREE.PlaneGeometry(1.2, 2.07), 1536); let c; for (const o of espFixo) { const b = new THREE.Box3().setFromObject(o), k = b.getCenter(new THREE.Vector3()); if (b.max.y - b.min.y > 1.2) { c = k; o.userData.i = 2; } else o.userData.i = k.x < 11.4 ? 0 : 1; }
      const nv = new THREE.Vector3(Math.cos(f), Math.sin(f), 0); q.position.copy(c).addScaledVector(nv, .002); q.lookAt(q.position.clone().add(nv)); }""")
t(".filter(h => h.object.visible)", ".filter(h => h.object.visible || h.object.userData.n === 'espelho')")
# o lava-loiça desta fração já tem o interior modelado
bloco("/* Interior do lava-loiça", "let parede, tudo = [];", ""); t(" CUBA.monta(env);", ""); t(" if (g === 'cuba') { o.material.envMap = LUZ[m][s]; continue; }", "")
bloco("    g.scene.updateMatrixWorld(true); g.scene.traverse(o => {", "    g.scene.traverse(o => { if (!o.isMesh) return; let q = o;", "    g.scene.updateMatrixWorld(true);\n")
assert 'CUBA' not in s and 'Escrit' not in s, 'sobras da D'
open(f'{R}/visita-3d-a/index.html', 'w').write(s); shutil.copy(f'{R}/../site/assets/plantas/A.svg', f'{R}/visita-3d-a/planta-A.svg')
for q in ('sala', 'quarto', 'is'): shutil.copy(f'{R}/visita-3d-d/imagem_{q}.webp', f'{R}/visita-3d-a/')
shutil.copy(f'{R}/visita-3d-d/tex/soalho_g.webp', f'{R}/visita-3d-a/tex/')
