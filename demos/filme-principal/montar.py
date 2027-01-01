import numpy as np, subprocess, wave; from PIL import Image, ImageDraw, ImageFont, ImageFilter; from scipy import ndimage as nd
S='/tmp/claude-0/s/445669497952/scratchpad/'; W,H,F=720,1280,24; f=lambda n,i:Image.open(f'{S}an/f/{n}_{i:03d}.jpg').convert('RGB').resize((W,H),Image.LANCZOS); sv=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
ft=lambda n,s:ImageFont.truetype(S+'an/'+('Marcellus-Regular.ttf' if n=='M' else 'InstrumentSans-Medium.ttf'),s)
g=np.zeros((H,W,4),'uint8'); g[...,:3]=(40,20,8); y=np.linspace(0,1,H); g[...,3]=(np.clip((y-.62)/.38,0,1)**1.2*175)[:,None]; GR=Image.fromarray(g)
def texto(im,tx,t,T,fora=True,esc=0):
    a=sv((t-.25)/.5)*(sv((T-t)/.35) if fora else 1)
    if a<=0: return im
    o=Image.new('RGBA',(W,H)); o.paste(Image.composite(GR,Image.new('RGBA',(W,H),(246,239,228,0)),Image.new('L',(W,H),int(255*(1-esc)))),(0,0)); d=ImageDraw.Draw(o); L=tx.split('\n'); y0=1015-len(L)*35+12*(1-sv((t-.25)/.6))
    for i,l in enumerate(L): d.text((W/2,y0+i*72),l,font=ft('M',60),fill=tuple(int(c*esc+255*(1-esc)) for c in (59,23,8)),anchor='mm')
    o.putalpha(o.getchannel('A').point(lambda v:int(v*a))); return Image.alpha_composite(im.convert('RGBA'),o).convert('RGB')
PLA=Image.open(S+'sb/planta.png').convert('RGB')
def planta(i,q):
    t=i/F; b=f('3',i); k=sv(t/2.2); w=1900-(1900-900)*k; cx,cy=1080+(640-1080)*k,700+(470-700)*k; h=w*H/W; c=Image.new('RGB',(int(w),int(h)),(246,239,228)); c.paste(PLA,(int(w/2-cx),int(h*.37-cy))); p=c.resize((W,H),Image.LANCZOS)
    a=sv((t-1.5)/.9); return Image.blend(p,b,a)
def quad(n): return np.asarray(Image.open(f'/home/user/Jos-/site/assets/v4-{n}.webp').convert('RGB').resize((1254,1254))).astype('float32')
N,Lz=quad('noite'),quad('luz'); df=nd.gaussian_filter(np.abs(Lz-N).max(2),1.5); lab,nl=nd.label(nd.binary_dilation(df>14,iterations=2)); r=np.random.default_rng(4).random(nl+1)*1.5+.25; r[0]=.9; TM=r[lab]
def ext(i,q):
    t=i/F; k=i/(q-1); m=np.clip((t-TM)/.3,0,1)[...,None]; im=Image.fromarray((N+(Lz-N)*m).clip(0,255).astype('uint8')); h=1254*(.99-.06*k); w=h*W/H; cx=500+70*k; y0=(1254-h)*.75; return im.resize((W,H),Image.LANCZOS,box=(cx-w/2,y0,cx+w/2,y0+h))
T=Image.open(S+'sb/terrea-conceito-terra-1920x1080.jpg').convert('RGB')
def fim(i,q):
    k=i/(q-1); h=1080*(1-.03*k); w=h*W/H; im=T.resize((W,H),Image.LANCZOS,box=(960-w/2,1080-h-30*(1-k)*0,960+w/2,1080)); t=i/F; o=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(o); co=(59,23,8)
    def l(s,y,fo,at,esp=0):
        a=int(255*sv((t-at)/.45))
        if esp:
            w=sum(d.textlength(c,font=fo)+esp for c in s)-esp; x=W/2-w/2
            for c in s: d.text((x,y),c,font=fo,fill=co+(a,),anchor='lm'); x+=d.textlength(c,font=fo)+esp
        else: d.text((W/2,y),s,font=fo,fill=co+(a,),anchor='mm')
    l('TERREA',165,ft('M',118),.1,6); l('ERMESINDE',258,ft('I',25),.3,11); l('Visita o teu',352,ft('M',56),.55); l('apartamento',418,ft('M',56),.55); l('terrea.aslrealestate.pt',497,ft('I',32),.8); return Image.alpha_composite(im.convert('RGBA'),o).convert('RGB')
