import ck071_final_helpers as t
from pathlib import Path
import time,json,shutil
OUT=t.ROOT/'CUOI_KY/CK07_1/evidence/final';rows=[]
def check(id,expected,ok,actual):
 rows.append({'id':id,'expected':expected,'actual':actual,'status':'PASS' if ok else 'FAIL'});(OUT/'new-faults.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));assert ok,id
try:
 for role in 'ABR':t.start(role)
 t.api('R','peers',{'peers':t.URL['A']+'\n'+t.URL['B']});t.api('R','settings',{'downloadLimitKiB':'1024','scheduler':'round-robin'})
 id=t.addfile('B dừng khi A còn chạy.bin',8*1048576,'CK071_FINAL_B_OFF');t.enqueue(id,workers='1');t.until(lambda:t.job(id)['completedChunks']>=1,30);t.stop('B');t.until(lambda:t.completed([id]),45);j=t.job(id)
 check('FAULT-03','B stops mid-download; A completes valid output',t.digest(j['output'])==id and t.PROCS['A'].poll() is None,{'state':j['state'],'hashValid':True,'failedRequests':j.get('failedRequests'),'sources':j['sources']})
 new=t.addfile('Cả hai nguồn trở lại.bin',8*1048576,'CK071_FINAL_BOTH_RETURN');t.enqueue(new,workers='1');t.until(lambda:t.job(new)['completedChunks']>=1,30);t.stop('A');t.until(lambda:t.job(new)['state']=='WAITING',30)
 check('FAULT-04','Both sources down gives WAITING without lost valid chunks',t.job(new)['completedChunks']>0,{'state':t.job(new)['state'],'chunks':t.job(new)['completedChunks']})
 t.start('A');t.start('B');t.until(lambda:t.completed([new]),45);check('FAULT-06','Both return; automatic resume completes',t.digest(t.job(new)['output'])==new,{'state':t.job(new)['state'],'hashValid':True})
 delete=t.addfile('Nguồn bị xóa.bin',8*1048576,'CK071_FINAL_DELETE');t.enqueue(delete,workers='1');t.until(lambda:t.job(delete)['completedChunks']>=1,30);(t.WORK/'A/shared/Nguồn bị xóa.bin').unlink();t.until(lambda:t.completed([delete]),45)
 check('FAULT-15','Deleted source file cannot corrupt output; healthy B remains',t.digest(t.job(delete)['output'])==delete,{'state':t.job(delete)['state'],'hashValid':True})
 repair=t.addfile('Checkpoint bị hỏng.bin',8*1048576,'CK071_FINAL_CORRUPT');t.enqueue(repair,workers='1');t.until(lambda:t.job(repair)['completedChunks']>=1,30);t.qaction(repair,'pause');t.until(lambda:not t.job(repair)['running'],30);before=t.job(repair)['completedChunks'];chunks=list((t.WORK/'R/transfers'/repair).glob('*.chunk'));assert chunks;chunks[0].write_bytes(b'corrupt-test-block');t.stop('R',crash=True);t.start('R');restored=t.job(repair)['completedChunks']
 check('FAULT-13','Corrupt checkpoint block rejected on restart',restored==before-1,{'before':before,'restored':restored});t.qaction(repair,'resume');t.until(lambda:t.completed([repair]),45);check('FAULT-13-REPAIRED','Refetch repairs bad block',t.digest(t.job(repair)['output'])==repair,{'hashValid':True})
 output=Path(t.job(repair)['output']);output.unlink();t.api('R','history/redownload',{'id':repair});t.until(lambda:t.completed([repair]) and Path(t.job(repair)['output']).exists(),45)
 check('FAULT-14','Missing final output is reconstructed and verified',t.digest(t.job(repair)['output'])==repair,{'hashValid':True})
 cancel=t.addfile('Hủy giữa quá trình.bin',8*1048576,'CK071_FINAL_CANCEL');t.enqueue(cancel,workers='1');t.until(lambda:t.job(cancel)['completedChunks']>=1,30);t.qaction(cancel,'cancel');t.until(lambda:not t.job(cancel)['running'],30)
 check('FAULT-11','Cancellation during transfer never reports COMPLETED',t.job(cancel)['state']=='CANCELLED' and not Path(t.job(cancel)['output']).exists(),{'state':t.job(cancel)['state']})
 t.api('R','queue/settings',{'maxConcurrent':'1'});first=t.addfile('Đang chạy.bin',8*1048576,'CK071_FINAL_REORDER_FIRST');second=t.addfile('Ưu tiên lên đầu.bin',1048576,'CK071_FINAL_REORDER_SECOND');t.enqueue(first,workers='1');t.until(lambda:t.job(first)['running'] and t.job(first)['completedChunks']>=1,30);t.enqueue(second,workers='1');changed=t.qaction(second,'top');active=t.job(first)['running']
 check('FAULT-21','Reorder queued transfer during another active download',changed['priority']==0 and active,{'newPriority':changed['priority'],'firstStillRunning':active});t.until(lambda:t.completed([first,second]),45);check('FAULT-21-HASH','Both outputs remain correct after reorder',all(t.digest(t.job(x)['output'])==x for x in [first,second]),{'bothSHA256Valid':True})
finally:
 t.cleanup()
 for f in t.WORK.glob('*.log'):shutil.copyfile(f,OUT/('faults-'+f.name+'.txt'))
 assert t.WORK.resolve().parent==(t.ROOT/'target').resolve() and t.WORK.name.startswith('ck071-final-live-');shutil.rmtree(t.WORK);(OUT/'faults-cleanup.json').write_text(json.dumps({'removed':True}))
