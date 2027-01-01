P=[("0–3 s","p1.png","","Entra.","A porta do quarto abre-se e a luz da manhã entra.","Porta a abrir, silêncio","Animar"),
("3–7 s","p2.png","","","A câmara avança da entrada até às janelas.","A música começa","Animar"),
("7–10 s","PLANTA","","Ermesinde,<br>Rua da Igreja","A planta ganha vida e transforma-se na sala.","Batida","Animar"),
("10–14 s","p4.png","","Materiais<br>com verdade","De perto: pedra, carvalho e cerâmico.","Textura suave","Animar"),
("14–18 s","p5.png","","Tudo tem<br>o seu lugar","A gaveta desliza e o armário abre.","Gaveta a deslizar","Animar"),
("18–21 s","c0.png","","","O closet abre e a luz interior acende sozinha.","Clique suave","Animar"),
("21–25 s","DN","","Do primeiro café<br>ao fim do dia","A mesma sala passa do dia para a noite.","A música abre","Animar"),
("25–28 s","v4-luz.webp","object-position:42% 50%","T1, T2 e T3","O edifício ao entardecer, com as casas a acender uma a uma.","Ambiente da rua","Animar"),
("28–30 s","FIM","","","Fecho com o nome, o convite e a ligação.","Nota final","Animar")]
h='''<meta charset=utf-8><style>@font-face{font-family:M;src:url(Marcellus-Regular.ttf)}@font-face{font-family:I;src:url(InstrumentSans-Medium.ttf)}
*{box-sizing:border-box;margin:0}body{width:1500px;background:#efe6d8;font-family:I;color:#3b1708;padding:64px 60px 52px}
h1{font:400 64px/1 M;letter-spacing:.03em}header p{font-size:25px;color:#6d5a49;margin:14px 0 44px}
.g{display:grid;grid-template-columns:repeat(3,1fr);gap:46px 36px}
.f{position:relative;aspect-ratio:9/16;border-radius:14px;overflow:hidden;background:#d9cab4}.f img,.f .x{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.t{position:absolute;left:0;right:0;bottom:0;padding:170px 28px 50px;font:400 45px/1.14 M;color:#fff;text-align:center;background:linear-gradient(transparent,rgba(40,20,8,.62))}
.c{display:flex;align-items:baseline;gap:14px;margin:17px 0 7px}.c b{font:400 38px/1 M;color:#a8613f}.c span{font-size:21px;color:#6d5a49}
.d{font-size:25px;line-height:1.32}.s{font-size:21px;color:#6d5a49;margin-top:7px}</style>
<header><h1>Terrea, filme principal</h1><p>Storyboard para aprovação. 30 segundos, vertical 9:16, 9 planos</p></header><div class=g>'''
for i,(t,a,st,tx,d,so,_) in enumerate(P):
    if a=='PLANTA': im='<img src=p2.png style="object-position:50% 50%"><div class=x style="background:#f6efe4;-webkit-mask:linear-gradient(#000 46%,transparent 64%)"><img src=U.svg style="object-fit:cover;object-position:16% 50%;height:50%"></div>'
    elif a=='DN': im='<img src=p7.png><img src=p7n.png style="clip-path:polygon(58% 0,100% 0,100% 100%,38% 100%)"><svg class=x viewBox="0 0 90 160" preserveAspectRatio=none><path d="M52.2 0L34.2 160" stroke="#fff" stroke-width=.5 /></svg>'
    elif a=='FIM': im='<img src=terrea-conceito-terra-1920x1080.jpg style="object-position:50% 100%;transform:translateY(5%) scale(1.1)"><div class=x style="text-align:center;padding-top:62px"><div style="font:400 74px/1 M;letter-spacing:.05em">TERREA</div><div style="font-size:17px;letter-spacing:.42em;margin:10px 0 26px">ERMESINDE</div><div style="font:400 35px/1.2 M">Visita o teu<br>apartamento</div><div style="font-size:20px;margin-top:14px">terrea.aslrealestate.pt</div></div>'
    else: im=f'<img src={a} style="{st}">'
    h+=f'<div><div class=f>{im}{f"<div class=t>{tx}</div>" if tx else ""}</div><div class=c><b>{i+1}</b><span>{t}</span></div><div class=d>{d}</div><div class=s>Som: {so[0].lower()+so[1:]}</div></div>'
open('b.html','w').write(h+'</div>')
