# r.py <res%> <amostras> tarefas...   ceu:<estado> | luz:<grupo> | sol:<i0>:<i1>:<passo>
import sys; sys.path.insert(0,'/tmp/claude-0/s/445669497952/scratchpad/dia'); from base import *
import time,bmesh; N=84; H0,H1=7.25,16.72
sc=abre(); ciclos(sc,int(sys.argv[2])); I4=None
def M(n,c,r=.5,met=0,tr=0,em=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=met; b.inputs['Transmission Weight'].default_value=tr
    if em: b.inputs['Emission Color'].default_value=(1,.62,.25,1); b.inputs['Emission Strength'].default_value=em
    return m
def vidro():   # vidro fino sem refração pesada: transparente + reflexo
    m=bpy.data.materials.new('copo_v'); m.use_nodes=True; nt=m.node_tree; o=nt.nodes['Material Output']; a=nt.nodes.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value=(.95,.96,.95,1); g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.02; f=nt.nodes.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.35; x=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f.outputs['Facing'],x.inputs[0]); nt.links.new(a.outputs[0],x.inputs[1]); nt.links.new(g.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs[0]); return m
LO=M('louca',(.82,.80,.76),.25); CA=M('cafe',(.035,.015,.006),.1); PG=M('pagina',(.80,.77,.70),.8); CP=M('capa',(.35,.12,.06),.6); AL=M('alu',(.55,.55,.56),.35,1); TE=M('ecra',(.012,.013,.016),.12); TC=M('tecla',(.05,.05,.055),.5); VI=vidro(); VN=M('vinho',(.16,.006,.012),.05); GR=M('garrafa',(.010,.030,.014),.08); LN=M('guardan',(.50,.42,.32),.9); VL=M('vela',(.86,.80,.70),.5); CH=M('chama',(1,.6,.2),.5,em=40); LT=M('talher',(.60,.46,.27),.3,1)
B1,B2,B3,B4=M('bl1',(.50,.16,.08),.5),M('bl2',(.62,.42,.20),.5),M('bl3',(.80,.76,.68),.5),M('bl4',(.16,.22,.17),.5)
EST={}
def put(e,bm,m,suave=True):
    me=bpy.data.meshes.new('v'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('vida',me); sc.collection.objects.link(o); me.materials.append(m); [setattr(p,'use_smooth',suave) for p in me.polygons]; EST.setdefault(e,[]).append(o); return o
def torno(e,x,y,z,pf,m,seg=40):
    bm=bmesh.new(); A=[[bm.verts.new((x+r*math.cos(2*math.pi*i/seg),y+r*math.sin(2*math.pi*i/seg),z+h)) for i in range(seg)] for r,h in pf]
    for a,b in zip(A,A[1:]):
        for i in range(seg): bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return put(e,bm,m)
def cx(e,c,d,m,rz=0,rx=0,bis=.0015,piv=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); [setattr(v,'co',Vector((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))) for v in bm.verts]
    if bis: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bis,segments=2,affect='EDGES')
    o=put(e,bm,m,False); o.location=c; o.rotation_euler=(rx,0,rz); return o
