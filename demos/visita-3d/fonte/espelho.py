#!/usr/bin/env python3
"""Fração espelhada a partir de uma visita já fechada. Espelha em x (nascente/poente) o modelo, os reflexos, a circulação e a página; os mapas de luz são os mesmos,
porque seguem as coordenadas de cada superfície. A luz de dia espelhada corresponde ao sol à mesma altura, do outro lado do sul (manhã em vez de tarde, ou o contrário).
Só serve para frações com planta, vãos e especialidades simétricas: confirmar antes nas folhas do projeto.
Uso: espelho.py <letra nova>"""
import sys, os, re, json, base64, struct, shutil, glob, numpy as np; from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); DM = os.path.abspath(AQUI + '/../..')
F = {'C': dict(de='D', M=7.726, vb=(723.2, 722.9)), 'K': dict(de='J', M=8.517, vb=(851.3, 852.2))}                        # M: soma das coordenadas x de dois pontos simétricos; vb: largura das duas plantas do sítio
L = sys.argv[1]; f = F[L]; A = f['de']; M = f['M']; O = f'{DM}/visita-3d' + ('' if A == 'J' else f'-{A.lower()}'); D = f'{DM}/visita-3d-{L.lower()}'
os.makedirs(D + '/tex', exist_ok=True)
for p in glob.glob(O + '/luz_*.webp') + glob.glob(O + '/imagem_*.webp') + [O + '/materiais.json']: shutil.copy(p, D)
for p in glob.glob(O + '/tex/*'): shutil.copy(p, D + '/tex')
shutil.copy(f'{DM}/../site/assets/plantas/{L}.svg', f'{D}/planta-{L}.svg')

# ---- modelo: posições e normais em x, e sentido dos triângulos
b = base64.b64decode(json.load(open(O + '/apartamento.json'))['glb']); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); H = (b[:20], b[20 + n:28 + n])
def vista(i, col=None):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = {5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]
    return np.ndarray((a['count'], k), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride') or np.dtype(t).itemsize * k, np.dtype(t).itemsize))
feito = set()
for m in g['meshes']:
    for q in m['primitives']:
        assert q.get('mode', 4) == 4
        i = q['attributes']['POSITION']
        if i not in feito: feito.add(i); a = g['accessors'][i]; assert a['componentType'] == 5123; p = vista(i); p[:, 0] = 65535 - p[:, 0]; a['min'][0], a['max'][0] = 65535 - a['max'][0], 65535 - a['min'][0]
        i = q['attributes']['NORMAL']
        if i not in feito: feito.add(i); p = vista(i); p[:, 0] = -np.maximum(p[:, 0], -32767)
        i = q['indices']
        if i not in feito: feito.add(i); p = vista(i)[:, 0]; k = p[1::3].copy(); p[1::3] = p[2::3]; p[2::3] = k
for q in g['nodes']:
    if 'mesh' in q: assert 'rotation' not in q and 'matrix' not in q; q['translation'][0] = M - q['translation'][0] - q['scale'][0] * 65535
    else: assert not set(q) & {'translation', 'rotation', 'scale', 'matrix'}, q
j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); out = b'glTF' + struct.pack('<II', 2, 28 + len(j) + len(B)) + struct.pack('<I', len(j)) + b'JSON' + j + struct.pack('<I', len(B)) + b'BIN\0' + bytes(B)
json.dump({'glb': base64.b64encode(out).decode()}, open(D + '/apartamento.json', 'w'))

# ---- circulação: grelha ao contrário; 'ele' fica nas coordenadas de origem, porque a página procura os acabamentos nessas
c = json.load(open(O + '/circulacao.json')); c['linhas'] = [l[::-1] for l in c['linhas']]; c['x0'] = round(M - c['x0'] - c['nx'] * c['passo'], 4); json.dump(c, open(D + '/circulacao.json', 'w'), ensure_ascii=False, separators=(',', ':'))

