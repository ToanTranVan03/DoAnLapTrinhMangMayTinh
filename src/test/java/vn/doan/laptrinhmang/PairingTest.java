package vn.doan.laptrinhmang;

import java.nio.file.*;
import java.security.cert.*;
import java.time.*;
import java.util.*;

public final class PairingTest {
    static int count;
    static void check(boolean result,String message) {
        if(!result)throw new AssertionError(message);
        count++;System.out.println("PASS "+message);
    }
    interface Action {void run() throws Exception;}
    static void reject(Action action,String message) throws Exception {
        try {action.run();}catch(IllegalArgumentException expected){check(true,message);return;}
        throw new AssertionError(message);
    }
    static class Time extends Clock {
        long now=System.currentTimeMillis();
        public long millis(){return now;}
        public Instant instant(){return Instant.ofEpochMilli(now);}
        public ZoneId getZone(){return ZoneOffset.UTC;}
        public Clock withZone(ZoneId zone){return this;}
    }
    static Path identity(Path root,String name) throws Exception {
        var method=SecurityLifecycleTest.class.getDeclaredMethod("identity",Path.class,String.class,String.class);
        method.setAccessible(true);
        return (Path)method.invoke(null,root,name,"dns:localhost,ip:127.0.0.1");
    }
    public static void main(String[] args) throws Exception {
        Path root=Files.createTempDirectory(Path.of("target"),"ck03-unit");
        Path a=identity(root,"a"),b=identity(root,"b");
        var method=SecurityLifecycleTest.class.getDeclaredMethod("trust",Path.class,String.class,String[].class);
        method.setAccessible(true);
        Path trust=(Path)method.invoke(null,root,"trust",new String[]{"a","b"});
        var tls=TlsSettings.load(b,trust,"test-only-password".toCharArray(),true);
        X509Certificate cert,other;
        try(var in=Files.newInputStream(root.resolve("a.cer"))){cert=(X509Certificate)CertificateFactory.getInstance("X.509").generateCertificate(in);}
        try(var in=Files.newInputStream(root.resolve("b.cer"))){other=(X509Certificate)CertificateFactory.getInstance("X.509").generateCertificate(in);}
        Path data=Files.createDirectory(root.resolve("data"));
        var id=new NodeIdentity(data);var clock=new Time();var service=new PairingService(id,tls,data,clock);
        String remote=UUID.randomUUID().toString(),session=UUID.randomUUID().toString();
        var form=new HashMap<>(Map.of("request",UUID.randomUUID().toString(),"device",remote,"instance",session,"name","Máy nguồn"));
        var response=service.receive("request",form,cert);
        check(response.get("code").matches("[0-9]{6}"),"six digit code");
        reject(()->service.receive("request",form,cert),"request replay rejected");
        String request=form.get("request"),code=response.get("code");
        reject(()->service.decide(request,code.equals("000000")?"111111":"000000",true),"wrong code rejected");
        service.decide(request,code,true);
        check(new TrustedDevices(data).matches(UUID.fromString(remote),cert),"persisted public key approval");
        check(!new TrustedDevices(data).matches(UUID.fromString(remote),other),"changed cryptographic key rejected");
        reject(()->service.decide(request,code,true),"decision replay rejected");
        var restarted=new PairingService(new NodeIdentity(data),tls,data,clock);
        check(((Map<?,?>)restarted.snapshot().get("trusted")).size()==1,"restart retains trust");
        check(((List<?>)restarted.snapshot().get("requests")).isEmpty(),"restart drops pending secret state");
        service.restrict(true);
        check(new PairingService(id,tls,data,clock).snapshot().get("restricted").equals(true),"access policy durable");
        service.revoke(remote);
        check(new TrustedDevices(data).snapshot().isEmpty(),"revocation durable");
        form.put("request",UUID.randomUUID().toString());response=service.receive("request",form,cert);
        String expire=form.get("request"),expiredCode=response.get("code");clock.now+=120000;
        reject(()->service.decide(expire,expiredCode,true),"expiry at exact boundary");
        form.put("request",UUID.randomUUID().toString());service.receive("request",form,cert);
        service.decide(form.get("request"),"",false);
        check(service.receive("status",Map.of("request",form.get("request"),"instance",session),cert).get("state").equals("REJECTED"),"explicit rejection");
        form.put("request",UUID.randomUUID().toString());var lock=service.receive("request",form,cert);
        String wrong=lock.get("code").equals("000000")?"111111":"000000";
        for(int i=0;i<3;i++)reject(()->service.decide(form.get("request"),wrong,true),"attempt limit "+i);
        reject(()->service.decide(form.get("request"),lock.get("code"),true),"locked request rejects correct code");
        var plain=new PairingService(id,null,Files.createDirectory(root.resolve("plain")),clock);
        reject(()->plain.restrict(true),"HTTP cannot enable trusted-only");
        reject(()->service.receive("status",Map.of("request",request,"instance",session),other),"status bound to cryptographic identity");
        reject(()->service.receive("status",Map.of("request",request,"instance",UUID.randomUUID().toString()),cert),"status bound to process instance");
        reject(()->service.receive("unknown",Map.of(),cert),"unknown operation rejected");
        var pins=new TrustedDevices(data);
        pins.approve(UUID.fromString(remote),cert);
        check(pins.contains(cert),"authorization independent of IP address");
        check(!pins.contains(other),"unapproved key cannot inherit device permission");
        System.out.println("PAIRING TESTS PASSED ("+count+" assertions)");
    }
}
