"""Windows, Python 3.10+, JDK 22. Isolated loopback measurements."""
from pathlib import Path
import csv, ctypes, hashlib, http.client, json, os, random, re, shutil, socket, ssl, subprocess, sys, tempfile, time, uuid
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
from time import perf_counter as now, sleep

if __name__!='__main__':raise ImportError('Run as script')
if sys.platform!='win32':raise SystemExit('Windows required')
if len(sys.argv)>1 and sys.argv[1] not in ('quick','matrix','compare','recovery','edges','protocol','all'):
    raise SystemExit('quick | matrix | compare | recovery | edges | protocol | all')
root = Path(__file__).resolve().parent
jar = root/'target/lan-transfer.jar'
base = root/'.build'
base.mkdir(exist_ok=True)
check_dir=root/'benchmark-results'
if check_dir.resolve()!=check_dir:raise SystemExit('Unexpected results path')
assert base.resolve()==base and jar.is_file()
work = Path(tempfile.mkdtemp(prefix='jvm32-',dir=base))
out = root/'benchmark-results'/work.name
out.mkdir(parents=True)
print(out,flush=True)
MB=1048576
host='127.0.0.1'
blob=random.Random(32).randbytes(8*MB)
sha=lambda b:hashlib.sha256(b).hexdigest()
fid=sha(blob)
nodes={}
peak=0
ports={k:21081+i for i,k in enumerate('ABCDE')}
ports.update({'R'+str(i):21100+i for i in range(1,6)})
ports.update(P=21086,S=21201,X=21202)
rr='round-robin'
rf='rarest-first'
def check(ok,msg):
    if not ok: raise ValueError(msg)
def ram():
    buf=(ctypes.c_ulonglong*8)()
    buf[0]=64
    check(ctypes.windll.kernel32.GlobalMemoryStatusEx(buf),'memory')
    return buf[2]//MB
def tcp(ps):
    # One row per established source-side connection (IPv4).
    size=ctypes.c_ulong(1024*1024)
    buf=ctypes.create_string_buffer(size.value)
    if ctypes.windll.iphlpapi.GetTcpTable(buf,ctypes.byref(size),False): return -1
    import struct
    return sum(s==5 and socket.ntohs(p&65535) in ps for s,ip,p,remote,rp in struct.iter_unpack('<IIIII',buf.raw[4:size.value][:20*struct.unpack_from('<I',buf)[0]]))
def safe_delete(d):
    check(work.resolve()==work and d.parent==work and d.resolve()==d and d.is_dir(),'unsafe path')
    for attempt in range(10):
        try:
            shutil.rmtree(d)
            return
        except PermissionError:
            if attempt==9:raise
            sleep(.15)
def stop(k):
    n=nodes.get(k)
    if not n:return
    if n.p.poll() is None:n.p.kill()
    n.p.wait(timeout=8)
    nodes.pop(k)
def clear():
    for k in list(nodes):stop(k)
    for d in work.iterdir():
        if d.is_dir():safe_delete(d)
def log(name,row):
    file=out/(name+'.csv')
    first=not file.exists()
    with file.open('a',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,list(row))
        if first:w.writeheader()
        w.writerow(row)
def path(k):return work/k
def share(k,b=blob,file='sample.bin'):
    folder=path(k)/'shared'
    folder.mkdir(exist_ok=True,parents=True)
    (folder/file).write_bytes(b)
