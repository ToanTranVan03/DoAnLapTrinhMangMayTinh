// Synthetic unit fixtures in an isolated VM, never injected into the running Live page.
const fs=require("fs"),vm=require("vm"),path=require("path"),assert=require("assert");
const root=path.resolve(__dirname,".."),base=path.join(root,"src/main/resources/web/assets");
let checks=[],labels=[],uid=0,apiCalls=0;const timers=new Map(),frames=new Map(),elements=new Map();
function check(name,ok){assert(ok,name);checks.push(name);console.log("PASS "+name);}
const context2d=new Proxy({fillText:s=>labels.push(String(s)),measureText:s=>({width:String(s).length*7})},{get:(o,k)=>k in o?o[k]:(()=>{}),set:(o,k,v)=>(o[k]=v,true)});
const element=()=>({value:"",innerHTML:"",textContent:"",hidden:false,checked:true,dataset:{},width:1400,height:580,getContext:()=>context2d});
const body={classList:{contains:()=>false,remove(){},toggle(){}},dataset:{}};
const world={console,performance:{now:()=>1000},Date,Map,Set,Math,Number,Array,String,Object,JSON,URL,Path2D:class{},location:{host:"unit.test"},
 document:{hidden:false,body,querySelector:s=>{if(!elements.has(s))elements.set(s,element());return elements.get(s)},addEventListener(){},removeEventListener(){}},
 MutationObserver:class{observe(){}disconnect(){}},matchMedia:()=>({matches:false,addEventListener(){},removeEventListener(){}}),
 requestAnimationFrame:f=>{frames.set(++uid,f);return uid},cancelAnimationFrame:i=>frames.delete(i),
 setTimeout:f=>{timers.set(++uid,f);return uid},clearTimeout:i=>timers.delete(i),
 addEventListener(){},size:n=>String(n),esc:s=>String(s),api:()=>{apiCalls++;throw Error("Unit must not call API")},action:(_,f)=>f(),LanReplay:{activate(){},render(){}},LanCharts:{source:()=>"#3982f6"}};
