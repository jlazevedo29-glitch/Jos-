import numpy as np,os,sys; S='/tmp/claude-0/s/445669497952/scratchpad/dia/'; CACHE={}
def conv():   # EXR -> npy
    import bpy,glob
    for f in glob.glob(S+'c/*.exr'):
        n=f[:-3]+'npy'
        if os.path.exists(n) and os.path.getmtime(n)>os.path.getmtime(f): continue
        i=bpy.data.images.load(f); i.colorspace_settings.name='Non-Color'; w,h=i.size; a=np.empty(w*h*4,'f4'); i.pixels.foreach_get(a); np.save(n,a.reshape(h,w,4)[::-1,:,:3].astype('f2')); bpy.data.images.remove(i)
def C(n):
    if n not in CACHE:
        if len(CACHE)>24: CACHE.pop(next(k for k in CACHE if k.startswith('sol')))
        CACHE[n]=np.load(S+f'c/{n}.npy').astype('f4')
    return CACHE[n]
def curva(h,P): return np.array([np.interp(h,[p[0] for p in P],[p[j] for p in P]) for j in range(1,len(P[0]))],'f4')
CEU=[(6.4,.050,.085,.190),(6.9,.11,.16,.31),(7.4,.30,.32,.46),(8.5,.74,.84,1.02),(12,.95,1.06,1.22),(15,.84,.92,1.05),(16.3,.52,.50,.60),(16.9,.24,.25,.43),(17.5,.085,.12,.255),(18.3,.022,.036,.085),(24,.014,.024,.060)]
SOLC=[(7.2,0,0,0),(7.6,.85,.46,.24),(8.4,1.15,.90,.64),(10,1.10,1.02,.90),(12,1.05,1.02,.94),(14,1.10,.99,.82),(15.6,1.25,.86,.54),(16.4,1.15,.58,.26),(16.75,0,0,0)]
EXP=[(6.4,1.9),(7.4,1.8),(8.5,1.5),(12,1.65),(15,1.65),(16.5,1.75),(17.5,1.7),(18.5,1.65),(24,1.65)]
WB=np.array([.90,1.0,1.17],'f4')
LUZ=dict(arco=1.0,mesa=.9,pe=1.0,discos=.9,tecto=.42,velas=1.3,ecra=1.1)
def tom(x,g=1.0):
    x=np.maximum(x*g,0); l=x@np.array([.2126,.7152,.0722],'f4'); y=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); d=np.clip((l-.9)/6,0,.6)[...,None]; y=y*(1-d)+d*y.max(-1,keepdims=True)
    y=np.clip(y,0,1); return np.where(y<.0031,12.92*y,1.055*y**(1/2.4)-.055)
K=2.05; A=.085
def quadro(h,est,acesas={},N=84,H0=7.25,H1=16.72):
    x=C('ceu_'+est)*curva(h,CEU)*A*14; s=curva(h,SOLC)
    if s.max()>0:
        k=np.clip((h-H0)/(H1-H0)*(N-1),0,N-1); a=int(k); b=min(a+1,N-1); f=k-a; f=f*f*(3-2*f); n=lambda i:C(f'sol_{i:02d}'); x=x+(n(a)*(1-f)+(n(b)*f if f>.02 else 0))*s*A*1.3
    x=x*np.array([.955,.985,1.16],'f4')
    for g,v in acesas.items():
        if v>0: x=x+C('luz_'+g)*LUZ[g]*v*.24*WB
    return tom(x,K*curva(h,EXP)[0])