def dn(i,q):
    t=i/F; a,b=f('7',i),f('7n',i); k=sv((t-1.1)/1.7); yy,xx=np.mgrid[0:H,0:W]; m=np.clip((xx+yy*.16-(W*1.45-k*(W*1.95)))/110+.5,0,1); return Image.composite(b,a,Image.fromarray((m*255).astype('uint8')))
Q=[(72,lambda i,q:f('1',i),'Entra.'),(96,lambda i,q:f('2',i),''),(72,planta,'Ermesinde,\nRua da Igreja'),(96,lambda i,q:f('4a',i) if i<48 else f('4b',i-48),'Materiais\ncom verdade'),(96,lambda i,q:f('5',i),'Tudo tem\no seu lugar'),(72,lambda i,q:f('6',i),''),(96,dn,'Do primeiro café\nao fim do dia'),(66,ext,'T1, T2 e T3'),(54,fim,'')]
# som provisório, sintetizado: acordes suaves ao ritmo dos cortes + pequenos ruídos
R=44100; D=30; s=np.zeros(R*D+R*3); tt=lambda d:np.arange(int(R*d))/R; no=lambda m:440*2**((m-69)/12); rg=np.random.default_rng(2)
def nota(m,at,d=3.2,v=.10): t=tt(d); w=sum(np.sin(2*np.pi*no(m)*k*t)*a*np.exp(-t*(1.1+k*.9)) for k,a in((1,1),(2,.35),(3,.12),(4,.05)))*np.minimum(1,t/.008); i=int(at*R); s[i:i+len(w)]+=w*v
def ruido(at,d,lo,hi,v): n=rg.normal(size=int(R*d)); n=nd.gaussian_filter1d(n,R/hi/2)-nd.gaussian_filter1d(n,R/lo/2); i=int(at*R); s[i:i+len(n)]+=n/n.std()*np.hanning(len(n))*v
AC=[(3,(50,57,66,69,73)),(7,(47,54,62,66,69)),(10,(43,50,59,62,66)),(14,(45,52,61,64,69)),(18,(50,57,66,69,73)),(21,(47,54,62,66,74)),(25,(43,50,59,66,71)),(27.75,(50,57,66,69,74))]
for j,(at,c) in enumerate(AC):
    for k,m in enumerate(c): nota(m,at+k*.018,4.2,.085)
    fim_=AC[j+1][0] if j<7 else 29
    for k,b in enumerate(np.arange(at+.5,fim_-.2,.5)): nota(c[2+(k*2)%3]+12*(k%4==1),b,1.8,.045)
ruido(.35,2.2,200,900,.012); ruido(.3,.12,300,2500,.05); ruido(14.5,1.2,250,1200,.016); ruido(15.3,.9,250,1200,.010); ruido(18.2,1.5,250,900,.011); ruido(18.2,.05,900,5000,.04)
s=s[:R*D]; s[-R:]*=np.linspace(1,0,R)**1.3; s=np.tanh(s*1.6); s*=.7/abs(s).max(); w=wave.open(S+'an/s.wav','wb'); w.setparams((1,2,R,0,'NONE','')); w.writeframes((s*32767).astype('int16').tobytes()); w.close()
out=S+'an/terrea-filme-teste-9x16.mp4'; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',S+'an/s.wav','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
fl=[(q,i,fn,tx) for q,fn,tx in Q for i in range(q)]; print(len(fl)/F,'s'); ant=None; n=0; folha=[]
for q,fn,tx in Q:
    ult=None
    for i in range(q):
        im=fn(i,q)
        if tx: im=texto(im,tx,i/F,q/F,esc=(1-sv((i/F-1.6)/.6)) if fn is planta else 0)
        if ant is not None and i<7 and fn is not planta and n>100: im=Image.blend(ant,im,sv((i+1)/8))
        p.stdin.write(im.tobytes()); n+=1; ult=im
        if i in (q//6,q//2,q-9): folha.append(im.resize((170,302)))
    ant=ult
p.stdin.close(); p.wait(); o=Image.new('RGB',(9*174,3*306)); [o.paste(x,(i//3*174,i%3*306)) for i,x in enumerate(folha)]; o.save(S+'an/folha.jpg',quality=90)
