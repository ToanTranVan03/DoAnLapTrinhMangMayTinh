window.LanLive={healthy:false,lastId:"",epoch:"",reconnects:0,frames:0};
(()=>{
 let stopped=false,controller=null,lastSeen=0,fallbackAt=0,retry=2000,failures=0,historyRefresh=null;
 const live=window.LanLive,badge=document.querySelector("#liveConnection");
 function status(ok,text){live.healthy=ok;badge.textContent=text;badge.className="liveBadge "+(ok?"ok":"warn");if(!ok)LanDashboard.gap();}
 async function snapshot(s){
  if(!Array.isArray(s.jobs))return;
  if(page===4&&latestStatus)s={...s,jobs:s.jobs.map(j=>({...j,events:latestStatus.jobs.find(old=>old.id===j.id)?.events||[]}))};
  if(!s.jobsTruncated||page===0)await refresh(s);LanDashboard.event({type:"SNAPSHOT",epoch:live.epoch,timestamp:s.timestamp||Date.now(),payload:s});window.LanNetwork?.snapshot(s,live.epoch);
  if(page===7&&s.queue?.total<=64)loadQueue({...s.queue,items:(s.queue?.items||[]).map(j=>({...j,message:j.state}))});
  if(page===9)loadPerformance({algorithm:s.settings.scheduler,jobs:s.jobs,sources:s.sources,sourceCap:2});
 }
 async function consume(frame){
  let id="",event="";const data=[];
  frame.split("\n").forEach(line=>{if(line.startsWith("id:"))id=line.slice(3).trim();if(line.startsWith("event:"))event=line.slice(6).trim();if(line.startsWith("data:"))data.push(line.slice(5).trimStart());});
  if(!data.length)return;const e=JSON.parse(data.join("\n"));
  if(e.version!==1||e.type!==event||e.id!==id||!e.epoch||!Number.isFinite(e.timestamp))return;
  if(e.epoch===live.epoch&&live.lastId&&Number(id.split(":").at(-1))<=Number(live.lastId.split(":").at(-1)))return;
  if(live.epoch&&live.epoch!==e.epoch)LanDashboard.gap();
  live.epoch=e.epoch;live.lastId=id;live.frames++;status(true,"SSE · trực tiếp");
  if(e.type==="SNAPSHOT")await snapshot(e.payload);else {LanDashboard.event(e);window.LanNetwork?.event(e);}
  if(e.type==="DEVICE_DIRECTORY_CHANGED"&&page===6)action(null,loadDirectory);
  if(e.type.startsWith("PAIRING")&&page===6)action(null,loadPairing);
  if((e.type==="COMPLETED"||e.type==="TRANSFER_STATE"&&e.payload?.state==="COMPLETED")&&page===8){
   clearTimeout(historyRefresh);historyRefresh=setTimeout(()=>{if(page===8)action(null,loadHistory);},1200);
  }
 }
 async function renewToken(){
  const response=await fetch("/",{cache:"no-store"});if(!response.ok)return;
  const doc=new DOMParser().parseFromString(await response.text(),"text/html"),token=doc.querySelector('meta[name="lan-token"]')?.content;
  if(token)TOKEN=token;
 }
 async function connect(){
  while(!stopped){
   controller=new AbortController();
   try{
    const headers={"X-Lan-Token":TOKEN};if(live.lastId)headers["Last-Event-ID"]=live.lastId;
    const res=await fetch("/api/events",{headers,signal:controller.signal,cache:"no-store"});
    if(res.status===403){await renewToken();throw Error("Session renewed");}
    if(!res.ok||!res.headers.get("Content-Type")?.startsWith("text/event-stream"))throw Error("SSE unavailable");
    const reader=res.body.getReader(),decoder=new TextDecoder();let buffer="";lastSeen=Date.now();
    try{while(!stopped){const result=await reader.read();if(result.done)break;lastSeen=Date.now();buffer+=decoder.decode(result.value,{stream:true}).replace(/\r\n/g,"\n");
      if(buffer.length>300000)throw Error("Frame too large");let at;while((at=buffer.indexOf("\n\n"))>=0){const frame=buffer.slice(0,at);buffer=buffer.slice(at+2);await consume(frame);}}
    }finally{await reader.cancel().catch(()=>{});}
    throw Error("Stream ended");
   }catch(e){if(stopped)break;failures++;live.reconnects++;status(false,"Đang nối lại · polling dự phòng");}
   retry=Math.min(15000,2000*Math.max(1,Math.min(5,failures)));await new Promise(r=>setTimeout(r,retry));
  }
 }
 const timer=setInterval(async()=>{
  if(stopped)return;
  if(live.healthy&&Date.now()-lastSeen>15000){controller?.abort();status(false,"Mất heartbeat · nối lại");}
  if(!live.healthy&&Date.now()-fallbackAt>=5000){
   fallbackAt=Date.now();try{const r=await fetch("/api/dashboard",{headers:{"X-Lan-Token":TOKEN},cache:"no-store"});if(r.ok){
      await snapshot(await r.json());
      if(page===6){await loadPairing();await loadDirectory();}
      if(page===8)await loadHistory();
     }else if(r.status===403)await renewToken();}catch{}
  }else if(live.healthy)failures=0;
 },1000);
 addEventListener("pagehide",()=>{stopped=true;controller?.abort();clearInterval(timer);clearTimeout(historyRefresh);},{once:true});
 document.body.dataset.page=page;connect();
})();
