"""Verify the released Windows package with real independent processes and browser UI.
Credentials and raw request bodies remain in target. Evidence excludes confirmation codes."""
from pathlib import Path
from contextlib import ExitStack
import argparse,base64,hashlib,json,os,re,socket,ssl,struct,subprocess,tempfile,time,zipfile
import requests
from websockets.sync.client import connect
from PIL import Image,ImageOps,ImageDraw
from cryptography.hazmat.primitives.serialization import pkcs12,Encoding,PrivateFormat,NoEncryption
import cv2,numpy as np

ROOT=Path(__file__).resolve().parents[1]
os.environ.pop("SSLKEYLOGFILE",None)
OUT=ROOT/"CUOI_KY/CK03_2/evidence"
WORK=ROOT/"target/ck032-acceptance"
BASE=23080
PORTS={r:BASE+i+1 for i,r in enumerate("ABR")}
URLS={r:"http://127.0.0.1:"+str(p) for r,p in PORTS.items()}
TOKENS={}
CHECKS=[]
def passed(name,condition=True):
    if not condition:raise AssertionError(name)
    CHECKS.append(name);print("PASS",name,flush=True)
def until(fn,timeout=40):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        try:
            result=fn()
            if result:return result
        except requests.ConnectionError:pass
        time.sleep(.15)
    raise TimeoutError("acceptance condition")
def api(role,path,form=None,status=200):
    response=requests.request("GET" if form is None else "POST",URLS[role]+"/api/"+path,
            headers={"X-Lan-Token":TOKENS[role],"Origin":URLS[role]},data=form,timeout=25)
    if response.status_code!=status:raise AssertionError((role,path,response.status_code,response.text[:350]))
    return response.json()
def sha(file):
    h=hashlib.sha256()
    with Path(file).open("rb") as stream:
        for block in iter(lambda:stream.read(1048576),b""):h.update(block)
    return h.hexdigest()
