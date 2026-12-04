// Recette navigateur indépendante. Exécuter depuis apps/vigie-feux.
import { createRequire } from 'node:module';
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
const require = createRequire(resolve(process.env.PW_HOME || 'geomatics/work/pw', 'package.json'));
const { chromium } = require('playwright');
const output = resolve('geomatics/work/browser-' + new Date().toISOString().replaceAll(':','-'));
await mkdir(output,{recursive:true});
const results=[], logs=[], pending=[];
const browser=await chromium.launch({headless:process.env.HEADFUL!=='1'});
try {
 const page=await browser.newPage({viewport:{width:1440,height:1000}});
 page.on('console',m=>{logs.push({type:m.type(),text:m.text()}); if(m.text().startsWith('GEO diagnostic')) pending.push(Promise.all(m.args().map(a=>a.jsonValue())).then(args=>logs.push({type:'diagnostic',args})).catch(()=>{}));});
 page.on('pageerror',e=>logs.push({type:'pageerror',text:String(e)}));
 page.on('requestfailed',q=>logs.push({type:'requestfailed',url:q.url(),error:q.failure()?.errorText}));
 page.on('response',r=>{if(r.status()>=400)logs.push({type:'http',url:r.url(),status:r.status()});});
 const wait=async fn=>{await page.waitForFunction(fn,undefined,{timeout:25000});};
 const check=async(id,fn)=>{try{await fn();results.push({id,status:'PASS'});}catch(e){results.push({id,status:'FAIL',error:String(e)});}finally{await page.screenshot({path:resolve(output,id+'.png')}).catch(()=>{});console.log(results.at(-1));}};
 const fixture=page.getByLabel('Diagnostic synthétique (pas une commune réelle)',{exact:true});
 const communes=page.getByLabel('Communes du 31',{exact:true});
 const centerClick=async()=>{const box=await page.locator('.map canvas').first().boundingBox();if(!box)throw Error('Canvas absent');await page.mouse.click(box.x+box.width/2,box.y+box.height/2);};
 const queried=()=>wait(()=>Array.from(document.querySelectorAll('.details p')).some(e=>/Entités distinctes dans la vue : [1-9]/.test(e.textContent||'')));
 await check('01-demarrage',async()=>{await page.goto('http://127.0.0.1:5173/',{waitUntil:'domcontentloaded'});await page.getByText('POC · v0.1.5',{exact:true}).waitFor();await page.locator('.map canvas').first().waitFor({state:'visible'});});
 await check('02-fixture',async()=>{await page.getByText('Diagnostic technique',{exact:true}).click();await fixture.check();await queried();});
 await check('03-clic-fixture',async()=>{await centerClick();await page.getByText(/Sélection : .*\(TEST\)/).waitFor({timeout:5000});});
 await check('04-communes',async()=>{await fixture.uncheck();await page.getByText('586 géométries reçues, non qualifiées',{exact:true}).waitFor({timeout:25000});await queried();});
 await check('05-clic-commune',async()=>{await page.getByRole('button',{name:'Recentrer'}).click();await centerClick();await page.getByText(/Sélection : .*\(31\d{3}\)/).waitFor({timeout:5000});});
 await check('06-ign',async()=>{await page.getByLabel('Photographie aérienne',{exact:true}).check();await queried();});
 await check('07-territoire',async()=>{await page.getByLabel('Territoire',{exact:true}).selectOption('occitanie');await page.getByLabel('Territoire',{exact:true}).selectOption('hg');await page.getByRole('button',{name:'Recentrer'}).click();});
 await check('08-masquer',async()=>{await communes.uncheck();await page.getByText('Masquée',{exact:true}).waitFor();});
 await check('09-reactiver',async()=>{await communes.check();await queried();});
 await check('10-erreur-api',async()=>{await communes.uncheck();await page.route('https://geo.api.gouv.fr/**',route=>route.abort());await communes.check();await page.getByText(/Limites communales indisponibles ou invalides/).waitFor({timeout:25000});await page.locator('.map canvas').first().waitFor({state:'visible'});});
 await Promise.all(pending);
} finally {
 await browser.close();
 await writeFile(resolve(output,'rapport.json'),JSON.stringify({results,logs,limits:'PASS = assertions DOM / interrogation MapLibre uniquement; rendu raster, contours et surbrillance à vérifier sur captures. Test réseau 10 volontaire.'},null,2));
 console.log('Rapport :',output);
}
process.exitCode=results.some(r=>r.status==='FAIL')?1:0;
