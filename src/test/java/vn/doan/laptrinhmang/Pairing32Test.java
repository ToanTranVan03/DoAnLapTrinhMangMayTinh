package vn.doan.laptrinhmang;

import java.io.*;
import java.nio.file.*;
import java.time.*;
import java.util.*;
import org.bouncycastle.crypto.*;
import org.bouncycastle.crypto.agreement.jpake.*;

public final class Pairing32Test {
    private static int checks;
    private static void check(boolean value,String label) {
        if(!value)throw new AssertionError(label);
        checks++;System.out.println("PASS "+label);
    }
    private interface Action {void run() throws Exception;}
    private static void rejected(Action action,String label) throws Exception {
        try {action.run();}
        catch(IllegalArgumentException|IllegalStateException|IOException|CryptoException expected){check(true,label);return;}
        throw new AssertionError(label);
    }
    private static final class Time extends Clock {
        long now=1_800_000_000_000L;
        public long millis(){return now;}
        public Instant instant(){return Instant.ofEpochMilli(now);}
        public ZoneId getZone(){return ZoneOffset.UTC;}
        public Clock withZone(ZoneId zone){return this;}
    }
    private static void guard(Path root) throws Exception {
        var clock=new Time();var guard=new PairingGuard(root,clock);
        String id=UUID.randomUUID().toString();
        guard.request("peer",id);
        rejected(()->guard.request("peer",id),"request replay");
        var restored=new PairingGuard(root,clock);
        rejected(()->restored.request("peer",id),"replay blocked across restart");
        guard.request("peer",UUID.randomUUID().toString());guard.request("peer",UUID.randomUUID().toString());
        rejected(()->guard.request("peer",UUID.randomUUID().toString()),"per-peer rate limit");
        clock.now+=60_000;guard.request("peer",UUID.randomUUID().toString());check(true,"rate window reopens");
        check(!guard.failure("peer"),"first wrong code");
        check(!guard.failure("peer"),"second wrong code");
        check(guard.failure("peer"),"third wrong code locks");
        rejected(()->guard.check("peer"),"temporary lock enforced");
        var locked=new PairingGuard(root,clock);
        rejected(()->locked.check("peer"),"lock survives restart");
        clock.now+=59_999;rejected(()->locked.check("peer"),"lock holds before deadline");
        clock.now++;locked.check("peer");check(locked.remaining("peer")==3,"lock expires with fresh attempt budget");
        locked.failure("peer");locked.success("peer");check(locked.remaining("peer")==3,"success resets failure budget");
        var globalRoot=Files.createDirectory(root.resolve("global"));
        var global=new PairingGuard(globalRoot,clock);
        for(int i=0;i<12;i++)global.request("peer-"+i,UUID.randomUUID().toString());
        rejected(()->global.request("new-peer",UUID.randomUUID().toString()),"global flood limit");
        clock.now+=60_000;global.request("new-peer",UUID.randomUUID().toString());check(true,"global window reopens");
        for(int round=0;round<20;round++){
            clock.now+=60_001;
            for(int i=0;i<3;i++)global.request("rotating",UUID.randomUUID().toString());
        }
        check(true,"processed requests age out without restarting");
    }
    private static void jpake() throws Exception {
        var a=new JPAKEParticipant("node-A:key-A:instance-A:nonce-A","123456".toCharArray(),JPAKEPrimeOrderGroups.NIST_3072);
        var b=new JPAKEParticipant("node-B:key-B:instance-B:nonce-A","123456".toCharArray(),JPAKEPrimeOrderGroups.NIST_3072);
        var oneA=a.createRound1PayloadToSend();var oneB=b.createRound1PayloadToSend();
        a.validateRound1PayloadReceived(PakeWire.one(PakeWire.one(oneB)));
        b.validateRound1PayloadReceived(PakeWire.one(PakeWire.one(oneA)));
        var twoA=a.createRound2PayloadToSend();var twoB=b.createRound2PayloadToSend();
        a.validateRound2PayloadReceived(PakeWire.two(PakeWire.two(twoB)));
        b.validateRound2PayloadReceived(PakeWire.two(PakeWire.two(twoA)));
        var keyA=a.calculateKeyingMaterial();var keyB=b.calculateKeyingMaterial();
        check(keyA.equals(keyB),"J-PAKE shared key agrees");
        var threeA=a.createRound3PayloadToSend(keyA);var threeB=b.createRound3PayloadToSend(keyB);
        a.validateRound3PayloadReceived(PakeWire.three(PakeWire.three(threeB)),keyA);
        b.validateRound3PayloadReceived(PakeWire.three(PakeWire.three(threeA)),keyB);
        check(true,"mutual key confirmation");
        rejected(()->a.validateRound3PayloadReceived(threeB,keyA),"round-three replay");
        var victim=new JPAKEParticipant("victim","123456".toCharArray());
        victim.createRound1PayloadToSend();
        var altered=new JPAKERound1Payload(oneA.getParticipantId()+":different-key",oneA.getGx1(),oneA.getGx2(),
                oneA.getKnowledgeProofForX1(),oneA.getKnowledgeProofForX2());
        rejected(()->victim.validateRound1PayloadReceived(altered),"identity binding tamper rejected");
        var x=new JPAKEParticipant("x","123456".toCharArray());
        var y=new JPAKEParticipant("y","654321".toCharArray());
        var x1=x.createRound1PayloadToSend();var y1=y.createRound1PayloadToSend();
        x.validateRound1PayloadReceived(y1);y.validateRound1PayloadReceived(x1);
        var x2=x.createRound2PayloadToSend();var y2=y.createRound2PayloadToSend();
        x.validateRound2PayloadReceived(y2);y.validateRound2PayloadReceived(x2);
        var kx=x.calculateKeyingMaterial();var ky=y.calculateKeyingMaterial();
        var x3=x.createRound3PayloadToSend(kx);var y3=y.createRound3PayloadToSend(ky);
        rejected(()->x.validateRound3PayloadReceived(y3,kx),"wrong password cannot confirm at A");
        rejected(()->y.validateRound3PayloadReceived(x3,ky),"wrong password cannot confirm at B");
        rejected(()->PakeWire.one("a".repeat(12001)),"oversized proof rejected");
        rejected(()->PakeWire.three("not-base64"),"invalid proof encoding rejected");
    }
    private static void journal(Path root) throws Exception {
        String id=UUID.randomUUID().toString(),pin="a".repeat(64),generation=UUID.randomUUID().toString();
        var journal=new TrustJournal(root);
        journal.put(new TrustJournal.Grant(id,"https://127.0.0.1:18081",pin,generation,"ACTIVE"));
        check(!journal.denies(pin),"active journal permits local policy check");
        journal.put(new TrustJournal.Grant(id,"https://127.0.0.1:18081",pin,generation,"PENDING"));
        check(journal.denies(pin),"pending revocation denies immediately");
        check(new TrustJournal(root).denies(pin),"pending revocation survives restart");
        journal.put(new TrustJournal.Grant(id,"https://127.0.0.1:18081",pin,generation,"REVOKED"));
        check(new TrustJournal(root).get(id).state().equals("REVOKED"),"revocation acknowledgement durable");
    }
    public static void main(String[] args) throws Exception {
        Path root=Files.createTempDirectory(Path.of("target"),"ck032-unit-");
        guard(Files.createDirectory(root.resolve("guard")));
        jpake();journal(Files.createDirectory(root.resolve("journal")));
        System.out.println("PAIRING 3.2 TESTS PASSED ("+checks+" assertions)");
    }
}
