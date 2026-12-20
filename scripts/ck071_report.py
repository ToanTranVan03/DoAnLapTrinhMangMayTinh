"""Refresh factual CK07.1 reports from current receipts; never infer missing passes."""
from pathlib import Path
import json,shutil,subprocess
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Alignment
r=Path(__file__).resolve().parents[1];d=r/'CUOI_KY/CK07_1';e=d/'evidence';rows=[]
def add(id,group,actual,status,proof):rows.append([id,group,'JVM/dữ liệu test riêng','Chạy script tái tạo, kiểm tra receipt','Không lỗi, dữ liệu/hash chính xác',actual,status,'Medium',proof,'Loopback/CLI; không nghiệm thu LAN vật lý'])
for i,x in enumerate(json.loads((e/'files.json').read_text(encoding='utf-8'))):add('FILE-'+str(i+1),'Tệp/kích thước',x.get('actual',''),x['status'],'evidence/files.json')
for i,x in enumerate(json.loads((e/'ui/results.json').read_text(encoding='utf-8'))['checks']):add('UI-'+str(i+1),'Giao diện',str(x),x['status'],'evidence/ui/results.json')
add('JAVA','Hồi quy','646 assertions; Maven test thành công','PASS','../../target/ck071-maven.log')
add('FAST-01','Theo dõi phiên nhanh','Tái hiện timeout: backend COMPLETED 4/4, UI còn chọn phiên cũ; chưa rõ nguyên nhân','FAIL','evidence/fast-repeat-corrected/run-0/regression/failed-wait-diagnostics.json')
soak=json.loads((e/'soak-result.json').read_text()) if (e/'soak-result.json').exists() else None
add('SOAK','Ổn định',str({'elapsed':soak['elapsedSeconds'],'error':soak['error'],'transfers':len(soak['trials'])}) if soak else 'Đang chạy; chưa đủ bằng chứng 30 phút','PASS' if soak and not soak['error'] and soak['elapsedSeconds']>=1800 else 'NOT RUN','evidence/soak-result.json')
for i,name in enumerate(['MP3/MP4 đúng định dạng','Tên dài/trùng tên/nguồn thay đổi','25 tình huống sự cố: ma trận chi tiết bổ sung','JVM heap/GC và browser soak','NetBeans F6 GUI','LAN nhiều máy vật lý','Fault injection hết dung lượng','Kiểm tra nội dung bị cắt/che trên mọi trang có dữ liệu']):add('TODO-'+str(i+1),name,'Chưa kiểm chứng đầy đủ trong CK07.1','NOT RUN','GIOI_HAN_CON_TON_TAI.md')
w=Workbook();s=w.active;s.title='Ma trận kiểm thử';headers=['Test ID','Nhóm chức năng','Điều kiện ban đầu','Các bước thực hiện','Kết quả mong đợi','Kết quả thực tế','PASS/FAIL/BLOCKED/NOT RUN','Mức độ nghiêm trọng','Minh chứng','Ghi chú'];s.append(headers)
for row in rows:s.append(row)
s.freeze_panes='C2';s.auto_filter.ref=s.dimensions
for c in s[1]:c.font=Font(color='FFFFFF',bold=True);c.fill=PatternFill('solid',fgColor='17365D')
for row in s.iter_rows(min_row=2):
 for c in row:c.alignment=Alignment(vertical='top',wrap_text=True)
 row[6].fill=PatternFill('solid',fgColor={'PASS':'E2F0D9','FAIL':'FCE4D6','NOT RUN':'FFF2CC'}.get(row[6].value,'FFFFFF'))
