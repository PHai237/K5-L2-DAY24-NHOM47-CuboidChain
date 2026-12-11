// Synthetic UI smoke through Chrome DevTools; Node >=22, no npm dependencies.
// Usage: node tests/browser_audit_smoke.mjs <python.exe> [chrome.exe]
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {mkdtemp,readFile,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {once} from 'node:events';

const python=process.argv[2],chrome=process.argv[3]||'C:/Program Files/Google/Chrome/Application/chrome.exe';
if(!python)throw Error('Pass the Python executable path');
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const profile=await mkdtemp(path.join(tmpdir(),'day24-SYNTHETIC-chrome-'));
const fixture=spawn(python,['-X','utf8','tests/serve_audit_fixture.py'],{stdio:['ignore','pipe','inherit'],env:{...process.env,PYTHONUTF8:'1'}});
let browser,ws,base,session;const pending=new Map();let sequence=0;
const fixtureClosed=once(fixture,'close');
function call(method,params={},sessionId){const id=++sequence;return new Promise((resolve,reject)=>{
  const timer=setTimeout(()=>{pending.delete(id);reject(Error('CDP timeout '+method));},15000);
  pending.set(id,{resolve:value=>{clearTimeout(timer);resolve(value);},reject:error=>{clearTimeout(timer);reject(error);}});
  ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));
});}
async function evaluate(expression){const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true},session);
  if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;}
