#!/usr/bin/env python3
"""Tira as coordenadas de textura às plantas da floreira, que só têm cor: a visita fica mais leve. Uso: sem_uv0.py <bruto.glb>"""
import json, struct, sys
b = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); k = 0
for m in j['meshes']:
    for p in m['primitives']:
        if j['materials'][p['material']]['name'].split('@')[0] in ('folha', 'graminea', 'espiga', 'prata', 'alfazema') and p['attributes'].pop('TEXCOORD_0', None) is not None: k += 1
c = json.dumps(j).encode(); c += b' ' * (-len(c) % 4); r = b[20 + n:]
open(sys.argv[1], 'wb').write(b[:8] + struct.pack('<II', 20 + len(c) + len(r), len(c)) + b[16:20] + c + r); print('sem textura:', k)
