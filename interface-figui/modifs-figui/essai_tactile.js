// Essai tactile (touches réelles de Chromium) de la page modifiée, contre le simulateur de serveur/ sur le port 8010.
// Lancement : node essai_tactile.js  (Playwright installé)
const {chromium,devices}=require('playwright');const assert=require('assert');
(async()=>{const b=await chromium.launch();
for(const [n,d] of [['tel','Pixel 7'],['tab','Galaxy Tab S4 landscape']]){
 const c=await b.newContext({...devices[d]});const p=await c.newPage();
 await p.goto('http://localhost:8010');await p.waitForTimeout(3000);
 const env=[];
 const cdp=await c.newCDPSession(p);await cdp.send('Network.enable');
 cdp.on('Network.webSocketFrameSent',e=>env.push({t:Date.now(),d:e.response.opcode==2?Buffer.from(e.response.payloadData,'base64').toString('hex'):e.response.payloadData.trim()}));
 const eff=p.getByText("Effacer l'alarme",{exact:true});if(await eff.count()){await eff.first().click();await p.waitForTimeout(1200);}
 if(n=='tel'){ const add=p.getByText('Ajouter les macros de base'); if(await add.count()){await add.click();await p.waitForTimeout(2500);} }
 await p.getByLabel('Déplacement continu').click();
 const Y=p.getByRole('button',{name:'Y-',exact:true});await Y.scrollIntoViewIfNeeded();
 const pos=()=>p.evaluate(()=>document.body.innerText.match(/-?\d+\.\d{3}/g).slice(0,3).map(Number));
 const touch=(type,x,y)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type=='touchEnd'||type=='touchCancel'?[]:[{x,y}]});
 const cas={
  'lever':async(x,y)=>touch('touchEnd'),
  'glisser hors du bouton':async(x,y,w)=>{for(let i=1;i<=6;i++)await touch('touchMove',x-i*w/5,y);},
  'petit glissement (doit continuer)':async(x,y)=>touch('touchMove',x+6,y+6),
  'perte du focus (app en arrière-plan)':async()=>p.evaluate(()=>window.dispatchEvent(new Event('blur'))),
  'annulation par le système':async()=>touch('touchCancel'),
 };
 for(const [nom,f] of Object.entries(cas)){
  const bb=await Y.boundingBox();const x=bb.x+bb.width/2,y=bb.y+bb.height/2;
  const a=await pos();env.length=0;await touch('touchStart',x,y);await p.waitForTimeout(900);
  const n0=env.filter(e=>/^\$J/.test(e.d)).length;assert(n0>3,'pas de mouvement '+n0);
  const t=Date.now();await f(x,y,bb.width);const t2=Date.now();await p.waitForTimeout(700);
  const apres=env.filter(e=>/^\$J/.test(e.d)&&e.t>t2+40).length;const stop=env.some(e=>e.d=='85'&&e.t>=t);
  const veutArret=!/continuer/.test(nom);
  console.log(n,nom,'| segments après:',apres,'| ordre stop:',stop,'|',a[1],'->',(await pos())[1]);
  assert.equal(apres===0,veutArret);assert.equal(stop,veutArret);
  await touch('touchEnd').catch(()=>{});await p.waitForTimeout(500);
 }
 if(n=='tel'){
  await p.getByRole('button',{name:'100',exact:true}).click();await p.getByRole('button',{name:'Z-',exact:true}).click();
  const attente=()=>p.waitForFunction(()=>/IDLE/i.test(document.body.innerText),null,{timeout:40000});await p.waitForTimeout(800);await attente();
  for(const m of ['Zéro X/Y','Zéro Z']){await p.getByRole('button',{name:m,exact:true}).last().click();await p.waitForTimeout(1500);}
  console.log('après zéros',await pos());
  await p.getByRole('button',{name:'X-',exact:true}).click();await p.waitForTimeout(800);await attente();console.log('décalé',await pos());
  env.length=0;const z=p.getByRole('button',{name:'Aller au zéro',exact:true});await z.scrollIntoViewIfNeeded();
  await z.click();await p.waitForTimeout(1500);console.log('macro',env.map(e=>e.d).filter(d=>/^G/.test(d)));
  console.log(await z.isDisabled(),await pos());}
 await c.close();}
await b.close()})().catch(e=>{console.error(e);process.exit(1)})