async function waitFor(expression){for(let i=0;i<100;i++){if(await evaluate(expression))return;await sleep(100);}throw Error('UI timeout: '+expression);}
async function set(id,value){await evaluate(`(()=>{const e=document.getElementById(${JSON.stringify(id)});e.value=${JSON.stringify(value)};e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));})()`);}
async function click(id){await evaluate(`document.getElementById(${JSON.stringify(id)}).click()`);}
try{
  base=await new Promise((resolve,reject)=>{let output='';fixture.stdout.on('data',d=>{output+=d;const m=output.match(/http:\/\/127\.0\.0\.1:\d+/);if(m)resolve(m[0]);});fixture.on('exit',c=>reject(Error('Fixture exited '+c)));setTimeout(()=>reject(Error('Fixture startup timeout')),15000).unref();});
  browser=spawn(chrome,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-extensions','--remote-debugging-port=0','--remote-debugging-address=127.0.0.1',`--user-data-dir=${profile}`],{stdio:'ignore'});
  let endpoint;for(let i=0;i<100;i++){try{const text=await readFile(path.join(profile,'DevToolsActivePort'),'utf8');const [port,route]=text.trim().split('\n');endpoint=`ws://127.0.0.1:${port}${route}`;break;}catch{await sleep(100);}}
  if(!endpoint)throw Error('Chrome debugging port not ready');
  ws=new WebSocket(endpoint);await once(ws,'open');
  ws.addEventListener('message',event=>{const msg=JSON.parse(event.data);if(!msg.id)return;const request=pending.get(msg.id);if(!request)return;pending.delete(msg.id);msg.error?request.reject(Error(JSON.stringify(msg.error))):request.resolve(msg.result);});
  ws.addEventListener('close',()=>{for(const request of pending.values())request.reject(Error('CDP closed'));pending.clear();});
  await call('Browser.setDownloadBehavior',{behavior:'deny'}); // Never create a synthetic CSV in user's Downloads.
  const target=await call('Target.createTarget',{url:base});session=(await call('Target.attachToTarget',{targetId:target.targetId,flatten:true})).sessionId;
  await call('Runtime.enable',{},session);await call('Page.enable',{},session);
  await waitFor(`document.getElementById('context')?.textContent.includes('K1: DUONG')`);
  assert.equal(await evaluate(`document.querySelector('#part option[value="L1"]').textContent`),'L1 — Hải');
  assert.ok(await evaluate(`document.getElementById('assignment').textContent.includes('K1: Dương | K2: Hùng')`));
  assert.equal(await evaluate(`document.getElementById('box_id').type`),'hidden');
  assert.deepEqual(await evaluate(`Array.from(document.querySelectorAll('legend'),e=>e.textContent)`),['1. Đang kiểm hộp nào?','2. Hộp sai ở đâu?','3. Đã xử lý thế nào?']);
  await set('part','L2');await waitFor(`document.getElementById('context').textContent.includes('K1: HUNG')`);
  assert.equal(await evaluate(`document.getElementById('boxes').options[0].value`),'101');
  await call('Input.dispatchKeyEvent',{type:'keyDown',modifiers:1,key:'1',code:'Digit1'},session);
  await call('Input.dispatchKeyEvent',{type:'keyUp',modifiers:1,key:'1',code:'Digit1'},session);
  assert.equal(await evaluate('document.activeElement.id'),'object_number');
  await set('object_number','48');
  await set('object_url','http://localhost:8080/tasks/2/jobs/2?frame=0&type=shape&serverID=999');
  await click('resolve_object');
  assert.equal(await evaluate(`document.getElementById('box_id').value`),'');
  assert.ok(await evaluate(`document.getElementById('status').textContent.includes('không có duy nhất')`));
  for(const [key,value] of Object.entries({reviewer:'HUNG',frame:'s01f06',object_number:'48',object_url:'http://localhost:8080/tasks/2/jobs/2?frame=0&type=shape&serverID=101',ma_loi:'E2',muc:'chinh',nguon_loi:'T',da_sua:'co',rule_id:'R-SYNTHETIC-04',evidence:'SYNTHETIC: đáy cao 0,45 m ở Side.'}))await set(key,value);
  await click('resolve_object');
  assert.equal(await evaluate(`document.getElementById('box_id').value`),'101');
  assert.ok(await evaluate(`document.getElementById('error_help').textContent.includes('0,30 m')`));
  assert.equal(await evaluate(`document.getElementById('muc').value`),'chinh');
  assert.equal(await evaluate(`document.getElementById('object_number').value`),'48');
  assert.equal(await evaluate(`document.getElementById('open_object').textContent`),'Mở Objects #48 trong CVAT');
  assert.ok(await evaluate(`document.getElementById('open_object').href.endsWith('serverID=101')`));
  await click('record');assert.equal(await evaluate(`document.querySelectorAll('#entries tr').length`),0);
  await click('confirmed');await evaluate(`document.dispatchEvent(new KeyboardEvent('keydown',{ctrlKey:true,key:'Enter',bubbles:true}))`);
  await waitFor(`document.querySelectorAll('#entries tr').length===1`);
  assert.equal(await evaluate(`document.querySelector('#entries tr td:nth-child(2)').textContent`),'Objects #48');
  assert.equal(await evaluate(`document.getElementById('confirmed').checked`),false);
  console.log('PASS UI: correct reviewer/box lookup, human confirmation, Ctrl+Enter');
  await evaluate(`(()=>{const original=window.fetch;window.fetch=(url,options)=>{if(url==='/api/context'){window.fetch=original;return Promise.resolve(new Response(JSON.stringify({error:'SYNTHETIC context failed'}),{status:400,headers:{'Content-Type':'application/json'}}));}return original(url,options);};})()`);
  await set('part','L3');await waitFor(`document.getElementById('status').textContent.includes('SYNTHETIC context failed')`);
  assert.equal(await evaluate(`document.getElementById('part').value`),'L2');
  assert.equal(await evaluate(`document.querySelectorAll('#entries tr').length`),1);
  console.log('PASS UI: failed context switch preserves correct part and existing rows');
  await set('evidence','SYNTHETIC nháp cuối trước khi đóng — không phải lỗi đã xác nhận');
  await call('Page.reload',{},session);
  await waitFor(`document.getElementById('evidence')?.value.includes('nháp cuối trước khi đóng')`);
  assert.equal(await evaluate(`document.querySelectorAll('#entries tr').length`),1);
  console.log('PASS UI: last draft survives immediate reload, no extra audit row');
  await evaluate(`document.querySelector('#entries button').click()`);
  await set('evidence','SYNTHETIC sửa bằng chứng "Side", không thêm dòng trùng.');await click('confirmed');await click('record');
  await waitFor(`document.querySelector('#entries tr')?.textContent.includes('sửa bằng chứng')`);
  assert.equal(await evaluate(`document.querySelectorAll('#entries tr').length`),1);
  await evaluate(`(()=>{const original=window.fetch;window.fetch=async(url,options)=>{const response=await original(url,options);if(url==='/api/export'&&response.ok)window.syntheticExport=(await response.clone().json()).csv;return response;};})()`);
  await click('export');await waitFor(`document.getElementById('status').textContent.includes('Đã export 1 dòng')`);
  assert.ok(await evaluate(`window.syntheticExport.includes(',101,Car,')`));
  assert.ok(await evaluate(`!window.syntheticExport.split('\\n')[0].includes('object_number')`));
  console.log('PASS UI: edit one record and export UTF-8 official CSV');
  await set('round','2');await waitFor(`document.getElementById('context').textContent.includes('vòng 2')`);
  await set('turn','3');await waitFor(`document.getElementById('context').textContent.includes('K2: HUNG')`);
  assert.ok(await evaluate(`document.getElementById('assignment').textContent.includes('K1: Hạ | K2: Hùng')`));
  assert.equal(await evaluate(`document.getElementById('flag_field').hidden`),false);
  for(const [key,value] of Object.entries({reviewer:'HUNG',frame:'s01f11',ma_loi:'E5',class:'Pedestrian',muc:'nang',nguon_loi:'PL',da_sua:'khong',rule_id:'R-SYNTHETIC-02',co_bi_script_co:'co',evidence:'SYNTHETIC vật chưa có hộp: vị trí x=10,y=2 ở Top.'}))await set(key,value);
  assert.ok(await evaluate(`document.getElementById('error_help').textContent.includes('≤30 m')`));
  await click('record');assert.equal(await evaluate(`document.querySelectorAll('#entries tr').length`),0);
  await click('confirmed');await click('record');await waitFor(`document.querySelectorAll('#entries tr').length===1`);
  assert.equal(await evaluate(`document.querySelector('#entries tr td:nth-child(2)').textContent`),'Chưa có hộp (E5)');
  console.log('PASS UI: round 2 K2 + E5 empty ID, script flag never bypasses human confirmation');
  await set('part','L1');await set('round','1');await set('turn','2');
  await waitFor(`document.getElementById('context').textContent.includes('L1 · vòng 1 · K1: DUONG')`);
  await evaluate(`(()=>{const b=view.context.boxes[0];window.syntheticCandidate={part:'L1',round:1,turn:2,snapshot_sha256:view.context.snapshot_sha256,frame:b.frame,frame_index:0,box_id:b.id,cls:b.class,code:'E2',source:'checks_starter.py',reason:'SYNTHETIC ground estimate; needs direct observation',object_url:'http://localhost:8080/tasks/1/jobs/1?frame=0&type=shape&serverID='+b.id};location.hash='candidate='+encodeURIComponent(JSON.stringify(window.syntheticCandidate));})()`);
  await waitFor(`!document.getElementById('candidate_panel').hidden`);
  await click('use_candidate');
  assert.equal(await evaluate(`document.getElementById('reviewer').value`),'DUONG');
  assert.equal(await evaluate(`document.getElementById('confirmed').checked`),false);
  assert.equal(await evaluate(`document.getElementById('evidence').value`),'');
  assert.equal(await evaluate(`document.getElementById('muc').value`),'');
  assert.equal(await evaluate(`document.querySelectorAll('#entries tr').length`),0);
  await set('evidence','SYNTHETIC direct Side observation, not an automatic finding');
  await click('use_candidate');
  assert.ok(await evaluate(`document.getElementById('status').textContent.includes('Phiếu đang có nội dung')`));
  for(const [key,value] of Object.entries({object_number:'42',muc:'chinh',nguon_loi:'T',da_sua:'khong',rule_id:'R-SYNTHETIC-04'}))await set(key,value);
  await click('confirmed');await click('record');
  await waitFor(`document.querySelectorAll('#entries tr').length===1`);
  assert.ok(await evaluate(`document.querySelector('#entries tr').textContent.includes('Gợi ý script: checks_starter.py')`));
  await evaluate(`location.hash='candidate='+encodeURIComponent(JSON.stringify({...window.syntheticCandidate,snapshot_sha256:'STALE'}))`);
  await waitFor(`document.getElementById('status').textContent.includes('không khớp snapshot')`);
  assert.equal(await evaluate(`document.getElementById('candidate_panel').hidden`),true);
  assert.equal(await evaluate(`document.querySelectorAll('#entries tr').length`),1);
  console.log('PASS UI: explicit candidate loading, no auto evidence/confirmation, preserve draft, provenance and stale-hash rejection');
  console.log('BROWSER SYNTHETIC SMOKE PASS');
}finally{
  if(ws?.readyState===WebSocket.OPEN){try{await call('Browser.close');}catch{}ws.close();}
  if(browser){await sleep(400);if(browser.exitCode===null)browser.kill();}
  if(base){try{await fetch(base+'/__test_stop',{method:'POST'});}catch{}}
  await Promise.race([fixtureClosed,sleep(5000)]);if(fixture.exitCode===null)fixture.kill();
  assert.equal(path.dirname(path.resolve(profile)),path.resolve(tmpdir()));
  assert.ok(path.basename(profile).startsWith('day24-SYNTHETIC-chrome-'));
  for(let i=0;i<10;i++){try{await rm(profile,{recursive:true,force:true});break;}catch{await sleep(200);}}
}
