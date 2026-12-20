/* Read-only visualization. Protocol Lab never calls api(), fetch(), or dispatches SSE. */
window.LanNetwork=(()=>{
 const $n=s=>document.querySelector(s),canvas=$n("#nvCanvas"),engine=new LanAnimation.Engine(canvas);
 let pendingSelectionAt=0,autoFollow=true,mode="live",snapshot=null,epoch="",selected="",sourcePage=0,lessonIndex=0,stepIndex=0,elapsed=0,playing=false,active=false,lastRecovery="",scan=false;
 const timeline=[],labTimeline=[],seen=new Set(),recentStates=new Map(),selectedSources=new Map(),transferStates=new Map();
 const counters={receivedEvents:0,verifiedEvents:0,rejectedEvents:0,duplicates:0,staleAnimations:0};
 const lessons=LanLessons,reduced=matchMedia("(prefers-reduced-motion: reduce)");
 const num=v=>Number(v)||0,bytes=v=>size(num(v)),bounded=(a,v,max)=>{a.unshift(v);if(a.length>max)a.pop();};
 function isShown(){return active&&!document.hidden;}
 function push(text,time=Date.now(),lab=false){bounded(lab?labTimeline:timeline,{text,time},96);}
 function job(){return snapshot?.jobs?.find(j=>j.id===selected);}
 function sources(j){
  if(!snapshot)return [];
  const rows=new Map((j?.performance?.sources||snapshot.sources||[]).map(x=>[x.peer,x]));
  const peers=[...new Set([...(snapshot.peers||[]),...rows.keys(),...(snapshot.devices||[]).map(d=>d.endpoint)])].slice(0,80);
  return peers.map((endpoint,i)=>{
   const row=rows.get(endpoint)||{},device=snapshot.devices?.find(d=>d.endpoint===endpoint);
   const trusted=device?(snapshot.pairing?.trustedIds||[]).includes(device.deviceId):null;
   const last=recentStates.get(endpoint),error=last==="SOURCE_UNAVAILABLE"||["BACKOFF","AUTH_DENIED","FAILED"].includes(row.state);
   const freshness=device?device.status==="ONLINE"?"Vừa quan sát":device.status==="STALE"?"Quan sát đã cũ":"Hết hạn quan sát":"Chưa có quan sát UDP";
   const request=device?snapshot.pairing?.requests?.find(q=>q.device===device.deviceId):null;
   const trust=request?.state==="PENDING"?(snapshot.pairing?.automatic?"J-PAKE: chờ đối chiếu":"Ghép nối TLS: chờ đối chiếu"):request?.state==="REVOKED"?"Đã thu hồi":trusted===null?"Chưa gắn được định danh":trusted?"Đã tin cậy":"Chưa tin cậy";
   const status=error?(row.state==="AUTH_DENIED"?"Lỗi quyền / xác thực":"Request thất bại · backoff"):row.state==="ACTIVE"?"Đang xử lý request":row.state==="RESPONDED"?"Đã phản hồi":"Chưa quan sát request";
   return {endpoint,name:device?.name||(["Source A","Source B","Source C"][i]||"Source "+(i+1)),color:LanCharts.source(endpoint),status:status+" · "+trust,error:error||request?.state==="REVOKED",trusted,metricsText:!rows.has(endpoint)?"Khối / byte: chưa có dữ liệu":"EWMA "+(row.ewmaBytesPerSecond==null?"chưa có":bytes(row.ewmaBytesPerSecond)+"/s")+" · "+num(row.validChunks)+" khối · "+bytes(row.validBytes),selected:selectedSources.get(endpoint)>Date.now(),device,trust,freshness,row,last};
  });
 }
 function liveScene(){
  const j=job(),all=sources(j),pages=Math.max(1,Math.ceil(all.length/4));sourcePage=Math.max(0,Math.min(pages-1,sourcePage));
  const subset=all.slice(sourcePage*4,sourcePage*4+4),restored=(j?.chunkBins||[]).reduce((v,b)=>v+num(b.restored),0);
  const coverage=(j?.chunkBins||[]).reduce((v,b)=>v+num(b.total),0),networkChunks=j&&coverage===j.chunks?Math.max(0,num(j.completedChunks)-restored):null;
  return {mode:"live",title:j?.name||(selected?"Phiên "+selected.slice(0,12)+" · chờ metadata":"Chưa có phiên tải · chờ dữ liệu backend"),sources:subset,receiver:snapshot?.name||"Node hiện tại",endpoint:location.host,
   chunkBins:j?.chunkBins||[],state:j?.state||(selected?"Chờ snapshot":"Sẵn sàng"),progress:j?num(j.completedChunks)+"/"+j.chunks+" khối · "+(j.size?100*num(j.received)/j.size:j.state==="COMPLETED"?100:0).toFixed(1)+"%":"",
   hash:j?.state==="COMPLETED"&&j.pipeline?.outputVerified?"SHA-256 đầu ra hợp lệ":"SHA-256 đầu ra: chưa xác minh",
   disk:j?"Đĩa "+restored+" · mạng "+(networkChunks??"?")+" · thiếu "+Math.max(0,j.chunks-num(j.completedChunks)):"Chưa có checkpoint quan sát",
   secure:snapshot?.transport?.mutualTls,security:snapshot?.pairing?.pendingCount?(snapshot.pairing?.automatic?"J-PAKE: chờ đối chiếu; không hiện mã":"Ghép nối TLS: chờ đối chiếu"):snapshot?.transport?.mutualTls?"mTLS cấu hình · trust ≠ socket đang mở":"HTTP học tập · không phải TLS",
   footer:"Khối ứng dụng ≠ gói TCP · "+(window.LanLive?.healthy?"SSE trực tiếp":"Mất SSE / dữ liệu snapshot gần nhất")+" · "+all.length+" nguồn quan sát · nhóm "+(sourcePage+1)+"/"+pages};
 }
 function labSource(l,index){if(l.id==="rr")return index===2?1:0;if(l.id==="recovery")return [2,3,6].includes(index)?1:0;return index%(["rarest","adaptive"].includes(l.id)?3:2);}
 function labScene(){
  const l=lessons[lessonIndex],step=l.steps[stepIndex],palette=["#3982f6","#9865ee","#f39a37"],state=step.state;
  return {mode:"lab",phase:elapsed/duration(),layout:["tcp","http","tls","mtls","jpake"].includes(l.id)?"sequence":l.id==="udp"?"discovery":l.id==="manifest"||l.id==="sha"?"pipeline":"scheduling",lessonId:l.id,step:stepIndex,steps:l.steps,detail:step.detail,title:l.title+" · "+l.english,sources:(["rarest","adaptive"].includes(l.id)?[0,1,2]:["tcp","http","tls","mtls","jpake","sha","manifest"].includes(l.id)?[0]:[0,1]).map((i)=>({name:"Thiết bị mẫu "+String.fromCharCode(65+i),endpoint:"lab:"+i,color:palette[i],trusted:["mtls","jpake"].includes(l.id)&&stepIndex===l.steps.length-1,status:"Mô phỏng · không phải thiết bị phát hiện thật",selected:i===labSource(l,stepIndex),error:l.id==="recovery"?(i===0&&stepIndex>=1||i===1&&[3,4,5].includes(stepIndex)):state==="ERROR"&&i===0})),
   receiver:"Receiver mẫu R",endpoint:l.protocol+" · bước "+(stepIndex+1)+"/"+l.steps.length,state,progress:step.label,hash:state==="COMPLETED"||state==="VERIFIED"?"Xác minh trong kịch bản giáo dục":"Không phải kết quả kiểm thử thật",
   disk:state==="RECOVERY"?"Ví dụ: phục hồi 20/32 từ đĩa":"Ổ đĩa minh họa",secure:["tls","mtls","jpake"].includes(l.id)&&stepIndex>=4,security:"MÔ PHỎNG KIẾN THỨC · không kết nối mạng",
   footer:"Không ghi SQLite/history/counter Live · "+l.protocol+" · "+(playing?"Đang chạy":"Tạm dừng")};
 }
 function detail(){
  $n("#nvRecording").hidden=mode!=="live";$n("#nrControls").hidden=mode!=="replay";$n("#nvLessonProgress").hidden=mode!=="lab";
  $n("#nvStepSeek").max=lessons[lessonIndex].steps.length-1;$n("#nvStepSeek").value=stepIndex;$n("#nvStepText").textContent=(stepIndex+1)+" / "+lessons[lessonIndex].steps.length;
  const j=job(),l=lessons[lessonIndex],step=l.steps[stepIndex];
  $n("#networkPage").dataset.mode=mode;
  $n("#nvScope").textContent=mode==="lab"?"Mô phỏng kiến thức: thông điệp giao thức minh họa, không phải gói tin bắt được hoặc phiên truyền thật.":"Chuyển động minh họa khối dữ liệu ở tầng ứng dụng, không biểu diễn từng gói tin TCP.";
  if(mode==="lab")sync();
  $n("#nvBadge").textContent=mode==="lab"?"Mô phỏng kiến thức · Protocol Lab":"Trực tiếp · Live Network";
  $n("#nvLessonLabel").hidden=mode!=="lab";$n("#nvLabControls").hidden=mode!=="lab";$n("#nvSessionLabel").hidden=mode!=="live";$n("#nvPortsLabel").hidden=$n("#nvScan").hidden=mode!=="live";
  const explanation=mode==="lab"?step.detail:!snapshot?"Đang chờ snapshot có xác thực.":j?.state==="RECOVERY"?"Minh họa trạng thái đã phục hồi từ snapshot: chỉ dữ liệu đĩa đã xác minh, không tạo sự kiện mạng.":j?.state==="WAITING"?"Chờ nguồn đáp ứng. Các khối hợp lệ được bảo toàn; không có countdown retry nếu backend không công bố.":j?.state==="VERIFYING"?(j.pipeline?.phase==="SAVING"?"Backend đang lưu đầu ra; chưa xác nhận COMPLETED.":"Backend đang ghép và xác minh SHA-256 toàn tệp."):j?.state==="FAILED"?"Backend báo thất bại; đủ khối chưa đồng nghĩa có đầu ra hợp lệ. Xem nhật ký cục bộ để biết lỗi ghép, hash hoặc lưu.":j?.state==="COMPLETED"?"Đầu ra đã được backend xác minh; trạng thái hoàn tất không suy ra chỉ từ đủ số khối.":lastExplanation||"Yêu cầu, nhận body và xác minh là ba giai đoạn riêng; tiến độ luôn lấy từ snapshot.";
  $n("#nvExplainTitle").textContent=mode==="lab"?(stepIndex+1)+". "+step.label:"Diễn biến thực tế";
  $n("#nvExplanation").textContent=explanation;$n("#nvExplanation").hidden=mode==="lab"&&!$n("#nvExplainToggle").checked;
  $n("#nvMetrics").textContent=mode==="lab"?l.protocol+" · "+l.english+" · dữ liệu kịch bản giáo dục":
   j?"Thuật toán: "+j.scheduler+" · Retry "+num(j.retryRequests)+" · Failover "+num(j.failoverAttempts)+" · mạng process "+bytes(j.performance?.processGoodBytes)+" · thời gian "+(num(j.activeMillis)/1000).toFixed(1)+" s · TB "+bytes(j.averageBytesPerSecond)+"/s":"Chưa có số liệu phiên.";
  if(mode==="live"){
   if(j?.scheduler==="rarest-first")$n("#nvMetrics").textContent+=" · Số bản sao từng khối: backend chưa công bố; không suy diễn.";
   const selectedRow=sources(j).find(s=>selectedSources.get(s.endpoint)>Date.now());
   if(selectedRow){const r=selectedRow.row;
    $n("#nvMetrics").textContent+=" · Nguồn chọn: "+selectedRow.name+" · EWMA "+(r.ewmaBytesPerSecond==null?"chưa có dữ liệu":bytes(r.ewmaBytesPerSecond)+"/s")+" · phản hồi "+(r.responseMs==null?"chưa có dữ liệu":r.responseMs.toFixed(1)+" ms")+" · thành công "+(r.successfulRequests+r.failedRequests?(100*r.successfulRequests/(r.successfulRequests+r.failedRequests)).toFixed(1)+"%":"chưa có dữ liệu")+" · tải "+num(r.activeTasks)+" · score "+(r.score??r.adaptiveScore??"chưa có dữ liệu");
   }
  }
  const items=mode==="lab"?labTimeline:timeline;
  $n("#nvTimeline").innerHTML=items.slice(0,32).map(e=>"<li>"+esc(new Date(e.time).toLocaleTimeString())+" · "+esc(e.text)+"</li>").join("")||"<li>Chưa có sự kiện quan sát.</li>";
  const bins=mode==="lab"?Array.from({length:l.id==="recovery"?32:8},(_,i)=>{
    let verified=0,restored=0,failed=0,active=0;
    if(l.id==="sha"){verified=stepIndex>=3&&i===0?1:0;failed=stepIndex===4&&i===1?1:0;}
    if(l.id==="rarest"){active=stepIndex>=1&&i===1?1:0;verified=stepIndex>=3&&i===1?1:0;}
    if(l.id==="rr")active=stepIndex>0&&i===stepIndex-1?1:0;
    if(l.id==="http")active=stepIndex===5&&i===0?1:0;
    if(l.id==="adaptive")active=stepIndex===2&&i===0?1:0;
    if(l.id==="recovery"){
     verified=i<labCount()?1:0;
     restored=i<diskCount()?1:0;if(restored)verified=1;
    }
    return {from:i,to:i+1,total:1,verified,restored,failed,active};
   }):(j?.chunkBins||[]);
  $n("#nvChunks").innerHTML=bins.slice(0,256).map(b=>'<span tabindex="0" class="'+(b.failed?"bad":b.restored?"disk":b.verified===b.total?"valid":b.active?"request":"")+'" title="'+b.from+"–"+(b.to-1)+" · xác minh "+b.verified+"/"+b.total+" · đĩa "+num(b.restored)+'"></span>').join("");
  $n("#nvProgress").textContent=mode==="lab"?l.id==="recovery"?labCount()+"/32 · từ đĩa "+diskCount():"Khối minh họa":j?num(j.completedChunks)+"/"+j.chunks+" khối thật":"Chưa có phiên";
  const all=sources(j);$n("#nvSourcesPage").textContent=mode==="live"?"Nguồn "+(sourcePage+1)+"/"+Math.max(1,Math.ceil(all.length/4)):"Nguồn mẫu";
  $n("#nvSourcesPrev").disabled=mode==="lab"||sourcePage===0;$n("#nvSourcesNext").disabled=mode==="lab"||(sourcePage+1)*4>=all.length;
  $n("#nvAccessible").textContent=mode==="lab"?l.title+" · "+step.label+" · Mô phỏng kiến thức":all.slice(sourcePage*4,sourcePage*4+4).map(s=>s.name+": "+s.status+"; "+s.freshness).join(" | ")||"Chưa có thiết bị quan sát.";
 }
 let lastExplanation="",renderTimer=0;
 function render(){
  if(!isShown()||renderTimer)return;
  renderTimer=setTimeout(()=>{renderTimer=0;if(!isShown())return;if(mode==="replay"){LanReplay.render();return;}detail();engine.setScene(mode==="lab"?labScene():liveScene());},100);
 }
 function snapshotChanged(s,newEpoch){
  if(epoch&&epoch!==newEpoch){engine.clear();seen.clear();recentStates.clear();selectedSources.clear();transferStates.clear();timeline.length=0;lastRecovery="";lastExplanation="Epoch mới; các counter lấy lại từ backend.";}
  epoch=newEpoch;snapshot=s;
  const jobs=s.jobs||[];if(!jobs.some(j=>j.id===selected)&&!(selected&&Date.now()-pendingSelectionAt<3000))selected=jobs.find(j=>j.running)?.id||jobs[0]?.id||"";
  if(!$n("#nvPorts").value)$n("#nvPorts").value=(s.peers||[]).map(p=>{try{return new URL(p).port;}catch{return "";}}).filter(Boolean).join(",")||(s.transport?.scheme==="https"?"18081-18083":"8081-8083");
  const options=jobs.map(j=>'<option value="'+esc(j.id)+'">'+esc(j.name)+'</option>').join("");
  if($n("#nvSession").innerHTML!==options)$n("#nvSession").innerHTML=options;$n("#nvSession").value=selected;
  const j=job(),restored=(j?.chunkBins||[]).reduce((v,b)=>v+num(b.restored),0),sig=j?.id+":"+restored+":"+j?.state;
  if(restored&&lastRecovery!==sig&&j?.state==="RECOVERY"){if(mode==="live")engine.emit("disk",null,null,restored+" khối");push("Snapshot đã phục hồi "+restored+"/"+j.chunks+" khối từ đĩa");lastRecovery=sig;}
  if(j&&["WAITING","PAUSED","FAILED","CANCELLED"].includes(j.state))engine.items=engine.items.filter(p=>p.kind==="disk"||p.kind==="error");
  if(snapshot.transport?.mutualTls){const denied=sources(j).filter(p=>p.device&&!p.trusted).map(p=>p.endpoint);engine.items=engine.items.filter(p=>!denied.includes(p.source));}
  if(mode==="live")render();
 }
 function event(e){
  if(e.id&&seen.has(e.id)){counters.duplicates++;return;}if(e.id){seen.add(e.id);if(seen.size>512)seen.delete(seen.values().next().value);}
  const p=e.payload||{};
  // Terminal events can precede the next periodic snapshot. Track them even for unselected jobs.
  if(e.jobId&&(e.type==="COMPLETED"||e.type==="TRANSFER_STATE")){transferStates.set(e.jobId,e.type==="COMPLETED"?"COMPLETED":p.state);while(transferStates.size>128)transferStates.delete(transferStates.keys().next().value);}
  // Follow a real new transfer before its first periodic snapshot, unless the user pinned a session.
  if(autoFollow&&e.jobId&&["SOURCE_SELECTED","CHUNK_REQUESTED"].includes(e.type)&&Date.now()-e.timestamp<=3000&&(!selected||["COMPLETED","CANCELLED","FAILED"].includes(transferStates.get(selected)||job()?.state)||!snapshot?.jobs?.some(j=>j.id===e.jobId)||num(snapshot?.jobs?.find(j=>j.id===e.jobId)?.createdAt)>num(job()?.createdAt))){selected=e.jobId;pendingSelectionAt=Date.now();}
  const relevant=!e.jobId||e.jobId===selected;
  if(!relevant)return;
  push(e.type+(p.source?" · "+p.source:"")+(Number.isInteger(p.chunk)?" · khối "+p.chunk:"")+(p.state?" · "+p.state:""),e.timestamp);
  const stale=Date.now()-e.timestamp>3000;if(stale)counters.staleAnimations++;
  const animate=mode==="live"&&!stale&&isShown();
  switch(e.type){
   case "DISCOVERY_STARTED":scan=true;lastExplanation="Backend bắt đầu lượt tìm UDP.";if(animate)engine.wave();break;
   case "DISCOVERY_FAILED":scan=false;lastExplanation="Lượt tìm UDP lỗi IO theo backend.";break;
   case "DISCOVERY_RESPONSE":lastExplanation="Nhận phản hồi UDP thực từ "+p.endpoint+"; chưa cấp quyền truy cập.";break;
   case "DISCOVERY_FINISHED":scan=false;lastExplanation="Tìm UDP kết thúc: "+p.responses+" phản hồi được backend ghi nhận.";break;
   case "CHUNK_REQUESTED":lastExplanation="R yêu cầu khối "+p.chunk+" từ "+p.source+".";if(animate)engine.emit("request",p.source,p.chunk);break;
   case "CHUNK_RECEIVED":counters.receivedEvents++;lastExplanation="Body khối "+p.chunk+" đã nhận; chưa xác minh SHA-256.";if(animate&&!(snapshot?.transport?.mutualTls&&sources(job()).some(q=>q.endpoint===p.source&&q.device&&!q.trusted)))engine.emit("body",p.source,p.chunk);break;
   case "CHUNK_VERIFIED":counters.verifiedEvents++;if(animate)engine.verified(p.source,p.chunk);lastExplanation="Khối "+p.chunk+" đã xác minh và commit checkpoint.";break;
   case "CHUNK_REJECTED":counters.rejectedEvents++;lastExplanation="Khối "+p.chunk+" bị loại do kiểm tra, không cộng hợp lệ.";if(animate)engine.reject(p.source,p.chunk);break;
   case "SOURCE_UNAVAILABLE":recentStates.set(p.source,e.type);lastExplanation="Request lỗi: "+p.reasonCategory+"; không kết luận thiết bị đã tắt.";if(animate)engine.reject(p.source,p.chunk);break;
   case "SOURCE_RECOVERED":recentStates.set(p.source,"SOURCE_RECOVERED");lastExplanation="Nguồn có khối hợp lệ sau lỗi đã quan sát: "+p.source;break;
   case "SCHEDULING_DECISION":selectedSources.set(p.source,Date.now()+1500);lastExplanation=p.selectionReason||"Backend chưa công bố lý do lựa chọn.";break;
   case "FAILOVER_ATTEMPT":lastExplanation="Backend thử chuyển nguồn cho khối "+p.chunk+"; đợi kết quả xác minh.";if(animate)engine.emit("request",p.source,p.chunk);break;
   case "RETRY":lastExplanation="Yêu cầu lại khối "+p.chunk+" theo counter backend.";break;
   case "CHUNK_RESTORED":case "RECOVERY":lastExplanation="Backend xác minh lại "+p.restoredChunks+" khối từ đĩa.";if(animate)engine.emit("disk",null,null,p.restoredChunks+" khối");break;
   case "PAIRING_STATE_CHANGED":lastExplanation="Trạng thái ghép nối đã cập nhật; không suy ra socket TLS đang hoạt động.";break;
   case "SHA256_VERIFIED":lastExplanation="Hash toàn tệp đã được kiểm tra hợp lệ.";break;
   case "COMPLETED":lastExplanation="Backend đã ghép, lưu và xác minh đầu ra.";break;
  }
  while(recentStates.size>128)recentStates.delete(recentStates.keys().next().value);
  while(selectedSources.size>128)selectedSources.delete(selectedSources.keys().next().value);
  if(mode==="live")render();
 }
 function labStep(index,emit=true){
  engine.clear();
  stepIndex=Math.max(0,Math.min(lessons[lessonIndex].steps.length-1,index));elapsed=0;
  const l=lessons[lessonIndex],s=l.steps[stepIndex];push(l.title+" · "+s.label,Date.now(),true);
  detail();sync();engine.setScene(labScene());if(!playing)engine.freeze();
 }
 const duration=()=>lessons[lessonIndex].id==="recovery"?4250:2600;
 const labCount=()=>[0,12,12,20,20,20,20,32][stepIndex]+(stepIndex===0?2*Math.floor(6*elapsed/duration()):Math.floor(([0,0,8,0,0,0,12,0][stepIndex]||0)*elapsed/duration()));
 const diskCount=()=>stepIndex===5?Math.floor(20*elapsed/duration()):stepIndex>5?20:0;
 const scrub=document.createElement("input");
 scrub.type="range";scrub.id="labTime";scrub.setAttribute("aria-label","Thời gian toàn bài");scrub.min=0;
 $n("#nvLessonProgress").append(scrub);
 function sync(){
  scrub.max=duration()*lessons[lessonIndex].steps.length-1;
  scrub.value=duration()*stepIndex+elapsed;
  $n("#nvStepText").textContent=(stepIndex+1)+"/"+lessons[lessonIndex].steps.length+" · "+(+scrub.value/1000).toFixed(1)+" s";
 }
 scrub.oninput=()=>{const ms=+scrub.value;pause();labStep(Math.floor(ms/duration()));elapsed=ms%duration();engine.setScene(labScene());detail();sync();};
 engine.onTick=dt=>{
  if(mode!=="lab"||!playing)return;
  const before=labCount()+diskCount();
  elapsed+=dt*num($n("#nvSpeed").value);
  if(elapsed>=duration()){
   if(stepIndex<lessons[lessonIndex].steps.length-1){const rest=elapsed-duration();labStep(stepIndex+1);elapsed=rest;}
   else{elapsed=duration()-1;playing=false;engine.playing=false;engine.scene=labScene();}
  }
  engine.scene.phase=elapsed/duration();
  if(lessons[lessonIndex].id==="recovery"&&before!==labCount()+diskCount())detail();
  sync();
 };
 function play(){if(elapsed>=duration()-1&&stepIndex===lessons[lessonIndex].steps.length-1)labStep(0);playing=true;engine.scene=labScene();engine.playing=true;engine.resume();engine.wake();}
 function pause(){playing=false;engine.playing=false;if(mode==="lab")engine.scene=labScene();engine.freeze();}
 $n("#nvScan").onclick=e=>{if(mode!=="live")return;action(e.target,async()=>{await api("devices/refresh",{ports:$n("#nvPorts").value});});};
 $n("#nvMode").onchange=e=>{pause();engine.clear();mode=e.target.value;LanReplay.activate(mode==="replay"&&isShown());engine.setVisible(mode!=="replay"&&isShown());detail();render();if(mode==="lab")labStep(stepIndex,false);};
 $n("#nvLesson").innerHTML=lessons.map((l,i)=>'<option value="'+i+'">'+esc(l.title+" · "+l.english)+'</option>').join("");
 $n("#nvLesson").onchange=e=>{pause();lessonIndex=num(e.target.value);labTimeline.length=0;engine.clear();labStep(0);};
 $n("#nvSession").onchange=e=>{autoFollow=false;pendingSelectionAt=0;selected=e.target.value;engine.clear();render();};
 $n("#nvMotion").onchange=e=>engine.setMotion(e.target.value);
 $n("#nvPlay").onclick=play;$n("#nvPause").onclick=pause;
 $n("#nvNext").onclick=()=>{pause();labStep(stepIndex+1);};$n("#nvPrev").onclick=()=>{pause();labStep(stepIndex-1);};$n("#nvReset").onclick=()=>{pause();engine.clear();labStep(0);};
 $n("#nvStepSeek").oninput=e=>{pause();labStep(num(e.target.value));};
 $n("#nvSpeed").add(new Option("1.5×","1.5"),3);$n("#nvExplainToggle").onchange=render;
 $n("#nvSourcesPrev").onclick=()=>{sourcePage--;engine.clear();render();};$n("#nvSourcesNext").onclick=()=>{sourcePage++;engine.clear();render();};
 addEventListener("keydown",e=>{if(!active||/BUTTON|INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;if(e.code==="Space"){e.preventDefault();if(mode==="lab")(playing?pause:play)();else if(mode==="replay")LanReplay.toggle();}if(mode==="lab"&&["ArrowRight","ArrowLeft"].includes(e.code)){e.preventDefault();pause();labStep(stepIndex+(e.code==="ArrowRight"?1:-1));}if(e.code==="KeyH"&&document.body.classList.contains("networkShow"))$n("#networkPage").classList.toggle("hidePanels");if(e.code==="Home"&&mode==="lab"){e.preventDefault();pause();labStep(0);}if(e.code==="Escape"&&document.body.classList.contains("networkShow")&&!document.fullscreenElement)$n("#nvPresentation").click();if(e.code==="KeyF")$n("#nvPresentation").click();});
 $n("#nvPresentation").ondblclick=()=>{if(!document.fullscreenElement)document.documentElement.requestFullscreen?.().catch(()=>{});else document.exitFullscreen?.();};
 const full=document.createElement("button");full.title="H để ẩn/hiện bảng điều khiển khi phóng rộng";full.textContent="Toàn màn hình";full.id="labFull";
 $n("#nvPresentation").after(full);
 full.onclick=()=>{if(document.fullscreenElement)return document.exitFullscreen();if(!document.body.classList.contains("networkShow"))$n("#nvPresentation").click();document.documentElement.requestFullscreen?.().catch(()=>notice("Dùng F11"));};
 document.addEventListener("fullscreenchange",()=>{if(!document.fullscreenElement&&document.body.classList.contains("networkShow"))$n("#nvPresentation").click();});
 $n("#nvChunks").onkeydown=e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();e.stopPropagation();e.target.click();}};
 $n("#nvChunks").onclick=e=>{if(e.target.title)$n("#nvProgress").textContent="Khối "+e.target.title;};
 $n("#nvPresentation").onclick=()=>{document.body.classList.toggle("networkShow");$n("#networkPage").classList.remove("hidePanels");$n("#nvPresentation").textContent=document.body.classList.contains("networkShow")?"Thu gọn":"Phóng rộng";if(mode==="replay")LanReplay.render();else engine.draw(performance.now());};
 $n("#finishedHistory").parentElement.querySelector('[data-go="10"]').addEventListener("click",()=>{
  const id=$n("#liveJob").value;
  if(id&&snapshot?.jobs.some(j=>j.id===id)){
   selected=id;engine.clear();sourcePage=0;$n("#nvSession").value=id;
   $n("#nvMode").value="live";$n("#nvMode").dispatchEvent(new Event("change"));
  }
 });
 function navigate(n){active=n===10;if(active&&mode==="live")LanReplay.refresh().catch(()=>{});if(!active){$n("#networkPage").classList.remove("hidePanels");clearTimeout(renderTimer);renderTimer=0;pause();document.body.classList.remove("networkShow");$n("#nvPresentation").textContent="Phóng rộng";}engine.setVisible(mode!=="replay"&&isShown());LanReplay.activate(mode==="replay"&&isShown());if(active)render();}
 function visibility(){if(document.hidden){clearTimeout(renderTimer);renderTimer=0;pause();engine.setVisible(false);LanReplay.activate(false);}else{engine.setVisible(active&&mode!=="replay");LanReplay.activate(active&&mode==="replay");render();}}
 document.addEventListener("visibilitychange",visibility);
 const themeObserver=new MutationObserver(()=>{if(active){if(mode==="replay")LanReplay.render();else engine.draw(performance.now());}});themeObserver.observe(document.body,{attributes:true,attributeFilter:["class"]});
 function preference(){if(reduced.matches){$n("#nvMotion").value="reduced";engine.setMotion("reduced");}}reduced.addEventListener("change",preference);preference();
 addEventListener("pagehide",()=>{clearTimeout(renderTimer);pause();engine.setVisible(false);LanReplay.activate(false);document.removeEventListener("visibilitychange",visibility);reduced.removeEventListener("change",preference);themeObserver.disconnect();},{once:true});
 return {snapshot:snapshotChanged,event,navigate,stats:()=>({...engine.stats(),mode,lesson:lessons[lessonIndex].id,step:stepIndex,playing,elapsed,timeline:timeline.length,seen:seen.size,...counters}),lessons:()=>lessons.map(l=>({id:l.id,steps:l.steps.length})),selected:()=>selected};
})();
