// n, fotogramas, câmara de/para [x,z,X,Y,Z,fov], folhas {id:[início,fim em s, de, para]}
const P={1:[72,[10.95,5.74,11.08,1.22,3.0,70],[10.98,5.50,11.08,1.22,3.0,68],{p1:[.35,2.9,.0,.80]}],
2:[96,[4.55,8.2,5.4,.80,3.4,0],[4.85,6.3,5.7,.90,3.0,0],{}],
3:[72,[4.85,6.3,5.7,.90,3.0,0],[4.95,5.75,5.8,.92,3.0,0],{}],
'4a':[48,[2.80,2.55,1.45,.98,1.85,31],[2.72,2.38,1.45,1.0,1.70,29],{}],
'4b':[48,[10.95,6.62,10.35,.74,7.58,36],[10.80,6.66,10.28,.78,7.58,34],{}],
5:[96,[3.50,2.32,1.5,.98,2.72,68],[3.34,2.40,1.5,1.0,2.74,65],{po3:[.5,1.7,0,1],pa1:[1.3,2.7,0,1]}],
6:[72,[12.70,5.60,14,1.25,5.48,0],[12.76,5.58,14,1.27,5.48,0],{s21:[.2,1.7,0,1],s22:[.35,1.85,0,1]}],
7:[96,[4.6,5.75,8.3,.74,3.1,0],[4.85,5.45,8.3,.78,2.9,0],{}]};
const fs=require('fs');module.exports=async p=>{const S='/tmp/claude-0/s/445669497952/scratchpad/an/f/',N=process.env.NOITE?'n':'';await p.waitForFunction(()=>visita.prontos,null,{timeout:90000});await p.evaluate(()=>{const V=visita;V.R.setAnimationLoop(null);V.R.setPixelRatio(1);V.R.setSize(1080,1920,false);V.cam.aspect=9/16;V.cam.updateProjectionMatrix();});await p.waitForTimeout(500);
for(const n of process.env.PL.split(',')){const[q,a,b,f]=P[n],t0=Date.now();for(let i=0;i<q;i++){const u=await p.evaluate(([a,b,f,t,k])=>{const V=visita,c=V.cam,m=a.map((v,i)=>v+(b[i]-v)*k),sv=t=>t*t*(3-2*t);V.__f||=c.fov;
 for(const g of Object.values(V.folhas))if(g.tipo!=='porta'&&g.s){g.s=0;V.poeFolha(g)}else if(g.tipo==='porta'&&g.s!==1){g.s=1;V.poeFolha(g)}
 for(const o in V.INT)for(const q of V.INT[o])q.visible=false;for(const o in f){const g=V.folhas[o],[i,j,d,e]=f[o];g.s=d+(e-d)*sv(Math.max(0,Math.min(1,(t-i)/(j-i))));V.poeFolha(g);if(g.comp&&g.s>.001)for(const q of V.INT[g.comp])q.visible=true;}
 c.position.set(m[0],1.58,m[1]);c.rotation.set(Math.atan2(m[3]-1.58,Math.hypot(m[2]-m[0],m[4]-m[1])),Math.atan2(-(m[2]-m[0]),-(m[4]-m[1])),0);c.fov=m[5]||V.__f;c.updateProjectionMatrix();V.R.render(V.cena,c);return V.R.domElement.toDataURL('image/jpeg',.95)},[a,b,f,i/24,(k=>k*k*(3-2*k)*.5+k*.5)(i/(q-1))]);
 fs.writeFileSync(`${S}${n}${N}_${String(i).padStart(3,0)}.jpg`,Buffer.from(u.split(',')[1],'base64'));}console.log(n+N,q,((Date.now()-t0)/1000).toFixed(0)+'s');}};
