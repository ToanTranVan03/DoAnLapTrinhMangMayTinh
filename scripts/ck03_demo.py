"""Three independent JVMs, real mTLS, local administration and Chrome evidence.
Temporary credentials remain under target and never enter evidence."""
import base64,datetime,hashlib,http.server,json,os,re,socket,ssl,subprocess,tempfile,threading,time,urllib.parse
from contextlib import ExitStack
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import requests
from websockets.sync.client import connect
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12
from PIL import Image,ImageOps,ImageDraw
root=Path.cwd();data=Path(tempfile.mkdtemp(prefix="ck03-live-",dir=root/"target"))
out=root/"CUOI_KY/CK03/evidence";out.mkdir(exist_ok=True)
jdk=next((Path(os.environ["ProgramFiles"])/"Java").glob("jdk-*/bin/java.exe"))
password=__import__("secrets").token_urlsafe(24)
def port():
    with socket.socket() as s:s.bind(("127.0.0.1",0));return s.getsockname()[1]
def until(fn,timeout=30):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        try:
            value=fn()
            if value:return value
        except requests.ConnectionError:pass
        time.sleep(.15)
    raise TimeoutError("acceptance condition")
def stop(proc):
    if proc.poll() is None:proc.terminate();proc.wait(timeout=12)
def run(stack):
    now=datetime.datetime.now(datetime.timezone.utc)
    keys={};certs={}
    for role in "ABR":
        key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        subject=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,"CK03-"+role)])
        cert=x509.CertificateBuilder().subject_name(subject).issuer_name(subject).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-datetime.timedelta(minutes=5)).not_valid_after(now+datetime.timedelta(days=2)).add_extension(x509.SubjectAlternativeName([x509.DNSName("localhost"),x509.IPAddress(__import__("ipaddress").ip_address("127.0.0.1"))]),critical=False).add_extension(x509.BasicConstraints(ca=True,path_length=None),critical=True).sign(key,hashes.SHA256())
        keys[role]=key;certs[role]=cert
        (data/(role+".pem")).write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        (data/(role+".key")).write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
        (data/(role+".p12")).write_bytes(pkcs12.serialize_key_and_certificates(b"node",key,cert,None,serialization.BestAvailableEncryption(password.encode())))
    bundle=data/"ca.pem";bundle.write_bytes(b"".join(c.public_bytes(serialization.Encoding.PEM) for c in certs.values()))
    trust=data/"trust.p12"
    for role in "ABR":
        subprocess.run([str(jdk.with_name("keytool.exe")),"-importcert","-noprompt","-alias",role,"-file",str(data/(role+".pem")),"-keystore",str(trust),"-storetype","PKCS12","-storepass",password],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    ports={r:port() for r in "ABR"};urls={r:"https://127.0.0.1:"+str(p) for r,p in ports.items()};tokens={};procs={}
    def req(role,path,form=None,admin=True,expected=200):
        headers={}
        if admin:headers={"X-Lan-Token":tokens[role],"Origin":urls[role]}
        response=requests.request("GET" if form is None else "POST",urls[role]+path,headers=headers,data=form,cert=(str(data/(role+".pem")),str(data/(role+".key"))),verify=str(bundle),timeout=12)
        assert response.status_code==expected,(path,response.status_code,response.text)
        return response
    def api(role,path,form=None,expected=200):return req(role,"/api/"+path,form,expected=expected).json()
    def start(role):
        env=dict(os.environ,LAN_TLS_PASSWORD=password)
        proc=subprocess.Popen([str(jdk),"-jar",str(root/"target/lan-transfer.jar"),"--port",str(ports[role]),"--bind","127.0.0.1","--data",str(data/role),"--tls-keystore",str(data/(role+".p12")),"--tls-truststore",str(trust),"--tls-client-auth","true"],env=env,stdout=subprocess.DEVNULL)
        procs[role]=proc;stack.callback(stop,proc)
        def ready():
            if proc.poll() is not None:raise RuntimeError("JVM exited")
            res=requests.get(urls[role],cert=(str(data/(role+".pem")),str(data/(role+".key"))),verify=str(bundle),timeout=2)
            return re.search(r'const TOKEN = "([^"]+)"',res.text).group(1)
        tokens[role]=until(ready)
    for role in "ABR":start(role)
    # A test-only loopback bridge lets headless Chrome inspect the exact admin HTML
    # while the bridge presents a temporary mTLS credential. It is never shipped.
    class Bridge(http.server.BaseHTTPRequestHandler):
        def handle_method(self):
            body=self.rfile.read(int(self.headers.get("Content-Length","0"))) if self.command=="POST" else None
            headers={k:v for k,v in self.headers.items() if k.lower() in ["x-lan-token","content-type"]}
            headers["Origin"]=urls["R"]
            response=requests.request(self.command,urls["R"]+self.path,data=body,headers=headers,cert=(str(data/"R.pem"),str(data/"R.key")),verify=str(bundle),timeout=12)
            self.send_response(response.status_code)
            for k,v in response.headers.items():
                if k.lower() in ["content-type","content-security-policy","cache-control"]:self.send_header(k,v)
            self.end_headers();self.wfile.write(response.content)
        do_GET=do_POST=handle_method
        def log_message(self,*args):pass
    bridge=http.server.ThreadingHTTPServer(("127.0.0.1",0),Bridge);threading.Thread(target=bridge.serve_forever,daemon=True).start();stack.callback(bridge.shutdown)
    profile=data/"chrome";chrome=subprocess.Popen([str(Path(os.environ["ProgramFiles"])/"Google/Chrome/Application/chrome.exe"),"--headless=new","--disable-gpu","--no-first-run","--remote-debugging-port=0","--user-data-dir="+str(profile),"http://127.0.0.1:"+str(bridge.server_port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);stack.callback(stop,chrome)
    until(lambda:(profile/"DevToolsActivePort").exists());debug=(profile/"DevToolsActivePort").read_text().splitlines()[0]
    tab=until(lambda:next((x for x in requests.get("http://127.0.0.1:"+debug+"/json").json() if x["type"]=="page"),None))
    ws=stack.enter_context(connect(tab["webSocketDebuggerUrl"],max_size=10000000));seq=0
    def cmd(method,params=None):
        nonlocal seq
        seq+=1;ws.send(json.dumps({"id":seq,"method":method,"params":params or {}}))
        while True:
            result=json.loads(ws.recv(timeout=20))
            if result.get("id")==seq:
                if "error" in result:raise RuntimeError(result["error"])
                return result["result"]
    def js(expr):
        result=cmd("Runtime.evaluate",{"expression":expr,"awaitPromise":True,"returnByValue":True})
        if "exceptionDetails" in result:raise RuntimeError(result["exceptionDetails"])
        return result["result"].get("value")
    def capture(name):
        js("loadPairing()")
        cmd("Emulation.setDeviceMetricsOverride",{"width":1920 if name not in ["01_Light","02_Dark"] else 1366,"height":1080 if name not in ["01_Light","02_Dark"] else 768,"deviceScaleFactor":1,"mobile":False})
        # Hide confirmation codes in evidence; actual codes remain only in volatile test state.
        js("document.querySelectorAll('.pairCode').forEach(x=>x.textContent='••••••')")
        assert js("document.documentElement.scrollWidth<=innerWidth")
        (out/(name+".png")).write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
    cmd("Emulation.setDeviceMetricsOverride",{"width":1366,"height":768,"deviceScaleFactor":1,"mobile":False})
    until(lambda:js("typeof go==='function'"));api("R","devices/refresh",{"ports":",".join(str(ports[k]) for k in "AB")});js("go(6);loadPairing();loadDirectory()");capture("01_Light")
    js("document.querySelector('#theme').click()");capture("02_Dark")
    api("R","pairing/policy",{"restricted":"true"})
    for path in ["/peer/index","/peer/catalog","/peer/manifest?id=x","/peer/availability?id=x","/peer/chunk?id=x&index=0"]:
        # Use the real A certificate, not the Receiver's credential.
        response=requests.get(urls["R"]+path,cert=(str(data/"A.pem"),str(data/"A.key")),verify=str(bundle),timeout=8);assert response.status_code==403
    def request(role):
        api(role,"pairing/request",{"endpoint":urls["R"]})
        incoming=api("R","pairing")["requests"][-1]
        return incoming
    print("guards passed",flush=True)
    pending=request("A");capture("03_Pending")
    js("loadPairing()")
    js("[...document.querySelectorAll('#pairRequests button')].find(b=>b.textContent==='Đối chiếu và chấp nhận').click()")
    capture("09_Confirmation")
    js("document.querySelector('#confirmCode').value="+json.dumps(pending["code"])+";document.querySelector('#acceptPair').click()")
    until(lambda:any(r["id"]==pending["id"] and r["state"]=="ACCEPTED" for r in api("R","pairing")["requests"]))
    api("A","pairing/poll",{"id":pending["id"]});capture("04_Accepted")
    response=requests.get(urls["R"]+"/peer/index",cert=(str(data/"A.pem"),str(data/"A.key")),verify=str(bundle),timeout=8);assert response.status_code==200
    rejected=request("B");api("R","pairing/decide",{"id":rejected["id"],"accept":"false"});api("B","pairing/poll",{"id":rejected["id"]});capture("05_Rejected")
    accepted=request("B");api("R","pairing/decide",{"id":accepted["id"],"accept":"true","code":accepted["code"]});api("B","pairing/poll",{"id":accepted["id"]})
    api("R","pairing/revoke",{"device":pending["device"]});capture("06_Revoked")
    response=requests.get(urls["R"]+"/peer/index",cert=(str(data/"A.pem"),str(data/"A.key")),verify=str(bundle),timeout=8);assert response.status_code==403
    again=request("A");api("R","pairing/decide",{"id":again["id"],"code":again["code"],"accept":"true"});api("A","pairing/poll",{"id":again["id"]})
    # Receiver trusts A/B. Enable restricted source service as well: both approved R by polling.
    for role in "AB":api(role,"pairing/policy",{"restricted":"true"})
    sample=os.urandom(12*1024*1024);digest=hashlib.sha256(sample).hexdigest()
    for role in "AB":
        file=data/role/"CK03.bin";file.write_bytes(sample);assert api(role,"share",{"path":str(file)})["id"]==digest
    api("R","peers",{"peers":"\n".join(urls[r] for r in "AB")});api("R","settings",{"downloadLimitKiB":"2048","scheduler":"round-robin"})
    api("R","discover",{});api("R","download",{"id":digest})
    until(lambda:0<api("R","status")["jobs"][0]["completedChunks"]<12)
    api("R","pause",{"id":digest});until(lambda:not api("R","status")["jobs"][0]["running"])
    stop(procs["R"]);start("R");saved=api("R","status")["jobs"][0]["completedChunks"];assert 0<saved<12
    assert api("R","pairing")["restricted"] and len(api("R","pairing")["trusted"])==2
    api("R","resume",{"id":digest});job=until(lambda:next((x for x in api("R","status")["jobs"] if x["state"]=="COMPLETED"),None))
    assert len(job["sources"])==2 and hashlib.sha256(Path(job["output"]).read_bytes()).hexdigest()==digest
    cmd("Page.reload");until(lambda:js("typeof go==='function'"));js("go(1);refresh()");capture("07_Transfer")
    request("B");js("go(6);loadPairing()")
    print("Waiting for real expiration",flush=True)
    time.sleep(121)
    assert any(r["state"]=="EXPIRED" for r in api("R","pairing")["requests"])
    capture("08_Expired")
    results={"scope":"three JVMs, IPv4 loopback, verified mutual TLS","ports":ports,"bytes":len(sample),"sha256":digest,"sources":job["sources"],"restoredChunks":saved,"state":job["state"],"browser":"Chrome via temporary loopback mTLS administration bridge","secrets":"excluded"}
    (out/"results.json").write_text(json.dumps(results,indent=2),encoding="utf8")
    sheet=Image.new("RGB",(960,1500),"white")
    for i,img in enumerate(sorted(out.glob("[0-9]*.png"))):
        with Image.open(img) as im:sheet.paste(ImageOps.contain(im,(478,270)),(i%2*480,i//2*300))
        ImageDraw.Draw(sheet).text((i%2*480+5,i//2*300+275),img.stem,fill="black")
    sheet.save(out/"Tong_hop.png")
    with ZipFile(out/"CK03.zip","w",ZIP_DEFLATED) as z:
        for f in out.iterdir():
            if f.suffix in [".png",".json"]:z.write(f,f.name)
    print(json.dumps(results))
if __name__=="__main__":
    with ExitStack() as stack:run(stack)
