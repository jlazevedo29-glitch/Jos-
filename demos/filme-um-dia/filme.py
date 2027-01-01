import sys; sys.path.insert(0,'/tmp/claude-0/s/445669497952/scratchpad/dia'); from mix import *; import subprocess,wave; from PIL import Image,ImageDraw,ImageFont; from scipy import ndimage as nd
F=24; W,H=1080,1920; T0='/tmp/claude-0/s/445669497952/scratchpad/'; sv=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
fM=lambda s:ImageFont.truetype(S+'Marcellus-Regular.ttf',s); fI=lambda s:ImageFont.truetype(S+'InstrumentSans-Medium.ttf',s)
DIA_=7.0                                   # s: da madrugada ao pôr do sol
def hora(t):                               # hora solar
    if t<.9: return 6.55+.75*(t/.9)**1.2
    if t<DIA_: u=(t-.9)/(DIA_-.9); return 7.3+9.5*u
    if t<8.2: return 16.8+1.5*(t-DIA_)/1.2
    return 18.3+4.4*min(1,(t-8.2)/3.6)
BAT=[('arco',7.75),('mesa',8.25),('discos',8.5),('pe',8.75),('tecto',9.0),('velas',9.25)]; APAGA=[('tecto',11.0),('discos',11.25),('pe',11.5),('mesa',11.75),('velas',12.0),('arco',12.5)]
ES=[('vazio',0),('manha',1.55),('tarde1',3.35),('tarde2',5.0),('noite',6.95)]
def est(t): return [n for n,a in ES if t>=a][-1]
def interior(t):
    h=hora(t); L={}
    for g,a in BAT:
        v=sv((t-a)/.10)*(1+.35*np.exp(-max(0,t-a)*9)*(t>a)); b=dict(APAGA)[g]; v*=1-sv((t-b)/.10)
        if g=='velas': v*=1+.06*np.sin(t*23)+.04*np.sin(t*37)
        L[g]=v
    if est(t)=='tarde1': L['ecra']=sv((t-3.5)/.25)
    a=quadro(h,est(t),L); k=1.0+.075*min(1,t/12.6); h_,w_=a.shape[:2]; im=Image.fromarray((a*255).clip(0,255).astype('u1')); w=w_/k; hh=h_/k; cx,cy=w_*.5,h_*.56; x0=cx-w*.5; y0=cy-hh*.56; return im.resize((W,H),Image.LANCZOS,box=(x0,y0,x0+w,y0+hh))
def relogio(im,t):
    h=hora(t)+.3; m=int(h*60); m=m//5*5 if t>.9 else m; d=ImageDraw.Draw(im,'RGBA'); a=int(255*sv(t/.25)*(1-sv((t-12.3)/.3))); tx=f'{m//60%24:02d}:{m%60:02d}'; f=fM(180); x=W/2-303
    for c in tx: w=139 if c!=':' else 50; d.text((x+w/2,300),c,font=f,fill=(255,250,242,a),anchor='mm'); x+=w
    return im
def quad(n): return np.asarray(Image.open(f'/home/user/Jos-/site/assets/v4-{n}.webp').convert('RGB')).astype('f4')
N_,LZ=quad('noite'),quad('luz'); lab,nl=nd.label(nd.binary_dilation(nd.gaussian_filter(np.abs(LZ-N_).max(2),1.5)>14,iterations=2)); TM=(np.random.default_rng(4).random(nl+1)*.9+.05)[lab]
def rua(t):
    im=N_+(LZ-N_)*np.clip((t-TM)/.12,0,1)[...,None]; h=1254*(.99-.05*t/2); w=h*W/H; cx=535; y0=(1254-h)*.75; im=Image.fromarray(im.clip(0,255).astype('u1')).resize((W,H),Image.LANCZOS,box=(cx-w/2,y0,cx+w/2,y0+h)); d=ImageDraw.Draw(im,'RGBA')
    d.text((W/2,420),'Todos os dias,',font=fM(92),fill=(255,250,242,int(255*sv((t-.15)/.3))),anchor='mm'); d.text((W/2,526),'a tua casa.',font=fM(92),fill=(255,250,242,int(255*sv((t-.45)/.3))),anchor='mm'); return im
