import ck0736_run as c
import base64,time,html
from pathlib import Path
h=c.harness('screenshot-index',34030)
try:
 h.U['R']='http://127.0.0.1:32231';h.openui();h.size(1920,1080)
 for role,port in [('A',32231),('B',32232)]:
  url='http://127.0.0.1:'+str(port);h.cdp('Page.navigate',{'url':url});h.until(lambda:h.js('location.origin')==url and h.js('!!window.LanLive?.healthy'),12)
  h.nav(3);time.sleep(.4);out=c.E/'images';out.mkdir(exist_ok=True)
  (out/('source-'+role+'-final.png')).write_bytes(base64.b64decode(h.cdp('Page.captureScreenshot',{'format':'png'})['data']))
 entries=[('Tổng quan có dữ liệu','fix_01'),('Truyền tệp','fix_transfer'),('Hàng đợi','fix_08'),('Lịch sử','fix_09'),('Chia sẻ','fix_share'),('Thiết bị','fix_12'),('Nguồn','fix_14'),('Hiệu năng','fix_15'),('Nhật ký','fix_17'),('Mô phỏng mạng','fix_network'),('Cài đặt','fix_27')]
 cards=[]
 for title,name in entries:
  rel='../evidence/web-functional-final/screenshots/'+name+'.png';assert (c.E/'images'/rel).resolve().exists()
  cards.append('<article><h2>'+title+'</h2><a href="'+rel+'"><img src="'+rel+'"></a></article>')
 text='<!doctype html><meta charset="utf-8"><title>CK07.3.6 – 11 trang thực tế</title><style>body{font:18px Segoe UI;background:#f3f6fa;color:#142940;margin:28px}h1{font-size:30px}main{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}article{background:white;border:1px solid #ccd6df;padding:12px;border-radius:10px}h2{font-size:18px;margin:0 0 8px}img{width:100%;height:270px;object-fit:contain;background:white}</style><h1>LAN Transfer Pro – Nhóm 6 – CK07.3.6</h1><p>Ảnh ứng dụng thật qua Chromium headless, loopback. Bảng thu nhỏ; nhấp để mở ảnh gốc. Không phải packet capture hay LAN vật lý.</p><main>'+''.join(cards)+'</main>'
 p=c.E/'images/INDEX.html';p.write_text(text,encoding='utf8')
 h.cdp('Page.navigate',{'url':p.as_uri()});h.size(1920,1540);h.until(lambda:h.js('document.images.length===11&&[...document.images].every(x=>x.complete&&x.naturalWidth>0)'),12)
 (c.E/'images/overview.png').write_bytes(base64.b64decode(h.cdp('Page.captureScreenshot',{'format':'png','captureBeyondViewport':True})['data']))
 c.save('image-index.json',{'status':'PASS','originalsPreserved':True,'method':'HTML contact sheet rendered by Chromium, no image substitution','images':entries})
finally:h.finish()
