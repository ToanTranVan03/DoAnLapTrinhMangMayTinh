/* Canvas geometry uses original SVG path data, no bitmap device sprites. */
window.LanAnimation=(()=>{
 const paths={device:"M3 2h18v14H3z M5 4h14v10H5z M3 16L0 21h24l-3-5 M8 19h8 M8 21h8",server:"M4 1h16v22H4z M4 8h16 M4 15h16 M7 4h2 M7 11h2 M7 18h2 M12 5h5 M12 12h5 M12 19h5",disk:"M3 3h18v18H3z M6 7h12 M6 17h2 M11 17h7",lock:"M6 11h12v11H6z M8 11V7a4 4 0 0 1 8 0v4",file:"M5 2h9l5 5v15H5z M14 2v6h5"};
 class Engine{
  constructor(canvas){this.canvas=canvas;this.ctx=canvas.getContext("2d");this.scene={sources:[]};this.items=[];this.id=0;this.clockTimer=0;this.frozenAt=0;this.visible=false;this.motion="normal";this.playing=false;this.last=0;this.frames=0;this.elapsed=0;this.dropped=0;this.grouped=0;this.maxItems=0;this.scanUntil=0;this.onTick=null;}
  allowed(){return this.visible&&!document.hidden;}
  setVisible(v){this.visible=v;if(!v){cancelAnimationFrame(this.id);clearTimeout(this.clockTimer);this.clockTimer=0;this.id=0;this.last=0;this.items.length=0;this.frozenAt=0;}else{this.draw(performance.now());this.wake();}}
  setScene(scene){this.scene=scene;if(!this.inTick)this.draw(performance.now());this.wake();}
  setMotion(m){this.motion=m;if(m==="off"||m==="reduced")this.items.length=0;this.draw(performance.now());this.wake();}
  emit(kind,source,chunk,label){
   if(!this.allowed()||this.motion==="off"||this.motion==="reduced")return;
   const now=performance.now(),peer=source||"disk";
   const old=this.items.find(p=>p.kind===kind&&p.source===peer&&now-p.born<160&&p.chunk!==chunk);
   if(old){old.count++;this.grouped++;return;}
   if(this.items.length>=48){this.items.shift();this.dropped++;}
   this.items.push({kind,source:peer,chunk,label,born:now,duration:this.motion==="slow"?1800:900,count:1});this.maxItems=Math.max(this.maxItems,this.items.length);this.wake();
  }
  verified(source,chunk){this.verifiedUntil=performance.now()+750;for(const p of this.items)if(p.kind==="body"&&p.source===source&&p.chunk===chunk)p.verified=true;}
  reject(source,chunk){this.items=this.items.filter(p=>!(p.source===source&&(chunk==null||p.chunk===chunk)));this.emit("error",source,chunk,"SHA-256 / độ dài không hợp lệ");}
  freeze(){if(!this.frozenAt)this.frozenAt=performance.now();cancelAnimationFrame(this.id);clearTimeout(this.clockTimer);this.id=0;this.clockTimer=0;this.last=0;}
  resume(){if(this.frozenAt){const delta=performance.now()-this.frozenAt;for(const p of this.items)p.born+=delta;this.scanUntil+=delta;this.frozenAt=0;}this.wake();}
  clear(){this.frozenAt=0;this.items.length=0;this.verifiedUntil=0;this.scanUntil=0;this.draw(performance.now());}
  wave(){if(this.motion!=="off"&&this.motion!=="reduced")this.scanUntil=performance.now()+2200;this.wake();}
  wake(){if(!this.frozenAt&&!this.id&&!this.clockTimer&&this.allowed()&&(this.items.length||this.playing||this.scanUntil>performance.now())){
   if(this.motion==="off"||this.motion==="reduced")this.clockTimer=setTimeout(()=>this.frame(performance.now()),200);
   else this.id=requestAnimationFrame(t=>this.frame(t));
  }}
  frame(t){this.id=0;this.clockTimer=0;if(!this.allowed()){this.last=0;return;}const dt=this.last?Math.min(250,t-this.last):16;this.last=t;this.frames++;this.elapsed+=dt;this.inTick=true;try{this.onTick?.(dt);}finally{this.inTick=false;}this.items=this.items.filter(p=>t-p.born<p.duration);this.draw(t);this.wake();if(!this.id&&!this.clockTimer)this.last=0;}
  text(text,x,y,color,size=16,bold=false,max=480){const c=this.ctx;c.fillStyle=color;c.font=(bold?"600 ":"")+size+'px "Segoe UI",sans-serif';let s=String(text??"");while(c.measureText(s).width>max&&s.length>2)s=s.slice(0,-2);c.fillText(s,x,y);}
  box(x,y,w,h,fill,stroke,r=16){const c=this.ctx;c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=fill;c.fill();if(stroke){c.strokeStyle=stroke;c.lineWidth=1;c.stroke();}}
  icon(kind,x,y,color,scale=1.6){const c=this.ctx;c.save();c.translate(x,y);c.scale(scale,scale);c.strokeStyle=color;c.lineWidth=1.5;c.lineJoin="round";c.stroke(new Path2D(paths[kind]||paths.device));c.restore();}
  coords(index){return{x:380,y:this.compact?(this.scene.sources.length<=2?140+index*150:120+index*92):140+index*(this.scene.sources.length<=2?150:104)};}
  draw(t){t=this.frozenAt||t;
   this.compact=!this.scene.layout&&this.canvas.isConnected&&document.body.classList.contains("networkShow");const height=this.compact&&!this.scene.layout?480:580;if(this.canvas.height!==height)this.canvas.height=height;
   const c=this.ctx,w=1400,h=height,dark=document.body.classList.contains("dark"),bg=dark?"#101f35":"#f4f8fd",card=dark?"#192d48":"#ffffff",fg=dark?"#ebf3ff":"#18334f",sub=dark?"#b6c9e4":"#536a85",grid=dark?"#24405e":"#dce7f3";
   c.clearRect(0,0,w,h);c.fillStyle=bg;c.fillRect(0,0,w,h);
   c.fillStyle=grid;for(let x=24;x<w;x+=30)for(let y=25;y<h;y+=30)c.fillRect(x,y,1,1);
   const s=this.scene;
   const phase=["off","reduced"].includes(this.motion)?.999:(s.phase||0);
   if(s.mode==="lab"&&s.layout==="scheduling")this.schedule(s,phase);
   const lab=s.mode==="lab";if(lab&&s.layout&&s.layout!=="scheduling"){this.lessonDiagram(t,{dark,bg,card,fg,sub,grid,w,h});return;}this.text(lab?"MÔ PHỎNG KIẾN THỨC · PROTOCOL LAB":s.mode==="replay"?"SESSION REPLAY · PHIÊN THỰC ĐÃ GHI":"TRỰC TIẾP · SỰ KIỆN ỨNG DỤNG SSE",30,35,lab?"#af731c":"#0aa18e",15,true,1200);
   this.text(s.title||"Chờ dữ liệu thực tế",30,65,fg,22,true,1250);
   const rx=1070,ry=this.compact?210:265;
   const sources=s.sources||[];
   for(let i=0;i<sources.length;i++){
    const p=sources[i],pos=this.coords(i),color=p.error?"#e56b76":p.color||"#3982f6";
    c.beginPath();c.moveTo(pos.x,pos.y);c.bezierCurveTo(650,pos.y,760,ry,rx,ry);c.strokeStyle=color;c.lineWidth=p.selected?4:2;c.globalAlpha=p.error?0.6:0.45;c.setLineDash(p.error?[8,7]:[]);c.stroke();c.setLineDash([]);c.globalAlpha=1;this.arrowHead(rx-10,ry,0,color);
    this.box(28,pos.y-(this.compact?40:48),352,this.compact?88:100,card,grid,13);this.box(28,pos.y-(this.compact?40:48),5,this.compact?88:100,color,null,2);
    this.icon("device",45,pos.y-23,color,1.5);this.text(p.name,96,pos.y-25,fg,17,true,230);this.icon("lock",343,pos.y-35,p.trusted?"#14bba7":sub,.75);
    this.text(p.endpoint||"",96,pos.y-4,sub,14,false,265);this.text(p.status||"Chưa quan sát",96,pos.y+16,p.error?"#e56b76":sub,14,false,265);this.text(p.metricsText||"",96,pos.y+36,sub,13,false,265);
   }
   this.box(rx,this.compact?115:180,300,this.compact?185:207,card,grid,18);this.icon("server",rx+20,this.compact?130:195,"#10bba7",1.8);
   this.text(s.receiver||"Node hiện tại",rx+75,this.compact?158:223,fg,18,true,215);this.text(s.endpoint||"",rx+20,this.compact?188:252,sub,13,false,260);
   this.text(s.state||"Sẵn sàng",rx+20,this.compact?220:286,s.state==="WAITING"?"#e5a139":s.state==="COMPLETED"?"#11b78f":s.state==="FAILED"?"#e56b76":fg,20,true,270);
   this.text(s.progress||"",rx+20,this.compact?250:318,fg,25,true,260);if(!lab&&s.chunkBins?.length){const total=s.chunkBins.reduce((n,b)=>n+b.total,0);if(total){this.box(rx+20,this.compact?288:365,260,6,grid,null,3);this.box(rx+20,this.compact?288:365,260*s.chunkBins.reduce((n,b)=>n+b.verified,0)/total,6,"#0ca592",null,3);}}this.text(s.hash||"SHA-256: chưa xác minh đầu ra",rx+20,this.compact?278:349,s.state==="COMPLETED"?"#11b78f":sub,13,false,260);
   if(s.state==="VERIFYING"||s.state==="COMPLETED"||s.state==="FAILED"){
    const color=s.state==="COMPLETED"?"#0bb99c":s.state==="FAILED"?"#e46978":"#dca346";
    this.icon("file",850,this.compact?305:395,color,2.2);this.text(s.state==="COMPLETED"?"✓ Hoàn thành":s.state==="FAILED"?"Đầu ra chưa hợp lệ":"Ghép / kiểm tra đầu ra",810,this.compact?380:470,color,15,true,260);
   }
   if(!lab&&this.verifiedUntil>t&&this.motion!=="off"&&this.motion!=="reduced")this.text("✓ SHA-256 khối",800,this.compact?180:230,"#0bb99c",18,true,250);
   this.icon("disk",1100,this.compact?330:440,"#dda84a",1.6);this.text(s.disk||"Checkpoint · chưa có dữ liệu",1150,this.compact?352:461,sub,13,false,225);
   this.icon("lock",1100,this.compact?385:495,s.secure?"#11bba7":sub,1.3);this.text(s.security||"Không suy ra phiên TLS từ ghép nối",1140,this.compact?409:518,sub,12,false,235);
   if(this.scanUntil>t){c.strokeStyle="#22b7c6";c.lineWidth=2;for(let k=0;k<3;k++){const phase=((t/1600+k/3)%1),radius=35+phase*220;c.globalAlpha=(1-phase)*.5;c.beginPath();c.arc(rx+145,280,radius,0,Math.PI*2);c.stroke();}c.globalAlpha=1;}
   const bins=(s.chunkBins||[]).slice(0,128),gridX=480,gridY=h-85;
   if(bins.length){this.text(lab?"Khối minh họa":"Bộ đệm khối · snapshot"+(s.chunkBins.length>128?" · 128 nhóm đầu":""),gridX,gridY-10,sub,11,false,500);
    bins.forEach((b,i)=>this.box(gridX+(i%32)*15,gridY+Math.floor(i/32)*10,12,7,b.restored?"#c8973e":b.verified===b.total?"#14ab96":"#8aa0b533",null,2));
   }
   if(lab && s.layout==="scheduling"){
    this.text(s.caption,430,109,fg,20,true,610);
    this.box(430,122,600,6,grid,null,3);
    this.box(430,122,600*phase,6,"#0ca592",null,3);
    if(s.lessonId==="recovery"){
     for(let i=0;i<32;i++){
      const x=40+i*32;
      this.box(x,h-105,29,29,i<s.done?(i<12&&i%2===0?"#246dda":"#8352cf"):grid,null,6);
      this.text(i+1,x+5,h-84,i<s.done?"white":sub,15,true,28);
      if(i<s.restore)this.box(x,h-74,29,5,"#ef992b",null,2);
     }
    }
   }
   for(const p of (lab?s.flights||[]:this.items)){
    if(!lab&&p.kind!=="disk"&&(["PAUSED","WAITING","FAILED","COMPLETED","CANCELLED","RECOVERY"].includes(s.state)||sources.some(q=>q.endpoint===p.source&&q.error&&p.kind!=="error")))continue;
    let start,end,color="#10bba7";
    if(p.kind==="disk"){start={x:1100,y:this.compact?343:458};end={x:rx+125,y:this.compact?306:392};color="#dda84a";}
    else {const i=sources.findIndex(q=>q.endpoint===p.source);if(i<0)continue;start=this.coords(i);end={x:rx,y:ry};color=sources[i].color||"#3982f6";if(p.kind==="request"){[start,end]=[end,start];}if(p.kind==="error")color="#e56b76";}
    const fraction=p.phase??Math.max(0,Math.min(1,(t-p.born)/p.duration)),u=fraction*fraction*(3-2*fraction);
    let x,y;
    const binIndex=bins.findIndex(b=>p.chunk>=b.from&&p.chunk<b.to);
    if(p.kind==="body"&&p.verified&&binIndex>=0&&fraction>.78){
     const q=(fraction-.78)/.22;x=rx+(gridX+(binIndex%32)*15-rx)*q;y=ry+(gridY+Math.floor(binIndex/32)*10-ry)*q;color="#12b99d";
    }else if(p.kind==="disk"){x=start.x+(end.x-start.x)*u;y=start.y+(end.y-start.y)*u;}
    else{
     const phase=p.kind==="body"&&p.verified&&binIndex>=0?Math.min(1,fraction/.78):fraction,v=phase*phase*(3-2*phase),q=1-v;
     const c1=p.kind==="request"?760:650,c2=p.kind==="request"?650:760;
     x=q*q*q*start.x+3*q*q*v*c1+3*q*v*v*c2+v*v*v*end.x;
     y=q*q*q*start.y+3*q*q*v*start.y+3*q*v*v*end.y+v*v*v*end.y;
    }
    const text=p.count>1?"×"+p.count:lab?(p.label||"THÔNG ĐIỆP"):p.kind==="request"?"GET":p.chunk==null?(p.label||"DATA"):"#"+p.chunk;
    c.font='600 13px "Segoe UI",sans-serif';const width=Math.min(160,Math.max(52,c.measureText(text).width+18));
    if(p.kind!=="disk")x=Math.max(382+width/2,Math.min(rx-width/2-2,x));this.box(x-width/2,y-12,width,26,color,null,7);this.text(text,x-width/2+8,y+6,"#fff",13,true,width-16);
   }
   this.text(s.footer||"Chuyển động là minh họa ứng dụng, không phải các gói TCP.",30,this.compact?465:553,sub,13,false,1300);
   if(!sources.length)this.text("Chưa có nguồn quan sát · thêm nguồn hoặc tìm thiết bị trong LAN",40,185,sub,18,false,900);
  }
  arrowHead(x,y,angle,color){const c=this.ctx;c.save();c.translate(x,y);c.rotate(angle);c.beginPath();c.moveTo(0,0);c.lineTo(-12,-6);c.lineTo(-12,6);c.closePath();c.fillStyle=color;c.fill();c.restore();}
  // Deterministic educational scene. Never called for live or archive events.
  schedule(s,u){
   const k=s.lessonId,i=s.step,a=s.sources;
   s.flights=[];s.caption=s.steps[i].label;
   const send=(j,n,p,kind="body")=>s.flights.push({source:a[j].endpoint,label:kind==="request"?"GET "+n:"#"+n,phase:p,kind,count:1});
   if(k==="recovery"){
    const start=[0,12,12,20,20,20,20,32][i],span=[12,0,8,0,0,0,12,0][i];
    const workers=i===0?2:1,step=Math.floor(u*span/workers);
    s.done=start+workers*step;s.restore=i===5?Math.floor(u*20):i>5?20:0;
    const ca=Math.min(6,Math.ceil(s.done/2));
    a.forEach((p,j)=>{p.status=p.error?"✕ Yêu cầu lỗi":span?"Đang gửi":"Đã phản hồi";p.metricsText=(j?s.done-ca:ca)+" MiB · nguồn "+(j?"B":"A");});
    if(span)for(let j=0;j<workers;j++)send(workers===2?j:1,s.done+j+1,u*span/workers-step);
    s.progress=s.done+"/32 · "+(100*s.done/32).toLocaleString("vi",{maximumFractionDigits:1})+"%";
    s.state=i===7?(u<.55?"VERIFYING":"COMPLETED"):span?"DOWNLOADING":i===4?"CHECKPOINT":s.steps[i].state;
    s.hash=s.state==="COMPLETED"?"✓ SHA-256 hợp lệ · A 6 + B 26 MiB":"Chưa xác minh toàn tệp";
    s.disk="Từ đĩa: "+s.restore+" · vạch cam";
   }else{
    const j=k==="rr"?(i===2?1:0):k==="rarest"?1:i>=3?1:0;
    a.forEach((p,n)=>{p.selected=n===j&&i>0;p.status=k==="rarest"?["Bitmap 101","Bitmap 111","Bitmap 001"][n]:k==="adaptive"?(n?"Nguồn đối chiếu":i>=3?"EWMA 8 → 6,5 MiB/s":"EWMA 8 MiB/s"):p.selected?"Đến lượt":"Chờ lượt";});
    if(k==="rarest")s.caption="K0 × 2     K1 × 1  ← hiếm nhất     K2 × 3";
    if(k==="adaptive"){
     // Educational observations, normalized exactly as SourceMetrics.score.
     const speed=i===4?6.5:8;
     a.forEach((p,n)=>{
      const v=n?5:speed,ms=n?60:i>=3?360:30,busy=n?0:i>=3?3:0;
      const score=.35*v/(v+4)+.15/(1+ms/100)+.20*10/11+.15/(1+busy)+.05+.10;
      p.metricsText=v+" MiB/s · "+ms+" ms · tải "+busy+" · điểm "+score.toFixed(3);
      p.status="Mẫu · 9 thành công, 0 lỗi";
     });
     s.caption=i>=3?"A chậm · mẫu 2 MiB/s → ưu tiên B":"EWMA · phản hồi · độ tin cậy · tải";
     if(i===4)send(1,1,u);
    }
    if(k==="rr"&&i||k==="rarest"&&i===2||k==="adaptive"&&i===2)send(j,k==="rr"?i-1:k==="rarest"?1:0,(u*2)%1,u<.5?"request":"body");
   }
  }
  lessonDiagram(t,theme){
   const u=["off","reduced"].includes(this.motion)?.95:(this.scene.phase||0);
   this.box(30,76,1340*u,5,"#11b7a2",null,2);
   const {fg,sub,card,grid,h}=theme,c=this.ctx,s=this.scene,sequence=s.layout==="sequence",udp=s.layout==="discovery",step=s.steps[s.step];
   this.text("MÔ PHỎNG KIẾN THỨC · PROTOCOL LAB",30,34,"#ae7c27",16,true,1300);this.text(s.title,30,68,fg,23,true,1320);
   const actors=udp?[{x:230,name:"Máy phát hiện R"},{x:750,name:"Thiết bị A"},{x:1180,name:"Thiết bị B"}]:sequence?[{x:280,name:s.lessonId==="jpake"?"Thiết bị ghép nối A":"Client / Receiver R"},{x:1110,name:s.lessonId==="jpake"?"Thiết bị ghép nối B":"Server / Source A"}]:[{x:210,name:"Manifest / khối"},{x:690,name:"Kiểm tra / bitmap"},{x:1190,name:"Tệp đã ghép"}];
   for(const a of actors){this.box(a.x-155,90,310,64,card,grid);this.icon("device",a.x-135,104,"#3982f6",1.5);this.text(a.name,a.x-85,128,fg,19,true,230);}
   if(sequence){
    if(s.lessonId==="tcp"){
     const after=u>=.9;
     this.text(["SYN-SENT","SYN-SENT","ESTABLISHED","ESTABLISHED"][s.step],100,475,fg,17,true,300);
     this.text([after?"SYN-RECEIVED":"LISTEN","SYN-RECEIVED",after?"ESTABLISHED":"SYN-RECEIVED","ESTABLISHED"][s.step],1040,475,fg,17,true,320);
    }
    for(const a of actors){c.beginPath();c.moveTo(a.x,158);c.lineTo(a.x,h-75);c.strokeStyle=grid;c.setLineDash([6,6]);c.stroke();c.setLineDash([]);}
    const first=Math.max(0,s.step-3),visible=s.steps.slice(first,Math.min(s.steps.length,first+5));
    visible.forEach((st,i)=>{const index=first+i,y=190+i*57;if(st.message===false){const reached=index<=s.step,color=reached?"#0fb59f":sub;this.box(350,y-20,690,38,card,color);this.text((reached?"Trạng thái: ":"Đích: ")+st.label,370,y+5,color,18,true,655);return;}const reverse=st.direction!=="reverse",x1=reverse?1110:280,x2=reverse?280:1110,color=index===s.step?"#0fb59f":index<s.step?"#718fb0":grid;
     c.strokeStyle=color;c.lineWidth=index===s.step?3:1.5;c.beginPath();c.moveTo(x1,y);c.lineTo(x2,y);c.stroke();this.arrowHead(x2,y,reverse?Math.PI:0,color);if(st.duplex)this.arrowHead(x1,y,reverse?0:Math.PI,color);this.text((index+1)+". "+st.label,390,y-12,index===s.step?fg:sub,index===s.step?18:15,index===s.step,610);
     if(index===s.step){
      const x=x1+(x2-x1)*u;
      this.box(x-26,y-9,52,22,"#087d73",null,6);this.text(reverse?"←":"→",x-8,y+7,"white",16,true,40);
      if(st.duplex)this.box(x2-(x2-x1)*u-10,y+16,20,6,"#9063df",null,3);
     }
    });
   }else if(udp){
    const y=260;if(step.message!==false)actors.slice(1).forEach((a,i)=>{const reverse=s.step>0,x1=reverse?a.x:230,x2=reverse?230:a.x,color=i?"#9865ee":"#3982f6";c.strokeStyle=color;c.beginPath();c.moveTo(x1,165+i*85);c.lineTo(x2,260+i*85);c.stroke();this.box(x1+(x2-x1)*u-12,156+i*85+95*u,24,18,color,null,6);this.arrowHead(x2,260+i*85,Math.atan2(95,x2-x1),color);this.text(reverse?"UDP response · nonce đối chiếu":"UDP discovery · broadcast minh họa",380,230+i*85,color,17,true,760);});
    this.text(s.step===3?"Danh bạ R   ·   A : 8081   "+(u>.45?"✓ B : 8082":"…")+"   ·   Phát hiện chưa cấp quyền":"Khám phá UDP · endpoint minh họa · chưa ghép nối",150,410,sub,18,false,1100);
    if(s.step===0&&this.motion!=="off"&&this.motion!=="reduced"){const phase=u;c.strokeStyle="#16b8ad";c.globalAlpha=1-phase;c.beginPath();c.arc(230,230,30+phase*130,0,Math.PI*2);c.stroke();c.globalAlpha=1;}
   }else{
    if(s.lessonId==="sha"){
     const rejected=step.state==="REJECTED",valid=step.state==="VERIFIED";
     ["Hash chuẩn từ manifest","Tính SHA-256 tại R",rejected?"✗ Không khớp · loại bỏ":valid?"✓ Khớp · commit khối":s.step===5?"Kiểm tra hash toàn tệp":"Chờ đối chiếu"].forEach((label,i)=>{
      const x=75+i*450,color=i===2?(rejected?"#e56b76":valid?"#12b99d":"#dba340"):"#3982f6";
      this.box(x,215,400,100,card,color);this.icon(i===2?"file":"lock",x+14,242,color,1.7);this.text(label,x+68,270,fg,18,true,315);if(i<2)this.arrowHead(x+432,263,0,color);
     });
     this.box(140,332,1130*u,8,rejected?"#dc5364":"#12b99d",null,4);for(let i=0;i<8;i++)this.box(140+i*145,360,115,35,s.step>=3&&i===0?"#12b99d":rejected&&i===1?"#e56b76":grid,null,6);
     this.text("Ví dụ khối tại R: xanh = hợp lệ; đỏ = bị loại; hash không xác thực danh tính người gửi.",90,435,sub,17,false,1250);
    }else{
     for(let i=0;i<8;i++){const x=100+i*145,y=235+Math.max(0,i/8-u)*65,has=s.step===2?i<=4:s.step===3?i>=2:false,color=has?(s.step===2?"#3982f6":"#9865ee"):grid;this.box(x,y,120,76,card,color,10);this.text("Khối "+i,x+12,y+29,fg,17,true,108);this.text(s.step===2||s.step===3?(has?"Có sẵn":"Chưa có"):"Hash chuẩn",x+12,y+55,sub,14,false,110);}
     this.text(s.step===2?"Availability A: 0,1,2,3,4":s.step===3?"Availability B: 2,3,4,5,6,7":"Manifest: kích thước + SHA-256 từng khối + SHA-256 toàn tệp",80,405,fg,21,true,1260);
    }
   }
   this.text("BƯỚC "+(s.step+1)+" / "+s.steps.length+" · "+step.label,30,h-62,"#0eaa98",21,true,1330);
   let line="",lineY=h-34;for(const word of String(step.detail).split(" ")){if(c.measureText(line+word).width>1250){this.text(line,30,lineY,sub,14,false,1320);line="";lineY+=20;}line+=word+" ";}this.text(line,30,lineY,sub,14,false,1320);
  }
  stats(){return {frames:this.frames,activeMilliseconds:this.elapsed,fps:this.elapsed?1000*this.frames/this.elapsed:null,particles:this.items.length,maxParticles:this.maxItems,grouped:this.grouped,droppedAnimations:this.dropped,rafActive:!!this.id,clockTimerActive:!!this.clockTimer,frozen:!!this.frozenAt};}
 }
 // SessionArchive filters each recording to one job. Do not synthesize a
 // terminal bitmap, source attribution or hashes for missing frames.
 function completed(job,payload){
  const count=payload?.chunks;
  if(!Number.isInteger(count)||count<0)return job;
  return {...job,state:"COMPLETED",completedChunks:count,chunks:count,
   chunkBins:job?.completedChunks===count?job.chunkBins:[],
   pipeline:{outputVerified:payload.sha256Valid===true}};
 }
 return {Engine,paths,completed};
})();
