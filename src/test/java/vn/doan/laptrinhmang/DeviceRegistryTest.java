package vn.doan.laptrinhmang;

import java.nio.file.*;
import java.time.*;
import java.net.*;
import java.util.*;
import java.util.concurrent.*;

public class DeviceRegistryTest {
    static void check(boolean condition,String test) {
        if (!condition) throw new AssertionError(test);
        System.out.println("PASS "+test);
    }
    static class Time extends Clock {
        long now;
        public long millis(){return now;}
        public Instant instant(){return Instant.ofEpochMilli(now);}
        public ZoneId getZone(){return ZoneOffset.UTC;}
        public Clock withZone(ZoneId z){return this;}
    }
    static DeviceRegistry.Peer peer(String id,String session,int port){
        return new DeviceRegistry.Peer(id,session,"Node","http://127.0.0.1:"+port,2);
    }
    public static void main(String[] args) throws Exception {
        var root=Files.createTempDirectory(Path.of("target"),"ck02-test");
        var a=new NodeIdentity(root);
        check(Files.exists(root.resolve("device.properties")),"T01");
        var restart=new NodeIdentity(root);
        check(a.deviceId.equals(restart.deviceId),"T02");
        check(!a.instanceId.equals(restart.instanceId),"T03");
        var b=new NodeIdentity(Files.createDirectory(root.resolve("B")));
        var t=new Time(); var r=new DeviceRegistry(t,3);
        var a1=peer(a.deviceId.toString(),"one",8011);
        var b1=peer(b.deviceId.toString(),"two",8012);
        r.observe(a1); r.observe(b1);
        check(r.snapshot().size()==2,"T04");
        r.observe(a1); check(r.snapshot().size()==2,"T05");
        String nonce="a".repeat(32);
        byte[] raw=("LANFILE-NODE/1 "+nonce+" 8011 "+"f".repeat(32)).getBytes();
        var pkt=new DatagramPacket(raw,raw.length,InetAddress.getLoopbackAddress(),8011);
        check(PeerDiscovery.parse(pkt,"wrong",List.of(8011))==null,"T06");
        t.now=20000; check(r.snapshot().getFirst().get("status").equals("STALE"),"T07");
        t.now=30000; check(r.snapshot().getFirst().get("status").equals("EXPIRED"),"T08");
        r.observe(peer(a1.deviceId(),"three",8011));
        check(r.snapshot().getFirst().get("restarted").equals(true) && r.snapshot().getFirst().get("status").equals("ONLINE"),"T09");
        r.observe(peer(a1.deviceId(),"three",8013));
        check(r.snapshot().getFirst().get("endpoint").toString().endsWith(":8013"),"T10");
        a.rename("Máy của nhóm Sáu");check(new NodeIdentity(root).name().equals("Máy của nhóm Sáu"),"T11");
        boolean rejected=false;try{a.rename("<script>");}catch(IllegalArgumentException expected){rejected=true;}
        check(rejected,"T12");
        check(PeerDiscovery.parse(pkt,nonce,List.of(8011)).version()==1,"T13");
        check(LanNode.parsePeers("http://127.0.0.1:8011").size()==1,"T14");
        try(var pool=Executors.newFixedThreadPool(4)){
            var futures=new ArrayList<Future<?>>();
            for(int i=0;i<100;i++) futures.add(pool.submit(()->{r.observe(b1);r.snapshot();}));
            for(var future:futures) future.get();
        }
        check(r.snapshot().size()==2,"T15");
        r.observe(peer(a1.deviceId(),"four",8014));r.observe(peer("extra","five",8015));
        check(r.snapshot().size()==3,"T16");
        check(r.snapshot().stream().filter(x->x.get("collision").equals(true)).count()==2,"T17");
    }
}
