window.LanDashboard=(()=>{
 const points=[],recent=[],notes=[],chunks=new Map(),previousBytes=new Map();
 let state=null,selected="",epoch="",nextNote=0,lastPaint=0;
 const sourcePoints=[],sourceCounters=new Map();
 const E=s=>document.querySelector(s),num=v=>Number(v)||0;
 const color=peer=>LanCharts.source(peer);
 function notification(e){
  if(["SNAPSHOT","CHUNK_RECEIVED","CHUNK_REQUESTED","CHUNK_VERIFIED","SOURCE_SELECTED","SCHEDULING_DECISION"].includes(e.type))return;
  const key=e.type+"|"+e.jobId+"|"+(e.payload?.source||"")+"|"+(e.payload?.state||"");
  if(notes.some(n=>n.key===key&&e.timestamp-n.time<15000))return;
  notes.unshift({id:++nextNote,key,type:e.type,job:e.jobId,time:e.timestamp,read:false,state:e.payload?.state||""});if(notes.length>100)notes.pop();renderNotes();
 }
 function renderNotes(){
  E("#notificationCount").textContent=notes.filter(n=>!n.read).length;
  E("#notificationsList").innerHTML=notes.map(n=>'<article class="liveEvent"><time>'+esc(new Date(n.time).toLocaleTimeString())+'</time><span>'+esc(n.type+" "+n.state)+(n.read?"":" · mới")+'</span><button data-note="'+n.id+'">Xem</button><button data-dismiss="'+n.id+'" aria-label="Xóa thông báo">×</button></article>').join("")||'<p>Chưa có thông báo.</p>';
 }
 function event(e){
  if(e.epoch!==epoch){epoch=e.epoch;points.length=0;chunks.clear();previousBytes.clear();sourcePoints.length=0;sourceCounters.clear();}
  if(e.type==="SNAPSHOT"){state=e.payload;sample(e.timestamp);render();return;}
  recent.unshift(e);if(recent.length>128)recent.pop();notification(e);
  if(e.jobId&&Number.isInteger(e.payload?.chunk)){
   const key=e.jobId+":"+e.payload.chunk,old=chunks.get(key)||{};
   const detail={...old,type:e.type,...e.payload,time:e.timestamp,observedRequests:(old.observedRequests||0)+(e.type==="CHUNK_REQUESTED"?1:0)};
   if(e.type==="CHUNK_RECEIVED")detail.receivedAt=e.timestamp;
   if(e.type==="CHUNK_VERIFIED")detail.verifiedAt=e.timestamp;
   chunks.delete(key);chunks.set(key,detail);while(chunks.size>512)chunks.delete(chunks.keys().next().value);
  }
 }
 function sample(t){
  if(points.length&&t-points.at(-1).t<800)return;
  const n=state.nodeStats||{};points.push({t,n:num(n.throughput),g:num(n.goodput),r:num(n.processRetries),f:num(n.processFailovers)});
  while(points.length>300)points.shift();
  const present=new Set((state.sources||[]).map(r=>r.peer));for(const key of sourceCounters.keys())if(!present.has(key))sourceCounters.delete(key);
  const row={t};for(const r of state.sources||[]){
   const old=sourceCounters.get(r.peer),bytes=num(r.networkBytes),elapsed=old?(t-old.t)/1000:0;
   row[r.peer]=old&&elapsed>0&&elapsed<2.8&&bytes>=old.bytes?(bytes-old.bytes)/elapsed:null;
   row[r.peer+"|response"]=r.responseMs??null;row[r.peer+"|error"]=r.errorRate==null?null:r.errorRate*100;row[r.peer+"|tasks"]=num(r.activeTasks);
   row[r.peer+"|cps"]=old&&elapsed>0&&elapsed<2.8&&num(r.validChunks)>=old.chunks?(num(r.validChunks)-old.chunks)/elapsed:null;
   sourceCounters.set(r.peer,{t,bytes,chunks:num(r.validChunks)});
  }
  sourcePoints.push(row);while(sourcePoints.length>300)sourcePoints.shift();
 }
 function render(){
  if(!state)return;lastPaint=Date.now();const s=state,n=s.nodeStats||{},jobs=s.jobs||[];
  E("#liveNode").textContent=(s.name||"Node")+" · "+location.host+" · "+s.transport?.scheme?.toUpperCase()+(s.transport?.mutualTls?" · mTLS":" · chế độ học tập HTTP")+(s.jobsTruncated?" · Dashboard rút gọn tối đa 8 phiên; mở Truyền tệp để xem toàn bộ":"")+(s.detailsOmitted?" · Một số chi tiết đã lược bỏ vì giới hạn kích thước":"");
  const online=(s.devices||[]).filter(d=>d.status==="ONLINE").length;
  E("#liveTotals").innerHTML=[["Phiên trên node",n.jobs??0],["Đã hoàn thành",n.completed??0],["Thiết bị vừa quan sát",online],["Đã xác minh trên đĩa",size(num(n.validBytes))],["Throughput toàn node",size(num(n.throughput))+"/s"],["Goodput toàn node",size(num(n.goodput))+"/s"]].map(([k,v])=>'<div><small>'+esc(k)+'</small><strong>'+esc(v)+'</strong></div>').join("");
  if(!jobs.some(j=>j.id===selected))selected=jobs.find(j=>j.running)?.id||jobs[0]?.id||"";
  const pick=E("#liveJob"),options=jobs.map(j=>'<option value="'+esc(j.id)+'">'+esc(j.name)+'</option>').join("");
  if(pick.innerHTML!==options)pick.innerHTML=options;pick.value=selected;
  const j=jobs.find(j=>j.id===selected);
  if(j){
   const percent=j.size?Math.min(100,100*num(j.received)/j.size):(j.state==="COMPLETED"?100:0),restored=(j.chunkBins||[]).reduce((v,b)=>v+num(b.restored),0);
   const sha=j.state==="COMPLETED"?"SHA-256 đầu ra hợp lệ":"SHA-256 đầu ra: chưa hoàn tất";
   E("#liveSession").innerHTML='<strong>'+esc(j.name)+'</strong><div class="livePercent">'+percent.toFixed(1)+'<small>%</small></div><div class="liveProgress"><i style="width:'+percent+'%"></i></div><div class="sessionState '+esc(j.state)+'">'+esc(j.state)+(j.state==="WAITING"?" · Chờ nguồn phản hồi; các khối đã xác minh được bảo toàn":j.state==="RECOVERY"?" · Đã phục hồi "+restored+"/"+j.chunks+" khối từ ổ đĩa":j.state==="COMPLETED"?" · Hoàn tất · "+sha:"")+'</div><div class="sessionMeta"><span>Khối xác minh<strong>'+num(j.completedChunks)+' / '+j.chunks+'</strong></span><span>Dung lượng<strong>'+size(j.size)+'</strong></span><span>Retry / Failover<strong>'+num(j.retryRequests)+' / '+num(j.failoverAttempts)+'</strong></span><span>Phục hồi ổ đĩa<strong>'+restored+' khối</strong></span><span>Thuật toán<strong>'+esc(j.scheduler||s.settings.scheduler)+'</strong></span><span>Tốc độ phiên<strong>'+size(num(j.bytesPerSecond))+'/s</strong></span></div><small>'+esc(sha)+'</small>'+(j.state==="RECOVERY"||j.state==="PAUSED"?'<p><button id="liveResume" class="primary">Tiếp tục</button></p>':"");
   const resume=E("#liveResume");if(resume)resume.onclick=()=>action(resume,async()=>{await api("resume",{id:j.id});});
   E("#liveChunks").innerHTML=(j.chunkBins||[]).map((b,i)=>{const c=chunks.get(j.id+":"+b.from),type=b.restored?"restored":b.verified===b.total?"verified":b.failed?"failed":b.active?"active":c?.type==="CHUNK_RECEIVED"?"received":"";return '<button class="'+type+'" data-bin="'+i+'" title="Khối '+b.from+'?'+b.to+' · xác minh '+b.verified+'/'+b.total+'">'+(j.chunks<=128?b.from:"")+'</button>';}).join("");
   E("#liveChunks").onclick=e=>{const b=j.chunkBins?.[Number(e.target.dataset.bin)];if(!b)return;const c=chunks.get(j.id+":"+b.from);E("#liveChunkDetail").textContent="Khối "+b.from+"?"+b.to+" · xác minh "+b.verified+"/"+b.total+" · ổ đĩa "+num(b.restored)+" · nguồn "+(c?.source||"chưa có dữ liệu phiên quan sát")+" · thời điểm "+(c?new Date(c.time).toLocaleTimeString():"chưa có dữ liệu")+" · SHA-256 "+(b.verified===b.total?"đã xác minh":"chưa xác minh đủ");};
   const src=j.performance?.sources||[],total=src.reduce((v,x)=>v+num(x.validBytes),0);
   E("#liveSources").innerHTML=src.map(r=>'<div class="sourceContribution"><span style="color:'+color(r.peer)+'">'+esc(r.peer)+'</span><b>'+(total?100*num(r.validBytes)/total:0).toFixed(1)+'%</b><div class="track"><i style="width:'+(total?100*num(r.validBytes)/total:0)+'%;background:'+color(r.peer)+'"></i></div><small>'+size(num(r.validBytes))+' · '+num(r.validChunks)+' khối · '+esc(r.state||"UNOBSERVED")+'</small></div>').join("")||'<p class="muted">Chưa quan sát nguồn cung cấp khối.</p>';
  }else{
   E("#liveSession").innerHTML='<h3>Chưa có phiên truyền</h3><p class="muted">Tìm thiết bị, ghép nối trong chế độ bảo mật, công bố cùng tệp trên các nguồn rồi thêm tệp vào hàng đợi.</p><button id="liveFind">Tìm nguồn</button>';E("#liveFind").onclick=()=>go(2);E("#liveChunks").innerHTML="";E("#liveSources").innerHTML='<p class="muted">Dữ liệu xuất hiện khi có yêu cầu truyền thực tế.</p>';
  }
  const sources=s.sources||[],actual=new Map(sources.map(r=>[r.peer,r]));
  const peerNames=[...new Set([...(s.peers||[]),...actual.keys()])];for(const key of previousBytes.keys())if(!peerNames.includes(key))previousBytes.delete(key);let moving=false;
  E("#liveNetwork").innerHTML='<div class="networkNodes"><div class="networkPeers">'+peerNames.slice(0,12).map((peer,i)=>{
   const r=actual.get(peer)||{},bytes=num(r.networkBytes),previous=previousBytes.get(peer),flow=previous!=null&&bytes>previous;previousBytes.set(peer,bytes);moving||=flow;
   const label=["Source A","Source B","Source C"][i]||"Source "+(i+1),status=r.state==="ACTIVE"?"Có yêu cầu đang xử lý":r.state==="RESPONDED"?"Đã phản hồi":r.state==="BACKOFF"?"Yêu cầu thất bại · backoff":r.state==="AUTH_DENIED"?"Bị từ chối quyền":"Chưa quan sát phản hồi";
   return '<div class="networkPeer" style="--source:'+color(peer)+'"><strong>'+label+'</strong><small>'+esc(peer)+'</small><small>'+status+(flow?" · có byte truyền":"")+'</small></div>';}).join("")+'</div><div class="networkLink '+(moving?"transmitting":"")+'"></div><div class="networkReceiver"><strong>'+esc(s.name||"Receiver R")+'</strong><small>'+esc(location.host)+'</small><p>'+esc(j?.state||"Sẵn sàng")+'</p></div></div>';
  if(!peerNames.length)E("#liveNetwork").innerHTML='<p class="muted">Chưa cấu hình nguồn. Dùng “Nguồn trong LAN” để tìm hoặc nhập endpoint thực tế.</p>';
  const seconds=num(E("#liveRange").value)||60;
  LanCharts.chart("#liveSourceRate",sourcePoints.filter(p=>p.t>=Date.now()-seconds*1000),(s.sources||[]).slice(0,8).map(r=>({key:r.peer,label:r.peer,color:color(r.peer)})));
  const metric=E("#liveMetric").value,filtered=points.filter(p=>p.t>=Date.now()-seconds*1000);
  if(metric==="payload")LanCharts.chart("#liveRate",filtered,[{key:"n",label:"Throughput",color:"#3982f6"},{key:"g",label:"Goodput",color:"#12b8a6"}]);
  else if(metric==="retry")LanCharts.chart("#liveRate",filtered,[{key:"r",label:"Retry trong process",color:"#f39a37"},{key:"f",label:"Failover attempts trong process",color:"#9865ee"}],v=>v.toFixed(1)+" lần");
  else{
   const unit=metric==="response"?" ms":metric==="error"?" %":metric==="cps"?" khối/s":" tác vụ";
   LanCharts.chart("#liveRate",sourcePoints.filter(p=>p.t>=Date.now()-seconds*1000),(s.sources||[]).slice(0,8).map(r=>({key:r.peer+"|"+metric,label:r.peer,color:color(r.peer)})),v=>v.toFixed(1)+unit);
  }
  E("#liveRecentQueue").innerHTML=(s.queue?.items||[]).slice(0,5).map(q=>'<div class="liveEvent"><span>'+esc(q.name)+'</span><strong>'+esc(q.state)+'</strong></div>').join("")||'<p class="muted">Hàng đợi trống.</p>';
  E("#liveRecentEvents").innerHTML=recent.slice(0,6).map(e=>'<div class="liveEvent"><time>'+esc(new Date(e.timestamp).toLocaleTimeString())+'</time><strong>'+esc(e.type)+'</strong><span>'+esc(e.payload?.state||e.payload?.reasonCategory||e.payload?.source||"")+'</span></div>').join("")||'<p class="muted">Chưa có sự kiện truyền tệp.</p>';
 }
 const detailDialog=document.createElement("dialog");detailDialog.id="liveChunkDialog";
 detailDialog.innerHTML='<h2>Chi tiết khối đã quan sát</h2><pre style="white-space:pre-wrap;overflow-wrap:anywhere"></pre><button>Đóng</button>';
 detailDialog.querySelector("button").onclick=()=>detailDialog.close();document.body.append(detailDialog);
 E("#liveChunks").addEventListener("click",e=>{
  const j=state?.jobs.find(j=>j.id===selected),b=j?.chunkBins?.[Number(e.target.dataset.bin)];if(!b)return;
  const c=chunks.get(j.id+":"+b.from);
  detailDialog.querySelector("pre").textContent="Tệp: "+j.name+"\nDải khối: "+b.from+"–"+(b.to-1)+"\nĐã xác minh: "+b.verified+"/"+b.total+"\nPhục hồi từ đĩa: "+num(b.restored)+"\nNguồn request quan sát gần nhất: "+(c?.source||"chưa có dữ liệu")+"\nSố request đã quan sát cho khối đầu dải: "+(c?.observedRequests??"chưa có dữ liệu")+"\nByte body lần quan sát: "+(c?.bytes??"chưa có dữ liệu")+"\nNhận body: "+(c?.receivedAt?new Date(c.receivedAt).toLocaleString():"chưa có dữ liệu")+"\nXác minh: "+(c?.verifiedAt?new Date(c.verifiedAt).toLocaleString():"chưa có dữ liệu")+"\nPhạm vi: tối đa 512 khối gần nhất trong lần mở trang; không phải toàn bộ lịch sử checkpoint.";
  detailDialog.showModal();
 });
 const headerTools=document.querySelector("header .tools");
 headerTools.prepend(E("#notificationsOpen"));
 headerTools.prepend(E("#liveConnection"));
 E("#liveJob").onchange=e=>{selected=e.target.value;chosen=selected;render();};
 E("#liveRange").onchange=E("#liveMetric").onchange=render;E("#liveQueueOpen").onclick=()=>go(7);
 E("#notificationsOpen").onclick=()=>E("#liveNotifications").showModal();
 E("#notificationsClose").onclick=()=>E("#liveNotifications").close();
 E("#notificationsRead").onclick=()=>{notes.forEach(n=>n.read=true);renderNotes();};
 E("#notificationsClear").onclick=()=>{notes.length=0;renderNotes();};
 E("#notificationsList").onclick=e=>{
  if(e.target.dataset.dismiss){const i=notes.findIndex(n=>n.id===+e.target.dataset.dismiss);if(i>=0)notes.splice(i,1);renderNotes();}
  const n=notes.find(n=>n.id===+e.target.dataset.note);if(n){n.read=true;E("#liveNotifications").close();if(n.job){chosen=n.job;selected=n.job;go(1);}else go(6);renderNotes();}
 };
 return {event,render,gap(){if(points.length)points.push({t:Date.now(),n:null,g:null});},state:()=>state,stats:()=>({samples:points.length,notifications:notes.length,recent:recent.length,chunkDetails:chunks.size})};
})();