# mesa de centro em madeira: tampo a z=.38; a câmara está a sul
ZM=.381
def chavena(e,x,y,z): torno(e,x,y,z,[(.0,.001),(.045,.001),(.068,.010),(.070,.013),(.045,.006),(.0,.006)],LO); torno(e,x,y,z+.007,[(.0,0),(.022,0),(.034,.018),(.040,.058),(.037,.058),(.031,.020),(.0,.012)],LO); torno(e,x,y,z+.055,[(0,0),(.0365,0)],CA); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=8,v_segments=6,radius=.001); o=put(e,bm,LO); bpy.ops.mesh.primitive_torus_add(major_radius=.016,minor_radius=.0038,location=(x-.046,y,z+.038),rotation=(math.pi/2,0,0)); t=bpy.context.object; t.data.materials.append(LO); [setattr(p,'use_smooth',True) for p in t.data.polygons]; EST[e].append(t)
def livro(e,x,y,z,rz):
    for s in(-1,1):
        bm=bmesh.new(); n=10; L=[]
        for i in range(n+1):
            u=i/n; X=s*u*.135; Z=.005+.020*math.sin(math.pi*min(1,u*1.15)**.6)*(1-u*.55); L.append([bm.verts.new((X,Y,Z)) for Y in(-.10,.10)]+[bm.verts.new((X,Y,.002)) for Y in(.10,-.10)])
        for a,b in zip(L,L[1:]):
            for i in range(4): bm.faces.new((a[i],a[(i+1)%4],b[(i+1)%4],b[i]))
        bm.faces.new(L[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=put(e,bm,PG,False); o.location=(x,y,z); o.rotation_euler=(0,0,rz)
    cx(e,(x,y,z+.001),(.282,.208,.002),CP,rz,bis=0)
def portatil(e,x,y,z,rz):
    R=lambda a,b:(x+a*math.cos(rz)-b*math.sin(rz),y+a*math.sin(rz)+b*math.cos(rz)); cx(e,(x,y,z+.008),(.31,.215,.014),AL,rz,bis=.004); cx(e,(*R(0,.025),z+.0155),(.27,.10,.001),TC,rz,bis=0); i=math.radians(-18); c=.105
    cx(e,(*R(0,.108+c*math.sin(-i)),z+.016+c*math.cos(i)),(.31,.006,.21),AL,rz,i,.002); cx(e,(*R(0,.1045+c*math.sin(-i)),z+.0155+c*math.cos(i)),(.298,.001,.198),TE,rz,i,0)
def copo(e,x,y,z,v=False,k=1):
    if v: torno(e,x,y,z,[(.0,.001),(.034,.002),(.005,.006),(.004,.085),(.020,.095),(.040,.130),(.041,.160),(.033,.205)],VI); torno(e,x,y,z,[(.0,.098),(.021,.099),(.036,.130),(.0,.130)],VN)
    else: torno(e,x,y,z,[(.0,.004),(.030,.004),(.034,.11),(.036,.11),(.032,0),(0,0)],VI)
chavena('manha',6.44,-14.26,ZM); livro('manha',6.64,-14.44,ZM,.30)
portatil('tarde1',6.60,-14.42,ZM,.12); copo('tarde1',6.98,-14.50,ZM)
import random; rg=random.Random(5)
for e in('tarde1','tarde2'):
    z=.03
    for i,m in enumerate((B2,B1,B3,B4,B1) if e=='tarde2' else (B2,B3)): cx(e,(7.28+.006*(i%2),-13.02,z+.045),(.085,.085,.085),m,.3+.22*i,bis=.006); z+=.086
    for a,b,m,r in((7.05,-13.22,B1,.9),(7.42,-13.30,B4,.2),(7.16,-13.42,B3,.5),(7.50,-12.95,B2,1.1)): cx(e,(a,b,.075),(.085,.085,.085),m,r,bis=.006)
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=.10); o=put(e,bm,B1); o.location=(6.98,-12.72,.13) if e=='tarde1' else (7.62,-13.45,.13)
livro('tarde2',6.60,-14.44,ZM,-.25)
# jantar: oito lugares
def lugar(e,x,y,a):
    c,s=math.cos(a),math.sin(a); R=lambda u,v:(x+u*c-v*s,y+u*s+v*c); z=.751; cx(e,(x,y,z+.0015),(.40,.30,.003),LN,a,bis=.001); torno(e,x,y,z+.003,[(0,.004),(.09,.004),(.132,.018),(.134,.021),(.09,.009),(0,.009)],LO); torno(e,x,y,z+.012,[(0,.004),(.06,.004),(.095,.014),(.097,.017),(.06,.008),(0,.008)],LO)
    for u in(-.165,.165,.185): cx(e,(*R(u,0),z+.006),(.012,.20,.003),LT,a,bis=.001)
    copo(e,*R(.15,.19),z,True)
for x in(5.68,6.31,6.94): lugar('noite',x,-10.44,0); lugar('noite',x,-9.81,math.pi)
lugar('noite',5.40,-10.125,-math.pi/2); lugar('noite',7.22,-10.125,math.pi/2)
def vela(e,x,y,z,h,r=.011): torno(e,x,y,z,[(0,.0),(.035,0),(.035,.006),(.013,.012),(.013,.03),(0,.03)],LT); torno(e,x,y,z+.02,[(r,0),(r,h),(0,h)],VL); torno('chama',x,y,z+.02+h+.004,[(0,0),(.005,.007),(.0045,.014),(0,.030)],CH)
for x,h in((5.90,.22),(6.00,.16),(6.86,.20)): vela('noite',x,-10.125,.751,h)
copo('noite',6.47,-14.34,ZM,True); copo('noite',6.60,-14.50,ZM,True); torno('noite',6.38,-14.18,ZM,[(0,0),(.037,0),(.037,.19),(.030,.215),(.014,.245),(.0135,.30),(0,.30)],GR); torno('noite',7.05,-14.42,ZM,[(0,0),(.035,0),(.037,.075),(.034,.075),(.031,.05),(0,.05)],LO); torno('chama',7.05,-14.42,ZM+.056,[(0,0),(.005,.007),(.0045,.014),(0,.028)],CH)
def estado(e):
    for k,l in EST.items():
        for o in l: o.hide_render=k!=e and not(k=='chama' and e=='noite')
    for o in bpy.data.objects:
        if o.name.split('.')[0]=='fruta' or o.name=='prato': o.hide_render=e=='noite'
CH.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
# mundo branco; o tom de cada hora entra na mistura
W=sc.world.node_tree; bg=W.nodes['Background']; [W.links.remove(l) for l in list(bg.inputs[0].links)]; bg.inputs[0].default_value=(1,1,1,1)
L=bpy.data.lights['sol']; L.color=(1,1,1); SOL=bpy.data.objects['sol']
camara(sc,(6.9,-15.45,1.48),(5.98,-9,.74),19.5,720,1280,int(sys.argv[1])); sc.camera.data.clip_start=.75
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'
def grava(n): q=time.time(); sc.render.filepath=f'{S}dia/c/{n}.exr'; bpy.ops.render.render(write_still=True); print('T',n,round(time.time()-q,1),flush=True)
LZ=bpy.data.materials['luz']; LAC=LZ.copy(); LAC.name='acesa'
for b in LAC.node_tree.nodes:
    if b.type=='BSDF_PRINCIPLED': b.inputs['Emission Strength'].default_value=3; b.inputs['Emission Color'].default_value=(1,.80,.55,1)
for o in bpy.data.objects:
    if o.type=='MESH' and any(m is LZ for m in o.data.materials): o.visible_shadow=False
def ponto(t,e,p,cor=(1,.86,.70),**k):
    l=bpy.data.lights.new('nn',t); l.energy=e; l.color=cor; [setattr(l,a,b) for a,b in k.items()]; o=bpy.data.objects.new('nn',l); sc.collection.objects.link(o); o.location=p; o.visible_camera=False; return o
def grupo(g):
    for o in [o for o in bpy.data.objects if o.name.startswith('nn')]: bpy.data.objects.remove(o)
    nm={'arco':('arcol',),'mesa':('lamp',),'pe':('cpl',),'discos':('danel.003','danel.004','danel.005'),'tecto':('focol','linhal','led'),'velas':(),'ecra':()}[g]
    for o in bpy.data.objects:
        if o.type=='MESH':
            for s in o.material_slots:
                if s.material in(LZ,LAC): s.material=LAC if o.name in nm or (g=='tecto' and o.name.split('.')[0] in nm) else LZ
    CH.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=40 if g=='velas' else 0
    TE.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.80,.90,1,1); TE.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1 if g=='ecra' else 0
    if g=='arco': ponto('POINT',70,(5.79,-12.495,1.875-.02),shadow_soft_size=.03)
    if g=='mesa': ponto('POINT',62,(6.31,-10.13,1.72),(1,.85,.68),shadow_soft_size=.15)
    if g=='pe': ponto('POINT',26,(8.28,-8.96,1.45),(1,.82,.62),shadow_soft_size=.03)
    if g=='discos':
        for p,r in(((5.26,-8.70,1.75),(-math.pi/2,0,0)),((7.36,-8.70,1.75),(-math.pi/2,0,0)),((8.54,-11.78,1.75),(0,math.pi/2,0))): q=ponto('AREA',7,p,shape='DISK',size=.33); q.rotation_euler=r; 
    if g=='tecto':
        for o in bpy.data.objects:
            if o.name.startswith('focol') and -15<o.matrix_world.translation.y+sum((v.co.y for v in o.data.vertices))/max(1,len(o.data.vertices))<-4.5: c=o.matrix_world@(sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)); ponto('SPOT',22,(c.x,c.y,2.37),spot_size=math.radians(105),spot_blend=.75,shadow_soft_size=.035)
        ponto('AREA',22,(3.231,-13.268,1.694),(1,.85,.68),shape='RECTANGLE',size=.019,size_y=1.97); ponto('AREA',8,(1.26,-12.68,1.592),shape='RECTANGLE',size=.02,size_y=2.36)
    if g=='velas':
        for o in EST['chama']: v=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices); ponto('POINT',1.1,(v.x,v.y,v.z+.01),(1,.60,.28),shadow_soft_size=.008)
def ult(k): return 'vazio' if k<11 else 'manha' if k<34 else 'tarde1' if k<56 else 'tarde2' if k<80 else 'noite'
if __name__=='__main__':
    for t in sys.argv[3:]:
        a=t.split(':')
        if a[0]=='ceu': SOL.hide_render=True; bg.inputs[1].default_value=1; estado(a[1]); grava('ceu_'+a[1])
        elif a[0]=='luz': SOL.hide_render=True; bg.inputs[1].default_value=0; estado('tarde1' if a[1]=='ecra' else 'noite'); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('portal')]; grupo(a[1]); grava('luz_'+a[1])
        else:
            SOL.hide_render=False; bg.inputs[1].default_value=0
            [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('portal')]
            for k in range(int(a[1]),int(a[2]),int(a[3])):
                if os.path.exists(f'{S}dia/c/sol_{k:02d}.exr') and len(a)<5: continue
                aponta(H0+(H1-H0)*k/(N-1),20); estado(ult(k)); grava(f'sol_{k:02d}')
