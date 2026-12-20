/* Sidebar presentation only. Route IDs, transfer state and the SSE lifecycle belong to existing code. */
window.LanSidebar=(()=>{
 const key="lan.sidebar.v1",groups=[{id:"overview",name:"Tổng quan",pages:[0]},{id:"transfer",name:"Truyền dữ liệu",pages:[1,7,8,3]},{id:"network",name:"Quản lý mạng",pages:[6,2]},{id:"monitor",name:"Giám sát & Phân tích",pages:[9,4,10]},{id:"system",name:"Hệ thống",pages:[5]}];
 let nav,fold,aside,active=0,compactPreference=null,identityName="Thiết bị",identityHost=location.host,connectionState=null;
 const expanded=Object.fromEntries(groups.map(g=>[g.id,true])),media=matchMedia("(max-width:1150px)");
 try{const s=JSON.parse(localStorage.getItem(key)||"{}");if(typeof s.compact==="boolean")compactPreference=s.compact;for(const g of groups)if(typeof s.groups?.[g.id]==="boolean")expanded[g.id]=s.groups[g.id];}catch{}
 function save(){try{localStorage.setItem(key,JSON.stringify({compact:compactPreference,groups:expanded}));}catch{}}
 function compact(){return compactPreference===null?media.matches:compactPreference;}
 function apply(){
  const small=compact();document.body.dataset.sidebarCompact=String(small);document.body.classList.toggle("slim",small);document.body.classList.toggle("wide",!small);
  fold.setAttribute("aria-expanded",String(!small));fold.setAttribute("aria-label",small?"Mở rộng sidebar":"Thu gọn sidebar");fold.title=fold.getAttribute("aria-label");fold.querySelector("span").textContent=small?"Mở rộng":"Thu gọn";
  for(const g of groups){const panel=document.getElementById("nav-"+g.id+"-items"),toggle=nav.querySelector('[data-nav-group="'+g.id+'"]');panel.hidden=!small&&!expanded[g.id];if(toggle){toggle.setAttribute("aria-expanded",String(expanded[g.id]));toggle.closest("section").classList.toggle("group-closed",!expanded[g.id]);}}
 }
 function setGroup(id,value){if(!Object.hasOwn(expanded,id))return;expanded[id]=value;save();apply();}
 function select(page){active=Number(page);const group=groups.find(g=>g.pages.includes(active));if(group&&!expanded[group.id]){expanded[group.id]=true;save();}for(const g of groups)nav.querySelector('[data-group="'+g.id+'"]').classList.toggle("has-active",g===group);for(const b of nav.querySelectorAll('[data-go]')){if(Number(b.dataset.go)===active)b.setAttribute("aria-current","page");else b.removeAttribute("aria-current");}apply();}
 function toggleSidebar(){compactPreference=!compact();save();apply();}
 function connection(value){connectionState=value;paintIdentity();}
 function identity(name,host,value=true){if(name)identityName=name;if(host)identityHost=host;connectionState=value;paintIdentity();}
 function paintIdentity(){const el=document.getElementById("node");if(!el)return;if(!el.querySelector('.sidebar-state')){el.replaceChildren();for(const [tag,cls] of [["b","sidebar-state"],["span","sidebar-device"],["span","sidebar-address"]]){const n=document.createElement(tag);n.className=cls;el.append(n);}}
  const status=connectionState===null?"Đang kết nối…":connectionState?"Đã kết nối":"Mất kết nối quản trị";
  el.dataset.connected=connectionState===null?"pending":connectionState?"online":"offline";el.querySelector('.sidebar-state').textContent=status;el.querySelector('.sidebar-device').textContent=identityName;el.querySelector('.sidebar-address').textContent=identityHost;el.title=status+" · "+identityName+" · "+identityHost;el.setAttribute("aria-label",el.title);
 }
 function mount(){
  nav=document.getElementById("nav");aside=document.getElementById("appSidebar");fold=document.getElementById("fold");if(nav.dataset.grouped)return;nav.dataset.grouped="true";
  const items=new Map([...nav.querySelectorAll('[data-go]')].map(b=>[Number(b.dataset.go),b]));const fragment=document.createDocumentFragment();
  for(const g of groups){const section=document.createElement("section");section.className="nav-group";section.dataset.group=g.id;section.setAttribute("aria-label",g.name);const heading=document.createElement("h2");heading.className="nav-group-title";
   if(g.pages.length>1){const button=document.createElement("button");button.type="button";button.className="nav-group-toggle";button.dataset.navGroup=g.id;button.setAttribute("aria-controls","nav-"+g.id+"-items");const text=document.createElement("span");text.textContent=g.name;button.append(text);button.insertAdjacentHTML("beforeend",'<svg class="nav-chevron" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="m4 6 4 4 4-4"/></svg>');heading.append(button);}else heading.textContent=g.name;
   const panel=document.createElement("div");panel.className="nav-items";panel.id="nav-"+g.id+"-items";for(const id of g.pages){const b=items.get(id);b.type="button";b.classList.add("nav-link");b.querySelector("span").classList.add("nav-label");b.setAttribute("aria-label",b.title);b.querySelector("svg")?.setAttribute("aria-hidden","true");panel.append(b);}section.append(heading,panel);fragment.append(section);
  }
  nav.replaceChildren(fragment);document.body.classList.add("sidebar-ready");fold.setAttribute("aria-controls","nav");
  nav.addEventListener("click",e=>{const b=e.target.closest('[data-nav-group]');if(b)setGroup(b.dataset.navGroup,!expanded[b.dataset.navGroup]);});
  nav.addEventListener("keydown",e=>{const b=e.target.closest("button");if(!b)return;const visible=[...nav.querySelectorAll("button")].filter(x=>x.getClientRects().length);let index=visible.indexOf(b);if(["ArrowDown","ArrowUp","Home","End"].includes(e.key)){e.preventDefault();index=e.key==="Home"?0:e.key==="End"?visible.length-1:(index+(e.key==="ArrowDown"?1:-1)+visible.length)%visible.length;visible[index]?.focus();}
   if(!compact()&&["ArrowLeft","ArrowRight"].includes(e.key)){const group=b.closest('[data-group]'),toggle=group.querySelector('[data-nav-group]');if(toggle){e.preventDefault();setGroup(group.dataset.group,e.key==="ArrowRight");toggle.focus();}}});
  media.addEventListener("change",apply);select(active);paintIdentity();
 }
 return {mount,select,toggleSidebar,identity,connection,state:()=>({compact:compact(),groups:{...expanded},active})};
})();
