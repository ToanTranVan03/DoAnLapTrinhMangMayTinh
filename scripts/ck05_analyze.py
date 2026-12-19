"""Charts and factual Markdown from retained measurements only."""
from pathlib import Path
import json,csv,statistics
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/"CUOI_KY/CK05/evidence/benchmark"
def main():
 d=json.loads((OUT/"results.json").read_text(encoding="utf8"));rows=[r for r in d["rows"] if not r["warmup"]];ss=d["summary"]
 cols=["scenario","algorithm","iteration","success","seconds","throughputBytesPerSecond","goodputBytesPerSecond","retryBytes","validChunks","errorRate","retryRequests","failoverAttempts","cpuSecondsReceiver","peakRssReceiver","diskBytes","observedMaxSourceActiveTasks","error"]
 with (OUT/"runs.csv").open("w",newline="",encoding="utf-8-sig") as f:
  w=csv.DictWriter(f,fieldnames=cols,extrasaction="ignore");w.writeheader();w.writerows(rows)
 for filename,keys,items in [
  ("source-observations.csv",["scenario","algorithm","iteration","endpoint","requests","injectedFaults","maxActiveHandlerSections","completedBodies","sentBodyBytes","recoverySeconds"],[(r,v) for r in rows for v in r.get("sources",[])]),
  ("sha256.csv",["scenario","algorithm","iteration","id","actual","match"],[(r,v) for r in rows for v in r.get("hashes",[])]),
  ("timeseries.csv",["scenario","algorithm","iteration","t","received","throughput","goodput","sourceActiveTasks"],[(r,v) for r in rows for v in r.get("metricSamples",[])])]:
  with (OUT/filename).open("w",newline="",encoding="utf-8-sig") as f:
   w=csv.DictWriter(f,fieldnames=keys,extrasaction="ignore");w.writeheader()
   for parent,child in items:
    value={k:parent[k] for k in ["scenario","algorithm","iteration"]};value.update(child)
    if "sourceActiveTasks" in value:value["sourceActiveTasks"]=json.dumps(value["sourceActiveTasks"],sort_keys=True)
    w.writerow(value)
 algs=["round-robin","rarest-first","adaptive"];colors=["#3276c2","#8b5cc8","#008d80"];scenarios=sorted({r["scenario"] for r in rows})
 fig,ax=plt.subplots(figsize=(13,5))
 for k,(a,c) in enumerate(zip(algs,colors)):
  pts=[next(s for s in ss if s["scenario"]==b and s["algorithm"]==a) for b in scenarios]
  ax.bar([i+(k-1)*.25 for i in range(len(scenarios))],[p["meanSeconds"] for p in pts],yerr=[p["stddevSeconds"] or 0 for p in pts],width=.24,label=a,color=c,capsize=2)
 ax.set_xticks(range(len(scenarios)),scenarios);ax.set_ylabel("Seconds: mean and sample SD");ax.set_title("CK05: 5 runs per case, isolated HTTP loopback");ax.legend();ax.grid(axis="y",alpha=.2);fig.tight_layout();fig.savefig(OUT/"01_completion.png",dpi=160);plt.close(fig)
 fig,axes=plt.subplots(1,2,figsize=(13,4))
 for a,c in zip(algs,colors):
  selected=[r for r in rows if r["algorithm"]==a and r["success"]]
  axes[0].scatter([r["seconds"] for r in selected],[r["peakRssReceiver"]/1048576 for r in selected],label=a,color=c,alpha=.6)
  axes[1].plot(scenarios,[statistics.mean([r["goodputBytesPerSecond"]/1048576 for r in selected if r["scenario"]==b]) for b in scenarios],marker="o",label=a,color=c)
 axes[0].set(xlabel="Seconds",ylabel="Peak receiver RSS MiB");axes[1].set(xlabel="Case",ylabel="Goodput MiB/s")
 for ax in axes:ax.grid(alpha=.2);ax.legend(fontsize=8)
 fig.tight_layout();fig.savefig(OUT/"02_resource_goodput.png",dpi=160);plt.close(fig)
 text=["# CK05 — Kết quả benchmark thực tế","Ngày 18/12/2026.","","Phạm vi: "+d["scope"],"","Seed "+str(d["seed"])+". JAR SHA-256: "+d["jarSha256"],"",f"**{sum(r['success'] for r in rows)}/{len(rows)} lượt thành công**, ngoài 3 warmup. Mean/median tính lượt thành công, không xóa lượt lỗi khỏi raw JSONL.","","| Ca | RR median (s) | Rarest median (s) | Adaptive median (s) | Adaptive so RR | Lỗi RR/RF/A |","|---|---:|---:|---:|---:|---|"]
 wins=[];loss=[]
 for b in scenarios:
  v=[next(s for s in ss if s["scenario"]==b and s["algorithm"]==a) for a in algs];rr,rf,ad=[x["medianSeconds"] for x in v];pct=100*(rr-ad)/rr
  (wins if pct>0 else loss).append(b)
  text.append(f"| {b} | {rr:.3f} | {rf:.3f} | {ad:.3f} | {pct:+.1f}% | "+"/".join(str(x["failed"]) for x in v)+" |")
 text+=["","Dấu dương nghĩa median Adaptive nhanh hơn RR. Dấu âm là chậm hơn; không suy nguyên nhân chỉ từ tổng thời gian.","","## Điều kiện","- 8 MiB, chunk1MiB; B08 bốn tệp2MiB+1byte. 4worker/file, source cap2/node; cap1/file/source khi nhiều file. Không giới hạn trừ B09=2048KiB/s.","- Mỗi lượt receiver JVM, checkpoint/kho mới. Cùng nội dung/hash, nguồn, giới hạn, HTTP auth. Warmup làm nóng OS/fixture, không phải JIT của cùng JVM.","- Xáo150 lượt theo seed. Không chạy hồi quy nặng cùng ma trận cuối; không có CPU/network isolation cấp OS.","- B06 bitmap khác nhau thật nên Rarest đổi thứ tự khối; các ca khác index order. Adaptive completion-driven, RR/Rarest giữ batch. So sánh toàn bộ cách điều phối, không riêng công thức điểm.","- B04/05/10 tạo HTTP503 ở chunk endpoint; metadata vẫn sống. Không phải mất điện/rút cáp. B05 A trở lại sau1,2s; B10 cả hai503 trong0,7s rồi A trở lại.","- recoverySeconds là từ lỗi đầu đến khi nguồn emulator ghi xong body thành công đầu, không phải SLA LAN.","- Delay/rate chi tiết trong results.json/config và script benchmark. Rate emulator áp dụng từng response body, không mô phỏng trần NIC tổng hợp của máy nguồn.","","## Nhận xét","Adaptive thắng median: "+", ".join(wins)+".","Adaptive không thắng median: "+(", ".join(loss) or "không có trong ma trận này")+".","Chi phí lấy mẫu, chấm điểm và lease có thể bất lợi khi nguồn tương đương/tệp nhỏ; chưa profile riêng nên không quy mọi chênh lệch cho overhead. Xem cả độ lệch chuẩn và từng lượt.","SourcePool cap2 được đối chiếu bằng activeTasks ở receiver; maxActiveHandlerSections tại emulator gồm cả sleep sau byte cuối và giai đoạn thu hồi handler, nên có thể lớn hơn2 mà không đồng nghĩa receiver vượt lease. ","Rate là trần, tốc độ thực có thể thấp hơn. CPU/RSS chỉ receiver, không gồm Python nguồn. diskBytes là dung lượng kho cuối lượt, không phải tổng write amplification.","","## Giữ dữ liệu bất lợi","150 lượt đầu nằm evidence/benchmark_initial; sau sửa token bucket và chia suất theo file đã chạy lại150 lượt, không gộp phiên bản vào cùng thống kê.","Lượt đo cap nối tiếp bị dừng sau70 dòng (69PASS,1FAIL phép đo B08) giữ tại evidence/benchmark_nonatomic_observer; đã sửa API/UI/observer dùng snapshot nguồn toàn node dưới khóa và chạy lại đủ150. ","CK02 lần đầu bị nhiễu discovery do chạy cùng UI; chạy lại riêng thành công. Bài bandwidth ban đầu dùng nhầm trường recoveredChunks; sửa dùng chunkBins.restored và giữ log diagnostics. Không tính lỗi công cụ thành lỗi truyền dữ liệu.","","## Dữ liệu","[CSV tổng hợp](evidence/benchmark/summary.csv) · [CSV từng lượt](evidence/benchmark/runs.csv) · [Nguồn](evidence/benchmark/source-observations.csv) · [SHA-256](evidence/benchmark/sha256.csv) · [Chuỗi thời gian](evidence/benchmark/timeseries.csv) · [JSON](evidence/benchmark/results.json) · [JSONL](evidence/benchmark/runs.jsonl)","![Thời gian](evidence/benchmark/01_completion.png)","![Tài nguyên](evidence/benchmark/02_resource_goodput.png)"]
 (ROOT/"CUOI_KY/CK05/KET_QUA_BENCHMARK.md").write_text("\n".join(text),encoding="utf8")
 print("ANALYZED",len(rows))
if __name__=="__main__":main()
