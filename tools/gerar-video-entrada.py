import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT, FD = sys.argv[1], sys.argv[2], sys.argv[3]
W,H,FPS = 1920,1080,24
SPEED=1.15; DUR=10.0; N=int(DUR*FPS)
T0=3.9/SPEED            # o nome começa a aparecer (igual ao site)
# ---------- camada do nome ----------
fs=int(0.12*W); ls=0.12*fs
F=ImageFont.truetype(FD+'/Marcellus.ttf',fs)
txt='TERREA'; adv=[F.getlength(c) for c in txt]
tw=sum(adv)+ls*(len(txt)-1)
x0=(W-tw)/2
asc,desc=F.getmetrics(); top=H*0.32-fs/2; base=top+(fs-(asc+desc))/2+asc
xs=[];x=x0
for a in adv: xs.append(x); x+=a+ls
def text_layer(color,alpha,dy=0):
    L=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(L)
    for c,xx in zip(txt,xs): d.text((xx,base+dy),c,font=F,fill=color+(alpha,),anchor='ls')
    return L
k=W/1440
title=Image.new('RGBA',(W,H),(0,0,0,0))
sh=text_layer((59,23,8),int(255*.18),dy=18*k).filter(ImageFilter.GaussianBlur(20*k))
hl=text_layer((255,236,210),int(255*.35),dy=1*k)
title=Image.alpha_composite(title,sh);title=Image.alpha_composite(title,hl);title=Image.alpha_composite(title,text_layer((59,23,8),255))
# ---------- ERMESINDE com a largura dos dois R ----------
SF=FD+'/InstrumentSans500.ttf'; sub_txt='ERMESINDE'; SLS=0.32
rx0=xs[2]; rx1=xs[3]+adv[3]; wR=rx1-rx0
f100=ImageFont.truetype(SF,100); nat=sum(f100.getlength(c) for c in sub_txt)/100+SLS*(len(sub_txt)-1)
sz=wR/nat; SFont=ImageFont.truetype(SF,max(8,round(sz)))
capT=base+0.121*fs; bb=SFont.getbbox('E'); capH=bb[3]-bb[1]; sbase=capT+capH
sub=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(sub);x=rx0
for c in sub_txt: d.text((x,sbase),c,font=SFont,fill=(59,23,8,255),anchor='ls'); x+=SFont.getlength(c)+SLS*sz
# recortes para acelerar
tb=title.getbbox(); pad=int(60*k); tbx=(max(0,tb[0]-pad),max(0,tb[1]-pad),min(W,tb[2]+pad),min(H,tb[3]+pad))
tcrop=title.crop(tbx); cx,cy=(tbx[0]+tbx[2])/2,(tbx[1]+tbx[3])/2
sbb=sub.getbbox(); scrop=sub.crop(sbb)
eo=lambda x:1-(1-max(0,min(1,x)))**3
ease=lambda x:(lambda t:t*t*(3-2*t))(max(0,min(1,x)))
def comp(frame,t):
    img=Image.fromarray(frame).convert('RGBA')
    p=(t-T0)
    if p>0:
        a=ease(p/2.0); blur=10*k*(1-ease(p/2.0)); sc=1+0.035*(1-eo(p/2.8))
        L=tcrop
        if sc>1.0005:
            L=L.resize((round(L.width*sc),round(L.height*sc)),Image.LANCZOS)
        if blur>0.3: L=L.filter(ImageFilter.GaussianBlur(blur))
        if a<1:
            al=np.asarray(L).copy(); al[...,3]=(al[...,3]*a).astype(np.uint8); L=Image.fromarray(al)
        img.alpha_composite(L,(round(cx-L.width/2),round(cy-L.height/2)))
    ps=t-(T0+0.7)
    if ps>0:
        a=0.82*ease(ps/1.6); dy=8*k*(1-eo(ps/1.8))
        al=np.asarray(scrop).copy(); al[...,3]=(al[...,3]*a).astype(np.uint8)
        img.alpha_composite(Image.fromarray(al),(sbb[0],round(sbb[1]+dy)))
    return np.asarray(img.convert('RGB'))
dec=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-vf',f'setpts=PTS/{SPEED},fps={FPS},scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-vf',f'noise=alls=3:allf=t,fade=t=in:st=0:d=0.4,fade=t=out:st={DUR-1.0}:d=1.0','-c:v','libx264','-preset','slow','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
last=None
for i in range(N):
    buf=dec.stdout.read(W*H*3)
    if len(buf)==W*H*3: last=np.frombuffer(buf,np.uint8).reshape(H,W,3)
    enc.stdin.write(comp(last,i/FPS).tobytes())
    if i in (int(T0*FPS),int((T0+1)*FPS),int(6*FPS),N-30): Image.fromarray(comp(last,i/FPS)).save(OUT.rsplit('/',1)[0]+f'/vf_{i}.png')
enc.stdin.close(); enc.wait(); dec.kill()
print('ok',N,'frames; ERMESINDE',round(sz,1),'px; nome',fs,'px')