world.window=world;vm.createContext(world);
for(const file of ["animation/lessons.js","animation/engine.js","pages/network.js"])vm.runInContext(fs.readFileSync(path.join(base,file),"utf8"),world,{filename:file});
const engine=new world.LanAnimation.Engine(element());engine.setVisible(true);
for(let i=0;i<300;i++)engine.emit("body","unit-source-"+i,i);
check("particle buffer bounded at 48",engine.items.length===48);
check("overflow drops visuals, not business state",engine.stats().droppedAnimations===252);
engine.clear();for(let i=0;i<100;i++)engine.emit("body","unit-source",i);
check("high-rate source events grouped",engine.items.length<=2&&engine.stats().grouped>=98);
engine.verified("unit-source",0);check("verification only marks matching particle",engine.items[0].verified===true);
engine.reject("unit-source",0);check("rejection removes successful particle",!engine.items.some(p=>p.kind==="body"&&p.chunk===0));
engine.freeze();check("pause cancels RAF while retaining particles",!engine.id&&engine.items.length>0);engine.resume();engine.setMotion("off");check("off clears particles",engine.items.length===0);
engine.setVisible(false);check("off-page releases RAF and timers",!engine.id&&!engine.clockTimer);
engine.playing=true;engine.setVisible(true);
world.clearTimeout(engine.clockTimer);engine.frame(1000);
world.clearTimeout(engine.clockTimer);engine.frame(1200);
check("reduced/off player clock follows elapsed time",engine.elapsed>=200);
engine.playing=false;engine.setVisible(false);
const educational=new world.LanAnimation.Engine(element());educational.setScene({mode:"lab",sources:[{endpoint:"lab:0",name:"unit",color:"#3982f6"}]});educational.setVisible(true);educational.emit("request","lab:0",1,"SYN");frames.delete(educational.id);educational.frame(1001);
check("TCP Lab arrow says SYN, not GET",labels.includes("SYN")&&!labels.includes("GET"));educational.setVisible(false);
const model={jobs:[],peers:[],devices:[],sources:[],pairing:{trustedIds:[],requests:[]},transport:{scheme:"http"},settings:{}};
world.LanNetwork.snapshot(model,"unit-epoch");
world.LanNetwork.event({id:"unit-start:1",epoch:"unit-epoch",timestamp:Date.now(),jobId:"fast-before-snapshot",type:"CHUNK_REQUESTED",payload:{source:"unit",chunk:0}});
check("fast transfer follows real job ID before snapshot",world.LanNetwork.selected()==="fast-before-snapshot");
world.LanNetwork.snapshot(model,"unit-epoch");
check("older in-flight snapshot cannot erase pending fast selection",world.LanNetwork.selected()==="fast-before-snapshot");
const event={id:"unit-epoch:1",epoch:"unit-epoch",timestamp:Date.now(),jobId:"",type:"CHUNK_RECEIVED",payload:{source:"unit",chunk:0}};
world.LanNetwork.event(event);world.LanNetwork.event(event);
check("duplicate event not recounted",world.LanNetwork.stats().receivedEvents===1&&world.LanNetwork.stats().duplicates===1);
world.LanNetwork.snapshot({...model,jobs:[{id:"u",name:"unit",state:"RECOVERY",completedChunks:3,chunks:8,chunkBins:[{from:0,to:8,total:8,verified:3,restored:3}]}]},"unit-epoch");
check("snapshot recovery never becomes network body",world.LanNetwork.stats().receivedEvents===1);
elements.get("#nvMode").onchange({target:{value:"lab"}});
elements.get("#nvScan").onclick({target:elements.get("#nvScan")});check("Lab scan guard prevents API call",apiCalls===0);
for(let i=0;i<12;i++){
 elements.get("#nvLesson").onchange({target:{value:String(i)}});const n=world.LanNetwork.lessons()[i].steps;
 for(let j=1;j<n;j++)elements.get("#nvNext").onclick();
 check("lesson "+i+" forward limit",world.LanNetwork.stats().step===n-1);
 elements.get("#nvNext").onclick();check("lesson "+i+" cannot overflow",world.LanNetwork.stats().step===n-1);
 elements.get("#nvReset").onclick();check("lesson "+i+" reset",world.LanNetwork.stats().step===0);
}
world.LanNetwork.navigate(0);check("leaving network releases render timers",timers.size===0&&frames.size===0);

vm.runInContext(fs.readFileSync(process.env.CK071_NETWORK_FILE||path.join(base,"pages/network.js"),"utf8"),world);
const net=world.LanNetwork;
net.snapshot({jobs:[{id:'previous',state:'DOWNLOADING',chunkBins:[]}],peers:[],transport:{},devices:[],pairing:{}},'test-epoch');
net.event({id:'terminal-old',jobId:'previous',type:'COMPLETED',timestamp:Date.now(),payload:{}});
net.event({id:'new-request',jobId:'new-fast',type:'SOURCE_SELECTED',timestamp:Date.now(),payload:{}});
check('terminal event overrides stale snapshot for auto-follow',net.selected()==='new-fast');
net.event({id:'new-body',jobId:'new-fast',type:'CHUNK_RECEIVED',timestamp:Date.now(),payload:{chunk:0,bytes:1}});
check('body for newly followed job is observed',net.stats().receivedEvents>0);
console.log('SESSION SELECTION REGRESSION PASS');

vm.runInContext(fs.readFileSync(process.env.CK071_NETWORK_FILE||path.join(base,"pages/network.js"),"utf8"),world);
world.LanNetwork.snapshot({jobs:[{id:'old-late',state:'DOWNLOADING',createdAt:1,chunkBins:[]}],peers:[],transport:{},devices:[],pairing:{}},'later-epoch');
world.LanNetwork.event({id:'request-before-terminal',jobId:'new-before-terminal',type:'SOURCE_SELECTED',timestamp:Date.now(),payload:{}});
check('new real request follows before prior terminal snapshot arrives',world.LanNetwork.selected()==='new-before-terminal');
