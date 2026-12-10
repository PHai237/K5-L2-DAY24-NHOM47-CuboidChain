'use strict';
const $=id=>document.getElementById(id);
const token=location.hash.slice(1);
let report,points=new Float32Array(),generation=0,loadedFrame='',selected=null,boxList=[];
let notes={};
const views={top:{x:0,y:0,span:9},side:{x:0,y:0,span:7},overview:{x:0,y:0,span:50}};
const colors={Car:'#61b6ff',Truck:'#f3a14b',Bus:'#c39aff',Cyclist:'#73db8c',Pedestrian:'#fa96c0'};
const frame=()=>$('frame').value,version=()=>$('version').value;
const boxes=()=>report.frames[frame()].versions[version()];
const key=()=>`${version()}/${frame()}/${selected?.id||''}`;
const storageKey=()=>`day24-private-qc/${report.current.sha256}`;
function option(select,value,label){const item=document.createElement('option');item.value=value;item.textContent=label;select.append(item);}
function saveNotes(){try{localStorage.setItem(storageKey(),JSON.stringify(notes));}catch{$('loading').textContent='Không lưu được ghi chú trên trình duyệt; giữ lại nội dung trước khi đóng.';}}
function loadNotes(){const entry=notes[key()]||{};$('review').value=entry.review||'pending';$('note').value=entry.note||'';$('sweep').value=notes[`sweep/${version()}/${frame()}`]||'pending';}
async function api(path,binary=false){const response=await fetch(path,{headers:{'X-QC-Token':token},cache:'no-store'});if(!response.ok)throw Error((await response.json()).error||response.status);return binary?response.arrayBuffer():response.json();}
function filtered(){return boxes().filter(box=>$('filter').value==='all'||($('filter').value==='flagged'?box.flags.length:box.flags.some(f=>f.code===$('filter').value)));}
function fillBoxes(id){boxList=filtered();$('box').replaceChildren();for(const box of boxList)option($('box'),box.id,`${box.cls} · ID ${box.id} · ${box.flags.map(f=>f.code).join(', ')||'không cờ'}`);if(boxList.some(b=>b.id===id))$('box').value=id;selectBox();}
function selectBox(){selected=boxes().find(b=>b.id===$('box').value)||null;
 $('boxTitle').textContent=selected?`${selected.cls} · server ID ${selected.id} · ${frame()}`:'Không có hộp theo bộ lọc';
 $('facts').textContent=selected?`Tâm (${selected.x.toFixed(3)}, ${selected.y.toFixed(3)}, ${selected.z.toFixed(3)}) m · L/W/H ${selected.l.toFixed(3)}/${selected.w.toFixed(3)}/${selected.h.toFixed(3)} m · yaw ${(selected.yaw*180/Math.PI).toFixed(2)}° · ${selected.point_count} điểm trong hộp · occluded=${selected.occluded} · đáy ${selected.bottom.toFixed(3)} m · đất ${selected.ground===null?'không đủ bằng chứng':selected.ground.toFixed(3)+' m'}`:'';
 $('reasons').replaceChildren();for(const flag of selected?.flags||[]){const li=document.createElement('li');li.textContent=`${flag.code} / ${flag.rule}: ${flag.detail}`;$('reasons').append(li);}
 $('cvat').hidden=!selected||version()!=='current';if(selected)$('cvat').href=`http://localhost:8080/tasks/${report.metadata.task}/jobs/${report.metadata.job}?frame=${report.frames[frame()].index}&type=shape&serverID=${selected.id}`;
 if(selected){views.top={x:selected.x,y:selected.y,span:Math.max(6,selected.l*1.2,selected.w*1.5)};views.side={x:0,y:selected.z,span:Math.max(4,selected.l*.8,selected.h*1.5)};}
 loadNotes();drawAll();
}
function fillQueue(){$('queue').replaceChildren();for(const b of boxes().filter(b=>b.flags.length)){const tr=document.createElement('tr');for(const text of [b.id,b.cls,b.point_count,b.flags.map(f=>f.code).join(', ')]){const td=document.createElement('td');td.textContent=text;tr.append(td);}tr.onclick=()=>{$('filter').value='all';fillBoxes(b.id);};$('queue').append(tr);}}
async function loadFrame(){const mine=++generation;points=new Float32Array();loadedFrame='';$('cameraImage').hidden=true;$('cameraImage').removeAttribute('src');$('camera').replaceChildren();for(const cam of report.frames[frame()].cameras)option($('camera'),cam,cam);views.overview={x:0,y:0,span:50};fillBoxes();fillQueue();$('frameInfo').textContent=`${frame()} · CVAT index ${report.frames[frame()].index} · ${report.frames[frame()].total_points} điểm LiDAR · ${boxes().length} hộp · ${version()}. Toàn cảnh hiển thị cả hộp không có cờ.`;$('loading').textContent='Đang đọc một frame…';
 try{const data=await api(`/api/frame/${frame()}/points`,true);if(mine!==generation)return;points=new Float32Array(data);loadedFrame=frame();$('loading').textContent='Sẵn sàng · chỉ đọc · một frame trong RAM';drawAll();}catch(error){if(mine===generation)$('loading').textContent=`STOP: ${error.message}`;}
}
function transform(canvas,view){const scale=Math.min(canvas.width,canvas.height)/(2*view.span);return {scale,p:(x,y)=>[canvas.width/2+(x-view.x)*scale,canvas.height/2-(y-view.y)*scale],world:(x,y)=>[view.x+(x-canvas.width/2)/scale,view.y-(y-canvas.height/2)/scale]};}
function line(ctx,xy,color,width=1){ctx.strokeStyle=color;ctx.lineWidth=width;ctx.beginPath();xy.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.stroke();}
function corners(b){const c=Math.cos(b.yaw),s=Math.sin(b.yaw);return [[-1,-1],[1,-1],[1,1],[-1,1],[-1,-1]].map(([u,v])=>[b.x+c*u*b.l/2-s*v*b.w/2,b.y+s*u*b.l/2+c*v*b.w/2]);}
function draw(name){const canvas=$(name),ctx=canvas.getContext('2d'),view=views[name],t=transform(canvas,view);ctx.fillStyle='#0b111b';ctx.fillRect(0,0,canvas.width,canvas.height);
 if(name!=='overview'&&!selected)return;
 ctx.strokeStyle='#233043';ctx.lineWidth=1;
 const step=view.span>35?10:view.span>10?5:1;for(let v=Math.floor((view.x-view.span*2)/step)*step;v<view.x+view.span*2;v+=step)line(ctx,[t.p(v,view.y-view.span*2),t.p(v,view.y+view.span*2)],'#1c293a');for(let v=Math.floor((view.y-view.span*2)/step)*step;v<view.y+view.span*2;v+=step)line(ctx,[t.p(view.x-view.span*2,v),t.p(view.x+view.span*2,v)],'#1c293a');
 if(loadedFrame===frame()){const c=Math.cos(selected?.yaw||0),s=Math.sin(selected?.yaw||0);for(let i=0;i<points.length;i+=4){let x=points[i],y=points[i+1],z=points[i+2];if(!Number.isFinite(x+y+z))continue;
 if(name==='side'){const dx=x-selected.x,dy=y-selected.y;const u=c*dx+s*dy,v=-s*dx+c*dy;if(Math.abs(v)>selected.w/2+.5||Math.abs(u)>selected.l/2+3)continue;x=u;y=z;}
 else if(name==='overview'&&!$('ground').checked&&z<-1.35)continue;
 const [px,py]=t.p(x,y);if(px<0||py<0||px>=canvas.width||py>=canvas.height)continue;ctx.fillStyle=name==='side'?'#cbd9e5':z>-.2?'#ebcd76':z>-1.3?'#75b7b6':'#42566b';ctx.fillRect(px,py,name==='overview'?1:1.5,name==='overview'?1:1.5);}}
 if(name==='side'){const b=selected;line(ctx,[[-b.l/2,b.bottom],[b.l/2,b.bottom],[b.l/2,b.z+b.h/2],[-b.l/2,b.z+b.h/2],[-b.l/2,b.bottom]].map(p=>t.p(...p)),'#ffdf5d',2);if(b.ground!==null){ctx.setLineDash([6,4]);line(ctx,[t.p(-b.l/2-3,b.ground),t.p(b.l/2+3,b.ground)],'#6cb9ff',1.5);ctx.setLineDash([]);}}
 else{if(name==='overview'&&$('compare').checked&&version()==='current'){ctx.setLineDash([5,5]);for(const b of report.frames[frame()].versions.r0)line(ctx,corners(b).map(p=>t.p(...p)),'#7d658e');ctx.setLineDash([]);}
 for(const b of boxes()){const chosen=b.id===selected?.id;if(name==='top'&&Math.hypot(b.x-view.x,b.y-view.y)>view.span*3)continue;line(ctx,corners(b).map(p=>t.p(...p)),chosen?'#ffdf5d':b.flags.length?'#f87676':colors[b.cls],chosen?2.5:1);const [x,y]=t.p(b.x,b.y),[ex,ey]=t.p(b.x+Math.cos(b.yaw)*b.l/2,b.y+Math.sin(b.yaw)*b.l/2);line(ctx,[[x,y],[ex,ey]],chosen?'#ffdf5d':colors[b.cls]);const angle=Math.atan2(ey-y,ex-x);line(ctx,[[ex-6*Math.cos(angle-.5),ey-6*Math.sin(angle-.5)],[ex,ey],[ex-6*Math.cos(angle+.5),ey-6*Math.sin(angle+.5)]],chosen?'#ffdf5d':colors[b.cls]);if(chosen||name==='top'||view.span<25){ctx.fillStyle=chosen?'#ffdf5d':'#d4deeb';ctx.font='12px system-ui';ctx.fillText(b.id,x+4,y-4);}}
 }
 ctx.fillStyle='#d4deeb';ctx.font='13px system-ui';ctx.fillText(`${name==='side'?'u / z':'x / y'} · lưới ${step} m · ${Math.round(points.length/4)} điểm nguồn`,10,20);
}
function drawAll(){for(const name of Object.keys(views))draw(name);}
function stepBox(delta){const s=$('box');if(s.options.length){s.selectedIndex=(s.selectedIndex+delta+s.options.length)%s.options.length;selectBox();}}
function stepFrame(delta){const s=$('frame');s.selectedIndex=(s.selectedIndex+delta+s.options.length)%s.options.length;loadFrame();}
for(const name of Object.keys(views)){const canvas=$(name);let drag=null,moved=false;const coords=e=>{const r=canvas.getBoundingClientRect();return [(e.clientX-r.left)*canvas.width/r.width,(e.clientY-r.top)*canvas.height/r.height];};canvas.addEventListener('wheel',e=>{e.preventDefault();views[name].span=Math.max(.5,Math.min(500,views[name].span*(e.deltaY>0?1.2:1/1.2)));draw(name);},{passive:false});canvas.addEventListener('pointerdown',e=>{canvas.setPointerCapture(e.pointerId);drag=coords(e);moved=false;});canvas.addEventListener('pointermove',e=>{if(!drag)return;const current=coords(e),t=transform(canvas,views[name]);if(Math.hypot(current[0]-drag[0],current[1]-drag[1])>2)moved=true;views[name].x-=(current[0]-drag[0])/t.scale;views[name].y+=(current[1]-drag[1])/t.scale;drag=current;draw(name);});canvas.addEventListener('pointerup',e=>{if(!moved&&name==='overview'){const [x,y]=transform(canvas,views[name]).world(...coords(e));const found=boxes().filter(b=>{const c=Math.cos(b.yaw),s=Math.sin(b.yaw),dx=x-b.x,dy=y-b.y;return Math.abs(c*dx+s*dy)<=b.l/2&&Math.abs(-s*dx+c*dy)<=b.w/2;}).sort((a,b)=>Math.hypot(a.x-x,a.y-y)-Math.hypot(b.x-x,b.y-y))[0];if(found){$('filter').value='all';fillBoxes(found.id);}}drag=null;});canvas.addEventListener('pointercancel',()=>drag=null);}
$('frame').onchange=loadFrame;$('version').onchange=loadFrame;$('filter').onchange=()=>{fillBoxes();fillQueue();};$('box').onchange=selectBox;
$('prevBox').onclick=()=>stepBox(-1);$('nextBox').onclick=()=>stepBox(1);$('prevFrame').onclick=()=>stepFrame(-1);$('nextFrame').onclick=()=>stepFrame(1);
$('ground').onchange=() =>draw('overview');$('compare').onchange=()=>draw('overview');$('resetView').onclick=()=>{views.overview={x:0,y:0,span:50};draw('overview');};
$('fullView').onclick=()=>{let extent=50;for(let i=0;i<points.length;i+=4){if(Number.isFinite(points[i]+points[i+1]))extent=Math.max(extent,Math.abs(points[i]),Math.abs(points[i+1]));}views.overview={x:0,y:0,span:extent*1.03};draw('overview');};
function cameraOff(){$('cameraImage').hidden=true;$('cameraImage').removeAttribute('src');}
$('hideCamera').onclick=cameraOff;$('camera').onchange=cameraOff;$('showCamera').onclick=()=>{$('cameraImage').src=`/api/frame/${frame()}/${$('camera').value}?token=${encodeURIComponent(token)}`;$('cameraImage').hidden=false;};
for(const id of ['review','note'])$(id).addEventListener('input',()=>{if(!selected)return;notes[key()]={review:$('review').value,note:$('note').value};saveNotes();});$('sweep').onchange=()=>{notes[`sweep/${version()}/${frame()}`]=$('sweep').value;saveNotes();};
document.addEventListener('keydown',e=>{if(['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName))return;if(e.key==='j')stepBox(-1);if(e.key==='k')stepBox(1);if(e.key==='[')stepFrame(-1);if(e.key===']')stepFrame(1);});
(async()=>{try{report=await api('/api/report');try{notes=JSON.parse(localStorage.getItem(storageKey())||'{}');}catch{notes={};}for(const [f,item]of Object.entries(report.frames))option($('frame'),f,`${f} · index ${item.index}`);for(const name of ['r0','current']){const block=document.createElement('div'),s=report[name];block.textContent=`${name}: ${s.total_boxes} hộp · ${s.flags} cờ / ${s.unique_flagged_boxes} hộp · ${Object.entries(s.by_code).map(([k,v])=>`${k}: ${v}`).join(', ')}`;$('summary').append(block);}const cost=document.createElement('div');cost.textContent=`Cost: ${report.cost.chi_phi_sua} · kept ${report.cost.kept} / edited ${report.cost.edited} / deleted ${report.cost.deleted} / added ${report.cost.added}`;$('summary').append(cost);await loadFrame();}catch(error){$('loading').textContent=`STOP: ${error.message}`;}})();
