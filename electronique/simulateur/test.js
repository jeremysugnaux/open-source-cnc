// Essai du simulateur : node test.js (il faut Playwright)
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1000,height:900}});let ko=0;
const ok=(n,c)=>{console.log((c?'ok  ':'KO  ')+n);if(!c)ko++};
p.on('pageerror',x=>ok('erreur de script : '+x.message,false));
await p.goto('file://'+path.join(__dirname,'index.html'));
const s=()=>p.evaluate(()=>({...simu.e,...simu.on,L2:simu.live.has('jL2'),K:simu.live.has('K1:1'),N2:simu.live.has('jN2')})),w=t=>p.waitForTimeout(t);
const clic=k=>p.click('#p'+k);let x;
x=await s();ok('Q0 OFF : pas de 24 V, K1 sans tension',!x.g2&&!x.K);
await clic('q0');x=await s();ok('Q0 ON : 24 V et PiBot, moteurs coupés, 230 V à l\'entrée de K1',x.g2&&x.pi&&!x.g1&&x.K&&!x.L2&&x.fs=='alarm');
await clic('s1');await w(1900);x=await s();ok('Marche relâché : K1 reste collé',x.k1&&!x.s1&&x.g1&&x.L2);
await p.click('#reset');await p.click('#lance');x=await s();ok('programme lancé, broche commandée',x.fs=='run'&&x.for);
await clic('s5');await w(500);x=await s();ok('Pause : hold, lampe, broche et 230 V toujours là',x.fs=='hold'&&x.h4&&x.for&&x.g1);
await clic('s4');await w(500);x=await s();ok('Play : reprise',x.fs=='run'&&!x.h4);
await clic('s3');x=await s();ok('S3 OUTIL : broche coupée, moteurs alimentés',x.fs=='door'&&!x.for&&x.g1);
await clic('s3');x=await s();ok('S3 USINAGE : attend Play',x.fs=='door'&&!x.for);
await clic('s4');await w(500);x=await s();ok('Play après S3 : reprise',x.fs=='run'&&x.for);
await clic('s2');await w(1400);x=await s();ok('Arrêt : K1 ouvert, L\' et N\' morts, alarme, PiBot allumée, rien ne repart',!x.k1&&!x.s2&&!x.L2&&!x.N2&&x.fs=='alarm'&&x.pi);
await clic('s1');await w(1900);await clic('s0');await w(500);x=await s();ok('AU : coupe et reste enfoncé',x.s0&&!x.k1&&!x.g1);
await clic('s1');await w(1900);x=await s();ok('AU enfoncé : Marche ne fait rien',!x.k1);
await clic('s0');await w(500);x=await s();ok('AU déverrouillé : rien ne repart',!x.s0&&!x.k1);
await p.check('#pb');await clic('s1');await w(1200);const y=await s();await w(1200);x=await s();ok('sans le bloc : K1 colle puis retombe',y.k1&&!x.k1);
await p.uncheck('#pb');await clic('s1');await w(1900);await p.check('#px');await w(500);x=await s();ok('coupure secteur : tout éteint',!x.k1&&!x.pi&&x.fs=='off');
await p.uncheck('#px');await w(1200);x=await s();ok('retour secteur : pas de redémarrage',!x.k1&&x.pi);
await clic('s1');await w(1900);await p.check('#pw');await w(500);x=await s();ok('fil du pupitre arraché : K1 retombe',!x.k1);await p.uncheck('#pw');
await clic('s1');await w(100);await p.evaluate(()=>simu.aller(2));await w(2000);x=await s();ok('leçon 3 : le vert reste tenu',x.s1&&x.k1);
for(let i=0;i<11;i++){await p.evaluate(i=>simu.aller(i),i);await w(1100);x=await s();ok('leçon '+(i+1)+' : K1 '+(x.k1?'collé':'ouvert'),x.k1==[2,3,8].includes(i))}
for(const L of[360,720]){await p.setViewportSize({width:L,height:800});ok('pas de débordement à '+L+' px',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))}
await b.close();process.exit(ko?1:0)})();
