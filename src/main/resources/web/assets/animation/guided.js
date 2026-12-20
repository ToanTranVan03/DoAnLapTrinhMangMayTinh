/* Read-only guided education + explicitly selected actual archive. No POST or process control. */
window.LanGuided=(()=>{
 const $=id=>document.getElementById(id),canvas=$("gdCanvas"),c=canvas.getContext("2d"),surface=document.createElement("canvas");surface.width=1400;surface.height=580;
 const engine=new LanAnimation.Engine(surface);engine.wake=()=>{};
 const chapters=[
  ["LAN Transfer Pro – Nhóm 6","Distributed Multi-source LAN File Transfer","Giới thiệu hệ thống truyền tệp phân tán có khả năng phục hồi.","Hai chế độ: học tập giao thức và truyền bảo mật; mọi cảnh minh họa có nhãn.","intro"],
  ["Kiến trúc A · B · R","Multi-source architecture","Nguồn A/B cung cấp khối; R điều phối và kiểm tra toàn vẹn.","Sơ đồ logic ứng dụng, không suy diễn router, switch hoặc phần cứng thật.","architecture"],
  ["Phát hiện thiết bị","UDP — User Datagram Protocol","Tìm thiết bị trong LAN.","Truy vấn/nonce/phản hồi; phát hiện không đồng nghĩa cấp quyền.","udp"],
  ["Bắt tay ba bước","TCP — Transmission Control Protocol","Thiết lập luồng byte hai chiều tin cậy.","Chỉ SYN, SYN-ACK, ACK là ba thông điệp; ESTABLISHED là trạng thái.","tcp"],
  ["Yêu cầu và phản hồi","HTTP — Hypertext Transfer Protocol","Xin metadata và khối ứng dụng.","Request đi từ client tới server; response quay lại. Chunk không phải packet.","http"],
  ["Thiết lập kênh bảo mật","HTTPS / TLS — Transport Layer Security 1.3","Bảo vệ dữ liệu trên đường truyền.","Sau ServerHello, handshake tiếp theo được bảo vệ; không gửi private key.","tls"],
  ["Xác thực và ghép nối","Mutual TLS / J-PAKE — Password Authenticated Key Exchange by Juggling","Xác minh hai phía và cấp tin cậy ban đầu.","J-PAKE bổ sung bootstrap; truyền tệp tiếp tục qua HTTPS/mTLS, không hạ HTTP.","pairing"],
  ["Metadata và khối khả dụng","Manifest & Availability Bitmap","Biết hash chuẩn và nguồn nào có khối cần tải.","Bitmap phản ánh quan sát; request sau đó vẫn có thể thất bại.","manifest"],
  ["Chia tệp thành khối","Application-level chunking","Cho phép tải song song và chỉ tải lại phần thiếu.","Chỉ số chunk khác sequence number của TCP; khối cuối có thể ngắn hơn.","chunking"],
  ["Luân phiên nguồn","Round-robin Scheduling","Phân bố lượt chọn giữa các ứng viên hợp lệ.","Không cam kết mỗi nguồn cung cấp đúng 50% byte.","rr"],
  ["Ưu tiên khối hiếm","Rarest-first Chunk Selection","Ưu tiên khối có ít holder.","Chọn khối trước, rồi chọn nguồn hợp lệ; không mặc định nguồn nhanh nhất.","rarest"],
  ["Lập lịch thích ứng","Adaptive Scheduling / Exponentially Weighted Moving Average","Dùng quan sát hiệu năng để chọn nguồn.","Quyền, availability và capacity vẫn là điều kiện bắt buộc; không luôn nhanh nhất.","adaptive"],
  ["Truyền đa nguồn","Parallel Multi-source Transfer","A và B cùng cung cấp các khối khác nhau.","Mô phỏng kiến thức; không lấy số minh họa làm số liệu Live.","multi"],
  ["Một nguồn lỗi · chuyển nguồn","Failover","Tiếp tục yêu cầu từ holder còn hợp lệ.","Request thất bại không chứng minh thiết bị vật lý đã tắt.","failover"],
  ["Không còn nguồn đáp ứng","WAITING","Bảo toàn khối đã xác minh và chờ nguồn trở lại.","Không dựng dữ liệu truyền thành công khi không có bằng chứng.","waiting"],
  ["Kiểm tra checkpoint","Checkpoint & Recovery","Đọc lại và xác minh byte thực trên đĩa.","Khối phục hồi từ ổ đĩa không phải byte nhận mới từ mạng.","recoveryDisk"],
  ["Tiếp tục phần còn thiếu","Resume","Yêu cầu các khối chưa có sau khi nguồn phản hồi.","Không gán khối cho nguồn khi thiếu bằng chứng cung cấp.","resume"],
  ["Ghép tệp và kiểm tra","SHA-256 — Secure Hash Algorithm, 256-bit","Kiểm tra hash từng khối và đầu ra hoàn chỉnh.","Đủ khối chưa phải COMPLETED; phải ghép, xác minh và lưu thành công.","sha"],
  ["Phát lại phiên đã ghi","Actual Session Replay","Đối chiếu diễn biến từ archive SQLite thực.","Chỉ đọc; không kết nối nguồn, không tải lại hoặc thay lịch sử.","replay"],
  ["Kế thừa giao thức · phát triển bền vững","LAN Transfer Pro – HUTECH – Group 6","Quan sát, giải thích và kiểm chứng bằng dữ liệu thực.","Bản preview chưa phải video nộp. LAN vật lý/F6 GUI cần xác minh riêng.","outro"]
 ];
 const per=7500,total=per*chapters.length;let open=false,playing=false,time=0,last=0,raf=0,frames=0,elapsed=0,lastStep="",selectedArchive="",archive=[],archiveRows=[],dataError="",loadGeneration=0;
 const reduced=matchMedia("(prefers-reduced-motion: reduce)");
 function text(s,x,y,size=30,color="#dce9f8",max=1780){c.font='600 '+size+'px "Segoe UI",sans-serif';c.fillStyle=color;c.fillText(String(s),x,y,max);}
 function wrap(s,x,y,width,size=29,color="#b8cce6"){c.font=size+'px "Segoe UI",sans-serif';c.fillStyle=color;let line="",n=0;for(const word of String(s).split(" ")){if(c.measureText(line+word).width>width){c.fillText(line,x,y+n*40);line="";n++;}line+=word+" ";}c.fillText(line,x,y+n*40);return y+(n+1)*40;}
 function basic(title,state="ILLUSTRATION"){return {mode:"lab",title,sources:[0,1].map(i=>({name:"Source "+(i?"B":"A"),endpoint:"lab:"+i,color:i?"#9865ee":"#3982f6",status:"Minh họa kiến thức",selected:false})),receiver:"Receiver R",endpoint:"Mô hình logic ứng dụng",state,progress:"",hash:"Không phải số liệu Live",disk:"Checkpoint minh họa",security:"Không gửi dữ liệu hoặc mã ghép nối",footer:"Khối ứng dụng ≠ segment TCP/IP",chunkBins:[]};}
 function education(ch,phase){
  let key=ch[4],lesson=LanLessons.find(l=>l.id===key),idx=0;
  if(key==="pairing"){lesson=LanLessons.find(l=>l.id===(phase<.5?"mtls":"jpake"));phase=(phase%.5)*2;}
  if(lesson){idx=Math.min(lesson.steps.length-1,Math.floor(phase*lesson.steps.length));const step=lesson.steps[idx],scene={...basic(ch[0],step.state),phase:phase*lesson.steps.length-idx,layout:["tcp","http","tls","mtls","jpake"].includes(lesson.id)?"sequence":lesson.id==="udp"?"discovery":["manifest","sha"].includes(lesson.id)?"pipeline":"scheduling",lessonId:lesson.id,step:idx,steps:lesson.steps,detail:step.detail,title:lesson.title,progress:step.label};
   if(["rarest","adaptive"].includes(lesson.id))scene.sources.push({name:"Source C",endpoint:"lab:2",color:"#e98625"});if(scene.layout==="sequence")scene.sources=scene.sources.slice(0,1);
   return {scene,step:step.label,detail:step.detail,emit:step.message!==false,kind:step.direction==="reverse"?"request":step.state==="REJECTED"?"error":"body",source:"lab:"+(lesson.id==="rr"?(idx===2?1:0):0),index:idx};
  }
  const scene=basic(ch[0]);let step=ch[0],kind="body",emit=true,source="lab:0";
  if(key==="intro"||key==="outro"){emit=false;scene.state="LAN TRANSFER PRO";scene.progress="NHÓM 6 · HUTECH";}
  if(key==="architecture"){emit=false;scene.progress="A + B → R";}
  if(key==="chunking"){scene.chunkBins=Array.from({length:16},(_,i)=>({from:i,to:i+1,total:1,verified:i<Math.min(16,Math.floor(phase*17))?1:0}));scene.progress="Chia 16 khối ví dụ";}
  if(key==="multi"){scene.sources.forEach(s=>s.selected=true);source=phase% .2<.1?"lab:0":"lab:1";scene.progress="Nhận khối song song";}
  if(key==="failover"){scene.sources[0].error=true;scene.sources[1].selected=true;source="lab:1";scene.state="FAILOVER";scene.progress="Yêu cầu từ B";}
  if(key==="waiting"){scene.sources.forEach(s=>s.error=true);scene.state="WAITING";scene.progress="Giữ các khối hợp lệ";emit=false;}
  if(key==="recoveryDisk"){kind="disk";scene.state="RECOVERY";scene.disk="Ví dụ: 20/32 khối từ đĩa";scene.progress="Không cộng byte mạng";}
  if(key==="resume"){source="lab:1";scene.sources[0].error=true;scene.sources[1].selected=true;scene.progress="Chỉ tải phần thiếu";}
  return {scene,step,detail:ch[3],emit,kind,source,index:Math.floor(phase*8)};
 }
 function actual(phase){
  const at=phase*(archive.at(-1)?.time||0);
  let lo=0,hi=archive.length;
  while(lo<hi){const mid=(lo+hi)>>1;if(archive[mid].time<=at)lo=mid+1;else hi=mid;}
  let snap,done;
  for(let k=lo-1;k>=0;k--){
   const f=archive[k];if(f.event?.type==="SNAPSHOT"){snap=f;break;}
   if(!done&&f.event?.type==="COMPLETED")done=f;
  }
  const lastJob=snap?.event?.payload?.jobs?.[0],j=done?LanAnimation.completed(lastJob,done.event.payload):lastJob,peers=snap?.event?.payload?.peers||[];
  const scene={...basic("Session Replay thực tế"),mode:"replay",sources:peers.slice(0,4).map((p,i)=>({endpoint:p,name:"Nguồn ghi "+(i+1),color:["#3982f6","#9865ee","#ef9a35","#13b6a1"][i],status:"Theo bản ghi, không kết nối lại",metricsText:"Lũy kế "+(j?.sourceChunks?.[p]??"chưa ghi")+" khối"})),state:j?.state||"Chờ snapshot đã ghi",progress:j?j.completedChunks+"/"+j.chunks+" khối":"Không dựng tiến độ",chunkBins:j?.chunkBins||[],hash:j?.pipeline?.outputVerified?"SHA-256 hợp lệ theo bản ghi":"Chưa có xác minh ở mốc này",security:"Replay chỉ đọc",footer:"Chỉ dữ liệu thực đã ghi · khoảng thiếu không nội suy"};
  const event=archive[lo-1]?.event;return {scene,step:j?.state||"Chọn bản ghi thực trước khi trình diễn",detail:dataError||(!archive.length?"Chưa chọn archive; không tạo bản ghi minh họa giả.":"Thời gian đã ghi "+(at/1000).toFixed(1)+"s · "+({CHUNK_REQUESTED:"Yêu cầu khối",CHUNK_RECEIVED:"Đã nhận khối",CHUNK_VERIFIED:"Khối hợp lệ",COMPLETED:"Tệp hoàn tất",RECOVERY:"Phục hồi từ đĩa",TRANSFER_STATE:"Cập nhật trạng thái",RECORDING_RESTART:"Khởi động lại máy nhận",SNAPSHOT:"Tiến độ được đối chiếu",SHA256_VERIFIED:"Hash đầu ra hợp lệ"}[event?.type]||"Đối chiếu mốc đã ghi")),emit:!!event&&["CHUNK_RECEIVED","CHUNK_REQUESTED"].includes(event.type),kind:event?.type==="CHUNK_REQUESTED"?"request":"body",source:event?.payload?.source,index:event?.payload?.chunk};
 }
 function render(stamp=performance.now()){
  if(!open)return;const i=Math.min(19,Math.floor(time/per)),ch=chapters[i],phase=(time%per)/per,real=ch[4]==="replay",data=real?actual(phase):education(ch,phase),dark=document.body.classList.contains("dark");
  c.fillStyle=dark?"#0a172a":"#edf4fc";c.fillRect(0,0,1920,1080);c.fillStyle=dark?"#152d48":"#fff";c.fillRect(0,0,1920,228);
  text("LAN TRANSFER PRO  /  NHÓM 6  /  HUTECH",64,51,23,dark?"#49d2c2":"#087f7e");
  text(String(i+1).padStart(2,"0")+" / 20     "+ch[0],64,108,47,dark?"#f1f7ff":"#163550");
  text(ch[1],66,153,ch[1].length>85?24:30,dark?"#bfd3eb":"#456581");
  text(real?"PHÁT LẠI BẢN GHI THỰC · CHỈ ĐỌC":"MÔ PHỎNG KIẾN THỨC · KHÔNG PHẢI LIVE",66,201,22,real?"#0f9c90":"#ab731b");
  if(!real&&!data.scene.layout){
   const s=data.scene,key=ch[4],p=reduced.matches?.999:phase;
   s.phase=p;s.flights=[];
   if(["multi","resume","failover","waiting","recoveryDisk"].includes(key)){
    Object.assign(s,{layout:"scheduling",lessonId:"recovery",step:({multi:0,failover:2,waiting:3,recoveryDisk:5,resume:6})[key],steps:LanLessons.find(l=>l.id==="recovery").steps});
    s.sources.forEach((a,n)=>a.error=key!=="multi"&&(!n||["waiting","recoveryDisk"].includes(key)));
   }else if(key==="architecture"||key==="intro"||key==="outro"){
    s.sources.forEach((a,n)=>{a.selected=p>(n+1)/3;a.status=a.selected?"✓ Liên kết logic tới R":"Nguồn minh họa";});
    s.progress=key==="architecture"?"A + B → R":key==="intro"?"Khám phá LAN":"Kiểm chứng";s.flights=s.sources.map((a,n)=>({source:a.endpoint,kind:"body",phase:p,label:key==="architecture"?"Liên kết":key==="intro"?"LAN":"✓",count:1}));
   }
  }
  engine.scene=data.scene;engine.motion=reduced.matches?"reduced":"normal";engine.visible=true;
  const sig=i+":"+data.step+":"+(real?data.index:Math.floor(phase*8));if(sig!==lastStep){lastStep=sig;if(real&&playing&&data.emit&&data.source&&!reduced.matches)engine.emit(data.kind,data.source,data.index,data.step);}
  if(playing)engine.items=engine.items.filter(p=>stamp-p.born<p.duration);engine.draw(stamp);c.drawImage(surface,155,237,1610,1610*surface.height/surface.width);
  c.fillStyle=dark?"#142b46":"#ffffff";c.fillRect(40,930,1840,125);text("Mục đích: "+ch[2],64,967,27,dark?"#e8f3ff":"#173c58");wrap("Nguyên lý: "+(data.detail||ch[3]),64,1006,1780,25,dark?"#bfd3eb":"#456581");
  c.fillStyle="#11b7a2";c.fillRect(0,914,1920*phase,8);chapter.value=i;c.fillRect(0,1072,1920*time/total,8);$("gdPosition").textContent=(i+1)+"/20 · "+(time/1000).toFixed(1)+"s";$("gdSeek").value=time;$("gdPlay").textContent=playing?"Tạm dừng":"Phát";
 }
 function frame(t){raf=0;if(!open||document.hidden){playing=false;last=0;return;}const dt=last?Math.min(150,t-last):0;last=t;frames++;elapsed+=dt;if(playing){time=Math.min(total-1,time+dt*Number(rate.value));if(time>=total-1)playing=false;}render(t);if(playing)raf=requestAnimationFrame(frame);}
 function wake(){if(open&&playing&&!raf&&!document.hidden){last=0;raf=requestAnimationFrame(frame);}}
 function pause(){engine.freeze();playing=false;cancelAnimationFrame(raf);raf=0;last=0;render();}
 function play(){engine.resume();if(time>=total-1)time=0;playing=true;wake();}
 function seek(ms){pause();time=Math.max(0,Math.min(total-1,Number(ms)||0));engine.clear();lastStep="";render();}
 async function load(id){const ticket=++loadGeneration;selectedArchive=id;archive=[];dataError="";if(id){try{const data=await LanReplay.readArchive(id,()=>ticket===loadGeneration);if(!data||ticket!==loadGeneration)return;archive=data.frames||[];if(data.corrupt)dataError="Bản ghi có frame hỏng; không thể tái dựng đầy đủ.";}catch(ex){if(ticket!==loadGeneration)return;dataError="Không đọc được bản ghi; không dùng dữ liệu thay thế.";}}render();}
 async function show(){if(open)return;open=true;LanNetwork.navigate(-1);$("gdDialog").showModal();time=0;lastStep="";engine.clear();render();try{const data=await api("replay");archiveRows=data.sessions;$("gdArchive").replaceChildren(new Option("Chọn bản ghi thật",""),...data.sessions.map(row=>new Option(new Date(row.started).toLocaleString()+" · "+row.state,row.id)));$("gdArchive").value=selectedArchive;}catch(ex){dataError="Chưa đọc được danh sách archive.";}}
 function close(){pause();open=false;loadGeneration++;archive=[];selectedArchive="";engine.clear();engine.setVisible(false);$("gdDialog").close();if(document.fullscreenElement)document.exitFullscreen?.();LanNetwork.navigate(Number(document.body.dataset.page));}
 const chapter=document.createElement("select"),rate=document.createElement("select"),again=document.createElement("button");
 chapter.id="gdChapter";rate.id="gdRate";again.id="gdAgain";again.textContent="↻ Chương";
 chapter.setAttribute("aria-label","Chọn chương");rate.setAttribute("aria-label","Tốc độ trình diễn");
 chapters.forEach((ch,i)=>chapter.add(new Option((i+1)+". "+ch[0],i)));
 [.5,1,1.5,2].forEach(x=>rate.add(new Option(x+"×",x)));rate.value="1";
 chapter.onchange=()=>seek(per*Number(chapter.value));again.onclick=()=>{seek(per*Math.floor(time/per));play();};
 $("gdControls").prepend(chapter,rate,again);
 $("gdOpen").onclick=show;$("gdClose").onclick=close;$("gdPlay").onclick=()=>playing?pause():play();$("gdNext").onclick=()=>seek((Math.floor(time/per)+1)*per);$("gdPrev").onclick=()=>seek((Math.floor(time/per)-1)*per);$("gdReset").onclick=()=>seek(0);$("gdSeek").oninput=e=>seek(e.target.value);$("gdArchive").onchange=e=>load(e.target.value);
 $("gdFullscreen").onclick=()=>document.documentElement.requestFullscreen?.().catch(()=>notice("Dùng F11 nếu trình duyệt chặn fullscreen"));
 $("gdDialog").addEventListener("cancel",e=>{e.preventDefault();close();});$("gdDialog").addEventListener("keydown",e=>{e.stopPropagation();if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;if(e.code==="Space"){e.preventDefault();playing?pause():play();}if(e.code==="ArrowRight")$("gdNext").click();if(e.code==="ArrowLeft")$("gdPrev").click();if(e.code==="Home")seek(0);});
 document.addEventListener("visibilitychange",()=>{if(document.hidden)pause();});addEventListener("pagehide",()=>{playing=false;cancelAnimationFrame(raf);engine.setVisible(false);});
 return {show,close,play,pause,seek,load,chapters:()=>chapters.map((ch,i)=>({number:i+1,title:ch[0],english:ch[1],purpose:ch[2],principle:ch[3],kind:ch[4],start:i*per/1000,end:(i+1)*per/1000})),stats:()=>({open,playing,time,chapter:Math.floor(time/per),raf:!!raf,renderFrames:frames,activeMilliseconds:elapsed,fps:elapsed?frames*1000/elapsed:0,archiveFrames:archive.length,archive:selectedArchive}),canvas:()=>canvas};
})();
