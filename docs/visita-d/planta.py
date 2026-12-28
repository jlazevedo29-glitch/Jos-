from PIL import Image,ImageDraw,ImageFont
F='/home/user/Jos-/docs/fontes/'; f=lambda n,s:ImageFont.truetype(F+n+'.ttf',s)
b=Image.open('d_arq.png').convert('RGB').crop((0,60,1107,2070)); oy=60
K=1.5748; W=1107+980; im=Image.new('RGB',(W,2010),(251,248,243)); im.paste(b,(0,0)); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
C=dict(mad=(201,164,118,255),bou=(238,229,213,255),tap=(222,205,180,255),ln=(92,68,50,255),ter=(166,92,62,255),luz=(243,190,92,255),ped=(228,221,209,255))
def R(x0,y0,x1,y1,c,r=6,w=3): d.rounded_rectangle((x0,y0-oy,x1,y1-oy),r,fill=C[c],outline=C['ln'],width=w)
def E(x,y,a,b_,c,w=3): d.ellipse((x-a,y-oy-b_,x+a,y-oy+b_),fill=C[c],outline=C['ln'],width=w)
def luz(x,y,r=9): E(x,y,r+7,r+7,'luz',2); E(x,y,3,3,'ln',1)
# tapete, sofá de dois lugares grandes, mesa de centro oval
R(212,1480,560,1786,'tap',8)
R(506,1460,648,1806,'bou',26); R(612,1482,646,1784,'bou',12,2); R(512,1490,610,1632,'bou',18,2); R(512,1634,610,1776,'bou',18,2); R(508,1462,640,1490,'bou',12,2); R(508,1776,640,1804,'bou',12,2)
E(368,1633,58,108,'mad')
R(84,1480,146,1746,'mad',4)                                     # móvel baixo
# mesa redonda Ø120, quatro cadeiras
import math
for a in (45,135,225,315):
    x,y=431+122*math.cos(math.radians(a)),1320+122*math.sin(math.radians(a)); E(x,y,37,37,'bou')
E(431,1320,95,95,'mad'); E(431,1320,30,30,'luz',2)
R(262,1183,452,1194,'ter',2,2)                                  # quadro
for x in (201,513): luz(x,1192)
# home office
R(890,722,982,1086,'mad',3); E(850,905,36,36,'bou'); R(950,740,981,1070,'ped',2,2); R(905,890,935,925,'ped',3,2)
# claraboia
x0,y0=728-78,904-78
for i in range(0,157,16):
    for a in ((x0+i,y0,x0+i+9,y0),(x0+i,y0+157,x0+i+9,y0+157),(x0,y0+i,x0,y0+i+9),(x0+157,y0+i,x0+157,y0+i+9)): d.line((a[0],a[1]-oy,a[2],a[3]-oy),fill=(40,120,190,255),width=5)
d.rectangle((x0+3,y0-oy+3,x0+154,y0-oy+154),fill=(120,180,225,60))
# quarto
R(130,480,440,730,'tap',8); R(84,494,396,714,'bou',10); R(300,496,372,712,'mad',4,2)
for y in (502,608): R(92,y,142,y+98,'ped',14,2)
for y in (452,756): E(113,y,28,28,'ped'); luz(94,y,6)
im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB'); d=ImageDraw.Draw(im)
def n(k,x,y): y-=oy; d.ellipse((x-21,y-21,x+21,y+21),fill=(120,58,36)); d.text((x,y),str(k),font=f('InstrumentSans-Medium',25),fill='white',anchor='mm')
for k,x,y in ((1,431,1375),(2,357,1222),(3,575,1560),(4,368,1633),(5,115,1613),(6,935,1500),(7,935,1010),(8,728,870),(9,240,640),(10,640,560),(11,700,1135),(12,775,430)): n(k,x,y)
L=1160; d.text((L,60),'Fração D, T1',font=f('Marcellus-Regular',62),fill=(60,40,30)); d.text((L,140),'Moradia em banda, piso 1 · 52,3 m2 · proposta de mobiliário',font=f('InstrumentSans-Medium',27),fill=(110,90,75))
T=[('Mesa redonda Ø120 em carvalho, quatro cadeiras','Candeeiro de papel centrado com a mesa'),('Quadro alto pousado no chão','120 × 210 cm, entre dois apliques de disco'),('Sofá de dois lugares em bouclé','De costas para a cozinha, sobre tapete em fibra'),('Mesa de centro oval em carvalho','140 × 75 cm, dois pés'),('Móvel baixo em carvalho','Onde o projeto tem as três tomadas'),('Cozinha do projeto','Armários greige e carvalho, bancada de 3 m'),('Secretária encastrada de 2,3 m','Duas prateleiras em carvalho e planta suspensa'),('Claraboia Velux 1 × 1 m','Posição e altura do teto por confirmar'),('Quarto','Cama de casal, mesas redondas, apliques em latão'),('Roupeiro do quarto','Portas greige, focos do projeto'),('Armário da máquina de lavar roupa','Do projeto'),('Entrada pela galeria norte','Porta envidraçada de 1,20 m')]
for i,(a,c) in enumerate(T):
    y=250+i*138; d.ellipse((L,y,L+48,y+48),fill=(120,58,36)); d.text((L+24,y+24),str(i+1),font=f('InstrumentSans-Medium',27),fill='white',anchor='mm'); d.text((L+70,y-2),a,font=f('InstrumentSans-Medium',32),fill=(50,36,28)); d.text((L+70,y+42),c,font=f('InstrumentSans-Medium',26),fill=(120,100,86))
d.text((L,1950),'Base: planta do piso 1 do projeto. Mobiliário ilustrativo.',font=f('InstrumentSans-Medium',24),fill=(130,110,95)); im.save('proposta-D.png'); print(im.size)