def run(package):
    global WORK
    WORK=Path(tempfile.mkdtemp(prefix="ck032-acceptance-",dir=ROOT/"target"))
    OUT.mkdir(parents=True,exist_ok=True);WORK.mkdir(exist_ok=True)
    env=dict(os.environ,LAN_TRANSFER_TEST_BASE=str(BASE),LAN_TRANSFER_TEST_NOPAUSE="1",LAN_TRANSFER_NO_BROWSER="1")
    supervisors={}
    def command(action,role=None):
        value=["powershell","-NoProfile","-ExecutionPolicy","Bypass","-File",str(package/"RUN.ps1"),"-Action",action]
        if role:value+=["-Role",role]
        return value
    def stop(role):
        subprocess.run(command("stop",role),env=env,check=True,stdout=subprocess.DEVNULL)
        supervisor=supervisors.get(role)
        if supervisor is not None:passed("owned STOP "+role,supervisor.wait(timeout=15)==0)
    def start(role):
        log=(WORK/(role+"-"+str(time.time_ns())+".log")).open("wb")
        proc=subprocess.Popen(command("start",role),env=env,stdout=log,stderr=subprocess.STDOUT)
        supervisors[role]=proc
        def ready():
            if proc.poll() is not None:raise RuntimeError("Supervisor exited for "+role)
            try:
                response=requests.get(URLS[role],timeout=2)
                match=re.search(r'const TOKEN = "([^"]+)"',response.text)
                return match.group(1) if match and (package/"state"/role/"active").exists() else None
            except requests.ConnectionError:return None
        TOKENS[role]=until(ready);return proc
    def cleanup():
        try:subprocess.run(command("stop-all"),env=env,timeout=45,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        except Exception:pass
    def credentials(role):
        security=package/"data"/role/"security"
        password=(security/"password.txt").read_text(encoding="ascii").encode()
        key,cert,unused=pkcs12.load_key_and_certificates((security/"node.p12").read_bytes(),password)
        public=WORK/(role+".pem");private=WORK/(role+".key")
        public.write_bytes(cert.public_bytes(Encoding.PEM))
        private.write_bytes(key.private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()))
        return public,private
    def probe(client,server,path="/peer/index"):
        public,private=credentials(client);server_cert,_=credentials(server)
        context=ssl.create_default_context(cafile=str(server_cert))
        context.load_cert_chain(str(public),str(private))
        try:
            with socket.create_connection(("127.0.0.1",PORTS[server]+10000),timeout=3) as raw:
                with context.wrap_socket(raw,server_hostname="127.0.0.1") as secure:
                    version=secure.version()
                    secure.sendall(("GET "+path+" HTTP/1.1\r\nHost: 127.0.0.1:"+str(PORTS[server]+10000)+"\r\nConnection: close\r\n\r\n").encode())
                    response=secure.recv(8192)
                    if not response:return "TLS_CLOSED",version
                    return int(response.split(b" ",2)[1]),version
        except ssl.SSLError:return "TLS_DENIED",None
    def job(file_id):
        return next((row for row in api("R","status")["jobs"] if row["id"]==file_id),None)
    def begin(source,target="R"):
        api(source,"pairing/request",{"endpoint":"https://127.0.0.1:"+str(PORTS[target]+10000)})
        row=api(source,"pairing")["requests"][-1]
        return row["id"],row["code"]
    def accept(source,target="R"):
        request,code=begin(source,target)
        api(target,"pairing/decide",{"id":request,"code":code,"accept":"true"})
        passed("J-PAKE mutual approval "+source,any(r["id"]==request and r["state"]=="ACCEPTED" for r in api(source,"pairing")["requests"]))
        return request
    with ExitStack() as stack:
        stack.callback(cleanup)
        for role in "ABR":start(role)
        identities={role:api(role,"device-info") for role in "ABR"}
        passed("three distinct persistent identities",len({x["deviceId"] for x in identities.values()})==3)
        passed("three distinct private certificates",len({sha(credentials(r)[0]) for r in "ABR"})==3)
        passed("secure mode is default in portable",all(api(r,"pairing")["restricted"] for r in "ABR"))
        api("R","pairing/policy",{"restricted":"false"},status=400)
        passed("secure mode cannot disable paired-only authorization",api("R","pairing")["restricted"])
        cross=requests.post("http://127.0.0.1:"+str(PORTS["R"]+20000)+"/bootstrap/hello",headers={"Origin":"https://untrusted.invalid"},timeout=3)
        passed("cross-origin bootstrap form refused",cross.status_code==403)
        passed("unpaired client refused",probe("A","R")[0] in ["TLS_DENIED","TLS_CLOSED"])
        # Actual browser is connected directly to the application's normal loopback gateway.
        profile=Path(tempfile.mkdtemp(prefix="browser-",dir=WORK))
        chrome=subprocess.Popen([str(Path(os.environ["ProgramFiles"])/"Google/Chrome/Application/chrome.exe"),"--headless=new",
                "--disable-gpu","--no-first-run","--remote-debugging-port=0","--user-data-dir="+str(profile),URLS["R"]],
                stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        def close_browser():
            if chrome.poll() is None:
                try:
                    info=requests.get("http://127.0.0.1:"+debug+"/json/version",timeout=2).json()
                    with connect(info["webSocketDebuggerUrl"],open_timeout=2) as control:
                        control.send(json.dumps({"id":1,"method":"Browser.close"}))
                    chrome.wait(timeout=8)
                except Exception:
                    if chrome.poll() is None:chrome.terminate()
                    chrome.wait(timeout=8)
        stack.callback(close_browser)
        until(lambda:(profile/"DevToolsActivePort").exists())
        debug=(profile/"DevToolsActivePort").read_text().splitlines()[0]
        tab=until(lambda:next((r for r in requests.get("http://127.0.0.1:"+debug+"/json").json() if r["type"]=="page"),None))
        ws=stack.enter_context(connect(tab["webSocketDebuggerUrl"],max_size=10000000));seq=0
        def cmd(method,params=None):
            nonlocal seq
            seq+=1;ws.send(json.dumps({"id":seq,"method":method,"params":params or {}}))
            end=time.monotonic()+25
            while time.monotonic()<end:
                message=json.loads(ws.recv(timeout=25))
                if message.get("id")==seq:
                    if "error" in message:raise RuntimeError(message["error"])
                    return message["result"]
            raise TimeoutError("CDP command")
        def js(expression):
            value=cmd("Runtime.evaluate",{"expression":expression,"returnByValue":True,"awaitPromise":True})
            if "exceptionDetails" in value:raise RuntimeError(value["exceptionDetails"])
            return value["result"].get("value")
        def size(width,height):
            cmd("Emulation.setDeviceMetricsOverride",{"width":width,"height":height,"deviceScaleFactor":1,"mobile":False})
        def picture(name,expression=None):
            if expression:js(expression)
            if name.startswith(("10_","11_","12_","13_","14_")):
                until(lambda:js("latestStatus && latestStatus.jobs.some(j=>j.id==="+json.dumps(digest)+")"))
                js("chosen="+json.dumps(digest)+";paint(latestStatus)")
                until(lambda:js("document.querySelector('#jobs').textContent.includes('CK03_2_Test_128MiB.bin')"))
            # Capture-only redaction, preserving real backend state.
            js("document.querySelectorAll('.pairCode').forEach(e=>e.textContent='••••••');document.querySelector('#confirmCode').type='password'")
            assert js("document.documentElement.scrollWidth<=innerWidth")
            (OUT/(name+".png")).write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
        def reload_page(page):
            cmd("Page.reload")
            until(lambda:js("typeof go==='function' && document.readyState==='complete'"))
            js("go("+str(page)+")")
        size(1366,768);until(lambda:js("typeof go==='function'"));js("go(6);loadPairing();loadDirectory()")
        picture("01_Light")
        js("document.querySelector('#theme').click()");picture("02_Dark")
        api("R","devices/refresh",{"ports":",".join(str(PORTS[r]+10000) for r in "AB")})
        js("loadDirectory()");picture("03_Devices")
        passed("real UDP directory",len(api("R","devices")["devices"])==2)
        # A request is allowed to expire under real wall time, without testing clock overrides.
        expired,expired_code=begin("A");js("loadPairing()");picture("04_Pending")
        print("WAIT real request expiry 121 seconds",flush=True);time.sleep(121)
        passed("request expired after real TTL",any(r["id"]==expired and r["state"]=="EXPIRED" for r in api("R","pairing")["requests"]))
        api("R","pairing/decide",{"id":expired,"code":expired_code,"accept":"true"},status=400)
        passed("expired code cannot approve")
        picture("05_Expired","loadPairing()")
        request,code=begin("A")
        wrong="000000" if code!="000000" else "111111"
        api("R","pairing/decide",{"id":request,"code":wrong,"accept":"true"},status=400)
        passed("wrong J-PAKE password rejected",len(api("R","pairing")["trusted"])==0)
        js("loadPairing()")
        js("[...document.querySelectorAll('#pairRequests button')].find(b=>b.textContent==='Đối chiếu và chấp nhận').click()")
        picture("06_Confirm_Dialog")
        js("document.querySelector('#confirmCode').value="+json.dumps(code)+";document.querySelector('#acceptPair').click()")
        until(lambda:any(r["id"]==request and r["state"]=="ACCEPTED" for r in api("A","pairing")["requests"]))
        first_grant=request
        api("R","pairing/decide",{"id":request,"code":code,"accept":"true"},status=400)
        passed("processed confirmation cannot replay")
        status,version=probe("A","R")
        passed("mutual TLS 1.3 after code confirmation",status==200 and version=="TLSv1.3")
        picture("07_Trusted","loadPairing()")
        # Three wrong guesses lock both participants; no existing transfer permission is granted.
        rejected,code_b=begin("B");wrong_b="000000" if code_b!="000000" else "111111"
        for unused in range(3):api("R","pairing/decide",{"id":rejected,"code":wrong_b,"accept":"true"},status=400)
        locked=api("R","pairing")
        passed("three failures create temporary lock",bool(locked["locks"]))
        picture("08_Temporary_Lock","loadPairing()")
        api("B","pairing/request",{"endpoint":"https://127.0.0.1:"+str(PORTS["R"]+10000)},status=429)
        passed("new request cannot bypass lock")
        stop("R");start("R")
        passed("temporary lock persists across restart",bool(api("R","pairing")["locks"]))
        passed("device ID survives secure restart",api("R","device-info")["deviceId"]==identities["R"]["deviceId"])
        passed("instance changes after restart",api("R","device-info")["instanceId"]!=identities["R"]["instanceId"])
        reload_page(6);picture("09_Lock_After_Restart","loadPairing()")
        # Prepare authentic file formats and Vietnamese names. No personal input file is used.
        fixtures=WORK/"fixtures";fixtures.mkdir(exist_ok=True)
        video=fixtures/"video.mp4"
        writer=cv2.VideoWriter(str(video),cv2.VideoWriter_fourcc(*"mp4v"),10,(160,96))
        assert writer.isOpened()
        for i in range(20):
            frame=np.zeros((96,160,3),dtype=np.uint8);frame[:,:,i%3]=120+i*5;writer.write(frame)
        writer.release();video.rename(fixtures/"Video thử nghiệm Nhóm 6.mp4")
        Image.new("RGB",(80,80),(18,167,143)).save(fixtures/"Ảnh thử nghiệm Nhóm 6.png")
        # A minimal valid PDF with calculated xref offsets.
        objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
                 b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Contents 4 0 R >>",
                 b"<< /Length 0 >>\nstream\n\nendstream"]
        pdf=bytearray(b"%PDF-1.4\n");offsets=[0]
        for i,obj in enumerate(objects,1):
            offsets.append(len(pdf));pdf.extend(str(i).encode()+b" 0 obj\n"+obj+b"\nendobj\n")
        xref=len(pdf);pdf.extend(b"xref\n0 5\n0000000000 65535 f \n")
        for offset in offsets[1:]:pdf.extend(("%010d 00000 n \n"%offset).encode())
        pdf.extend(("trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n"%xref).encode())
        (fixtures/"Tài liệu thử nghiệm Nhóm 6.pdf").write_bytes(pdf)
        with zipfile.ZipFile(fixtures/"Gói thử nghiệm Nhóm 6.zip","w") as archive:archive.writestr("Nội dung.txt","LAN Transfer Pro – Nhóm 6")
        api("R","peers",{"peers":"https://127.0.0.1:"+str(PORTS["A"]+10000)})
        format_results=[]
        for file in fixtures.iterdir():
            digest=sha(file)
            for role in "AB":
                dest=package/"data"/role/"shared"/file.name;dest.parent.mkdir(exist_ok=True);dest.write_bytes(file.read_bytes())
                assert api(role,"share",{"path":str(dest)})["id"]==digest
            api("R","discover",{});api("R","download",{"id":digest})
            done=until(lambda:job(digest) if job(digest) and job(digest)["state"]=="COMPLETED" else None)
            passed("Vietnamese "+file.suffix+" transfer",sha(done["output"])==digest)
            format_results.append({"name":file.name,"bytes":file.stat().st_size,"sha256":digest})
        wait=max((x["until"] for x in api("R","pairing")["locks"]),default=0)/1000-time.time()+.3
        if wait>0:
            print("WAIT temporary lock",round(wait,1),flush=True);time.sleep(wait)
        accept("B")
        # Independent source bytes, 128 MiB, and both contributor counters must be observed.
        big=fixtures/"CK03_2_Test_128MiB.bin"
        with big.open("wb") as stream:
            for unused in range(128):stream.write(os.urandom(1048576))
        digest=sha(big);passed("new sample differs from official old prefixes",not digest.startswith(("6663dea909bc","ce2c108f9fd7")))
        for role in "AB":
            dest=package/"data"/role/"shared"/big.name
            with big.open("rb") as source,dest.open("wb") as target:
                while chunk:=source.read(1048576):target.write(chunk)
            assert api(role,"share",{"path":str(dest)})["id"]==digest
        api("R","peers",{"peers":"\n".join("https://127.0.0.1:"+str(PORTS[r]+10000) for r in "AB")})
        api("R","settings",{"downloadLimitKiB":"4096","scheduler":"round-robin"})
        api("R","discover",{});api("R","download",{"id":digest})
        until(lambda:job(digest)["completedChunks"]>=5 and len(job(digest)["sources"])==2)
        reload_page(1);picture("10_MultiSource","refresh()")
        before_b=job(digest)["sources"].get("https://127.0.0.1:"+str(PORTS["B"]+10000),0)
        stop("A")
        until(lambda:job(digest)["sources"].get("https://127.0.0.1:"+str(PORTS["B"]+10000),0)>=before_b+3)
        passed("failover keeps B transferring")
        picture("11_Failover","refresh()")
        stop("B");until(lambda:job(digest)["state"]=="WAITING")
        passed("both sources stopped gives WAITING")
        picture("12_WAITING","refresh()")
        before=job(digest)["completedChunks"];stop("R");start("R")
        recovered=job(digest)
        passed("checkpoint retained valid chunks",0<recovered["completedChunks"]<128 and recovered["completedChunks"]>=before)
        reload_page(1);picture("13_RECOVERY","refresh()")
        start("B");api("R","resume",{"id":digest})
        done=until(lambda:job(digest) if job(digest)["state"]=="COMPLETED" else None,timeout=100)
        passed("128/128 after recovery",done["completedChunks"]==128)
        passed("independent SHA256 A/B/R",sha(done["output"])==sha(package/"data/A/shared"/big.name)==sha(package/"data/B/shared"/big.name)==digest)
        passed("real multisource accounting",len(done["sources"])==2 and sum(done["sources"].values())==128)
        picture("14_COMPLETED","refresh()")
        # Offline revocation survives both supervisor and receiver restarts.
        start("A");stop("R")
        remote_id=identities["R"]["deviceId"]
        api("A","pairing/revoke",{"device":remote_id})
        passed("offline revocation queued",any(r["state"]=="PENDING" for r in api("A","pairing")["revocations"]))
        stop("A");start("A")
        passed("revocation outbox survives restart",any(r["state"]=="PENDING" for r in api("A","pairing")["revocations"]))
        start("R")
        passed("revoked peer denied on data request",probe("R","A")[0]==403)
        passed("reciprocal access check blocks reverse direction",probe("A","R")[0]==403)
        until(lambda:any(r["state"]=="REVOKED" for r in api("A","pairing")["revocations"]))
        passed("two-sided revocation synchronized",identities["A"]["deviceId"] not in api("R","pairing")["trusted"])
        reload_page(6);picture("15_Revoked","loadPairing()")
        fresh_grant=accept("A")
        # An old revocation generation cannot remove a later explicitly confirmed grant.
        public,private=credentials("A");ca,_=credentials("R")
        reply=requests.post("https://127.0.0.1:"+str(PORTS["R"]+10000)+"/peer/pair/revoke",
                cert=(str(public),str(private)),verify=str(ca),data={"target":identities["R"]["deviceId"],
                "device":identities["A"]["deviceId"],"generation":first_grant},timeout=8)
        passed("stale revoke cannot invalidate new grant",reply.status_code==200 and "SUPERSEDED" in reply.text and probe("A","R")[0]==200)
        # A fresh key claiming the old logical UUID must be refused before any trust update.
        alias_root=Path(api("A","status")["root"]).parents[1]
        fake_data=Path(tempfile.mkdtemp(prefix="key-change-",dir=WORK))
        (fake_data/"device.properties").write_bytes((package/"data/A/device.properties").read_bytes())
        fake_log=(WORK/"key-change.log").open("wb")
        impostor=subprocess.Popen([str(alias_root/"runtime/bin/java.exe"),"-jar","lan-transfer.jar",
                "--auto-secure","true","--port",str(BASE+11),"--bind","127.0.0.1","--data",str(fake_data)],
                cwd=alias_root,stdout=fake_log,stderr=subprocess.STDOUT)
        stack.callback(lambda:impostor.terminate() if impostor.poll() is None else None)
        fake_url="http://127.0.0.1:"+str(BASE+11)
        until(lambda:requests.get(fake_url,timeout=2).ok)
        before_pins=api("R","pairing")["trusted"]
        api("R","pairing/request",{"endpoint":"https://127.0.0.1:"+str(BASE+10011)},status=400)
        passed("changed key with same device ID rejected",api("R","pairing")["trusted"]==before_pins)
        reload_page(6)
        js("document.querySelector('#pairEndpoint').value="+json.dumps("https://127.0.0.1:"+str(BASE+10011))+";document.querySelector('#sendPair').click()")
        until(lambda:js("document.querySelector('#notice').textContent.includes('thay đổi')"))
        picture("16_Key_Changed")
        fake_token=re.search(r'const TOKEN = "([^"]+)"',requests.get(fake_url).text).group(1)
        requests.post(fake_url+"/api/launcher/stop",headers={"X-Lan-Token":fake_token,"Origin":fake_url},timeout=5)
        impostor.wait(timeout=12);fake_log.close()
        # The explicit loopback learning mode is retained for TCP/HTTP/Wireshark.
        lab_log=(WORK/"learning.log").open("wb")
        lab=subprocess.Popen(command("learn","A"),env=env,stdout=lab_log,stderr=subprocess.STDOUT)
        supervisors["LAB_A"]=lab
        URLS["L"]="http://127.0.0.1:"+str(BASE+11001)
        def lab_ready():
            if lab.poll() is not None:raise RuntimeError("HTTP learning supervisor exited")
            response=requests.get(URLS["L"],timeout=2)
            match=re.search(r'const TOKEN = "([^"]+)"',response.text)
            return match.group(1) if match and (package/"state/LAB_A/active").exists() else None
        TOKENS["L"]=until(lab_ready)
        learned_file=next(fixtures.glob("*.png"));learned_hash=sha(learned_file)
        api("L","share",{"path":str(learned_file)})
        passed("explicit isolated HTTP learning mode",api("L","status")["transport"]["scheme"]=="http")
        protocol_capture={"available":False}
        tshark=Path(os.environ["ProgramFiles"])/"Wireshark/tshark.exe"
        if tshark.exists():
            capture_file=OUT/"17_Protocol_Modes.pcapng"
            trace_log=(WORK/"capture.log").open("wb")
            filters="tcp port "+str(BASE+11001)+" or tcp port "+str(PORTS["A"]+10000)+" or tcp port "+str(PORTS["R"]+10000)+" or udp port "+str(PORTS["A"]+10000)+" or udp port "+str(PORTS["B"]+10000)
            capture=subprocess.Popen([str(tshark),"-i",r"\Device\NPF_Loopback","-f",filters,"-a","duration:7","-w",str(capture_file)],stdout=subprocess.DEVNULL,stderr=trace_log)
            time.sleep(1.2)
            for path in ["/peer/index","/peer/catalog","/peer/manifest?id="+learned_hash,
                    "/peer/availability?id="+learned_hash,"/peer/chunk?id="+learned_hash+"&index=0"]:
                response=requests.get(URLS["L"]+path,timeout=5)
                assert response.status_code==200
            probe("R","A")
            api("R","devices/refresh",{"ports":",".join(str(PORTS[r]+10000) for r in "AB")})
            capture.wait(timeout=15);trace_log.close()
            if capture.returncode==0:
                def frames(filter):
                    return subprocess.check_output([str(tshark),"-r",str(capture_file),"-Y",filter,"-T","fields","-e","frame.number"],stderr=subprocess.DEVNULL).decode().splitlines()
                protocol_capture={"available":True,"bytes":capture_file.stat().st_size,"sha256":sha(capture_file),
                    "udp":len(frames("udp")),"httpRequests":len(frames("http.request")),
                    "tcpSyn":len(frames("tcp.flags.syn==1 && tcp.flags.ack==0")),
                    "tcpSynAck":len(frames("tcp.flags.syn==1 && tcp.flags.ack==1")),
                    "tcpAck":len(frames("tcp.flags.syn==0 && tcp.flags.ack==1 && tcp.len==0")),
                    "tls13Negotiation":len(frames("tls.handshake.extensions.supported_version==0x0304"))}
                passed("Wireshark captured UDP/HTTP/TCP/TLS1.3",all(protocol_capture[k]>0 for k in ["udp","httpRequests","tcpSyn","tcpSynAck","tcpAck","tls13Negotiation"]))
        cmd("Page.navigate",{"url":URLS["L"]});until(lambda:js("typeof go==='function' && document.readyState==='complete'"))
        js("go(2);refresh()");picture("18_HTTP_Learning")
        passed("learning mode does not disable secure peers",probe("R","A")[1]=="TLSv1.3")
        # Stop-all changes only children supervised by this package, not a separate JVM.
        java=package/"runtime/bin/java.exe"
        alias_root=Path(api("A","status")["root"]).parents[1]
        keep=WORK/"KeepAlive.java";keep.write_text("public class KeepAlive { public static void main(String[] a) throws Exception {Thread.sleep(120000);} }")
        compiler=next(Path(os.environ["ProgramFiles"]).glob("Java/jdk-*/bin/javac.exe"))
        subprocess.run([str(compiler),str(keep)],check=True)
        outsider=subprocess.Popen([str(alias_root/"runtime/bin/java.exe"),"-cp",str(WORK),"KeepAlive"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        stack.callback(lambda:outsider.terminate() if outsider.poll() is None else None)
        subprocess.run(command("stop-all"),env=env,check=True,stdout=subprocess.DEVNULL)
        passed("STOP_ALL leaves unrelated JVM alive",outsider.poll() is None)
        for role,supervisor in supervisors.items():passed("supervisor stopped "+role,supervisor.wait(timeout=15)==0)
        lab_log.close()
        outsider.terminate();outsider.wait(timeout=10)
        results={"scope":"three independent JVMs, one Windows laptop, Unicode package path","checks":CHECKS,
                "javaRuntime":(package/"runtime/release").read_text(encoding="utf8").splitlines()[:4],
                "ports":PORTS,"formats":format_results,"largeFile":{"bytes":134217728,"chunks":128,"sha256":digest,
                "sources":done["sources"],"recoveredChunks":recovered["completedChunks"],"state":done["state"]},
                "tlsVersion":version,"protocolCapture":protocol_capture,"privateMaterial":"excluded from evidence and release"}
        (OUT/"results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf8")
        pictures=sorted(OUT.glob("[0-9]*.png"));height=((len(pictures)+1)//2)*300
        montage=Image.new("RGB",(960,height),"white")
        for i,file in enumerate(pictures):
            with Image.open(file) as im:montage.paste(ImageOps.contain(im,(478,270)),(i%2*480,i//2*300))
            ImageDraw.Draw(montage).text((i%2*480+5,i//2*300+275),file.stem,fill="black")
        montage.save(OUT/"Tong_hop.png")
        print("PORTABLE ACCEPTANCE PASS",len(CHECKS),"checks",digest,flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--package",type=Path)
    options=parser.parse_args()
    package=options.package
    if package is None:parser.error("--package is required. Create an isolated probe with tools/portable/Prepare-TestProbe.ps1.")
    run(package)