TE=Image.open(T0+'sb/terrea-conceito-terra-1920x1080.jpg').convert('RGB')
def fim(t):
    h=1080*(1-.03*t/2); w=h*W/H; im=TE.resize((W,H),Image.LANCZOS,box=(960-w/2,1080-h,960+w/2,1080)); d=ImageDraw.Draw(im,'RGBA'); co=(59,23,8)
    def l(s,y,f,at,e=0):
        c=(*co,int(255*sv((t-at)/.3)))
        if not e: return d.text((W/2,y),s,font=f,fill=c,anchor='mm')
        x=W/2-(sum(d.textlength(q,font=f)+e for q in s)-e)/2
        for q in s: d.text((x,y),q,font=f,fill=c,anchor='lm'); x+=d.textlength(q,font=f)+e
    l('TERREA',300,fM(177),.05,9); l('ERMESINDE',440,fI(38),.2,16); l('T1, T2 e T3',590,fM(84),.4); l('terrea.aslrealestate.pt',705,fI(46),.6); return im
FIM_I,FIM_R,TOT=12.9,15.0,17.0
# sons da casa (Earshot, licença MIT, sons livres): (ficheiro, segundo do ataque, nível, posição esq/dir, corte em s)
EV=[('chavena',1.58,.50,-.35,0),('pagina',1.95,.34,-.1,0),('teclas',3.55,.26,-.2,1.25),('copo',3.38,.30,.2,0),('bl1',3.62,.34,.5,0),('bola',3.95,.32,.4,0),('bola',4.28,.22,.45,0),('bl2',5.02,.36,.5,0),('blocos2',5.22,.34,.5,0),('bl3',5.42,.34,.5,0),('pagina',5.75,.26,-.2,0),('pratos',7.0,.32,0,0),('talher',7.32,.34,.1,0),('fosforo',9.28,.42,0,1.6),('rolha',9.75,.36,-.3,0),('vinho',10.05,.22,-.3,1.3),('brinde',10.75,.34,.05,0),('sopro',12.02,.40,0,0)]
EV+=[('sw%d'%(1+i%3),a,.55,dict(arco=-.4,pe=.5,tecto=-.2).get(g,0),0) for i,(g,a) in enumerate(BAT+APAGA) if g!='velas']
def vivo(X,R):
    import soundfile as sf
    def le(n):
        a,r=sf.read(f'{T0}ear/s/{n}.wav',always_2d=True); a=a if a.shape[1]==2 else np.repeat(a,2,1); from scipy.signal import resample_poly; return resample_poly(a,147,160) if r==48000 else a
    for n,at,v,pan,cut in EV:
        a=le(n); a=a/abs(a).max(); k=int(np.argmax(abs(a).max(1)>.5)); 
        if cut: a=a[:k+int(cut*R)]; z=min(len(a),R//4); a[-z:]*=np.linspace(1,0,z)[:,None]
        i=int(at*R)-k; a=a[max(0,-i):]; i=max(0,i); a=a[:len(X)-i]; X[i:i+len(a)]+=a*v*np.array([1-max(0,pan)*.6,1+min(0,pan)*.6])
    t=np.arange(len(X))/R
    for n,E,v in(('aves',[(0,.0),(.4,1),(3,.8),(5,.15),(6.5,0)],.16),('cidade',[(6.5,0),(8,.5),(12.7,.6),(12.95,1),(15,.7),(16.5,0)],.14)):
        a=le(n); a=a/np.percentile(abs(a),99.5); a=np.resize(a,X.shape); X+=a*np.interp(t,*zip(*E))[:,None]*v
def som():
    R=44100; s=np.zeros(int(R*(TOT+3))); rg=np.random.default_rng(3); no=lambda m:440*2**((m-69)/12); tt=lambda d:np.arange(int(R*d))/R
    def add(at,w): i=int(at*R); w=w[:max(0,len(s)-i)]; s[i:i+len(w)]+=w
    def piano(m,at,d=2.0,v=.08): t=tt(d); add(at,v*np.minimum(1,t/.004)*sum(np.sin(2*np.pi*no(m)*k*t*(1+.0004*k*k))*a*np.exp(-t*(1.4+k*1.1)) for k,a in((1,1),(2,.5),(3,.22),(4,.1),(5,.05))))
    def bombo(at,v=.15): t=tt(.35); add(at,v*np.sin(2*np.pi*(48*t+ 9*(1-np.exp(-t*28))))*np.exp(-t*11))
    def prato(at,v=.03,d=.05): n=rg.normal(size=int(R*d)); n=n-nd.gaussian_filter1d(n,3); add(at,v*n*np.exp(-np.arange(len(n))/R*70))
    def clique(at,v=.25): n=rg.normal(size=int(R*.02)); t=np.arange(len(n))/R; add(at,v*n*np.exp(-t*420)); t=tt(.05); add(at+.002,v*.7*np.sin(2*np.pi*1900*t)*np.exp(-t*150))
    AC=[(50,57,62,66,69),(47,54,62,66,71),(43,50,59,62,67),(45,52,61,64,69)]; b=.5
    for i in range(int(12.5/b)):                 # 120 bpm; a densidade cresce com o dia
        t=i*b; c=AC[(i//4)%4]
        if i%4==0: [piano(m,t,2.4,.055) for m in c[:3]]
        q=2 if t<1 else 4 if t<7 else 2
        for k in range(q): piano(c[2+(i*q+k)%3]+12*((i+k)%2),t+k*b/q,1.0,.045 if t<7 else .035)
        if 1<=t<7.5 or 8.25<=t<11: bombo(t)
        if 2<=t<7 or 9<=t<11: prato(t+b/2); prato(t+b/4,.012); prato(t+3*b/4,.012)
    n=rg.normal(size=int(R*1.2)); n=nd.gaussian_filter1d(n,20); add(6.0,n/n.std()*.05*np.linspace(0,1,len(n))**3)
    for at,c in((FIM_I,(43,50,59,62,67)),(FIM_I+1,(45,52,61,64,69)),(FIM_R,(50,57,62,66,69,74))): [piano(m,at+j*.02,3.5,.08) for j,m in enumerate(c)]; bombo(at)
    e=np.zeros_like(s)
    for d,g in((.031,.20),(.047,.16),(.083,.12),(.127,.09),(.191,.06)): k=int(d*R); e[k:]+=s[:-k]*g
    s=(s+e)[:int(R*TOT)]; s=np.tanh(s*1.5); s*=.36/abs(s).max(); X=np.stack([s,s],1); vivo(X,R); X[-R//2:]*=np.linspace(1,0,R//2)[:,None]; X=np.tanh(X*1.1); X*=.85/abs(X).max()
    w=wave.open(S+'s0.wav','wb'); w.setparams((2,2,R,0,'NONE','')); w.writeframes((X*32767).astype('<i2').tobytes()); w.close(); subprocess.run(['ffmpeg','-y','-v','error','-i',S+'s0.wav','-af','loudnorm=I=-15:TP=-3:LRA=11,alimiter=limit=.63:level=0:attack=2:release=60','-ar','48000',S+'s.wav'],check=True)
def frame(t):
    if t<FIM_I: return relogio(interior(t),t)
    return rua(t-FIM_I) if t<FIM_R else fim(t-FIM_R)
def bytes_(t): return frame(t).tobytes()
if __name__=='__main__':
    from multiprocessing import Pool
    conv(); som(); out=S+'terrea-um-dia-teste-9x16.mp4'; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',S+'s.wav','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with Pool(3) as P:
        for b in P.imap(bytes_,[i/F for i in range(int(TOT*F))],chunksize=6): p.stdin.write(b)
    p.stdin.close(); p.wait()