class Node:
    def __init__(self,k,tls=None):
        global peak
        free=ram()
        check(free>1100,'RAM guard')
        check(k not in nodes,'duplicate')
        self.k=k
        self.port=ports[k]
        self.ctx=tls
        self.url=('https' if tls else 'http')+'://'+host+':'+str(self.port)
        for typ in [socket.SOCK_STREAM,socket.SOCK_DGRAM]:
            with socket.socket(socket.AF_INET,typ) as s:
                s.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
                s.bind((host,self.port))
        folder=path(k)
        folder.mkdir(exist_ok=True)
        java=Path(os.getenv('JAVA_HOME',r'C:\Program Files\Java\jdk-22'))/'bin/java.exe'
        check(java.is_file(),'JAVA_HOME')
        args=[str(java),'-Xms16m','-Xmx128m','-XX:ActiveProcessorCount=2','-jar',str(jar),'--bind',host,'--port',str(self.port),'--data',str(folder)]
        env=os.environ.copy()
        if tls:
            env['LAN_TLS_PASSWORD']=secret
            args+=['--tls-keystore',str(folder/'node.p12'),'--tls-truststore',str(folder/'trusted.p12'),'--tls-client-auth','true' if k=='S' else 'false']
        with (folder/'node.log').open('ab') as f:
            self.p=subprocess.Popen(args,cwd=folder,stdout=f,stderr=f,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
        nodes[k]=self
        end=now()+15
        while now()<end:
            check(self.p.poll() is None,'startup '+k)
            try:
                self.token=re.search(rb"const TOKEN='([^']+)'",self.req('/')).group(1).decode()
                self.api()
                break
            except OSError:sleep(.06)
        else:raise TimeoutError(k)
        peak=max(peak,len(nodes))
        log('nodes',dict(node=k,port=self.port,pid=self.p.pid,live=len(nodes),freeMiB=free))
    def req(self,url,data=None):
        c=http.client.HTTPSConnection(host,self.port,timeout=8,context=self.ctx) if self.ctx else http.client.HTTPConnection(host,self.port,timeout=8)
        try:
            h={'X-Lan-Token':self.token,'Content-Type':'application/x-www-form-urlencoded'} if url.startswith('/api/') else {}
            c.request('GET' if data is None else 'POST',url,None if data is None else urlencode(data),h)
            r=c.getresponse()
            b=r.read()
            check(r.status==200,(url,r.status,b[:120]))
            return b
        finally:c.close()
    def api(self,a='status',**kw):return json.loads(self.req('/api/'+a,kw or None))
    def config(self,src,limit,mode):
        self.api('peers',peers='\n'.join(nodes[k].url for k in src))
        self.api('settings',scheduler=mode,downloadLimitKiB=limit)
    def job(self,i=fid):return next(x for x in self.api()['jobs'] if x['id']==i)
    def wait(self,pred,i=fid,secs=40):
        end=now()+secs
        while now()<end:
            j=self.job(i)
            if pred(j):return j
            check(j['state']!='ERROR',j['message'])
            sleep(.045)
        raise TimeoutError((self.k,j['state'],j['completedChunks']))
def done(j):return j['state']=='COMPLETED' and not j['running']
def count(j):return j['completedChunks']
def dist(j):
    return ' '.join(next(k for k,p in ports.items() if u.endswith(':'+str(p)))+'='+str(v) for u,v in sorted(j['sources'].items())) or '-'
def inspect_job(n,j):
    i=j['id']
    folder=path(n.k)/'transfers'/i
    h=(folder/'manifest.txt').read_text().splitlines()
    check(h[1]==i,'manifest')
    valid={a for a,x in enumerate(h[5:]) if x and (f:=folder/(str(a)+'.chunk')).exists() and sha(f.read_bytes())==x}
    return valid
def result(t,n,j,start,finish,src,limit,mode,connections='',order='',extra='',repeat=1):
    f=Path(j['output'])
    check(f.resolve().parent==path(n.k)/'downloads','isolation')
    digest=sha(f.read_bytes())
    valid=len(inspect_job(n,j))
    dt=finish-start
    ok=done(j) and digest==j['id'] and valid==count(j)==j['chunks'] and f.stat().st_size==j['size']
    log('runs',dict(case=t,run=repeat,node=n.k,sources=src,scheduler=mode,KiBs=limit,seconds=round(dt,4),MiBs=round(j['size']/MB/dt,4),tcpPeak=connections,bytes=j['size'],chunks=j['chunks'],valid=valid,bySource=dist(j),errors=j['failedRequests'],retry=j['retryRequests'],switches=j['failoverAttempts'],state=j['state'],expected=j['id'],actual=digest,requests=order,note=extra,verdict='PASS' if ok else 'FAIL'))
    print(t,n.k,round(dt,3),dist(j),valid,ok,order,extra,flush=True)
    check(ok,'verification')
def start_sources(src):
    for k in src:
        if k not in nodes:
            if not path(k).exists():share(k)
            Node(k)
        check(fid.encode() in nodes[k].req('/peer/index'),'index')
def matrix(t,src,num):
    start_sources(src)
    rs=[Node('R'+str(i+1)) for i in range(num)]
    for n in rs:n.config(src,8192,rr)
    start=now()
    with ThreadPoolExecutor(num) as pool:
        list(pool.map(lambda n:n.api('download',id=fid),rs))
    last={}
    high=-1
    overlap=0
    while len(last)<num and now()-start<30:
        high=max(high,tcp({ports[k] for k in src}))
        jobs=[n.job() for n in rs]
        overlap=max(overlap,sum(j['running'] for j in jobs))
        for n,j in zip(rs,jobs):
            if done(j):last.setdefault(n,(j,now()))
        sleep(.045)
    check(len(last)==num,'timeout')
    for n,(j,end) in last.items():
        result(t,n,j,start,end,src,8192,rr,high,extra='overlap='+str(overlap))
        check(sum(j['sources'].values())==8 and overlap==num,'accounting or overlap')
    for n in rs:
        stop(n.k)
        safe_delete(path(n.k))
def test(fn):
    try:fn()
    except Exception as e:
        import traceback
        traceback.print_exc()
        log('errors',dict(error=type(e).__name__,line=traceback.extract_tb(e.__traceback__)[-1].lineno))
    finally:clear()
def algorithm(scenario,mode,rep):
    src='AP' if scenario=='partial' else 'AB'
    start_sources('A' if scenario=='partial' else 'AB')
    if scenario=='partial':
        p=Node('P')
        p.config('A',4096,rr)
        p.api('download',id=fid)
        p.wait(lambda j:count(j)>=4)
        p.api('pause',id=fid)
        p.wait(lambda j:not j['running'])
        stop('P')
        for f in (path('P')/'transfers'/fid).glob('*.chunk'):
            if int(f.stem)>=4:f.unlink()
        p=Node('P')
        check(sorted(json.loads(p.req('/peer/availability?id='+fid))['chunks'])==list(range(4)),'partial')
    n=Node('R1')
    n.config(src,4096,mode)
    start=now()
    n.api('download',id=fid)
    events={}
    cut=0
    while now()-start<35:
        j=n.job()
        for line in reversed(j['events']):
            if '[REQUEST]' in line:
                events[line]=re.search(r'\s(\d+) .*:(\d+)$',line).group(1)+'@'+line.split(':')[-1]
        if scenario=='drop' and not cut and count(j)>=4:
            cut=count(j)
            stop('A')
        if done(j):break
        sleep(.055)
    result(scenario,n,j,start,now(),src,4096,mode,order=' '.join(events.values()),extra='cut='+str(cut),repeat=rep)
    check(len(events)>=8 and (scenario!='drop' or cut==4),'request coverage or intervention')
def comparison():
    for scenario in ('full', 'partial', 'drop'):
        for rep in (1,2,3):
            for mode in ((rr,rf) if rep!=2 else (rf,rr)):
                test(lambda:algorithm(scenario,mode,rep))

def faults(i):
    t='T'+str(i).zfill(2)
    src='ABC' if i==10 else 'AB'
    start_sources(src)
    n=Node('R1')
    n.config(src,2048,rr)
    start=now()
    n.api('download',id=fid)
    def record(event,a,b,at):
        x=inspect_job(n,b)
        log('steps',dict(case=t,event=event,before=count(a),after=count(b),validDisk=len(x),retained=len(before_set & x),left=8-count(b),state1=a['state'],state2=b['state'],source1=dist(a),source2=dist(b),seconds=round(now()-at,4),recoveries=b['recoveryCount']))
        check(len(x)>=count(b),'disk')
    j=n.wait(lambda j:count(j)>=2)
    before_set=inspect_job(n,j)
    at=now()
    if i in (9,10):
        for k in ('AB' if i==10 else 'A'):
            before_set=inspect_job(n,j)
            at=now()
            stop(k)
            b=n.wait(lambda x:count(x)>count(j))
            record('stop '+k,j,b,at)
            j=b
        check(j['state']!='COMPLETED','late cut')
    if i in (11,12,15,16):
        stop('A')
        stop('B')
        b=n.wait(lambda x:x['state']=='WAITING')
        record('all off',j,b,at)
        check(count(b)<8 and before_set<=inspect_job(n,b),'waiting')
        j=b
        if i in (11,12):
            at=now()
            before_set=inspect_job(n,j)
            start_sources('AB' if i==11 else 'B')
            b=n.wait(lambda x:count(x)>count(j))
            record('auto',j,b,at)
            j=b
    if i==17 or i in (20,21):
        n.api('pause',id=fid)
        b=n.wait(lambda x:not x['running'])
        record('pause',j,b,at)
        check(b['state']=='PAUSED' and count(b)<8,'pause')
        j=b
        if i==17:
            before_set=inspect_job(n,j)
            at=now()
            n.api('resume',id=fid)
            b=n.wait(lambda x:count(x)>count(j))
            record('resume',j,b,at)
    if i==18:j=n.wait(done)
    if i in (13,14,15,16,18,19,20,21):
        for m in range(2 if i==14 else 1):
            before_set=inspect_job(n,j)
            at=now()
            stop('R1')
            damaged=i in (20,21)
            if damaged:
                shutil.copytree(path('R1'),path('copy'))
                f=path('copy')/'transfers'/fid/(str(min(before_set))+'.chunk')
                if i==20:
                    with f.open('r+b') as h:
                        v=h.read(1)[0]
                        h.seek(0)
                        h.write(bytes([v^1]))
                else:f.unlink()
                ports['copy']=21102
            n=Node('copy' if damaged else 'R1')
            b=n.job()
            record('restart'+str(m+1),j,b,at)
            check(b['state']==('COMPLETED' if i==18 else 'PAUSED'),'restart state')
            check(len(before_set & inspect_job(n,b))==len(before_set)-int(damaged),'preserved')
            check(sum(b['sources'].values())==count(b)+int(damaged),'ledger')
            if i==18:
                check(b['downloadedBytes']==j['downloadedBytes'] and b['sources']==j['sources'],'completed')
                break
            if i in (15,16):start_sources('A' if i==15 else 'B')
            at=now()
            before_set=inspect_job(n,b)
            n.api('resume',id=fid)
            j=n.wait(lambda x:count(x)>count(b))
            record('resume'+str(m+1),b,j,at)
    j=n.wait(done)
    result(t,n,j,start,now(),src,2048,rr,extra='cumulative='+str(sum(j['sources'].values())))
    check(sum(j['sources'].values())==8+int(i in (20,21)),'contributions')
def recovery():
    for i in range(9,22):test(lambda:faults(i))
def edges(i):
    if i==22:
        files=[('A',b'one','same.bin'),('B',b'two','same.bin')]
    elif i==23:files=[('A',blob[:MB],'first.bin'),('B',blob[:MB],'alias.bin')]
    elif i==24:files=[('A',blob[:size],str(size)+'.bin') for size in (0,1,MB-1,MB,MB+1,4*MB+19)]
    else:files=[('A',blob[:2*MB+z],str(z)+'.bin') for z in range(4)]
    for k,data,name in files:share(k,data,name)
    src=''.join(sorted({x[0] for x in files}))
    for k in src:Node(k)
    n=Node('R1')
    n.config(src,4096,rf)
    discovered=n.api('discover',dummy='1')['files']
    ids=list(dict.fromkeys(sha(x[1]) for x in files))
    check(sorted(ids)==sorted(x['id'] for x in discovered),'identity')
    if i==23:check(len(discovered[0]['sources'])==2,'merged')
    starts={}
    for f in ids:
        starts[f]=now()
        n.api('download',id=f)
        if i!=25:result('T'+str(i),n,n.wait(done,f),starts[f],now(),src,4096,rf,extra='catalog='+str(len(discovered)))
    if i==25:
        live=sum(x['running'] for x in n.api()['jobs'])
        check(live==4,'overlap')
        for f in ids:result('T25',n,n.wait(done,f),starts[f],now(),src,4096,rf,extra='live='+str(live))
    check(len(list((path('R1')/'downloads').iterdir()))==len(ids),'output count')
    for f in ids:check(sha(Path(n.job(f)['output']).read_bytes())==f,'overwrite')
def boundary():
    for i in range(22,26):test(lambda:edges(i))
def protocol():
    ports.update(A=21211,B=21212,C=21213)
    for k in 'ABC':
        share(k,b'x','tiny.bin')
        Node(k)
    a=nodes['A']
    wire=Path(os.getenv('ProgramFiles'))/'Wireshark'
    capture=path('A')/'small.pcapng'
    proc=None
    if (wire/'dumpcap.exe').is_file():
        filt='src host 127.0.0.1 and dst host 127.0.0.1 and (tcp port 21211 or udp portrange 21211-21213)'
        proc=subprocess.Popen([str(wire/'dumpcap.exe'),'-i',r'\Device\NPF_Loopback','-f',filt,'-s','512','-a','duration:6','-a','filesize:256','-w',str(capture)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        sleep(2)
    try:
        nonce=uuid.uuid4().hex
        ids=set()
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            s.bind((host,0));s.settimeout(2)
            for k in 'ABC':
                peer=(host,ports[k])
                s.sendto(('LANFILE-DISCOVER/1 '+nonce).encode(),peer)
                data,address=s.recvfrom(512)
                fields=data.decode().split()
                check(address==peer and fields[:3]==['LANFILE-NODE/1',nonce,str(peer[1])],'nonce')
                ids.add(fields[3])
        check(len(ids)==3,'instance')
        log('protocol',dict(item='UDP',observed='3 distinct instances, nonce and port OK'))
        i=sha(b'x')
        for name,suffix in [('index',''),('manifest','?id='+i),('availability','?id='+i),('chunk','?id='+i+'&index=0')]:
            b=a.req('/peer/'+name+suffix)
            check((b==b'x' if name=='chunk' else i.encode() in b),'peer '+name)
            log('protocol',dict(item='GET '+name,observed='200 bytes='+str(len(b))))
    finally:
        if proc:
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    if proc and proc.returncode==0:
        lines=subprocess.check_output([str(wire/'tshark.exe'),'-r',str(capture),'-d','tcp.port==21211,http','-T','fields','-e','frame.number','-e','tcp.stream','-e','tcp.flags','-e','http.request.method','-e','http.request.uri','-e','http.response.code','-e','udp.length'],timeout=15).decode()
        for line in lines.splitlines():
            no,stream,flags,method,uri,code,udp=line.split('\t')
            log('frames',dict(frame=no,stream=stream,flags=flags,method=method,path=uri.split('?')[0],code=code,udpLength=udp))
        log('protocol',dict(item='capture',observed=str(capture.stat().st_size)+' bytes'))
def secure():
    global secret
    from cryptography.hazmat.primitives.serialization import pkcs12,Encoding,PrivateFormat,BestAvailableEncryption
    secret=uuid.uuid4().hex
    env=dict(os.environ,LAN_TLS_PASSWORD=secret)
    tools=path('cert')
    tools.mkdir()
    shutil.copyfile(root/'setup-tls.ps1',tools/'setup-tls.ps1')
    for k in 'SX':
        subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(tools/'setup-tls.ps1'),'-NodeName',k],env=env,check=True,timeout=30,stdout=subprocess.DEVNULL)
        shutil.copytree(tools/'.tls'/k,path(k))
    for k,peer in [('S','X'),('X','S')]:
        keytool=Path(os.getenv('JAVA_HOME',r'C:\Program Files\Java\jdk-22'))/'bin/keytool.exe'
        subprocess.run([str(keytool),'-importcert','-noprompt','-alias','other','-file',str(path(peer)/'node.cer'),'-keystore',str(path(k)/'trusted.p12'),'-storepass:env','LAN_TLS_PASSWORD'],env=env,check=True,timeout=12)
    def context(k,client):
        ctx=ssl.create_default_context(cafile=str(path(k)/'node.cer'))
        ctx.minimum_version=ssl.TLSVersion.TLSv1_3
        if client:
            pw=secret.encode()
            key,cert,_=pkcs12.load_key_and_certificates((path('X')/'node.p12').read_bytes(),pw)
            pem=tools/'client.pem'
            pem.write_bytes(key.private_bytes(Encoding.PEM,PrivateFormat.PKCS8,BestAvailableEncryption(pw)))
            ctx.load_cert_chain(str(path('X')/'node.cer'),str(pem),pw)
            pem.unlink()
        return ctx
    share('S')
    sc=context('S',True)
    s=Node('S',sc)
    with socket.create_connection((host,s.port),timeout=5) as sock:
        with sc.wrap_socket(sock,server_hostname=host) as conn:
            log('protocol',dict(item='TLS',observed=conn.version()))
    client=http.client.HTTPSConnection(host,s.port,context=context('S',False),timeout=5)
    try:
        client.request('GET','/peer/index')
        client.getresponse()
        raise ValueError('anonymous accepted')
    except (ssl.SSLError,ConnectionResetError,http.client.RemoteDisconnected) as err:
        log('protocol',dict(item='no client certificate',observed=type(err).__name__+' '+str(getattr(err,'reason','closed'))))
    finally:client.close()
    n=Node('X',context('X',False))
    n.config('S',4096,rf)
    at=now()
    n.api('download',id=fid)
    result('HTTPS',n,n.wait(done),at,now(),'S',4096,rf,extra='mTLS')
def main(group):
    try:
        if group in ('quick','matrix','all'):
            for i,(a,b) in enumerate([(1,1),(2,1),(3,1),(5,1),(2,2),(2,3),(3,3),(5,5)],1):
                if group=='quick' and i!=2:continue
                test(lambda:matrix('T%02d'%i,'ABCDE'[:a],b))
        # GROUPS
    finally:
        clear()
        work.rmdir()
        print('Peak JVM',peak,flush=True)
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'quick')
