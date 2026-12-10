// Synthetic UI regression, Node >=22, no npm packages and no real VF images.
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {mkdtemp,readFile,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {once} from 'node:events';

const python=process.argv[2],chrome=process.argv[3]||'C:/Program Files/Google/Chrome/Application/chrome.exe';
if(!python)throw Error('Pass Python executable');
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const profile=await mkdtemp(path.join(tmpdir(),'day24-SYNTHETIC-qc-chrome-'));
const fixture=spawn(python,['-X','utf8','tests/serve_qc_fixture.py'],{stdio:['pipe','pipe','inherit'],env:{...process.env,PYTHONUTF8:'1'}});
const fixtureExit=once(fixture,'close');
let browser,browserExit,ws,session,sequence=0;
const pending=new Map(),errors=[];
function call(method,params={},sessionId){const id=++sequence;return new Promise((resolve,reject)=>{const timer=setTimeout(()=>{pending.delete(id);reject(Error('CDP timeout '+method));},15000);pending.set(id,{resolve:value=>{clearTimeout(timer);resolve(value);},reject:error=>{clearTimeout(timer);reject(error);}});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));});}
async function evaluate(expression){const result=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true},session);if(result.exceptionDetails)throw Error(JSON.stringify(result.exceptionDetails));return result.result.value;}
async function wait(expression){for(let i=0;i<100;i++){if(await evaluate(expression))return;await sleep(100);}throw Error('UI timeout '+expression);}
async function set(id,value){await evaluate(`(()=>{const e=document.getElementById(${JSON.stringify(id)});e.value=${JSON.stringify(value)};e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));})()`);}
try{
 const base=await new Promise((resolve,reject)=>{let output='';fixture.stdout.on('data',data=>{output+=data;const match=output.match(/http:\/\/127\.0\.0\.1:\d+\/#\S+/);if(match)resolve(match[0]);});fixture.on('exit',code=>reject(Error('Fixture exit '+code)));setTimeout(()=>reject(Error('Fixture startup timeout')),15000).unref();});
 browser=spawn(chrome,['--headless=new','--disable-gpu','--renderer-process-limit=1','--no-first-run','--no-default-browser-check','--disable-extensions','--remote-debugging-port=0','--remote-debugging-address=127.0.0.1',`--user-data-dir=${profile}`],{stdio:'ignore'});
 browserExit=once(browser,'close');
 let endpoint;for(let i=0;i<100;i++){try{const value=await readFile(path.join(profile,'DevToolsActivePort'),'utf8');const [port,route]=value.trim().split('\n');endpoint=`ws://127.0.0.1:${port}${route}`;break;}catch{await sleep(100);}}
 if(!endpoint)throw Error('Browser CDP not ready');
 ws=new WebSocket(endpoint);await once(ws,'open');
 ws.addEventListener('message',event=>{const message=JSON.parse(event.data);if(message.method==='Runtime.exceptionThrown')errors.push(message.params.exceptionDetails.text);if(!message.id)return;const request=pending.get(message.id);if(!request)return;pending.delete(message.id);message.error?request.reject(Error(JSON.stringify(message.error))):request.resolve(message.result);});
 await call('Browser.setDownloadBehavior',{behavior:'deny'});
 const target=await call('Target.createTarget',{url:base});session=(await call('Target.attachToTarget',{targetId:target.targetId,flatten:true})).sessionId;
 await call('Runtime.enable',{},session);await call('Page.enable',{},session);
 await wait(`document.getElementById('loading').textContent.startsWith('Sẵn sàng')`);
 assert.equal(await evaluate(`document.getElementById('box').value`),'101');
 assert.ok(await evaluate(`document.getElementById('boxTitle').textContent.startsWith('QC01 · Car · CVAT frame 0')`));
 assert.ok(await evaluate(`!document.getElementById('box').selectedOptions[0].textContent.includes('101')`));
 assert.ok(await evaluate(`document.getElementById('queue').rows[0].cells[0].textContent==='QC01'`));
 assert.ok(await evaluate(`document.getElementById('queue').rows[0].cells[2].textContent.includes('x 0.0, y 0.0')`));
 assert.equal(await evaluate(`document.getElementById('frame').options.length`),1);
 assert.ok(await evaluate(`document.getElementById('facts').textContent.includes('3 điểm trong hộp')`));
 assert.ok(await evaluate(`document.getElementById('reasons').textContent.includes('SYNTHETIC visual case')`));
 assert.ok(await evaluate(`document.getElementById('cvat').href.endsWith('frame=0&type=shape&serverID=101')`));
 assert.ok(await evaluate(`document.getElementById('top').getContext('2d').getImageData(0,0,640,440).data.some((v,i)=>i%4!==3&&v>80)`));
 await set('review','question');await set('note','SYNTHETIC ghi chú riêng, không phải audit');
 await call('Page.reload',{},session);await wait(`document.getElementById('loading').textContent.startsWith('Sẵn sàng')`);
 assert.equal(await evaluate(`document.getElementById('review').value`),'question');
 assert.equal(await evaluate(`document.getElementById('note').value`),'SYNTHETIC ghi chú riêng, không phải audit');
 await set('version','r0');await wait(`document.getElementById('loading').textContent.startsWith('Sẵn sàng')`);
 assert.ok(await evaluate(`document.getElementById('boxTitle').textContent.startsWith('R0-01')`));
 assert.equal(await evaluate(`document.getElementById('review').value`),'pending');
 assert.equal(await evaluate(`document.getElementById('cvat').hidden`),true);
 await set('filter','E3');assert.equal(await evaluate(`document.getElementById('box').options.length`),0);
 await set('filter','all');await set('version','current');await wait(`document.getElementById('loading').textContent.startsWith('Sẵn sàng')`);
 assert.equal(await evaluate(`document.getElementById('review').value`),'question');
 await evaluate(`document.getElementById('fullView').click();document.getElementById('resetView').click();document.getElementById('nextFrame').click()`);
 await wait(`document.getElementById('loading').textContent.startsWith('Sẵn sàng')`);
 assert.equal(errors.length,0,errors.join('\n'));
 console.log('PASS synthetic browser: Top/Side/overview, point count, flag reasons, exact CVAT link, empty filter, frame navigation, private note persistence and version isolation');
}finally{
 if(ws?.readyState===1){try{await call('Browser.close');}catch{}ws.close();}
 if(browserExit)await Promise.race([browserExit,sleep(10000)]);
 fixture.stdin.end('\n');await fixtureExit;
 await rm(profile,{recursive:true,force:true,maxRetries:5,retryDelay:200});
}
