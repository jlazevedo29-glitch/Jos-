"""Gera a página da fração D (demos/visita-3d-d/index.html) a partir da página da fração Y."""
import os
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'; s = open(f'{R}/visita-3d-y/index.html').read()
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloco(a, b, novo):
    global s; assert s.count(a) == 1, a; i = s.index(a); j = s.index(b, i); s = s[:i] + novo + s[j:]
t('<title>Terrea, visita 3D à fração Y</title>', '<title>Terrea, visita 3D à fração D</title>')
bloco('<meta name="claude:search"', '<link rel="stylesheet"', '<meta name="claude:search" content="Visita virtual em 3D a um apartamento T1 do empreendimento Terrea (fração D, 52,3 m², piso 1). A pessoa anda pela sala, cozinha, escritório com claraboia, entrada, quarto e instalação sanitária na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural realista, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração Y, T3</h1>', '<h1>Fração D, T1</h1>'); t('</span> · 110,4 m² · Piso 3</p>', '</span> · 52,3 m² · Piso 1</p>'); t('A preparar a visita à fração Y', 'A preparar a visita à fração D'); t('planta-Y.svg', 'planta-D.svg')
# mapa: 100 unidades do desenho por metro
VB, OX, OZ = 723.2, -.247, -.248; MX, MZ, ML, MA = .58, .68, 6.62, 10.18; W = ML * 100
t('aspect-ratio:9.64/15.08', f'aspect-ratio:{ML}/{MA}'); t('width:112.37%;left:-6.43%;top:-3.42%', f'width:{VB / W * 100:.2f}%;left:{-(OX + MX) / ML * 100:.2f}%;top:{-(OZ + MZ) / MA * 100:.2f}%')
t('/* planta: a caixa mostra x -0.6 a 9.04 m e z 0.74 a 15.82 m */\nconst MX = -0.6, MZ = 0.74, ML = 9.64, MA = 15.08;', f'/* planta: a caixa mostra x {MX} a {MX + ML:.2f} m e z {MZ} a {MZ + MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};')
t("['sala', 'cozinha', 'quarto1', 'suite', 'quarto2', 'is1', 'is2', 'corredor', 'lav', 'fora']", "['sala', 'cozinha', 'escritorio', 'hall', 'quarto', 'is', 'fora']")
bloco("const SONDAS = {", "let MAT;", """const SONDAS = {
  sala:       { p: [3.9, 1.35, 8.6],  a: [1, 0, 6.3],     b: [6.726, 2.4, 10.58] },
  cozinha:    { p: [5.6, 1.35, 8.0],  a: [1, 0, 6.3],     b: [6.726, 2.4, 10.58] },
  escritorio: { p: [5.3, 1.35, 4.5],  a: [4.326, 0, 3.39], b: [6.726, 2.4, 6.3] },
  hall:       { p: [5.5, 1.35, 2.2],  a: [4.926, 0, 1.0], b: [6.13, 2.2, 3.39] },
  quarto:     { p: [3.3, 1.35, 3.0],  a: [1, 0, 1.18],    b: [4.206, 2.4, 4.27] },
  is:         { p: [2.9, 1.35, 5.2],  a: [1.015, 0, 4.405], b: [4.191, 2.4, 6.145] },
  fora:       { p: [0, 0, 0], a: [-1e4, -1e4, -1e4], b: [1e4, 1e4, 1e4] } };
""")
bloco("const DIV = {", "let nav, yaw", """const DIV = {
  'Sala': [5.15, 9.7, 4.0, 6.3, 1.1], 'Cozinha': [4.75, 9.2, 6.6, 7.7, 1.1], 'Escritório': [5.05, 5.9, 6.0, 3.6, 1.35], 'Entrada': [5.5, 1.5, 5.35, 7.0, 1.3], 'Quarto': [3.9, 3.9, 1.4, 1.95, .9], 'Inst. sanitária': [3.85, 4.85, 2.4, 6.1, 1.05] };
const nomeDe = (x, z) => x < 4.26 && z > 4.33 && z < 6.23 ? 'Inst. sanitária' : x < 4.86 && z < 4.33 ? 'Quarto' : z < 3.39 ? 'Entrada' : z < 6.2 ? 'Escritório' : x > 4.7 && z < 9.35 ? 'Cozinha' : 'Sala';
""")
bloco("const PAV = z =>", "const marca =", """const PAV = z => /^Inst/.test(z) ? 'cerâmico Aleluia Specks' : 'multicamada LICO Wood Longus, Cortina Oak Alabaster';
const DECOR = ['Mobiliário e decoração', 'Elemento ilustrativo, não incluído na fração.'];
function acabamento(n, g, { x, y, z }) {
  // aparelhagem, luminárias e ar condicionado: o mais próximo do ponto tocado (posições vindas dos projetos de especialidade)
  let e = null, m = 1; for (const q of nav.ele || []) { const d = Math.hypot(x - q[0], y - q[1], z - q[2]) / q[3]; if (d < m) { m = d; e = q; } } if (e) return [e[4], e[5]];
  const is = x < 4.22 && z > 4.38 && z < 6.17, coz = x > 5.4 && z > 5.69 && z < 10.36, vao = z < 1.02 || z > 10.5, clara = y > 2.402 && x > 5 && x < 6 && z > 4 && z < 5;
  if (g === 'movel' && x > 6.1 && z > 3.38 && z < 5.72 && n === 'madeira') return ['Secretária e prateleiras', 'Folheado de carvalho natural.'];
  if (g === 'movel') return DECOR;
  if (g === 'fora') return n === 'bronze' ? ['Guarda e pilares da galeria', 'Aço lacado à cor bronze.'] : n === 'relvado' || n === 'folha' || z < -.7 ? ['Jardim', 'Representação ilustrativa do espaço exterior.'] : y < .02 ? ['Pavimento da galeria', 'Lajetas de betão 50 × 50 cm.'] : ['Betão', 'Painéis de fachada em betão pré-fabricado à vista, pigmentado à cor bege.'];
  if (clara && y > 2.42) return ['Claraboia', 'Claraboia de cobertura com vidro duplo e abertura de 80 × 80 cm, revestida a gesso cartonado pintado.'];
  if (vao && ['bronze', 'vidro', 'inox'].includes(n)) return z < 1.02 && x > 4.8 ? ['Porta de entrada', 'Porta envidraçada em PVC Caixiave W76 com película à cor bronze e vidro duplo.'] : ['Janela', 'Caixilho em PVC Caixiave W76 com película à cor bronze e vidro duplo.'];
  if (n === 'vidro' || n === 'cromado' && is && Math.abs(x - 1.92) < .06 && z < 6.05) return ['Resguardo de duche', 'Vidro temperado, com perfis cromados.'];
  if (n === 'espelho' || n === 'bronze' && is) return ['Espelho', 'Espelho circular com 80 cm de diâmetro.'];
  if (n === 'parede') return ['Parede', 'Gesso cartonado com pintura acrílica mate.'];
  if (n === 'teto') return ['Teto', y < 2.3 ? 'Teto falso em gesso cartonado, com pintura mate branca. Altura livre de 2,20 m nesta zona.' : 'Teto falso em gesso cartonado, com pintura mate branca. Altura livre de 2,40 m.'];
  if (n === 'specks') return ['Parede da instalação sanitária', 'Revestimento cerâmico Aleluia Specks.'];
  if (n === 'pedra') return ['Bancada e parede da cozinha', 'Pedra sinterizada Neolith Dorset Mist, com 12 mm de espessura.'];
  if (coz) {
    if (n === 'greige' || n === 'madeira' && (y > 1.6 || z < 6.9 || z > 9.74)) return y < .1 ? ['Rodapé da cozinha', 'Lacado mate bege/greige.'] : ['Móveis altos da cozinha', 'Colunas e módulos superiores em lacado mate bege/greige, com puxador circular em carvalho.'];
    if (n === 'carvalho' || n === 'madeira') return ['Móveis inferiores da cozinha', 'Folheado de carvalho natural, com puxador circular e fecho amortecido.'];
    if (z > 8.5 && z < 9.18 && ['preto', 'inox'].includes(n)) return y > 1.5 ? ['Exaustor', 'Teka CNL 6415, 60 cm.'] : y > .87 ? ['Placa de indução', 'Teka IBC 64000 TTC, 60 cm, 4 zonas.'] : ['Forno', 'Equipamento encastrado sob a bancada, à cor preta.'];
    if (['cromado', 'inox'].includes(n)) return n === 'cromado' && y > .885 ? ['Torneira da cozinha', 'Bruma Ginger, com chuveiro extraível, cromada.'] : ['Lava-loiça', 'Rodi Laguna, em aço inoxidável.'];
  }
  if (is) {
    if (n === 'carvalho') return ['Móvel de lavatório', 'Móvel suspenso em termolaminado a imitar madeira de carvalho.'];
    if (n === 'ceramica') return x < 2.7 ? ['Sanita', 'Sanita suspensa Sanitana Nexo.'] : ['Lavatório', 'Lavatório cerâmico de pousar Sanitana Halo, 38 cm.'];
    if (n === 'estremoz') return ['Tampo do lavatório', 'Mármore Estremoz, acabamento amaciado, 20 mm.'];
    if (n === 'cromado') return x < 1.92 ? ['Duche', 'Sistema termostático embutido Bruma Lusitano, com chuveiro de parede de 23 cm.'] : x < 2.7 ? ['Placa de comando', 'OLI Slim, cromado polido.'] : ['Torneira do lavatório', 'Bruma Lusitano, cromada.'];
    if (n === 'inox' && y < .1) return ['Ralo de duche', 'Ralo linear Geberit CleanLine20.'];
    if (n === 'lencol') return DECOR;
  }
  const mlr = x > 4.3 && x < 5 && z > 5.68 && z < 6.32, roup = x > 6.05 && z < 3.41 || x > 4.15 && x < 4.85 && z < 3.3;
  if (n === 'greige' || (roup || mlr) && ['inox', 'madeira'].includes(n)) return mlr ? ['Armário da máquina de lavar roupa', 'Lacado mate bege/greige, com interior em melamina.'] : ['Roupeiro', 'Lacado mate bege/greige, com interior em melamina.'];
  if (n === 'lacado' && y < .075) return ['Rodapé', 'MDF lacado à cor das paredes, 70 × 12 mm.'];
  if (n === 'lacado' || n === 'inox') return ['Porta interior', 'Madeira revestida a MDF, lacada, com guarnições à mesma cor.'];
  return null;
}
""")
bloco("const IMG = {", "\n", "const IMG = { 'Sala': ['sala', 'Ver imagem da sala'], 'Cozinha': ['sala', 'Ver imagem da cozinha'], 'Escritório': ['escritorio', 'Ver imagem do escritório'], 'Quarto': ['quarto', 'Ver imagem do quarto'], 'Inst. sanitária': ['is', 'Ver imagem da casa de banho'] };")
t("m === 'noite' || ['is1', 'is2', 'lav'].includes(s) ? 1 : 0; }", "m === 'noite' || s === 'is' ? 1 : .06; if (n === 'luz') { mt.side = THREE.DoubleSide; mt.polygonOffset = true; mt.polygonOffsetFactor = mt.polygonOffsetUnits = -3; } }")      # de dia a lente do foco apagado lê-se clara
t("modo === 'noite' ? 1 : /^(Inst|IS|Lav)/.test(divAtual) ? .75 : /^(Suite|Quarto)/.test(divAtual) ? .92 : /^(Corr|Entr)/.test(divAtual) ? 1.2 : 1", "(modo === 'noite' ? { 'Entrada': 1.45, 'Escritório': 1.4, 'Quarto': 1.12 } : { 'Inst. sanitária': .92, 'Quarto': 1.2, 'Entrada': 1.15, 'Escritório': 1.2 })[divAtual] || 1")
t("ve = [dv === 'Inst. sanitária' || dv === 'Corredor', dv === 'IS da suite' || dv === 'Suite']", "ve = [dv === 'Inst. sanitária' || dv === 'Escritório']")
t(".getCenter(o.position.clone()).z > 5 ? o.userData.i = 0 : o.userData.i = 1;", ", o.userData.i = 0;")
t("[[2.617, 6.62, 0], [4.147, 3.176, Math.PI / 2]]", "[[3.295, 6.103, Math.PI]]")
t("Os candeeiros de pé e o da ilha são proposta de decoração.", "O candeeiro de pé é proposta de decoração.")
t("  if (grupo !== 'vidro') { m.lightMap", "  if (n === 'cromado' || n === 'inox') m.color.multiply(new THREE.Color().setRGB(.86, .99, 1.22));      // o cromado reflete o bege das paredes: compensa para se ler prateado\n  if (grupo !== 'vidro') { m.lightMap")
t("for (const o of tudo) { const [n, s] = o.material.name.split('@'), g = o.userData.g;", "for (const o of tudo) { const [n, s] = o.material.name.split('@'), g = o.userData.g; if (g === 'cuba') { o.material.envMap = LUZ[m][s]; continue; }")
# lava-loiça: o fundo do móvel tapava a cuba por dentro; tira essa face (escondida pelo tampo) e mostra o interior em inox
t("    g.scene.traverse(o => { if (!o.isMesh) return; let q = o;", """    g.scene.updateMatrixWorld(true); g.scene.traverse(o => {
      if (!o.isMesh || !o.material.name.startsWith('junta')) return; const P = o.geometry.attributes.position, I = o.geometry.index, v = new THREE.Vector3(), fica = [];
      for (let i = 0; i < I.count; i += 3) { let topo = true; for (let k = 0; k < 3; k++) { v.fromBufferAttribute(P, I.getX(i + k)).applyMatrix4(o.matrixWorld); topo &&= v.y > .864 && v.y < .872 && v.x > 5.9 && v.z > 6.8 && v.z < 9.8; } if (!topo) fica.push(I.getX(i), I.getX(i + 1), I.getX(i + 2)); }
      CUBA.tirou += (I.count - fica.length) / 3; o.geometry.setIndex(fica);
    });
    g.scene.traverse(o => { if (!o.isMesh) return; let q = o;""")