# ---- panorâmicas: u passa a 1,5 - u
for p in glob.glob(O + '/pano_*.webp'):
    I = np.asarray(Image.open(p)); W = I.shape[1]; Image.fromarray(I[:, (W * 3 // 2 - 1 - np.arange(W)) % W]).save(f'{D}/{os.path.basename(p)}', lossless=True, quality=70, method=4)

# ---- página
s = open(O + '/index.html').read(); r3 = lambda v: f'{v:.4f}'.rstrip('0').rstrip('.')
def t(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def rx(a, fn, n=1):
    global s; s, k = re.subn(a, fn, s, flags=re.S); assert k == n, (k, a)
s = re.sub(rf'([Ff]ração) {A}\b', rf'\1 {L}', s); s = s.replace(f'planta-{A}.svg', f'planta-{L}.svg')
num = lambda x: [float(v) for v in x.split(',')]; lst = lambda v: '[' + ', '.join(r3(x) for x in v) + ']'
def sonda(m):
    p, a, b = map(num, m.group(1, 2, 3)); return m.group(0) if a[0] < -1e3 else f'{{ p: {lst([M - p[0], *p[1:]])}, a: {lst([M - b[0], *a[1:]])}, b: {lst([M - a[0], *b[1:]])} }}'
i, k = s.index('const SONDAS = {'), s.index('let MAT;'); s = s[:i] + re.sub(r"\{ p: \[([^\]]+)\],\s*a: \[([^\]]+)\],\s*b: \[([^\]]+)\] \}", sonda, s[i:k]) + s[k:]
i, k = s.index('const DIV = {'), s.index('const nomeDe ='); s = s[:i] + re.sub(r"(: )\[([^\]]+)\]", lambda m: ': ' + lst((lambda d: [M - d[0], d[1], M - d[2], *d[3:]])(num(m.group(2)))), s[i:k]) + s[k:]
rx(r'const nomeDe = \(x, z\) => (.*?);\n', lambda m: f'const ESP = {M};                                                 // fração espelhada: x aqui = ESP - x na fração {A}, onde estão escritas as regras das divisões e dos acabamentos\nconst nomeDaOrigem = (x, z) => {m.group(1)};\nconst nomeDe = (x, z) => nomeDaOrigem(ESP - x, z);\n')
t('function acabamento(n, g, { x, y, z }) {', 'function acabamento(n, g, { x, y, z }) {\n  x = ESP - x;')
m = re.search(r'const MX = (-?[\d.]+), MZ = (-?[\d.]+), ML = ([\d.]+), MA = ([\d.]+);', s); assert m; mx, mz, ml, ma = map(float, m.groups()); nx = M - mx - ml; t(m.group(0), f'const MX = {r3(nx)}, MZ = {r3(mz)}, ML = {r3(ml)}, MA = {r3(ma)};'); rx(r'a caixa mostra x (-?[\d.,]+) a (-?[\d.,]+) m', lambda q: f'a caixa mostra x {r3(nx)} a {r3(nx + ml)} m')
va, vb = f['vb']; q = re.search(r'#mapa img\{position:absolute;width:([\d.]+)%;left:(-?[\d.]+)%', s); w, l = map(float, q.groups()); fim = 100 - w - l       # margem à direita, que passa para a esquerda
t(q.group(0), f'#mapa img{{position:absolute;width:{w * vb / va:.2f}%;left:{fim:.2f}%')
# peças criadas na página: só existem em algumas
def op(a, fn):
    global s; s, k = re.subn(a, fn, s, flags=re.S); print(f'{k} x', a[:50])
def cuba(m): a = num(m.group(2)); return f'{m.group(1)}{lst([M - a[1], M - a[0], *a[2:]])}'
esp = lambda k: (lambda m: 'of [' + re.sub(r'\[([^\]]+)\]', lambda e: (lambda q: '[' + ', '.join([r3(M - float(q[0])), *q[1:k], f'-({q[k]})', *q[k + 1:]]) + ']')([v.strip() for v in e.group(1).split(',')]), m.group(1)) + ']) {')
op(r'(const \[x0, x1, z0, z1, y0, y1\] = )\[([^\]]+)\]', cuba)
op(r'v\.x > ([\d.]+) && v\.z >', lambda m: f'v.x < {r3(M - float(m.group(1)))} && v.z >')
op(r'(?<=const \[x, z, r\] )of \[(.*?)\]\) \{', lambda m: esp(2)(m)); op(r'(?<=const \[x, z, w, r\] )of \[(.*?)\]\) \{', lambda m: esp(3)(m))
op(r'espelho\.position\.set\(([\d.]+),', lambda m: f'espelho.position.set({r3(M - float(m.group(1)))},')
op(r'pos\.x > ([\d.]+) &&', lambda m: f'pos.x < {r3(M - float(m.group(1)))} &&')
open(D + '/index.html', 'w').write(s)
