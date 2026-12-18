"""Run isolated CK02 loopback acceptance and capture Chrome with a disposable profile."""
import base64, hashlib, json, os, re, socket, subprocess, tempfile, time
from contextlib import ExitStack
from pathlib import Path
import requests
from websockets.sync.client import connect
from PIL import Image, ImageOps, ImageDraw
from zipfile import ZipFile, ZIP_DEFLATED

root=Path(__file__).resolve().parents[1]
data=Path(tempfile.mkdtemp(prefix="ck02-",dir=root/"target"))
out=root/"CUOI_KY/05_MINH_CHUNG/CK02"
out.mkdir(parents=True,exist_ok=True)
def until(fn, timeout=20):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        try:
            result=fn()
            if result:return result
        except requests.ConnectionError:pass
        time.sleep(.15)
    raise TimeoutError(fn)

def stop(proc):
    if proc.poll() is None:
        proc.terminate()
        proc.wait(timeout=10)

def run(stack):
    tokens={}
    urls={}
    def start(role,port):
        url=f"http://127.0.0.1:{port}"
        proc=subprocess.Popen([str(next((Path(os.environ["ProgramFiles"])/"Java").glob("jdk-*/bin/java.exe"))),"-jar",str(root/"target/lan-transfer.jar"),"--port",str(port),"--bind","127.0.0.1","--data",str(data/role)],stdout=subprocess.DEVNULL)
        stack.callback(stop,proc)
        def ready():
            if proc.poll() is not None:raise RuntimeError("Node exited")
            return requests.get(url,timeout=2).text
        tokens[role]=re.search(r'const TOKEN = "([^"]+)"',until(ready)).group(1)
        urls[role]=url
        return proc
    def api(role,path,form=None):
        url=urls[role]
        res=requests.request("GET" if form is None else "POST",url+"/api/"+path,headers={"X-Lan-Token":tokens[role],"Origin":url},data=form,timeout=12)
        res.raise_for_status()
        return res.json()
    ports=[]
    for i in range(3):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0));ports.append(sock.getsockname()[1])
    a,b,r=[start(role,port) for role,port in zip("ABR",ports)]
    spec=",".join(map(str,ports[:2]))
    original=api("A","device-info")
    for role in "AB":api(role,"device-name",{"name":"Máy nguồn "+role})
    refresh=lambda:api("R","devices/refresh",{"ports":spec})["devices"]
    assert len(refresh())==2
    assert not api("R","status")["peers"]
    assert requests.get(urls["R"]+"/api/devices").status_code==403
    assert requests.post(urls["R"]+"/api/device-name",headers={"X-Lan-Token":tokens["R"],"Origin":"http://example.invalid"},data={"name":"Denied"}).status_code==403
    assert api("R","devices/auto",{"enabled":"true"})["auto"]
    initial=max(x["last"] for x in refresh())
    until(lambda:min(x["last"] for x in api("R","devices")["devices"])>initial)
    assert not api("R","devices/auto",{"enabled":"false"})["auto"]
    stopped=[x["last"] for x in api("R","devices")["devices"]]
    time.sleep(11.5);assert stopped==[x["last"] for x in api("R","devices")["devices"]]
    exe=Path(os.environ["ProgramFiles"])/"Google/Chrome/Application/chrome.exe"
    profile=data/"browser"
    chrome=subprocess.Popen([str(exe),"--headless=new","--disable-gpu","--no-first-run","--remote-debugging-port=0","--user-data-dir="+str(profile),urls["R"]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    stack.callback(stop,chrome)
    until(lambda:(profile/"DevToolsActivePort").exists())
    debug=(profile/"DevToolsActivePort").read_text().splitlines()[0]
    tab=until(lambda:next((x for x in requests.get("http://127.0.0.1:"+debug+"/json").json() if x["type"]=="page"),None))
    ws=stack.enter_context(connect(tab["webSocketDebuggerUrl"],max_size=10000000))
    seq=0
    def cmd(method,params=None):
        nonlocal seq
        seq+=1;ws.send(json.dumps(dict(id=seq,method=method,params=params or {})))
        while True:
            msg=json.loads(ws.recv(timeout=15))
            if msg.get("id")==seq:
                if "error" in msg:raise RuntimeError(msg["error"])
                return msg["result"]
    def js(expr):
        res=cmd("Runtime.evaluate",{"expression":expr,"returnByValue":True,"awaitPromise":True})
        if "exceptionDetails" in res:raise RuntimeError(res["exceptionDetails"])
        return res["result"].get("value")
    def size(w,h):
        cmd("Emulation.setDeviceMetricsOverride",dict(width=w,height=h,deviceScaleFactor=1,mobile=False))
    def capture(name):
        assert js("document.documentElement.scrollWidth<=innerWidth")
        (out/(name+".png")).write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
    size(1366,768);until(lambda:js("!!document.querySelector('[data-go=\"6\"]')"))
    js("go(6);document.querySelector('#devicePorts').value="+json.dumps(spec)+";loadDirectory()");assert js("document.querySelectorAll('#deviceList article').length")==2
    capture("01_DEVICE_LIST_LIGHT");js("document.querySelector('#theme').click()");capture("02_DEVICE_LIST_DARK")
    size(1920,1080);js("document.querySelector('#deviceList details').open=true");capture("03_DEVICE_DETAILS")
    js("document.querySelector('#theme').click()");stop(a)
    time.sleep(30.2);expired=refresh()
    assert any(d["name"].endswith("A") and d["status"]=="EXPIRED" for d in expired)
    js("loadDirectory()");capture("04_DEVICE_EXPIRED")
    a=start("A",ports[0]);new=api("A","device-info");assert original["deviceId"]==new["deviceId"] and original["instanceId"]!=new["instanceId"]
    after=refresh();assert len(after)==2 and any(x["restarted"] and x["status"]=="ONLINE" for x in after)
    js("loadDirectory()");capture("05_DEVICE_RECONNECTED")
    js("document.querySelector('#deviceName').value='Máy nhận kiểm thử';document.querySelector('#renameDevice').click()")
    until(lambda:"Máy nhận kiểm thử" in js("document.querySelector('#localDevice').textContent"))
    capture("06_RENAME_DEVICE")
    sample=os.urandom(12*1024*1024);digest=hashlib.sha256(sample).hexdigest()
    for role in "AB":
        file=data/role/"CK02.bin";file.write_bytes(sample);assert api(role,"share",{"path":str(file)})["id"]==digest
    api("R","peers",{"peers":"\n".join(urls[k] for k in "AB")})
    api("R","settings",{"downloadLimitKiB":"2048","scheduler":"round-robin"})
    api("R","discover",{});api("R","download",{"id":digest})
    until(lambda:any(0<x["completedChunks"]<x["chunks"] for x in api("R","status")["jobs"]))
    api("R","pause",{"id":digest})
    until(lambda:not api("R","status")["jobs"][0]["running"])
    stop(r);r=start("R",ports[2])
    saved=api("R","status")["jobs"][0]["completedChunks"]
    assert 0<saved<12
    api("R","resume",{"id":digest})
    cmd("Page.reload");until(lambda:js("typeof go==='function' && document.readyState==='complete'"))
    job=until(lambda:next((x for x in api("R","status")["jobs"] if x["state"]=="COMPLETED"),None))
    assert len(job["sources"])==2 and min(job["sources"].values())>0 and hashlib.sha256(Path(job["output"]).read_bytes()).hexdigest()==digest
    js("go(1);refresh()");capture("07_TRANSFER_REGRESSION")
    (out/"experiment.json").write_text(json.dumps(dict(scope="IPv4 loopback",ports=ports,initialDeviceId=original["deviceId"],restartDeviceId=new["deviceId"],expired=expired,reconnected=after,sha256=digest,bytes=len(sample),restoredChunks=saved,sources=job["sources"],admin="T18 PASS",periodic="T19 PASS"),ensure_ascii=False,indent=2),encoding="utf8")
    sheet=Image.new("RGB",(960,4*300),"white");draw=ImageDraw.Draw(sheet)
    for i,img in enumerate(sorted(out.glob("[0-9]*.png"))):
        with Image.open(img) as im:sheet.paste(ImageOps.contain(im,(478,270)),(i%2*480,i//2*300))
        draw.text((i%2*480+5,i//2*300+273),img.stem,fill="black")
    sheet.save(out/"Tong_hop.png")
    with ZipFile(out/"CK02.zip","w",ZIP_DEFLATED) as archive:
        for img in sorted(out.glob("*.png")):archive.write(img,img.name)
        archive.write(out/"experiment.json","experiment.json")
    print("PASS",ports,job["sources"],digest)

if __name__=="__main__":
    with ExitStack() as stack:run(stack)
