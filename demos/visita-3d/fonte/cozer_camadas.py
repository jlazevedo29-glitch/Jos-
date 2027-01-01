#!/usr/bin/env python3
"""Luz da noite por camadas (laboratório da U): a luz de cada candeeiro em separado, três por mapa (um por canal). Os materiais passam a cinzento no cálculo, para os canais
não se misturarem; a cor volta na página, tirada do mapa completo da noite.
Uso: cozer_camadas.py <trabalho> <saída> <amostras> <resolução> <tríade 0..3> [grupos]"""
import sys, os, json; A_ = sys.argv[:]; W, D, AM, RES, TR = A_[1], A_[2], int(A_[3]), int(A_[4]), int(A_[5]); os.environ['CENA'] = 'cena_u_lab'; os.environ['NOITE'] = '1'; sys.argv = [A_[0], 'nada', W, W]; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cozer.py')).read().split("if fase == 'preparar'")[0])
import pyoidn; from scipy import ndimage as ndi
LUZES = ['mesa', 'papel', 'apliques', 'cozinha', 'corredor', 'rua', 'cabq', 'tetoq', 'is1', 'cabs', 'tetos', 'is2']
def qual(l):
    x, y, z = l.location.x * 100, -l.location.y * 100, l.location.z; d = cena.interior(x, y)
    if y < 90: return 'rua'
    if d == 'cozinha': return 'cozinha'
    if d == 'sala': return 'mesa' if abs(x - cena.MESA[0]) < 30 and abs(y - cena.MESA[1]) < 30 else 'papel' if z < 1 else 'apliques'
    if d in ('quarto', 'suite'): return ('cab' if z < 1.6 else 'teto') + d[0]
    return d
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=f'{W}/r/lab.blend'); sc = bpy.context.scene; tapar(); ciclos(AM); anoitecer(candeeiros=False); v = Vector((.2126, .7152, .0722)); ver = {}
    for o in bpy.data.objects:
        if o.type != 'LIGHT': continue
        if o.name.startswith('LED_'): o.hide_render = True
        elif o.name.startswith('noite'):
            k = LUZES.index(qual(o)); ver.setdefault(LUZES[k], []).append(round(o.data.energy, 1)); c = Vector(o.data.color).dot(v); o.hide_render = k // 3 != TR; o.data.color = [c * (i == k % 3) for i in range(3)]
    print(ver, flush=True); b = sc.world.node_tree.nodes['Background']; c = Vector(b.inputs[0].default_value[:3]).dot(v); b.inputs[0].default_value = (0, 0, c, 1) if TR == 1 else (0, 0, 0, 1)
    if TR != 1:
        for o in bpy.data.objects:
            if o.type == 'LIGHT' and o.name.startswith('portal'): o.hide_render = True
    for m in bpy.data.materials:
        if not m.node_tree: continue
        nt = m.node_tree
        for n in list(nt.nodes):
            if not n.type.startswith(('BSDF', 'EMISSION', 'SUBSURFACE')): continue
            for i in n.inputs:
                if i.type != 'RGBA' or i.name == 'Emission Color': continue
                if i.links: s = i.links[0].from_socket; g = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(s, g.inputs[0]); nt.links.new(g.outputs[0], i)
                else: q = Vector(i.default_value[:3]).dot(v); i.default_value = (q, q, q, 1)
    for g in A_[6:] or ['casca', 'fixo', 'movel']:
        ob = [o for o in bpy.data.objects if o.name == 'G_' + g or g == 'fixo' and o.name.startswith('F_')]; im = bpy.data.images.new('lm_' + g, RES, RES, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0)
        for m in {m for o in ob for m in o.data.materials if m}:
            nt = m.node_tree; n = nt.nodes.get('alvo') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'alvo'; n.image = im; nt.nodes.active = n
            for b in nt.nodes:
                if b.type == 'BSDF_PRINCIPLED':
                    b.inputs['Metallic'].default_value = 0; [nt.links.remove(l) for l in list(b.inputs['Normal'].links)]
                    if m.name.split('@')[0] in ('cromado', 'inox', 'preto', 'bronze', 'luz'): b.inputs['Base Color'].default_value = (.5, .5, .5, 1)
        bpy.ops.object.select_all(action='DESELECT')
        for o in ob: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['LM']
        bpy.context.view_layer.objects.active = ob[0]; t = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True); a = np.array(im.pixels[:], dtype='float32').reshape(RES, RES, 4)[::-1]; np.save(f'{W}/r/cam_{g}_{TR}.npy', a.astype('float16'))
        m = a[..., 3] > .5; c = np.nan_to_num(a[..., :3]); out = np.zeros_like(c); lab, n = ndi.label(m, np.ones((3, 3)))
        for i, (sy, sx) in enumerate(ndi.find_objects(lab), 1):
            P = 12; cx = np.s_[max(sy.start - P, 0):sy.stop + P, max(sx.start - P, 0):sx.stop + P]; q = lab[cx] == i; v_ = c[cx]; ar = q.sum()
            if ar < 20: out[cx][q] = np.median(v_[q], 0); continue
            bom = q if g != 'casca' else ndi.binary_erosion(q & (v_.sum(2) >= 0), iterations=1); bom = bom if bom.any() else q; f = v_[tuple(ndi.distance_transform_edt(~bom, return_distances=False, return_indices=True))]
            if min(f.shape[:2]) - 2 * P > 10 and ar > 300: d = np.stack([pyoidn.denoise(np.ascontiguousarray(np.repeat(f[..., k:k + 1], 3, 2), dtype='float32'), hdr=True, filter_type='RTLightmap')[..., 0] for k in range(3)], -1)
            else: w = np.maximum(ndi.gaussian_filter(q.astype('float32'), 2), 1e-4)[..., None]; d = ndi.gaussian_filter(v_ * q[..., None], (2, 2, 0)) / w
            out[cx][q] = d[q]
        d = out[tuple(ndi.distance_transform_edt(~m, return_distances=False, return_indices=True))]; e = srgb(np.sqrt(np.clip(d / 2.5, 0, 1))); Image.fromarray((e * 255 + .5).clip(0, 255).astype('uint8')).save(f'{D}/luz_{g}_c{TR}.webp', lossless=True, quality=60, method=4); print(g, TR, round(time.time() - t), 's', 'p95', np.round(np.percentile(d[m], 95, axis=0), 3), flush=True)
    os._exit(0)
