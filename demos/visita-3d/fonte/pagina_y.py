"""Gera a página da fração Y (demos/visita-3d-y/index.html) a partir da página da fração J."""
import re
O='/home/user/Jos-/demos/visita-3d/index.html'; D='/home/user/Jos-/demos/visita-3d-y/index.html'; s=open(O).read()
def t(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def bloco(a,b,novo):
    global s; i=s.index(a); j=s.index(b,i); s=s[:i]+novo+s[j:]
t('<title>Terrea, visita 3D à fração J</title>','<title>Terrea, visita 3D à fração Y</title>')
bloco('<meta name="claude:search"','<link rel="stylesheet"','<meta name="claude:search" content="Visita virtual em 3D a um apartamento T3 do empreendimento Terrea (fração Y, 110,4 m²). A pessoa anda pela sala, cozinha, quartos, instalações sanitárias e lavandaria na primeira pessoa, com rato, teclado ou toque, como numa visita Matterport. Luz natural realista, planta com a posição e atalhos por divisão.">\n')
t('<h1>Fração J, T1</h1>','<h1>Fração Y, T3</h1>'); t('</span> · 47,2 m² · Piso 1</p>','</span> · 110,4 m² · Piso 3</p>'); t('A preparar a visita à fração J','A preparar a visita à fração Y'); t('planta-J.svg','planta-Y.svg')
# mapa
U=100; VB=(1083.2,1668.3); OX,OZ=1.220,-.224     # unidades por metro e origem da planta, em metros
MX,MZ,ML,MA=-.60,.74,9.64,15.08; W=ML*U
t('aspect-ratio:760/745',f'aspect-ratio:{ML:.2f}/{MA:.2f}'); t('#mapa img{position:absolute;width:111.9%;left:-5.6%;top:-5.7%',f'#mapa img{{position:absolute;width:{VB[0]/W*100:.2f}%;left:{-(OX*100+MX*U)/W*100:.2f}%;top:{-(OZ*100+MZ*U)/(MA*U)*100:.2f}%')
t('#mapa{position:fixed;right:16px;top:16px;width:150px;','#mapa{position:fixed;right:16px;top:16px;width:146px;'); t('#mapa{right:10px;top:10px;width:122px;padding:6px}','#mapa{right:10px;top:10px;width:104px;padding:6px}')
t('#dianoite{position:fixed;right:16px;top:180px;','#dianoite{position:fixed;right:16px;top:256px;'); t('#dianoite{right:10px;top:140px}','#dianoite{right:10px;top:176px}')
t('@media(max-width:1100px) and (min-width:601px){#verimg{bottom:84px}}','@media(max-width:1500px) and (min-width:601px){#verimg{bottom:84px}#nota{bottom:90px}#ajuda{bottom:146px}}')
t('/* planta: a caixa mostra x 0,45 a 8,05 m e z 0,46 a 7,91 m */\nconst MX = .456, MZ = .521, ML = 7.608, MA = 7.458;',f'/* planta: a caixa mostra x {MX} a {MX+ML:.2f} m e z {MZ} a {MZ+MA:.2f} m */\nconst MX = {MX}, MZ = {MZ}, ML = {ML}, MA = {MA};')
# ficheiros
t('max-width:min(330px,calc(100vw - 180px))','max-width:min(340px,calc(100vw - 140px))')
bloco("const FICH = [","let feitos = 0;","""const GRANDE = !matchMedia('(pointer:coarse)').matches && R.capabilities.maxTextureSize >= 8192;      // mapas de luz a 3072 px e pavimento a 4096 px no computador, 2048 px no telemóvel
const DIVS = ['sala', 'cozinha', 'quarto1', 'suite', 'quarto2', 'is1', 'is2', 'corredor', 'lav', 'fora'], GRUPOS = ['casca', 'fixo', 'movel', 'fora'], G_ = GRANDE ? '_g' : '';
const mapas = suf => [...GRUPOS.map(g => `luz_${g}${suf}${g === 'fora' ? '' : G_}.webp`), ...DIVS.map(d => `pano_${d}${suf}.webp`)];
const FICH = ['apartamento.json', 'circulacao.json', ...mapas('')];
""")
t("dados[n === 'soalho_g' ? 'soalho' : n] = t;","dados[n.replace(/_g$/, '')] = t;")
bloco("const SONDAS = {","let MAT;","""const SONDAS = {
  sala:     { p: [6.6, 1.35, 11.6], a: [.975, 0, 8.628],  b: [8.611, 2.4, 15.309] },
  cozinha:  { p: [2.2, 1.35, 12.7], a: [.975, 0, 10.864], b: [8.611, 2.4, 15.309] },
  quarto1:  { p: [2.9, 1.35, 3.8],  a: [.975, 0, 1.238],  b: [3.75, 2.4, 6.443] },
  suite:    { p: [7.4, 1.35, 3.2],  a: [3.87, 0, 1.138],  b: [8.611, 2.4, 5.358] },
  quarto2:  { p: [5.9, 1.35, 6.6],  a: [4.974, 0, 5.478], b: [8.611, 2.4, 8.508] },
  is1:      { p: [2.8, 1.35, 7.5],  a: [1.19, 0, 6.578],  b: [3.51, 2.4, 8.493] },
  is2:      { p: [5.0, 1.35, 2.6],  a: [4.105, 0, 1.003], b: [5.705, 2.4, 3.623] },
  corredor: { p: [4.25, 1.35, 7.0], a: [3.645, 0, 5.478], b: [4.854, 2.4, 8.508] },
  lav:      { p: [.2, 1.35, 14.6],  a: [-.454, 0, 13.64], b: [.855, 2.4, 15.559] },
  fora:     { p: [0, 0, 0], a: [-1e4, -1e4, -1e4], b: [1e4, 1e4, 1e4] } };
""")
bloco("const DIV = {","let nav, yaw","""const DIV = {
  'Sala': [3.95, 9.75, 7.0, 13.4, 1.05], 'Cozinha': [2.25, 14.75, 1.75, 11.6, 1.2], 'Quarto 1': [3.35, 4.3, 1.5, 1.8, 1.0], 'Suite': [6.95, 4.35, 7.2, 1.6, .95], 'Quarto 2': [5.5, 5.95, 7.7, 7.9, .95],
  'Inst. sanitária': [2.35, 8.0, 2.3, 6.6, 1.25], 'IS da suite': [5.3, 3.3, 4.5, 1.6, 1.2], 'Lavandaria': [.35, 15.2, .1, 13.7, 1.3], 'Entrada': [1.5, 9.95, 5.0, 10.6, 1.25] };
const nomeDe = (x, z) => x < .92 && z > 12.85 ? 'Lavandaria' : z > 8.56 ? (x < 3.7 && z > 10.8 ? 'Cozinha' : x < 3.35 ? 'Entrada' : 'Sala') : x < 3.58 && z > 6.5 ? 'Inst. sanitária' : x > 4.03 && x < 5.78 && z < 3.69 ? 'IS da suite' : z > 5.41 ? (x > 3.58 && x < 4.91 ? 'Corredor' : x > 4.9 ? 'Quarto 2' : 'Quarto 1') : x < 3.81 ? 'Quarto 1' : 'Suite';
""")
t("const pos = new THREE.Vector2(DIV.Sala[0], DIV.Sala[1]);","const pos = new THREE.Vector2(DIV.Sala[0], DIV.Sala[1]);")
bloco("const PAV = z =>","const marca =","""const PAV = z => /^(Inst|IS)/.test(z) ? 'cerâmico Aleluia Specks' : z === 'Cozinha' || z === 'Lavandaria' ? 'cerâmico Aleluia Flow Stone Sand, 45 × 90 cm' : 'multicamada LICO Wood Longus, Cortina Oak Alabaster';
const DECOR = ['Mobiliário e decoração', 'Elemento ilustrativo, não incluído na fração.'];
function acabamento(n, g, { x, y, z }) {
  // aparelhagem, luminárias e ar condicionado: o mais próximo do ponto tocado (posições vindas dos projetos de especialidade)
  let e = null, m = 1; for (const q of nav.ele || []) { const d = Math.hypot(x - q[0], y - q[1], z - q[2]) / q[3]; if (d < m) { m = d; e = q; } } if (e) return [e[4], e[5]];
  const is1 = x > 1.08 && x < 3.58 && z > 6.5 && z < 8.56, is2 = x > 4.05 && x < 5.78 && z < 3.7, is = is1 || is2, lav = x < .9 && z > 12.9, coz = !lav && x < 3.72 && z > 10.86, ilha = coz && x > 2.7;
  const vao = x > 8.56 || z < 1.15 && (x > 1.6 && x < 3.55 || x > 6.75) || z > 15.25 && x > .97;
  if (g === 'movel' && x > 4 && x < 6.3 && z > 11 && z < 12.9 && (['carrara', 'cromado'].includes(n) || y > 1.6)) return ['Candeeiro de pé Arco', 'Flos, com base em mármore branco. Elemento ilustrativo, não incluído na fração.'];
  if (g === 'movel' && ['pele', 'nogueira2'].includes(n)) return ['Poltrona com apoio de pés', 'Eames Lounge Chair, em pele preta e nogueira. Elemento ilustrativo, não incluído na fração.'];
  if (g === 'movel') return DECOR;
  if (g === 'fora') return n === 'bronze' ? ['Guarda e pilares da varanda', 'Aço lacado à cor bronze.'] : y < .02 ? ['Pavimento da varanda', 'Lajetas de betão 50 × 50 cm.'] : ['Betão', 'Painéis de fachada em betão pré-fabricado à vista, pigmentado à cor bege.'];
  if (vao && ['bronze', 'vidro', 'inox'].includes(n)) return ['Janela', 'Caixilho em PVC Caixiave W76 com película à cor bronze e vidro duplo.'];
  if (n === 'vidro' || n === 'cromado' && (is1 && Math.abs(x - 2.1) < .06 && z < 8.44 || is2 && Math.abs(z - 1.906) < .06)) return ['Resguardo de duche', 'Vidro temperado, com perfis cromados.'];
  if (n === 'espelho' || n === 'bronze' && is) return ['Espelho', 'Espelho circular com 80 cm de diâmetro.'];
  if (n === 'parede') return ['Parede', 'Gesso cartonado com pintura acrílica mate.'];
  if (n === 'teto') return ['Teto', 'Teto falso em gesso cartonado, com pintura mate branca.'];
  if (n === 'specks') return ['Parede da instalação sanitária', 'Revestimento cerâmico Aleluia Specks.'];
  if (n === 'pedra') return ilha ? ['Ilha da cozinha', 'Tampo e topos em pedra sinterizada Neolith Dorset Mist.'] : ['Bancada e parede da cozinha', 'Pedra sinterizada Neolith Dorset Mist, com 12 mm de espessura.'];
  if (coz) {
    const torre = !ilha && (z < 11.48 || z > 13.88);
    if (n === 'greige' || n === 'madeira' && !ilha && (y > 1.6 || torre)) return y < .1 ? ['Rodapé da cozinha', 'Lacado mate bege/greige.'] : ['Móveis altos da cozinha', 'Colunas e módulos superiores em lacado mate bege/greige, com puxador circular em carvalho.'];
    if (n === 'carvalho' || n === 'madeira') return ilha ? ['Móveis da ilha', 'Folheado de carvalho natural, com puxador circular e fecho amortecido.'] : ['Móveis inferiores da cozinha', 'Folheado de carvalho natural, com puxador circular e fecho amortecido.'];
    if (!ilha && x > .98 && ['preto', 'inox'].includes(n)) return y > 1.5 ? ['Exaustor', 'Teka CNL 6415, 60 cm.'] : z < 11.48 ? ['Micro-ondas', 'Equipamento encastrado na coluna, à cor preta.'] : y > .87 ? ['Placa de indução', 'Teka IBC 64000 TTC, 60 cm, 4 zonas.'] : ['Forno', 'Equipamento encastrado sob a bancada, à cor preta.'];
    if (ilha && ['cromado', 'inox'].includes(n)) return n === 'cromado' && y > .885 ? ['Torneira da cozinha', 'Bruma Ginger, com chuveiro extraível, cromada.'] : ['Lava-loiça', 'Rodi Laguna, em aço inoxidável.'];
  }
  if (is) {
    if (n === 'carvalho') return ['Móvel de lavatório', 'Móvel suspenso em termolaminado a imitar madeira de carvalho.'];
    if (n === 'ceramica') return (is1 ? z > 7.6 : z < 2.72) ? ['Sanita', 'Sanita suspensa Sanitana Nexo.'] : ['Lavatório', 'Lavatório cerâmico de pousar Sanitana Halo, 38 cm.'];
    if (n === 'estremoz') return ['Tampo do lavatório', 'Mármore Estremoz, acabamento amaciado, 20 mm.'];
    if (n === 'cromado') return (is1 ? x < 2.1 : z < 1.9) ? ['Duche', 'Sistema termostático embutido Bruma Lusitano, com chuveiro de parede de 23 cm.'] : (is1 ? z > 8.2 : z < 2.7) ? ['Placa de comando', 'OLI Slim, cromado polido.'] : ['Torneira do lavatório', 'Bruma Lusitano, cromada.'];
    if (n === 'inox' && y < .1) return ['Ralo de duche', 'Ralo linear Geberit CleanLine20.'];
    if (n === 'lencol') return DECOR;
  }
  const roup = x < 1.7 && z > 4.6 && z < 6.46 || x > 1.5 && x < 2.85 && z > 4.6 && z < 5.35 || x > 4.98 && z > 4.68 && z < 5.37 || x > 4.95 && x < 5.65 && z > 7 && z < 8.52 || x < 3.4 && z > 8.6 && z < 9.27;
  if (n === 'greige' || roup && n === 'inox') return lav ? ['Armário da lavandaria', 'Lacado mate bege/greige, com interior em melamina.'] : ['Roupeiro', 'Lacado mate bege/greige, com interior em melamina.'];
  if (lav && n === 'inox' && z < 13.8) return ['Armário da lavandaria', 'Lacado mate bege/greige, com interior em melamina.'];
  if (n === 'lacado' && y < .075) return ['Rodapé', 'MDF lacado à cor das paredes, 70 × 12 mm.'];
  if (n === 'lacado' || n === 'inox') return x < 1.06 && z > 9.3 && z < 10.6 ? ['Porta de entrada', 'Porta TRIA Invita S.1, em madeira lacada pelo interior.'] : ['Porta interior', 'Madeira revestida a MDF, lacada, com guarnições à mesma cor.'];
  return null;
}
""")
t("if (h.object.userData.n === 'vidro' && h.point.z > 7.68) h = hs.find(k => k.object.userData.n !== 'vidro' && k.object.userData.g === 'fora' && k.point.z < 9.2) || h;   // através da janela: floreira, tapa-vistas",
  "if (h.object.userData.n === 'vidro') { const k = hs.find(k => k.object.userData.n !== 'vidro'); if (k && k.object.userData.g === 'fora' && k.distance < h.distance + 2) h = k; }   // através da janela: guarda da varanda")
t("if (h.point.y < .06 && nv.y > .7) return false;","if (h.point.y < .06 && nv.y > .7 && u.n !== 'inox') return false;")
t("const IMG = { 'Sala': ['sala', 'Ver imagem da sala'], 'Cozinha': ['sala', 'Ver imagem da cozinha'], 'Quarto': ['quarto', 'Ver imagem do quarto'], 'Inst. sanitária': ['is', 'Ver imagem da casa de banho'] };",
  "const IMG = { 'Sala': ['sala', 'Ver imagem da sala'], 'Cozinha': ['sala', 'Ver imagem da cozinha'] }; for (const q of ['Quarto 1', 'Suite', 'Quarto 2']) IMG[q] = ['quarto', 'Ver imagem do quarto']; for (const q of ['Inst. sanitária', 'IS da suite']) IMG[q] = ['is', 'Ver imagem da casa de banho'];")
t("const EXPO = { dia: 2.0, noite: 1.6 }","const EXPO = { dia: 1.75, noite: 1.6 }")
t("const NOITE = ['luz_casca', 'luz_fixo', 'luz_movel', 'luz_fora', 'pano_fora', 'pano_sala', 'pano_quarto', 'pano_is'];\n","")
t("for (const s of ['sala', 'quarto', 'is', 'fora']) env[s]","for (const s of DIVS) env[s]")
t("/* De dia só a instalação sanitária, sem janela, tem a luz acesa */","/* De dia só as divisões sem janela têm a luz acesa */"); t("m === 'noite' || s === 'is' ? 1 : 0","m === 'noite' || ['is1', 'is2', 'lav'].includes(s) ? 1 : 0")
t("await Promise.all(NOITE.filter(n => !dados[n + '_n']).map(n => buscar(n + '_n.webp')));","await Promise.all(mapas('_n').filter(n => !dados[n.replace(/(_g)?\\.webp$/, '')]).map(buscar));")
t("'Luzes de teto, apliques e luz da bancada acesos, nas posições do projeto de eletricidade.'","'Focos, apliques, candeeiros e luz da bancada acesos, a partir do projeto de eletricidade.'"); t("'Modelos de luminária e intensidade ilustrativos. O candeeiro de pé é decorativo.'","'Modelos de luminária e intensidade ilustrativos. Os candeeiros de pé e o da ilha são proposta de decoração.'")
t("let espelho, espFixo, passada","let espelhos = [], espFixo = [], passada")
t("cam.position.set(pos.x, OLHOS - (pos.y > 7.95 ? .02 : 0), pos.y)","cam.position.set(pos.x, OLHOS, pos.y)")
t("const ve = pos.x > 4.85 && pos.y < 3.05; if (espelho) { espelho.visible = ve; if (espFixo) espFixo.visible = !ve; }\n","const dv = nomeDe(pos.x, pos.y), ve = [dv === 'Inst. sanitária' || dv === 'Corredor', dv === 'IS da suite' || dv === 'Suite']; espelhos.forEach((q, i) => q.visible = ve[i]); for (const q of espFixo) q.visible = !ve[q.userData.i];\n")
t("b.setAttribute('aria-pressed', b.dataset.n === d); }","{ const a = b.dataset.n === d; b.setAttribute('aria-pressed', a); if (a) $('salas').scrollTo({ left: b.offsetLeft - ($('salas').clientWidth - b.offsetWidth) / 2, behavior: 'smooth' }); } }")
t("modo === 'dia' && pos.x > 4.8 && pos.y < 2.45 ? .85 : 1","modo === 'noite' ? 1 : /^(Inst|IS|Lav)/.test(divAtual) ? .75 : /^(Suite|Quarto)/.test(divAtual) ? .92 : /^(Corr|Entr)/.test(divAtual) ? 1.2 : 1")
t("espFixo = o; return; }","new THREE.Box3().setFromObject(o).getCenter(o.position.clone()).z > 5 ? o.userData.i = 0 : o.userData.i = 1; espFixo.push(o); return; }")
bloco("    // fundo escuro por trás","    const sombra","")
bloco("    espelho = new Reflector(","    const d = DIV.Sala;","""    for (const [x, z, r] of [[2.617, 6.62, 0], [4.147, 3.176, Math.PI / 2]]) { const q = new Reflector(new THREE.CircleGeometry(.392, 96), { textureWidth: 1024, textureHeight: 1024, multisample: 4, color: 0xf2f2f0, shader: sombra }); q.position.set(x, 1.55, z); q.rotation.y = r; cena.add(q); espelhos.push(q); }
""")
open(D,'w').write(s); print('J' , [l for l in re.findall(r".*(?:'is'|'quarto'|espelho\b|NOITE).*",s)][:6])
