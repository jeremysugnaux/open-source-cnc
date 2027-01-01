// Essai des zéros précédents, de la vérification du programme et du contour de la machine.
// Lance lui-même serveur/ avec le simulateur. Il faut Playwright et FigUI construit :
//   FIGUI=…/FigUI/dist node essai_zeros.js zeros|programme [dossier pour les captures]
// Les deux parties sont indépendantes et peuvent tourner en même temps.
const {chromium,devices}=require('playwright');const assert=require('assert');
const {spawn}=require('child_process');const path=require('path'),fs=require('fs'),os=require('os');
const WebSocket=require(path.join(__dirname,'../serveur/node_modules/ws'));
const partie=process.argv[2],PORT=partie==='zeros'?8011:8012,URL=`http://localhost:${PORT}`,captures=process.argv[3];
const pause=ms=>new Promise(r=>setTimeout(r,ms));
// Un deuxième client, comme le PC : sert à changer des choses quand l'app est fermée
const direPC=(...lignes)=>new Promise((ok,non)=>{const w=new WebSocket(`ws://localhost:${PORT}/`,'arduino');w.on('error',non);
 w.on('open',async()=>{for(const l of lignes){w.send(l+'\n');await pause(200);}w.close();ok();});});
const demarrer=async env=>{const s=spawn('node',['server.js'],{cwd:path.join(__dirname,'../serveur'),stdio:'ignore',
 env:{...process.env,...env,PORT,PORT_CNC:'simulateur',DONNEES:fs.mkdtempSync(path.join(os.tmpdir(),'zeros-'))}});await pause(1500);return s;};