t("    cena.add(g.scene);\n", '''    cena.add(g.scene); CUBA.monta(env);
''')
t("let parede, tudo = [];", '''/* Interior do lava-loiça: caixa em inox vista por dentro, com sombra de contacto nos cantos e no fundo */
const CUBA = { tirou: 0, monta(env) {
  const [x0, x1, z0, z1, y0, y1] = [6.241, 6.631, 7.555, 8.045, .7026, .8855], b = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0, 8, 6, 8), p = b.attributes.position, c = [];
  for (let i = 0; i < p.count; i++) { const h = p.getY(i) / (y1 - y0) + .5, r = Math.max(Math.abs(p.getX(i)) / (x1 - x0), Math.abs(p.getZ(i)) / (z1 - z0)) * 2, s = h < .01 ? .62 - .22 * r ** 4 : .40 + .5 * h; c.push(s, s, s); }
  b.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); const I = b.index.array, g = b.groups[2], k = []; for (let i = 0; i < I.length; i++) if (i < g.start || i >= g.start + g.count) k.push(I[i]); b.setIndex(k); b.clearGroups();
  const m = new THREE.MeshStandardMaterial({ name: 'inox@cozinha', color: new THREE.Color().setRGB(.56, .73, 1.02), metalness: .85, roughness: .38, envMap: env.cozinha, envMapIntensity: K, vertexColors: true, side: THREE.BackSide });
  const o = new THREE.Mesh(b, m); o.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); o.userData = { n: 'inox', g: 'cuba' }; cena.add(o); tudo.push(o); } };
let parede, tudo = [];''')
open(f'{R}/visita-3d-d/index.html', 'w').write(s)
