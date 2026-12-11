'use strict';
const $ = id => document.getElementById(id);
const fields = ['reviewer','frame','box_id','class','ma_loi','muc','nguon_loi','da_sua','rule_id','co_bi_script_co','evidence','object_number','object_url','candidate_source'];
const names={HAI:'Hải',DUONG:'Dương',HUNG:'Hùng',HA:'Hạ'};
const people=['HAI','DUONG','HUNG','HA'];
function human(code){return names[code]||code;}
const errorHelp={
 E1:'Xem camera để xác định đầu–đuôi. Day 24: lệch hướng trên 30° đến 90° là lỗi chính; trên 90° là lỗi nặng. Không xác định đầu xe chỉ từ PCA.',
 E2:'Xem Side/Front và mặt đường thực tế. Day 24: đáy nổi hoặc chìm quá 0,30 m là lỗi chính. Số đo mặt đất của script chỉ là gợi ý.',
 E3:'Đối chiếu vật ở nhiều view: dài/rộng/cao lệch trên 15% hoặc ngoài khoảng tham chiếu theo đề là E3 chính. Căn nhãn theo guideline Day 14 của nhóm; không sửa hộp chỉ để vừa khoảng của checker.',
 E4:'So camera và công năng xe. Car ↔ Truck: lỗi chính; Pedestrian ↔ Cyclist: lỗi nặng. Ghi lớp cũ và lớp đúng trong mô tả.',
 E5:'Vật đủ bằng chứng trong phạm vi 50 m nhưng chưa có hộp. Khoảng cách ≤30 m: nặng; trên 30–50 m: chính. Để trống số Objects/link và mô tả vị trí vật.',
 E6:'Xác minh hộp không có vật thật hoặc hai hộp cùng một vật. Ít điểm riêng lẻ chưa chứng minh hộp ma, nhất là khi bị che khuất. Mức chính.',
 E7:'Xem Top: tâm lệch rõ khỏi vật/cụm điểm; lệch trên 0,30 m là dấu hiệu cần xem. Mức chính. Không coi dấu hiệu này là phép chấm Gold.',
 E8:'Đối chiếu thuộc tính occluded với guideline nhóm đã chốt: bị vật khác che một phần thì bật. Không lấy tỷ lệ điểm ít làm ngưỡng bật occluded. Mức nhẹ.'
};
function explainError(){$('error_help').textContent=errorHelp[$('ma_loi').value]||'Chọn mô tả lỗi để xem tiêu chí Day 24. Đối chiếu camera và các view trong CVAT trước khi kết luận.';}
const token = document.querySelector('meta[name="audit-token"]').content;
let view = null, active = null, editId = null, timer = null, chain = Promise.resolve(), switching = false;
let candidate=null;
function readCandidate(){
  const value=new URLSearchParams(location.hash.slice(1)).get('candidate');
  candidate=value?JSON.parse(value):null;
  if(candidate&&(!['L1','L2','L3','L4'].includes(candidate.part)||![1,2].includes(candidate.round)||![2,3].includes(candidate.turn)))throw Error('Sai lượt của gợi ý.');
  return candidate;
}
function showCandidate(){
  $('candidate_panel').hidden=true;
  if(!candidate||!view)return;
  const c=view.context,b=(c.boxes||[]).find(b=>b.frame===candidate.frame&&b.id===candidate.box_id);
  if(c.part!==candidate.part||c.round!==candidate.round||Number(c.turn)!==candidate.turn||c.snapshot_sha256!==candidate.snapshot_sha256||!b||b.class!==candidate.cls||!/^E[1-8]$/.test(candidate.code)||candidate.source!=='checks_starter.py')throw Error('Gợi ý không khớp snapshot/lượt hiện tại; không nạp.');
  if(new URL(candidate.object_url).searchParams.get('serverID')!==candidate.box_id)throw Error('Link gợi ý trỏ sai hộp; không nạp.');
  $('candidate_text').textContent=`CVAT frame ${candidate.frame_index} (${candidate.frame}) · ${candidate.cls} · ${candidate.code}: ${candidate.reason}`;
  $('candidate_panel').hidden=false;
}
function cacheKey(){return 'day24-audit-draft-'+view.context.key;}
function cacheDraft(){if(view&&!switching)localStorage.setItem(cacheKey(),JSON.stringify({draft:{...form(),_entry_id:editId},snapshot:view.context.snapshot_sha256,dirty:true}));}
function status(message, error=false) { $('status').textContent=message; $('status').className=error?'error':''; }
function form() { return Object.fromEntries([...fields.map(k=>[k,$(k).value]),['confirmed',$('confirmed').checked]]); }
function enqueue(fn) { const work=chain.then(fn); chain=work.catch(e=>status(e.message,true)); return work; }
async function api(action, body) {
  const response=await fetch('/api/'+action,{method:'POST',headers:{'Content-Type':'application/json','X-Audit-Token':token},body:JSON.stringify(body)});
  const result=await response.json(); if(!response.ok) throw Error(result.error); return result;
}
function request(extra={}) { return {...active,revision:view.revision,...extra}; }
function boxOptions() {
  $('boxes').replaceChildren(); if(!view) return;
  for(const b of view.context.boxes||[]) if(b.frame===$('frame').value) {
    const option=document.createElement('option'); option.value=b.id; option.label=b.class; $('boxes').append(option);
  }
}
function fill(data={}) { for(const k of fields) $(k).value=data[k]||''; $('confirmed').checked=false; $('open_object').hidden=true; boxOptions(); explainError(); }
function resolveObject(){
  if(!view||view.context.boxes===null)throw Error('Chưa có snapshot trước lượt kiểm.');
  const u=new URL($('object_url').value.trim());
  if(!['http:','https:'].includes(u.protocol)||!['localhost','127.0.0.1'].includes(u.hostname)||u.username||u.password||!/^\/tasks\/\d+\/jobs\/\d+\/?$/.test(u.pathname)||u.searchParams.get('type')!=='shape')throw Error('Dán Copy object URL của cuboid Shape từ CVAT local.');
  const id=u.searchParams.get('serverID');
  const matches=view.context.boxes.filter(b=>b.id===id);
  if(matches.length!==1)throw Error('Hộp trong link không có duy nhất trong snapshot trước lượt này. Kiểm lại phần việc và link; E5 chưa có hộp thì để trống.');
  const b=matches[0];$('box_id').value=b.id;$('frame').value=b.frame;$('class').value=b.class;boxOptions();
  $('open_object').href=u.href;$('open_object').textContent=$('object_number').value?`Mở Objects #${$('object_number').value} trong CVAT`:'Mở hộp đã chọn trong CVAT';$('open_object').hidden=false;
  $('object_hint').textContent=`Đã đối chiếu ${$('object_number').value?'Objects #'+$('object_number').value:'hộp từ link CVAT'} · ${b.class} · ${b.frame} với bản trước lượt. Số Objects do người kiểm đọc trực tiếp trong CVAT.`;
}
function renderEntries() {
  $('entries').replaceChildren(); $('count').textContent=`${view.entries.length} lỗi đã xác nhận trong lượt này`;
  for(const item of [...view.entries].reverse()) {
    const tr=document.createElement('tr'); for(const key of ['frame','box_id','ma_loi','muc','ghi_chu']) {
      const td=document.createElement('td'); td.textContent=key==='box_id'?(item.form.object_number?'Objects #'+item.form.object_number:item.row.box_id?'Hộp trong bản trước lượt':'Chưa có hộp (E5)'):item.row[key]; tr.append(td);
    }
    const td=document.createElement('td'), button=document.createElement('button'); button.type='button'; button.textContent='Sửa';
    button.onclick=()=>{editId=item.id;fill(item.form);$('record').textContent='Lưu sửa · Ctrl+Enter';$('evidence').focus();scheduleDraft();};
    td.append(button);tr.append(td);$('entries').append(tr);
  }
}
async function saveDraft() {
  if(!view||switching) return;
  const data=form(); data._entry_id=editId;
  const result=await api('draft',request({form:data}));view.revision=result.revision;
  if(JSON.stringify({...form(),_entry_id:editId})===JSON.stringify(data))localStorage.removeItem(cacheKey());
  status('Đã lưu nháp trên máy này. Nháp chưa xác nhận không được export thành lỗi.');
}
function scheduleDraft() { cacheDraft();clearTimeout(timer);timer=setTimeout(()=>enqueue(saveDraft).catch(()=>{}),400); }
async function load() {
  clearTimeout(timer);
  try {
    if(view) await saveDraft();
    switching=true;
    const next={part:$('part').value,round:$('round').value,turn:$('turn').value};
    const loaded=await api('context',next);active=next;view=loaded;const c=view.context;
    localStorage.setItem('day24-audit-context',JSON.stringify(active));
    $('frame').replaceChildren();for(const name of c.frames) {const o=document.createElement('option');o.value=o.textContent=name;$('frame').append(o);}
    let draft=view.draft;
    try{const cached=JSON.parse(localStorage.getItem(cacheKey()));if(cached?.dirty&&cached.snapshot===c.snapshot_sha256)draft=cached.draft;}catch{}
    fill(draft);if(!$('frame').value)$('frame').value=c.frames[0];boxOptions();editId=draft._entry_id||null;
    $('record').textContent=editId?'Lưu sửa · Ctrl+Enter':'Ghi lỗi · Ctrl+Enter';
    $('flag_field').hidden=c.round!==2;$('co_bi_script_co').required=c.round===2;
    const ruleNames={'R-NHOM47-01':'Che khuất','R-NHOM47-02':'Thưa điểm / thiếu vật','R-NHOM47-03':'Hướng đầu','R-NHOM47-04':'Đáy chạm đường','R-NHOM47-05':'Phân loại vật','R-NHOM47-06':'Độ khít / kích thước / tâm'};
    $('rules').replaceChildren();for(const id of c.rule_ids){const o=document.createElement('option');o.value=id;o.label=ruleNames[id]||id;$('rules').append(o);}
    $('context').textContent=`${c.part} · vòng ${c.round} · ${c.role}: ${c.reviewer} · máy tác giả ${c.author} · nguồn ${c.snapshot} (${c.boxes===null?'CHƯA CÓ':c.boxes.length+' hộp'}). Sau Save: ${c.next_snapshot}`;
    const authorIndex=people.indexOf(c.author),k1=people[(authorIndex+(c.round===1?1:2))%4],k2=people[(authorIndex+(c.round===1?2:1))%4];
    $('assignment').textContent=`Đang kiểm ${c.part} — bài của ${human(c.author)} | K1: ${human(k1)} | K2: ${human(k2)} | Người kiểm lượt này: ${human(c.reviewer)}`;
    $('record').disabled=c.boxes===null;$('snapshot').disabled=c.boxes===null;
    $('command').textContent=`& .venv/Scripts/python.exe -X utf8 prep/snapshot_quick.py --part ${c.part} --round ${c.round} --role ${c.role} --operator ${c.reviewer} --saved`;
    renderEntries();showCandidate();status(c.boxes===null?`Chờ ${c.snapshot}. Không dùng r0 hoặc K2 thay bản trước lượt.`:'Sẵn sàng. Chọn tên người đang kiểm và xác nhận từng bằng chứng.',c.boxes===null);
  } catch(error) {if(active)for(const key of ['part','round','turn'])$(key).value=active[key];throw error;
  } finally {switching=false;}
}
function clearRow() {
  const keep={reviewer:$('reviewer').value,frame:$('frame').value,rule_id:$('rule_id').value};
  editId=null;fill(keep);$('record').textContent='Ghi lỗi · Ctrl+Enter';$('object_number').focus();
}
$('load').onclick=()=>enqueue(load).catch(()=>{});
$('use_candidate').onclick=()=>{try{
  showCandidate();if(!candidate)throw Error('Chưa có gợi ý.');
  if(editId||$('evidence').value||$('box_id').value||$('ma_loi').value)throw Error('Phiếu đang có nội dung. Ghi xong dòng hiện tại rồi bấm Dòng mới trước khi nạp gợi ý khác.');
  fill({reviewer:view.context.reviewer,frame:candidate.frame,class:candidate.cls,ma_loi:candidate.code,object_url:candidate.object_url,candidate_source:'checks_starter.py'});
  resolveObject();scheduleDraft();$('evidence').focus();status('Đã nạp gợi ý. Tự xem hộp, nhập số Objects và bằng chứng; chọn mức/nguồn/đã sửa, rồi xác nhận.');
}catch(error){status(error.message,true);}};
for(const id of ['part','round','turn']) $(id).onchange=()=>enqueue(load).catch(()=>{});
$('audit').addEventListener('input',scheduleDraft);
$('frame').addEventListener('change',()=>{for(const id of ['box_id','object_number','object_url'])$(id).value='';$('open_object').hidden=true;boxOptions();});
$('resolve_object').onclick=()=>{try{resolveObject();scheduleDraft();status('Đã chọn đúng hộp từ link; tiếp tục ghi bằng chứng.');}catch(error){$('box_id').value='';$('open_object').hidden=true;status(error.message,true);}};
$('object_url').addEventListener('input',()=>{$('box_id').value='';$('open_object').hidden=true;});
$('box_id').addEventListener('input',()=>{const b=(view?.context.boxes||[]).find(b=>b.frame===$('frame').value&&b.id===$('box_id').value);if(b)$('class').value=b.class;});
$('ma_loi').addEventListener('change',()=>{explainError();if($('ma_loi').value==='E5'){for(const id of ['box_id','object_number','object_url'])$(id).value='';$('open_object').hidden=true;status('E5: mô tả vật/vị trí và bằng chứng; không tạo ID giả cho vật chưa có hộp.');}});
$('audit').onsubmit=event=>{event.preventDefault();clearTimeout(timer);try{if($('object_url').value)resolveObject();else if($('ma_loi').value!=='E5'&&!editId)throw Error('Dán Copy object URL để đối chiếu hộp trước khi ghi. Không nhập số Objects vào mã nguồn.');}catch(error){status(error.message,true);return;}const data=form(),id=editId;
  const originTag='[Gợi ý script: checks_starter.py; người kiểm xác nhận trực tiếp] ';
  if(data.candidate_source==='checks_starter.py'&&!data.evidence.startsWith(originTag))data.evidence=originTag+data.evidence;
  enqueue(async()=>{view=await api('record',request({form:data,entry_id:id,snapshot_sha256:view.context.snapshot_sha256}));localStorage.removeItem(cacheKey());renderEntries();clearRow();await saveDraft();status('Đã ghi bằng chứng. Tiếp tục hộp tiếp theo.');}).catch(()=>{});
};
$('new').onclick=()=>{clearRow();scheduleDraft();};
$('export').onclick=()=>{clearTimeout(timer);enqueue(async()=>{await saveDraft();const result=await api('export',request());
  const blob=new Blob([result.csv],{type:'text/csv;charset=utf-8'}),url=URL.createObjectURL(blob),link=document.createElement('a');
  link.href=url;link.download=result.filename;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  status(`Đã export ${result.rows} dòng. Bản gốc local: ${result.path}\nSHA256 ${result.sha256}`);
}).catch(()=>{});};
$('snapshot').onclick=()=>{$('command').parentElement.open=true;$('command').scrollIntoView({block:'center'});};
document.addEventListener('keydown',event=>{
  if(event.ctrlKey&&event.key==='Enter'){event.preventDefault();$('audit').requestSubmit();}
  if(event.altKey){const key=event.key.toLowerCase(),map={'1':'object_number','2':'frame','3':'evidence'};
    if(map[key]){event.preventDefault();$(map[key]).focus();}if(key==='n'){event.preventDefault();$('new').click();}if(key==='x'){event.preventDefault();$('export').click();}}
});
window.addEventListener('pagehide',()=>{if(!view||switching)return;const data=form();data._entry_id=editId;
  cacheDraft();
  fetch('/api/draft',{method:'POST',keepalive:true,headers:{'Content-Type':'application/json','X-Audit-Token':token},body:JSON.stringify(request({form:data}))}).catch(()=>{});
});
try {const previous=JSON.parse(localStorage.getItem('day24-audit-context'));if(previous)for(const key of ['part','round','turn'])$(key).value=previous[key];}catch{}
try{readCandidate();if(candidate)for(const key of ['part','round','turn'])$(key).value=candidate[key];}catch(error){status(error.message,true);candidate=null;}
window.addEventListener('hashchange',()=>enqueue(async()=>{readCandidate();if(candidate){for(const key of ['part','round','turn'])$(key).value=candidate[key];await load();}else $('candidate_panel').hidden=true;}).catch(()=>{}));
enqueue(load).catch(()=>{});