const PROG='G21 G90\nG0 Z5\nG0 X10 Y10\nG1 Z-0.5 F300\nG1 X60 F1000\nG3 X60 Y50 I0 J20\nG1 X10\nG1 Y10\nG0 Z5\nM2\n';
(async()=>{const b=await chromium.launch();let srv;
 let page;
 // App ouverte : par sa propre liaison, car la carte n'accepte qu'une interface à la fois
 const dire=async(...lignes)=>{if(!page||page.isClosed())return direPC(...lignes);for(const l of lignes){await page.evaluate(t=>window.__ws.send(t+'\n'),l);await pause(200);}};
 const ouvrir=async c=>{const p=page=await c.newPage();await p.addInitScript(()=>{const W=window.WebSocket;window.WebSocket=class extends W{constructor(...a){super(...a);window.__ws=this;}};});p.on('dialog',d=>{p.dernier=d.message();d.accept();});await p.goto(URL);
  await p.waitForFunction(()=>/IDLE|ALARM/i.test(document.body.innerText),null,{timeout:20000});await pause(1500);return p;};
 const memoire=p=>p.evaluate(()=>JSON.parse(localStorage.getItem('cnc_zeros_v1')));
 const fenetre=async p=>{await p.getByRole('button',{name:'Zéros précédents'}).first().click();await pause(900);};
 const fermer=p=>p.getByLabel('Fermer les zéros précédents').click();
 const lignes=p=>p.locator('dialog[open] li').allInnerTexts();
 const taper=async(p,nom)=>{await p.locator('dialog[open] li').first().getByRole('button',{name:nom,exact:true}).click();await pause(1500);};
 const charger=async(p,texte,nom)=>{await p.locator('input[type=file]').first().setInputFiles({name:nom,mimeType:'text/plain',buffer:Buffer.from(texte)});await pause(1500);};
 const onglet=(p,n)=>p.getByRole('button',{name:n,exact:true}).last().click();
 try{
  if(partie==='zeros'){
  // ---- machine d'aujourd'hui : sans capteurs
  srv=await demarrer({SIM_SANS_ORIGINE:'1'});
  const c=await b.newContext({...devices['Pixel 7']});let p=await ouvrir(c);
  await dire('G10 L20 P0 X0 Y0 Z0','G0 X-100 Y-50 Z-10');await pause(7000);
  assert.equal((await memoire(p)).entrees.length,0);
  await dire('G10 L20 P0 X0 Y0');await pause(1200);await dire('G10 L20 P0 Z0');await pause(1500);
  let m=await memoire(p);assert.equal(m.entrees.length,1,'X/Y puis Z = une entrée');
  assert.deepEqual(m.connus.G54.x,-100);
  await fenetre(p);let l=await lignes(p);console.log('premier zéro :',l);
  assert(/périmé/i.test(l[0]),'un zéro d\'avant l\'app est d\'âge inconnu');await fermer(p);
  // Erreur de zéro, puis reprise
  await dire('G0 X-20 Y-30 Z5');await pause(3500);await dire('G10 L20 P0 X0 Y0 Z0');await pause(1500);
  m=await memoire(p);assert.equal(m.connus.G54.x,-120);
  await fenetre(p);l=await lignes(p);console.log('après erreur :',l[0].replace(/\n/g,' | '));
  assert(/X 20\.000\s+Y 30\.000\s+Z -5\.000/.test(l[0]));
  if(captures)await p.screenshot({path:captures+'/zeros.png'});
  await taper(p,'X/Y');m=await memoire(p);assert.deepEqual([m.connus.G54.x,m.connus.G54.y,m.connus.G54.z],[-100,-50,-5]);
  assert(/ne bouge pas/.test(p.dernier)&&!/fraise/.test(p.dernier));
  console.log('reprise X/Y :',m.connus.G54);
  await fermer(p);await fenetre(p);
  const i=(await lignes(p)).findIndex(t=>/Z -5\.000/.test(t));
  await p.locator('dialog[open] li').nth(i).getByRole('button',{name:'Z',exact:true}).click();await pause(1500);
  m=await memoire(p);assert.equal(m.connus.G54.z,-10);assert(/fraise/.test(p.dernier));console.log('reprise Z :',m.connus.G54);
  await fermer(p);
  // App fermée : le dernier zéro connu est quand même noté ; puis redémarrage de la carte
  await p.close();await dire('G0 X3','G10 L20 P0 X0');await pause(1200);p=await ouvrir(c);await pause(1200);
  m=await memoire(p);assert.equal(m.entrees[0].x,-100);assert.equal(m.connus.G54.x,-97);
  await fenetre(p);l=await lignes(p);assert(!/périmé/i.test(l[0]),'app fermée sans redémarrage : valable');
  await taper(p,'Tout');m=await memoire(p);assert.equal(m.connus.G54.x,-100);console.log('app fermée, reprise tout : ok');
  assert(m.entrees.length<=5);await fermer(p);
  await p.close();await dire('$SIM/REDEMARRER');await pause(500);p=await ouvrir(c);await pause(1200);
  await fenetre(p);l=await lignes(p);assert(l.length&&l.every(t=>/périmé/i.test(t)));
  assert.equal(await p.locator('dialog[open] li button').count(),0);assert(await p.getByText('zéro actuel est aussi à refaire').count());
  if(captures)await p.screenshot({path:captures+'/perimes.png'});console.log('redémarrage app fermée : tous périmés');await fermer(p);
  // Redémarrage app ouverte
  await dire('G10 L20 P0 X1 Y1 Z1');await pause(1200);await dire('G10 L20 P0 X2 Y2 Z2');await pause(1200);
  await fenetre(p);assert(!/périmé/i.test((await lignes(p))[0]));
  await dire('$SIM/REDEMARRER');await pause(2000);assert((await lignes(p)).every(t=>/périmé|vérifier/i.test(t)));console.log('redémarrage app ouverte : périmés');await fermer(p);
  // Après un redémarrage, X/Y refaits mais pas Z : l'ancien Z reste périmé
  await dire('G10 L20 P0 X7 Y7');await pause(1500);await dire('G10 L20 P0 X8 Y8');await pause(1500);await fenetre(p);
  const un=p.locator('dialog[open] li').first(),actif=n=>un.getByRole('button',{name:n,exact:true}).isEnabled();
  assert.deepEqual([await actif('X/Y'),await actif('Z'),await actif('Tout')],[true,false,false]);console.log('X/Y refaits seuls : Z pas proposé');await fermer(p);
  // Arrêt brutal pendant un mouvement : position perdue
  await dire('G10 L20 P0 X1 Y1 Z1');await pause(1200);await dire('G10 L20 P0 X2 Y2 Z2');await pause(1200);
  await dire('G1 X-50 F300','\x18');await pause(1200);assert((await memoire(p)).aRenouveler);await dire('$X');await pause(2500);
  await fenetre(p);assert((await lignes(p)).every(t=>/périmé/i.test(t)));console.log('reset en mouvement : périmés');await fermer(p);
  await c.close();
  }else{
  // ---- vérification du programme, sans capteurs
  srv=await demarrer({SIM_SANS_ORIGINE:'1'});const c=await b.newContext({...devices['Pixel 7']});let p=await ouvrir(c);
  await onglet(p,'Visionneuse');await charger(p,PROG,'essai.nc');
  let v=await p.getByLabel('Vérification du programme').innerText();console.log('vérification :',v.replace(/\n/g,' | '));
  assert(/70\.0 × 40\.0/.test(v)&&/-0\.50/.test(v)&&/00:\d\d/.test(v)&&/prise d'origine/.test(v));
  if(captures)await p.screenshot({path:captures+'/verification.png'});
  await c.close();srv.kill();
  // ---- plus tard : avec capteurs et prise d'origine
  srv=await demarrer({});const c2=await b.newContext({...devices['Pixel 7']});
  p=await ouvrir(c2);await onglet(p,'Visionneuse');await charger(p,PROG,'essai.nc');
  assert(/prise d'origine/.test(await p.getByLabel('Vérification du programme').innerText()));
  await dire('$H');await pause(2500);await dire('G0 X-300 Y-300 Z-20','G10 L20 P0 X0 Y0 Z0');await pause(8000);
  v=await p.getByLabel('Vérification du programme').innerText();assert(!/origine|Sort de/.test(v),v);
  await p.getByRole('button',{name:'Machine',exact:true}).click();await pause(500);
  if(captures)await p.screenshot({path:captures+'/contour.png'});
  await dire('G0 X290');await pause(6000);await dire('G10 L20 P0 X0');await pause(2500);
  v=await p.getByLabel('Vérification du programme').innerText();console.log('hors zone :',v.split('\n').at(-1));
  assert(/Sort de la zone.*X dépasse de 70\.0 mm côté \+/.test(v));
  // Une deuxième origine retrouve la même position : rien ne se périme
  const s1=(await memoire(p)).connus.G54.sessions.x;await dire('$H');await pause(2000);await p.reload();await pause(4000);
  await dire('G10 L20 P0 Y5');await pause(1500);assert.equal((await memoire(p)).connus.G54.sessions.y,s1);console.log('origine refaite et page rechargée : zéros gardés');
  await c2.close();}
  console.log(partie,'TOUT OK');
 }finally{srv?.kill();await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
