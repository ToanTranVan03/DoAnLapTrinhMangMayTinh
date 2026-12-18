window.LanCharts=(()=>{
 const palette=["#3982f6","#9865ee","#f39a37","#12b8a6","#ef6791","#4ba9bb","#b3a137"];
 const colors=new Map();
 const source=p=>{if(!colors.has(p)){if(colors.size>=128)colors.delete(colors.keys().next().value);colors.set(p,palette[colors.size%palette.length]);}return colors.get(p)};
 function chart(target,points,keys,format=v=>size(v)+"/s"){
  const el=document.querySelector(target);if(!el)return;
  const max=Math.max(1,...points.flatMap(p=>keys.map(k=>Number.isFinite(p[k.key])?p[k.key]:0)));
  const start=points[0]?.t||Date.now(),end=Math.max(start+1000,points.at(-1)?.t||start);
  let html='<svg class="liveChart" viewBox="0 0 600 190" role="img" aria-label="Biểu đồ tốc độ theo thời gian">';
  [0,.5,1].forEach(f=>{const y=150-130*f;html+='<line x1="65" y1="'+y+'" x2="590" y2="'+y+'" stroke="currentColor" opacity=".1"/><text x="0" y="'+(y+4)+'">'+esc(format(max*f))+'</text>';});
  keys.forEach(k=>{let paths=[],path="",last=0;for(const p of points){if(p[k.key]==null||last&&p.t-last>2800){if(path)paths.push(path);path="";}if(p[k.key]!=null){const x=65+525*(p.t-start)/(end-start),y=150-130*p[k.key]/max;path+=(path?" L":"M")+x.toFixed(1)+","+y.toFixed(1);}last=p.t;}if(path)paths.push(path);
   paths.forEach(d=>html+='<path d="'+d+'" fill="none" stroke="'+k.color+'" stroke-width="2.5"/>');
   for(const p of points.filter((_,i)=>i%Math.max(1,Math.floor(points.length/12))===0)){if(p[k.key]==null)continue;html+='<circle cx="'+(65+525*(p.t-start)/(end-start))+'" cy="'+(150-130*p[k.key]/max)+'" r="4" fill="'+k.color+'" opacity=".3"><title>'+esc(new Date(p.t).toLocaleTimeString()+" · "+k.label+": "+format(p[k.key]))+'</title></circle>';}
  });
  html+='<text x="65" y="178">'+esc(new Date(start).toLocaleTimeString())+'</text><text x="500" y="178">'+esc(new Date(end).toLocaleTimeString())+'</text></svg>';
  html+='<div class="chunkLegend">'+keys.map(k=>'<span style="color:'+k.color+'">'+esc(k.label)+'</span>').join(" · ")+'</div>';el.innerHTML=html;
 }
 return {chart,source};
})();
