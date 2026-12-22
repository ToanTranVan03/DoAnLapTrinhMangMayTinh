(()=>{
 const input=document.querySelector("#benchmarkImport");if(!input)return;
 const colors={"round-robin":"#3982f6","rarest-first":"#9865ee","adaptive":"#12b8a6"};
 let dataset=null;
 const tools=document.createElement("div");tools.className="liveTools";
 tools.innerHTML='<label>Chỉ số <select id="benchmarkMetric"><option value="medianSeconds">Thời gian trung vị (s)</option><option value="meanSeconds">Thời gian trung bình (s)</option><option value="meanGoodput">Goodput trung bình (B/s)</option><option value="retryRequests">Retry</option><option value="failoverAttempts">Failover</option><option value="cpu">CPU</option><option value="rss">RAM</option></select></label><label>Kịch bản <select id="benchmarkCase"><option value="">Tất cả</option></select></label>';
 document.querySelector("#benchmarkChart").before(tools);
 const detail=document.createElement("div");detail.id="benchmarkDetails";document.querySelector("#benchmarkChart").after(detail);
 function render(){
  if(!dataset)return;const metric=document.querySelector("#benchmarkMetric").value,scenario=document.querySelector("#benchmarkCase").value;
  const rows=dataset.summary.filter(r=>!scenario||r.scenario===scenario),cases=[...new Set(rows.map(r=>r.scenario))],algorithms=["round-robin","rarest-first","adaptive"];
  const measuredRows=rows.filter(r=>typeof r[metric]==="number"&&Number.isFinite(r[metric])),max=Math.max(1,...measuredRows.map(r=>r[metric]));
  let svg='<svg class="benchmarkSvg" viewBox="0 0 940 300" role="img" aria-label="So sánh ba thuật toán theo nhóm kịch bản">';
  const group=840/Math.max(1,cases.length),numbered=cases.some(c=>c.length*7>group-12);
  for(let i=0;i<cases.length;i++){
   const c=cases[i],values=rows.filter(r=>r.scenario===c&&Number.isFinite(r[metric])),best=metric.endsWith("Seconds")&&values.length?Math.min(...values.map(r=>r[metric])):null;
   algorithms.forEach((algorithm,k)=>{const r=rows.find(r=>r.scenario===c&&r.algorithm===algorithm),v=r?.[metric],x=70+i*group+k*group/4,w=Math.max(3,group/4-3);
    if(typeof v!=="number"||!Number.isFinite(v)){svg+='<text x="'+x+'" y="240" transform="rotate(-90 '+x+' 240)">Không có dữ liệu</text>';return;}
    const h=200*v/max;svg+='<rect data-scenario="'+esc(c)+'" x="'+x+'" y="'+(240-h)+'" width="'+w+'" height="'+Math.max(1,h)+'" fill="'+colors[algorithm]+'" stroke="'+(best===v?"currentColor":"none")+'" stroke-width="2"><title>'+esc(c+" · "+algorithm+" · "+metric+": "+v+" · runs: "+r.runs)+'</title></rect>';
   });
   svg+='<g aria-label="'+esc(c)+'"><title>'+esc(c)+'</title><text x="'+(70+i*group)+'" y="262">'+esc(numbered?String(i+1):c)+'</text></g>';
  }
  svg+='<text x="0" y="45">'+esc(metric==="meanGoodput"?size(max)+"/s":max.toFixed(2))+'</text><text x="25" y="242">0</text></svg>';
  document.querySelector("#benchmarkChart").innerHTML=svg+(numbered?'<p class="muted">Nhãn 1–'+cases.length+' tương ứng kịch bản trong bảng; rê chuột hoặc lọc để xem tên đầy đủ.</p>':'')+'<p>'+algorithms.map(k=>'<span style="color:'+colors[k]+'">'+k+'</span>').join(" · ")+'</p><p class="muted">Viền đậm: thời gian nhỏ nhất trong nhóm, không phải kết luận Adaptive luôn tốt nhất. Chỉ số thiếu không được thay bằng 0.</p>';
  detail.innerHTML='<div class="tableScroll"><table><thead><tr><th>Kịch bản</th><th>Thuật toán</th><th>Lần chạy</th><th>Mean (s)</th><th>Median (s)</th><th>Min–Max (s)</th><th>SD (s)</th></tr></thead><tbody>'+rows.map(r=>'<tr><td>'+esc((numbered?String(cases.indexOf(r.scenario)+1)+'. ':'')+r.scenario)+'</td><td>'+esc(r.algorithm)+'</td><td>'+esc(r.runs??"Không có dữ liệu")+'</td>'+["meanSeconds","medianSeconds"].map(k=>'<td>'+(Number.isFinite(r[k])?r[k].toFixed(3):"Không có dữ liệu")+'</td>').join("")+'<td>'+(Number.isFinite(r.minSeconds)?r.minSeconds.toFixed(3):"Không có dữ liệu")+"–"+(Number.isFinite(r.maxSeconds)?r.maxSeconds.toFixed(3):"Không có dữ liệu")+'</td><td>'+(Number.isFinite(r.stddevSeconds)?r.stddevSeconds.toFixed(3):"Không có dữ liệu")+'</td></tr>').join("")+'</tbody></table></div>';
 }
 input.onchange=async e=>{try{
  const file=e.target.files[0];if(!file)return;if(file.size>8*1024*1024)throw Error("Tệp số liệu quá lớn (tối đa 8 MiB)");
  const data=JSON.parse(await file.text());if(!Array.isArray(data.summary)||data.summary.length>1000)throw Error("Cần summary thực nghiệm hữu hạn");dataset=data;
  document.querySelector("#benchmarkContext").textContent=(data.scope||"Chưa khai báo phạm vi")+" · JAR đã đo: "+(data.jarSha256||"chưa có fingerprint")+" · Số liệu nhập, KHÔNG phải phép đo JAR đang chạy";
  document.querySelector("#benchmarkCase").innerHTML='<option value="">Tất cả</option>'+[...new Set(data.summary.map(r=>r.scenario))].sort().map(c=>'<option>'+esc(c)+'</option>').join("");render();
 }catch(err){notice(err.message,true);}};
 tools.onchange=render;document.querySelector("#benchmarkChart").onclick=e=>{const scenario=e.target.dataset.scenario;if(scenario){document.querySelector("#benchmarkCase").value=scenario;render();}};
})();
