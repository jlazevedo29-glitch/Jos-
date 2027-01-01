import bpy,sys,math,os
from mathutils import Vector
S='/tmp/claude-0/s/445669497952/scratchpad/'
def sol(h,dec=-18.0,lat=41.2):   # h: hora solar; fim de setembro / março
    H=math.radians(15*(h-12)); d=math.radians(dec); l=math.radians(lat)
    e=math.asin(math.sin(l)*math.sin(d)+math.cos(l)*math.cos(d)*math.cos(H)); a=math.atan2(-math.cos(d)*math.sin(H),math.sin(d)*math.cos(l)-math.cos(d)*math.sin(l)*math.cos(H)); return math.degrees(e),math.degrees(a)%360
def abre():
    bpy.ops.wm.open_mainfile(filepath=S+'y/r/cena.blend'); sc=bpy.context.scene
    for o in bpy.data.objects:
        if o.name.split('.')[0] in('casa','telhado','rua','passeio'): o.hide_render=True
    for m in bpy.data.materials:
        if m.name.split('@')[0]=='luz' and m.use_nodes:
            for b in m.node_tree.nodes:
                if b.type=='BSDF_PRINCIPLED': b.inputs['Emission Strength'].default_value=0
    return sc
def aponta(h,en=30.6):
    e,a=sol(h); o=bpy.data.objects['sol']; o.data.energy=en; a,e=math.radians(a),math.radians(e); o.rotation_euler=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler()
def camara(sc,p,t,f,W,H,esc=100):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=f; c.clip_start=.05; o.location=p; d=Vector(t)-Vector(p); o.rotation_euler=(math.pi/2,0,math.atan2(-d.x,d.y)); c.shift_y=(t[2]-p[2])/math.hypot(d.x,d.y)*f/36
    r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=W,H,esc; r.engine='CYCLES'; r.use_persistent_data=True
def ciclos(sc,am):
    k=sc.cycles; k.samples=am; k.use_adaptive_sampling=True; k.adaptive_threshold=.03; k.use_denoising=True; k.denoiser='OPENIMAGEDENOISE'; k.max_bounces=6; k.diffuse_bounces=4; k.transparent_max_bounces=12; k.sample_clamp_indirect=4; k.caustics_reflective=k.caustics_refractive=False
