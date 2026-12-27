// Grava planos da visita 3D (fração J) fotograma a fotograma, em 1080x1920, para o Reel e a Story.
// Uso: node tools/gravar-visita.js <pasta_saida> <plano> [passo] [pasta_three]     passo > 1 = só alguns fotogramas (ensaio)
const { chromium } = require('playwright'), fs = require('fs'), http = require('http'), path = require('path');
const [, , SAI, PL, PASSO = '1', THREE_ = ''] = process.argv, raiz = path.join(__dirname, '../demos/visita-3d'), fontes = path.join(__dirname, '../docs/fontes'), FPS = 24;
// plano: duração, de [x,z], até [x,z], olhar de [x,y,z], olhar até [x,y,z], modo, toque [segundo, x, y (0 a 1)]
const P = {
  entrada:   { d: 2.6, a: [1.6, 2.1], b: [2.35, 4.2], u: [2.9, 1.2, 7.9], v: [3.1, 1.2, 7.9] },
  sala:      { d: 2.6, a: [3.55, 7.2], b: [2.75, 5.0], u: [2.4, 1.2, .8], v: [2.75, 1.2, .8] },
  quartodia: { d: 2.0, a: [5.3, 4.85], b: [5.4, 5.2], u: [6.75, 1.0, 6.95], v: [6.85, .95, 6.95] },
  cozinha:   { d: 2.9, a: [2.85, 3.6], b: [2.7, 2.95], u: [2.55, 1.2, .78], v: [2.45, 1.2, .78], toque: [.9, .6, .79] },
  is:        { d: 1.8, a: [5.3, 1.95], b: [5.55, 1.9], u: [6.1, 1.25, .78], v: [6.2, 1.25, .78] },
  dia:       { d: 2.0, a: [4.1, 7.35], b: [3.86, 7.0], u: [2.4, 1.15, .8], v: [2.5, 1.15, .8], T: 4.4, i: 0, botao: 1 },
  noite:     { d: 3.0, a: [4.1, 7.35], b: [3.86, 7.0], u: [2.4, 1.15, .8], v: [2.5, 1.15, .8], T: 4.4, i: 1.4, botao: 1, n: 1 } };
const p = P[PL], T = p.T || p.d, i0 = p.i || 0, mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k), suave = t => .55 * t + .45 * t * t * (3 - 2 * t);
const tipo = { '.html': 'text/html', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const f = path.join(raiz, q.url.split('?')[0].replace(/\/$/, '/index.html')); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': tipo[path.extname(f)] || 'text/plain' }); r.end(d); }); });
(async () => {
  await new Promise(r => srv.listen(0, r)); fs.mkdirSync(SAI, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await (await b.newContext({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 })).newPage(); pg.on('pageerror', e => console.log('ERRO', e.message));
  // relógio manual: a página só avança quando o gravador manda
  await pg.addInitScript(() => { let fila = [], t = 1000; window.requestAnimationFrame = f => fila.push(f); window.passo = ms => { t += ms; const q = fila; fila = []; q.forEach(f => f(t)); }; });
  // para gravar: campo de visão mais fechado (menos teto e menos distorção) e sem a redução automática de resolução
  await pg.route(u => u.pathname === '/', async r => { const q = await r.fetch(), h = await q.text(); const k = h.replace('w < h ? 82', 'w < h ? 74').replace('quadros > 34', 'false'); if (k.length === h.length) throw new Error('página mudou'); r.fulfill({ response: q, body: k }); });
  if (THREE_) await pg.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**', r => r.fulfill({ path: THREE_ + '/' + r.request().url().split('three@0.170.0/')[1], contentType: 'text/javascript' }));
  await pg.route('https://fonts.g*/**', r => r.request().url().includes('css2') ? r.fulfill({ contentType: 'text/css', body: "@font-face{font-family:Marcellus;src:url(https://fonts.gstatic.com/m)}@font-face{font-family:'Instrument Sans';font-weight:400 600;src:url(https://fonts.gstatic.com/i)}" }) : r.fulfill({ path: fontes + (r.request().url().endsWith('/m') ? '/Marcellus-Regular.ttf' : '/InstrumentSans-Medium.ttf') }));
  await pg.goto(`http://localhost:${srv.address().port}/`); await pg.waitForFunction(() => window.visita, null, { timeout: 60000, polling: 200 });
  await pg.addStyleTag({ content: `#ficha,#mapa,#nota,#ajuda,#alav,#salas,#verimg,#carga{display:none!important}#dianoite,#acab{zoom:2}#dianoite{${p.botao ? '' : 'display:none!important;'}top:640px;right:auto;left:270px;translate:-50% 0;min-height:58px;padding:0 26px 0 20px;font-size:22px;border-radius:14px}#dianoite svg{width:28px;height:28px}#acab{bottom:235px!important;width:450px;padding:20px 58px 20px 24px}#acab h2{font-size:30px}#acab p{font-size:20px}#acab .pe{display:none}#acab button{display:none}` });
  if (p.n) { await pg.evaluate(() => document.getElementById('dianoite').click()); for (let i = 0; i < 400; i++) { if (await pg.evaluate(() => { passo(33); return visita.modo() === 'noite'; })) break; await pg.waitForTimeout(100); } await pg.waitForTimeout(300); await pg.evaluate(() => document.querySelector('#acab').hidden = true); }
  const N = Math.round(p.d * FPS);
  for (let i = 0; i < N; i++) {
    const t = i / FPS, k = suave((i0 + t) / T), [x, z] = mix(p.a, p.b, k), [X, Y, Z] = mix(p.u, p.v, k), h = Math.hypot(X - x, Z - z);
    const naHora = p.toque && i === Math.round(p.toque[0] * FPS); if (!naHora && i % +PASSO && i !== 0) continue;
    await pg.evaluate(([x, z, a, c, n]) => { visita.por(x, z, a, c); for (let j = 0; j < n; j++) passo(1000 / 24); }, [x, z, Math.atan2(-(X - x), -(Z - z)), Math.atan2(Y - 1.58, h), i ? 1 : 30]);
    if (naHora) { await pg.mouse.click(1080 * p.toque[1], 1920 * p.toque[2]); await pg.evaluate(() => passo(1)); }
    await pg.screenshot({ path: `${SAI}/${PL}_${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92, timeout: 240000 });
  }
  console.log(PL, N, await pg.evaluate(() => [visita.modo(), document.querySelector('#acab h2').textContent].join(' '))); await b.close(); srv.close();
})().catch(e => { console.log('FALHOU', e.message); process.exit(1); });
