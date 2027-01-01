// Essai tactile du joystick, contre le simulateur de serveur/ sur le port 8010.
// Lancement : node essai_joystick.js [dossier pour une capture]  (Playwright installé)
const {chromium,devices}=require('playwright');const assert=require('assert');
(async()=>{const b=await chromium.launch();
 const c=await b.newContext({...devices['Pixel 7']});const p=await c.newPage();
 await p.addInitScript(()=>{window.CNC={etats:[],connexion(ok){this.etats.push(ok)}}});
 await p.goto('http://localhost:8010');await p.waitForTimeout(3000);
 const cdp=await c.newCDPSession(p);await cdp.send('Network.enable');const env=[];
 cdp.on('Network.webSocketFrameSent',e=>env.push({t:Date.now(),d:e.response.opcode==2?Buffer.from(e.response.payloadData,'base64').toString('hex'):e.response.payloadData.trim()}));
 const eff=p.getByText("Effacer l'alarme",{exact:true});if(await eff.count()){await eff.first().click();await p.waitForTimeout(1200);}
 // Loin des butées, à X-250 Y-300
 await p.getByRole('button',{name:'100',exact:true}).click();
 for(const k of ['X-','X-','Y-','Y-','Y-']){await p.getByRole('button',{name:k,exact:true}).click();await p.waitForTimeout(300);}
 const repos=()=>p.waitForFunction(()=>/IDLE/i.test(document.body.innerText),null,{timeout:50000});await p.waitForTimeout(800);await repos();
 await p.getByRole('button',{name:'Joystick',exact:true}).click();
 const J=p.getByLabel('Joystick X/Y');await J.scrollIntoViewIfNeeded();
 const pos=()=>p.evaluate(()=>document.body.innerText.match(/-?\d+\.\d{3}/g).slice(0,3).map(Number));
 const touch=(type,x,y)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:/End|Cancel/.test(type)?[]:[{x,y}]});
 const bb=await J.boundingBox(),cx=bb.x+bb.width/2,cy=bb.y+bb.height/2,R=bb.width/2*0.62;
 const jogs=()=>env.filter(e=>/^\$J/.test(e.d)).map(e=>({t:e.t,F:+/F(\d+)/.exec(e.d)[1],X:+(/ X(-?[\d.]+)/.exec(e.d)||[0,0])[1],Y:+(/ Y(-?[\d.]+)/.exec(e.d)||[0,0])[1]}));
 const geste=async(nom,dx,dy,fin,verif)=>{const a=await pos();env.length=0;
  await touch('touchStart',cx,cy);for(let i=1;i<=4;i++)await touch('touchMove',cx+dx*R*i/4,cy-dy*R*i/4);
  await p.waitForTimeout(1500);if(process.argv[2]&&nom=='diagonale')await p.screenshot({path:process.argv[2]+'/joystick.png'});
  const t=Date.now();await fin();await p.waitForTimeout(60);const t2=Date.now();await p.waitForTimeout(700);
  const z=await pos(),j=jogs(),F=j.length?j.at(-1).F:0;
  const S=j.reduce((s,e)=>[s[0]+e.X,s[1]+e.Y],[0,0]);
  console.log(nom,'| ordres',j.length,'| vitesse finale',F,'| envoyé',S.map(v=>v.toFixed(1)),'| parcouru',(z[0]-a[0]).toFixed(1),(z[1]-a[1]).toFixed(1));
  assert.equal(j.filter(e=>e.t>t2).length,0,'ordre après arrêt');assert(env.some(e=>e.d=='85'&&e.t>=t),'pas d\'annulation');
  verif(z[0]-a[0],z[1]-a[1],F,j);await touch('touchEnd').catch(()=>{});await repos();};
 const lever=()=>touch('touchEnd');
 await geste('diagonale',.7,.7,lever,(x,y,F)=>{assert(x>3&&y>3&&Math.abs(x-y)<1.5);assert(F>900&&F<=1000)});
 await geste('un peu à gauche',-.35,0,lever,(x,y,F)=>{assert(x<0&&Math.abs(y)<.3);assert(F<150)});
 await geste('zone morte',.08,0,lever,(x,y,F,j)=>assert.equal(j.length,0));
 await geste('hors du cercle',0,-2,lever,(x,y,F)=>{assert(y<-3&&F===1000)});
 await geste('annulé par le système',1,0,()=>touch('touchCancel'),x=>assert(x>3));
 await geste('perte du focus',-1,0,()=>p.evaluate(()=>window.dispatchEvent(new Event('blur'))),x=>assert(x<-3));
 await geste('bouton stop',0,1,()=>p.getByLabel('Arrêter le déplacement').evaluate(e=>e.click()),(x,y)=>assert(y>3));
 // Aller-retour vif : la vitesse doit passer par zéro, pas sauter
 env.length=0;await touch('touchStart',cx,cy);await touch('touchMove',cx+R,cy);await p.waitForTimeout(900);await touch('touchMove',cx-R,cy);await p.waitForTimeout(900);await lever();await p.waitForTimeout(600);
 const j=jogs();let saut=0;for(let i=1;i<j.length;i++){const s=e=>Math.sign(e.X)*e.F;saut=Math.max(saut,Math.abs(s(j[i])-s(j[i-1])));}
 console.log('aller-retour | plus grand saut de vitesse',saut,'mm/min');
 console.log('annonces de connexion',await p.evaluate(()=>window.CNC.etats));
 await b.close()})().catch(e=>{console.error(e);process.exit(1)});
