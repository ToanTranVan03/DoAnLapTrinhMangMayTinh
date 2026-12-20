from ck0736fix_common import *
import subprocess,traceback
src=S/'udp-src/vn/doan/laptrinhmang';src.mkdir(parents=True,exist_ok=True)
body=(R/'src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java').read_text(encoding='utf8')
body=body.replace('listener.setDaemon(true); listener.start();','listener.setDaemon(true); listener.start(); System.out.println("TRACE READY " + System.nanoTime()+" port="+socket.getLocalPort()+" alive="+listener.isAlive());')
body=body.replace('client.send(new DatagramPacket(request, request.length, address, port));','System.out.println("TRACE SEND "+System.nanoTime()+" target="+address+":"+port); client.send(new DatagramPacket(request, request.length, address, port));')
body=body.replace('var peer = parse(reply,nonce,ports);','var peer = parse(reply,nonce,ports); System.out.println("TRACE RECEIVE "+System.nanoTime()+" port="+reply.getPort()+" parsed="+(peer!=null)+" bytes="+reply.getLength());')
body=body.replace('socket.send(new DatagramPacket(reply, reply.length, packet.getAddress(), packet.getPort()));','System.out.println("TRACE RESPOND "+System.nanoTime()+" port="+socket.getLocalPort()+" remotePort="+packet.getPort()); socket.send(new DatagramPacket(reply, reply.length, packet.getAddress(), packet.getPort()));')
(src/'PeerDiscovery.java').write_text(body,encoding='utf8')
java='''package vn.doan.laptrinhmang;
import java.net.*;import java.util.*;import java.nio.file.*;
public class DiscoveryTraceTest {
 static int port(PeerDiscovery p)throws Exception{var f=PeerDiscovery.class.getDeclaredField("socket");f.setAccessible(true);return ((DatagramSocket)f.get(p)).getLocalPort();}
 public static void main(String[] args)throws Exception{
  for(int i=0;i<100;i++){
   PeerDiscovery a=null,b=null,r=null;long t=System.nanoTime();
   try{
    if(i%3==0)r=new PeerDiscovery("127.0.0.1",0,"https");
    if(i%3==1){b=new PeerDiscovery("127.0.0.1",0,"https");a=new PeerDiscovery("127.0.0.1",0,"https");}
    else{a=new PeerDiscovery("127.0.0.1",0,"https");b=new PeerDiscovery("127.0.0.1",0,"https");}
    if(r==null)r=new PeerDiscovery("127.0.0.1",0,"https");
    int ap=port(a),bp=port(b),rp=port(r);var expected=new TreeSet<>(List.of("https://127.0.0.1:"+ap,"https://127.0.0.1:"+bp));
    if(i%5==1){a.close();a=null;expected.remove("https://127.0.0.1:"+ap);}
    if(i%5==2){a.close();a=new PeerDiscovery("127.0.0.1",ap,"https");}
    if(i%5==3){b.close();b=null;expected.remove("https://127.0.0.1:"+bp);}
    if(i%5==4){b.close();b=new PeerDiscovery("127.0.0.1",bp,"https");}
    var actual=new TreeSet<>(PeerDiscovery.find(List.of(ap,bp,rp),rp));
    boolean ok=expected.equals(actual);System.out.println("RESULT "+i+" "+(ok?"PASS":"FAIL")+" expected="+expected+" actual="+actual+" nanos="+(System.nanoTime()-t));
   }finally{if(a!=null)a.close();if(b!=null)b.close();if(r!=null)r.close();}
  }
  // Reproduce one specific fixture risk without claiming it caused the historical failures.
  try(var occupied=new DatagramSocket(new InetSocketAddress("127.0.0.1",0));var n=new LanNode("127.0.0.1",occupied.getLocalPort(),Path.of(args[0]))){
   n.start();var f=LanNode.class.getDeclaredField("discoveryMessage");f.setAccessible(true);System.out.println("CONTROLLED_UDP_COLLISION "+f.get(n));
   if(!PeerDiscovery.find(List.of(n.port()),0).isEmpty())throw new AssertionError("Unexpected discovery when own UDP listener could not bind");
  }
 }
}
'''
(src/'DiscoveryTraceTest.java').write_text(java,encoding='utf8')
cp=str(R/'target/classes')+';'+str(R/'target/lib/*');out=S/'udp-classes';out.mkdir(exist_ok=True)
c.command([c.J/'javac.exe','-encoding','UTF-8','--release','21','-cp',cp,'-d',out,src/'PeerDiscovery.java',src/'DiscoveryTraceTest.java'],'udp-compile.log')
c.command([c.J/'java.exe','-cp',str(out)+';'+cp,'vn.doan.laptrinhmang.DiscoveryTraceTest',S/'udp-collision-data'],'udp-trace.log',timeout=240)
text=(V/'udp-trace.log').read_text(encoding='utf8');rows=[]
for line in text.splitlines():
 if line.startswith('RESULT '):
  a=line.split(' ',3);rows.append(dict(cycle=int(a[1]),status=a[2],detail=a[3]))
save('udp.json',rows);save('udp-instrumentation.json',{'productModified':False,'method':'Diagnostic-only copy of PeerDiscovery compiled in a separate classpath; original logic plus timestamp statements','originalHash':c.sha(R/'src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java'),'diagnosticHash':c.sha(src/'PeerDiscovery.java'),'controlledCollision':'Occupying same-number UDP port proves TCP allocation does not reserve UDP. Historical root cause remains unproven without original listener log.'})
checkpoint('udp-grouped','PASS' if len(rows)==100 and all(x['status']=='PASS' for x in rows) else 'FAIL',trials=len(rows))