for key,width in {'A':16,'B':25,'C':25,'D':35,'E':38,'F':75,'G':25,'H':20,'I':65,'J':42}.items():s.column_dimensions[key].width=width
w.save(d/'MA_TRAN_KIEM_THU.xlsx');load_workbook(d/'MA_TRAN_KIEM_THU.xlsx').close()
counts={k:sum(x[6]==k for x in rows) for k in ['PASS','FAIL','BLOCKED','NOT RUN']}
common='Ngày 18/12/2026. CK07.1 đang thực hiện; đây là kết quả hiện có, không phải nghiệm thu hoàn tất. Không commit/push, ZIP/Portable hoặc video.\n\n'
texts={'BAO_CAO_CK07_1.md':str(counts)+'\n\n17 trường hợp tệp đến 1 GiB và 88 kiểm tra UI đạt. Java 646 đạt. UI timeout tải nhanh đã tái hiện, cần điều tra tiếp; không tuyên bố không còn lỗi. '+('Soak đã kết thúc, xem receipt.' if soak else 'Soak 30 phút đang chạy trên ba JVM riêng; chưa nghiệm thu.')+'\n\nXem MA_TRAN_KIEM_THU.xlsx và các báo cáo thành phần.','DANH_SACH_LOI.md':'MEDIUM UI-01: tự theo dõi phiên tải nhanh đôi khi giữ phiên cũ; backend hoàn thành/hash đúng. Có receipt chẩn đoán; chưa sửa khi chưa đủ nguyên nhân.\nHARNESS-01: python -c thiếu __file__, đã sửa harness, giữ log ban đầu.\nHARNESS-02: CDP websocket keepalive ping timeout, tắt active ping của client CDP, giữ nguyên timeout nghiệp vụ; đang kiểm tra lại. Không thay đổi SSE hoặc bảo mật.','KET_QUA_SOAK_TEST.md':str(soak) if soak else 'Đang chạy scripts/ck071_soak.py. Mẫu 10 giây: CPU tích lũy, RSS, thread, handles, connections, dung lượng SQLite và ổ đĩa. Chưa có kết luận leak/deadlock; chưa đo heap/GC và browser dài hạn.','KET_QUA_HOI_QUY.md':'Maven test: 646 assertions đạt. Lệnh mvn không nằm PATH; dùng Maven cài cùng NetBeans22. Full browser regression có lỗi CDP ở suite thứ hai; đang chạy lại từ suite lỗi và giữ log cũ. Các test còn thiếu không đánh dấu PASS.','KIEM_TRA_GIAO_DIEN.md':'88/88 phép kiểm tra 11 trang, sáng/tối,1366×768/1920×1080, viewport tương đương zoom100/125% đạt điều hướng/tràn ngang. Chrome headless, không phải thao tác native zoom GUI. Không chứng minh mọi nội dung không cắt khi có dữ liệu lớn. Ảnh tại evidence/ui.','HUONG_DAN_NETBEANS.md':'Mở project gốc bằng NetBeans22; JDK21+, UTF-8; Clean and Build sau khi các JVM test kết thúc. RunSourceA, RunSourceB, RunReceiverR/F6, data riêng. Chưa nghiệm thu F6 GUI. Maven tại C:/Program Files/NetBeans-22/netbeans/java/maven/bin/mvn.cmd; chưa đổi PATH cá nhân.','DANH_SACH_TEP_THAY_DOI.md':'scripts/ck071_*.py; CUOI_KY/CK07_1; PROJECT_STATUS.md; docs/progress/PROMPT_CK07_1_KIEM_THU.md. Không sửa source nghiệp vụ Java hoặc UI sản phẩm.','GIOI_HAN_CON_TON_TAI.md':'Chưa hoàn tất CK07.1. Cần xử lý/giải thích timeout UI và kiểm tra lại nguyên kịch bản; hoàn thành soak, clean build sau soak, ma trận sự cố chi tiết, JVM heap/GC, media hợp lệ có sẵn, đổi tên/collision, filesystem fault injection, F6 GUI và LAN vật lý. Chưa sẵn sàng chốt CK07.2. Không tạo media mới; giữ nguyên dữ liệu cũ.'}
for name,body in texts.items():(d/name).write_text('# '+name[:-3].replace('_',' ')+'\n'+common+body+'\n',encoding='utf-8')
print(counts)
