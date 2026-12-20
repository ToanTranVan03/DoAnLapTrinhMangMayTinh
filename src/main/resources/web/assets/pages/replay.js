/* Session Replay: GET-only playback; record/delete are explicit management actions. */
window.LanReplay=(()=>{
 const q=s=>document.querySelector(s),engine=new LanAnimation.Engine(q("#nvCanvas"));
 let active=false,playing=false,frames=[],rows=[],recording="",id="",time=0,duration=0,cursor=0,view=null,lastEvent=null,warning="",generation=0,corruptArchive=false,legacyIdentity=false;
 const peers=new Map();
 function empty(){return {jobs:[],peers:[],sources:[],devices:[],pairing:{},transport:{}};}
 function apply(frame,animate=false){
  if(frame.corrupt){warning="Bản ghi có frame hỏng; đã bỏ qua và giữ khoảng trống.";return;}
  const e=frame.event||{},p=e.payload||{};lastEvent=e;
  if(e.type==="SNAPSHOT"){for(const value of peers.values())value.historical=true;view=p;for(const source of p.peers||[])if(!peers.has(source))peers.set(source,{endpoint:source});for(const row of p.jobs?.[0]?.performance?.sources||[]){peers.set(row.peer,{endpoint:row.peer,row,historical:false,error:["BACKOFF","AUTH_DENIED"].includes(row.state)});}}
  if(e.type==="COMPLETED")view={...view,jobs:[LanAnimation.completed(view.jobs?.[0],p)]};
  if(p.source){const source=peers.get(p.source)||{endpoint:p.source};if(e.type==="SOURCE_UNAVAILABLE")source.error=true;if(e.type==="SOURCE_RECOVERED"||e.type==="CHUNK_VERIFIED")source.error=false;source.selected=["SOURCE_SELECTED","SCHEDULING_DECISION"].includes(e.type);peers.set(p.source,source);}
  if(/GAP|RESTART/.test(e.type))warning="Có gián đoạn ghi/restart. Không suy diễn diễn biến trong khoảng thiếu.";
  if(!animate)return;
  if(e.type==="CHUNK_REQUESTED"||e.type==="FAILOVER_ATTEMPT")engine.emit("request",p.source,p.chunk);
  if(e.type==="CHUNK_RECEIVED")engine.emit("body",p.source,p.chunk);
  if(e.type==="CHUNK_VERIFIED")engine.verified(p.source,p.chunk);
  if(e.type==="CHUNK_REJECTED"||e.type==="SOURCE_UNAVAILABLE")engine.reject(p.source,p.chunk);
  if(e.type==="CHUNK_RESTORED"||e.type==="RECOVERY")engine.emit("disk",null,null,String(p.restoredChunks));
 }
 function seek(t){
  time=Math.max(0,Math.min(duration,Number(t)||0));engine.clear();view=empty();peers.clear();lastEvent=null;warning=corruptArchive?"Bản ghi có frame hỏng; không thể tái dựng đầy đủ.":rows.find(r=>r.id===id)?.gaps?"Bản ghi báo có khoảng trống dữ liệu.":"";
  let lo=0,hi=frames.length;while(lo<hi){const m=(lo+hi)>>1;if(frames[m].time<=time)lo=m+1;else hi=m;}const end=lo;
  let start=end-1;while(start>=0&&frames[start].event?.type!=="SNAPSHOT")start--;
  for(let i=Math.max(0,start);i<end;i++)apply(frames[i],false);cursor=end;render();
 }
 let paintedBins=null;
 function render(){if(!active)return;
  const shownWarning=(legacyIdentity?"Bản ghi cũ dùng alias theo process: alias lịch sử không đồng nghĩa thiết bị độc lập; không đủ dữ liệu để tự gộp. ":"")+warning;
  const j=view?.jobs?.[0],restored=(j?.chunkBins||[]).reduce((n,b)=>n+(b.restored||0),0),sources=[...peers.values()].slice(0,4).map((p,i)=>({...p,name:"Nguồn đã ghi "+p.endpoint.replace("source-",""),color:["#3982f6","#9865ee","#ef9a35","#11bba7"][(Math.max(1,parseInt(p.endpoint.split("-").at(-1))||i+1)-1)%4],status:p.historical?"Nguồn lịch sử · chưa có quan sát tại mốc này":p.error?"Request lỗi tại mốc này":p.row?.activeTasks>0?"Đang xử lý theo snapshot":"Đã quan sát · không suy ra đang truyền",metricsText:"Lũy kế "+(j?.sourceChunks?.[p.endpoint]??"chưa ghi")+" khối · process "+(p.row?.validChunks??"?")}));
  engine.setScene({mode:"replay",sources,title:"SESSION REPLAY · "+id.slice(0,12),receiver:"Receiver R (đã ghi)",endpoint:"Chỉ đọc · không phát yêu cầu tải",state:j?.state||"Chưa có snapshot",progress:j?j.completedChunks+"/"+j.chunks+" khối":"Chờ mốc snapshot đầu tiên",chunkBins:j?.chunkBins||[],hash:j?.state==="COMPLETED"&&j.pipeline?.outputVerified?"SHA-256 hợp lệ theo bản ghi":"Chưa có bằng chứng hash đầu ra",disk:"Khối từ đĩa: "+restored,security:"Không xác thực/kết nối lại trong Replay",footer:"SESSION REPLAY · dữ liệu đã ghi · không phải Live · khoảng thiếu không được nội suy"});
  q("#networkPage").dataset.mode="replay";q("#nvBadge").textContent="Phiên đã ghi · SESSION REPLAY";q("#nvScope").textContent="Phát lại metadata thực đã ghi; không gửi yêu cầu truyền tệp. Mốc thiếu/restart được đánh dấu.";
  q("#nvExplainTitle").textContent=lastEvent?.type||"Chọn bản ghi";q("#nvExplanation").hidden=false;q("#nvExplanation").textContent=shownWarning||"Snapshot tại hoặc trước thời điểm tua là căn cứ tiến độ; không lấy trạng thái tương lai.";
  q("#nvMetrics").textContent="Thời gian "+(time/1000).toFixed(1)+" / "+(duration/1000).toFixed(1)+"s · "+cursor+"/"+frames.length+" frame · "+(playing?"Đang phát":"Tạm dừng");
  q("#nrWarning").textContent=shownWarning;q("#nrDetail").textContent=JSON.stringify(lastEvent,null,2)||"";q("#nrSeek").value=time;q("#nrTime").textContent=(time/1000).toFixed(1)+" / "+(duration/1000).toFixed(1)+"s";
  q("#nvTimeline").textContent=lastEvent?lastEvent.type:"Chưa có dữ liệu";q("#nvProgress").textContent=j?j.completedChunks+"/"+j.chunks+" khối (đã ghi)":"";
  if(paintedBins!==j?.chunkBins||!q("#nvChunks").childElementCount){paintedBins=j?.chunkBins;q("#nvChunks").replaceChildren();for(const b of (j?.chunkBins||[]).slice(0,256)){const s=document.createElement("span");s.className=b.restored?"disk":b.verified===b.total?"valid":"";s.tabIndex=0;s.title=b.from+"–"+(b.to-1)+" · xác minh "+b.verified+"/"+b.total+" · đĩa "+(b.restored||0);q("#nvChunks").append(s);}}
  q("#nvAccessible").textContent="SESSION REPLAY · "+(j?.state||"Chưa có snapshot")+" · "+(lastEvent?.type||"")+" · "+(j?.pipeline?.outputVerified?"SHA-256 hợp lệ":"Chưa xác minh đầu ra");
 }
 function pause(){playing=false;engine.playing=false;engine.freeze();}
 function play(){if(!frames.length)return;if(time>=duration)seek(0);playing=true;engine.playing=true;engine.resume();engine.wake();}
 engine.onTick=dt=>{if(!playing||!active)return;time=Math.min(duration,time+dt*Number(q("#nrSpeed").value));let budget=1000;while(cursor<frames.length&&frames[cursor].time<=time&&budget-->0)apply(frames[cursor++],true);render();if(time>=duration&&cursor>=frames.length)pause();};
 async function refresh(){const data=await api("replay");rows=data.sessions;recording=data.active;q("#nrStatus").textContent=recording?"● Đang ghi "+recording.slice(0,8):"Không ghi · "+rows.length+" bản ghi";q("#nrStart").disabled=!!recording;q("#nrStop").disabled=!recording;const old=q("#nrSession").value;q("#nrSession").replaceChildren(new Option("Chọn bản ghi", ""),...rows.map(r=>new Option(new Date(r.started).toLocaleString()+" · "+r.state+" · "+r.frames+" frame"+(r.gaps?" · CÓ KHOẢNG TRỐNG":""),r.id)));q("#nrSession").value=id||old;return data;}
 // Only publish complete, ordered selections. Never merge frames from two generations.
 async function readArchive(key,current,progress){
  const result=[];let end=null,corrupt=false,previous=-1;
  do{
   const data=await api("replay/frames?id="+encodeURIComponent(key)+"&after="+result.length+"&through="+(end??0));
   if(!current())return null;
   const first=result.length;
   end??=data.through;
   if(!Number.isInteger(end)||end<0||end>20000||data.through!==end||!Array.isArray(data.frames))
    throw Error("invalid page");
   for(const f of data.frames){
    if(f.seq!==result.length+1||!Number.isSafeInteger(f.time)||f.time<previous||
      (!f.corrupt&&(!f.event||typeof f.event.type!=="string")))throw Error("invalid sequence");
    previous=f.time;result.push(f);
   }
   if(data.next!==result.length||result.length>end||(end>first&&first===result.length))throw Error("missing page");
   corrupt||=!!data.corrupt;progress?.(result.length,end);
  }while(result.length<end);
  return {frames:result,corrupt};
 }
 q("#nrSpeed").add(new Option("1.5","1.5"),3);
 async function load(value){pause();const mine=++generation;id=value;q("#nrSession").value=id;frames=[];corruptArchive=false;time=duration=0;view=empty();peers.clear();lastEvent=null;cursor=0;legacyIdentity=false;engine.clear();
  q("#nrMarker").replaceChildren(new Option("Nhảy đến mốc",""));
  warning=value?"Đang đọc phiên…":"";render();if(!value)return;
  let data;
  try{
   data=await readArchive(value,()=>mine===generation,(n,total)=>{q("#nrWarning").textContent="Đang đọc "+n+"/"+total+" frame";});
  }catch(error){
   if(mine===generation){
    warning=/vượt giới hạn|Không tìm thấy/.test(error.message)?error.message:"Không thể đọc trọn phiên. Kiểm tra kết nối hoặc chọn lại bản ghi.";
    render();
   }
   return;
  }
  if(!data||mine!==generation)return;
  if(!data.frames.length){warning="Bản ghi rỗng, chưa có sự kiện.";render();return;}
  legacyIdentity=!data.frames.some(f=>f.event?.payload?.sourceIdentity);corruptArchive=!!data.corrupt;frames=data.frames;duration=frames.at(-1)?.time||0;q("#nrSeek").max=duration||1;
  const types=new Set(["SOURCE_UNAVAILABLE","FAILOVER_ATTEMPT","WAITING","RECOVERY","CHUNK_RESTORED","COMPLETED","RECORDING_RESTART","SHA256_VERIFIED"]);
  q("#nrMarker").replaceChildren(new Option("Nhảy đến mốc", ""),...frames.filter(f=>f.corrupt||/GAP/.test(f.event?.type)||types.has(f.event?.type)||f.event?.payload?.state==="WAITING").slice(0,256).map(f=>new Option((f.time/1000).toFixed(1)+"s · "+(f.event?.type||"Gián đoạn")+(f.event?.payload?.state?" · "+f.event.payload.state:""),f.time)));seek(0);
 }
 q("#nrStart").onclick=e=>action(e.target,async()=>{const job=LanNetwork.selected();if(!job)throw Error("Chọn phiên tải thực trước khi ghi");await api("replay/start",{job});await refresh();});
 q("#nrStop").onclick=e=>action(e.target,async()=>{await api("replay/stop",{});await refresh();});
 q("#nrRefresh").onclick=e=>action(e.target,refresh);q("#nrSession").onchange=e=>action(null,()=>load(e.target.value));
 q("#nrDelete").onclick=e=>action(e.target,async()=>{if(!id)return;if(!confirm("Xóa bản ghi này? Không xóa tệp đã tải hoặc lịch sử truyền."))return;await api("replay/delete",{id});id="";frames=[];seek(0);await refresh();});
 q("#nrPlay").onclick=play;q("#nrPause").onclick=pause;q("#nrReset").onclick=()=>{pause();seek(0);};q("#nrSeek").oninput=e=>{pause();seek(e.target.value);};q("#nrMarker").onchange=e=>{if(e.target.value!==""){pause();seek(e.target.value);}};
 q("#nrFullscreen").onclick=()=>{document.body.classList.add("networkShow");document.documentElement.requestFullscreen?.().catch(()=>notice("Có thể dùng F11 để toàn màn hình"));};
 function activate(v){if(!v){generation++;if(!frames.length){id="";warning="";}}paintedBins=null;active=v;pause();engine.setVisible(v);if(v){refresh().catch(e=>notice(e.message,true));render();}}
 q("#nvMotion").addEventListener("change",e=>engine.setMotion(e.target.value));if(matchMedia("(prefers-reduced-motion: reduce)").matches)engine.setMotion("reduced");
 addEventListener("pagehide",()=>{pause();engine.setVisible(false);},{once:true});
 setTimeout(()=>refresh().catch(e=>notice(e.message,true)),500);
 return {readArchive,activate,render,refresh,load,seek,toggle:()=>playing?pause():play(),stats:()=>({...engine.stats(),time,duration,cursor,frames:frames.length,playing,active,id})};
})();
