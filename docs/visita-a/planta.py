#!/usr/bin/env python3
"""Fração A: proposta de mobiliário sobre a planta do piso 1. Uso: planta.py <arq.png a 300 dpi> <saída.png>   (118,11 px = 1 m)"""
import sys, math
from PIL import Image, ImageDraw, ImageFont
F='/home/user/Jos-/docs/fontes/'; f=lambda n,s:ImageFont.truetype(F+n+'.ttf',s); IN='InstrumentSans-Medium'
b=Image.open(sys.argv[1]).convert('RGB'); W0,H0=b.size; im=Image.new('RGB',(W0+960,H0),(251,248,243)); im.paste(b,(0,0)); d=ImageDraw.Draw(im)
C=dict(mad=(201,164,118),bou=(238,229,213),tap=(222,205,180),ln=(92,68,50),ter=(166,92,62),luz=(243,190,92),ped=(228,221,209),fol=(136,152,104))
def R(x0,y0,x1,y1,c,r=6,w=3): d.rounded_rectangle((x0,y0,x1,y1),r,fill=C[c],outline=C['ln'],width=w)
def E(x,y,a,b_,c,w=3): d.ellipse((x-a,y-b_,x+a,y+b_),fill=C[c],outline=C['ln'],width=w)
def luz(x,y,r=8): E(x,y,r+6,r+6,'luz',2); E(x,y,3,3,'ln',1)
# refeições: mesa de 2,20 x 1,00 m, oito cadeiras, candeeiro ao centro
for y in (956,1035,1113):
    R(592,y-28,652,y+28,'bou',12); R(711,y-28,771,y+28,'bou',12)
for y in (904,1166): R(653,y-32,710,y+32,'bou',12)
R(622,905,741,1165,'mad',10); E(681,1035,34,34,'luz')
# estar
R(905,1034,1150,1328,'tap',8)
R(853,1050,963,1312,'bou',22); R(856,1070,880,1292,'bou',8,2)
for y in (1074,1147,1219): R(880,y,958,y+70,'bou',14,2)
R(858,1052,958,1074,'bou',10,2); R(858,1290,958,1311,'bou',10,2)
E(1062,1181,38,70,'mad'); R(1166,1076,1210,1286,'mad',4)
R(964,909,1069,1014,'bou',30); R(988,934,1045,1012,'bou',14,2); E(1017,1048,30,20,'bou')
E(984,1352,17,17,'luz'); E(574,1212,30,30,'fol'); E(574,1212,11,11,'ter',2)
for x,y in ((611,1279),(869,1373),(1203,976)): luz(x,y)
# suite e quarto: camas onde o projeto as tem
for y0,forma in ((371,'r'),(1113,'q')):
    R(1455,y0-28,1700,y0+194,'tap',8); R(1490,y0,1724,y0+166,'bou',10); R(1512,y0+2,1566,y0+164,'mad',4,2)
    for y in (y0+7,y0+87): R(1680,y,1720,y+73,'ped',12,2)
    for y in (y0-27,y0+192):
        E(1698,y,23,23,'ped') if forma=='r' else R(1674,y-21,1724,y+21,'mad',4)
        luz(1716,y,5)
R(1401,372,1412,514,'ter',2,2)
# varanda poente
for x,y in ((300,790),(300,930)): R(x-44,y-40,x+44,y+40,'bou',20); R(x-22,y-28,x+36,y+28,'ped',12,2)
E(300,860,24,24,'mad'); E(410,1040,26,26,'fol'); E(410,1040,10,10,'ter',2)
def n(k,x,y): d.ellipse((x-17,y-17,x+17,y+17),fill=(120,58,36)); d.text((x,y),str(k),font=f(IN,20),fill='white',anchor='mm')
P=((1,681,1095),(2,919,1181),(3,1062,1181),(4,1188,1181),(5,1017,970),(6,984,1312),(7,740,1296),(8,780,690),(9,300,720),(10,1144,420),(11,1600,454),(12,1432,443),(13,1600,1196),(14,1318,920),(15,1247,1345))
for k,x,y in P: n(k,x,y)
L=W0+50; d.text((L,44),'Fração A, T2',font=f('Marcellus-Regular',56),fill=(60,40,30)); d.text((L,116),'Topo poente da banda, piso 1 · 77,4 m2 · proposta de mobiliário',font=f(IN,24),fill=(110,90,75))
T=[('Mesa de 2,20 × 1,00 m, oito cadeiras','Candeeiro de papel ao centro, no ponto de luz do projeto'),('Sofá de três lugares em bouclé','De costas para a mesa, sobre tapete em fibra'),('Mesa de centro oval em carvalho','120 × 65 cm'),('Móvel baixo em carvalho, 1,80 m','Nas três tomadas do projeto, sob o ar condicionado'),('Poltrona com apoio de pés','No sítio marcado na planta'),('Candeeiro de pé','Junto à porta da varanda sul'),('Parede curva livre','Dois apliques de disco do projeto e uma oliveira em vaso'),('Cozinha linear do projeto, 4,8 m','Armários greige e carvalho, chão em madeira contínua'),('Varanda poente','Duas poltronas de exterior e mesa de apoio'),('Entrada pela galeria norte','Porta envidraçada, três focos do projeto'),('Suite','Mesas de cabeceira redondas, apliques em latão'),('Quadro alto pousado no chão','120 × 210 cm, em frente à cama'),('Quarto','Mesas de cabeceira em carvalho, para variar da suite'),('Hall dos quartos','Porta de correr para a sala, teto a 2,30 m'),('Armário da máquina de lavar roupa','Do projeto')]
for i,(a,c) in enumerate(T):
    y=182+i*89; d.ellipse((L,y,L+42,y+42),fill=(120,58,36)); d.text((L+21,y+21),str(i+1),font=f(IN,23),fill='white',anchor='mm'); d.text((L+60,y-4),a,font=f(IN,28),fill=(50,36,28)); d.text((L+60,y+33),c,font=f(IN,23),fill=(120,100,86))
d.text((L,H0-50),'Base: planta do piso 1 do projeto. Mobiliário ilustrativo.',font=f(IN,21),fill=(130,110,95)); im.save(sys.argv[2]); print(im.size)
