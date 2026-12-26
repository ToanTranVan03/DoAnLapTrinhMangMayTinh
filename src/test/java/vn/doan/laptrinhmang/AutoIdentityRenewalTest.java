package vn.doan.laptrinhmang;

import java.nio.file.*;
import java.util.*;
import java.io.*;
import java.security.*;
import javax.net.ssl.*;

/** Tests real mTLS after reissuing a pinned identity certificate with the same key. */
public final class AutoIdentityRenewalTest {
    private static int checks;
    private static void ok(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
        checks++;
    }
    private static void renew(Path root) throws Exception {
        Path security = root.resolve("security");
        String password = Files.readString(security.resolve("password.txt"));
        var process = new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","keytool.exe").toString(),
            "-selfcert","-alias","node","-keystore","node.p12","-storetype","PKCS12",
            "-storepass:env","LAN_TEST_PASSWORD","-keypass:env","LAN_TEST_PASSWORD",
            "-validity","3650","-ext","SAN=dns:localhost,ip:127.0.0.1")
            .directory(security.toFile()).redirectErrorStream(true);
        process.environment().put("LAN_TEST_PASSWORD", password);
        var child = process.start();
        child.getInputStream().readAllBytes();
        if (child.waitFor()!=0) throw new IOException("test certificate renewal failed");
    }
    private static SSLContext sameSubjectDifferentKey(Path root, AutoIdentity original, AutoIdentity server) throws Exception {
        Path storePath=root.resolve("different-key.p12");
        byte[] random=new byte[32];new SecureRandom().nextBytes(random);
        String password=Base64.getUrlEncoder().withoutPadding().encodeToString(random);
        Arrays.fill(random,(byte)0);
        var process=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","keytool.exe").toString(),
            "-genkeypair","-alias","node","-keyalg","EC","-groupname","secp256r1","-validity","2",
            "-dname",original.certificate.getSubjectX500Principal().getName(),"-ext","SAN=dns:localhost,ip:127.0.0.1",
            "-storetype","PKCS12","-keystore",storePath.toString(),"-storepass:env","LAN_TEST_PASSWORD",
            "-keypass:env","LAN_TEST_PASSWORD").redirectErrorStream(true);
        process.environment().put("LAN_TEST_PASSWORD",password);
        var child=process.start();child.getInputStream().readAllBytes();
        if(child.waitFor()!=0)throw new IOException("test key generation failed");
        var store=KeyStore.getInstance("PKCS12");
        try(var input=Files.newInputStream(storePath)){store.load(input,password.toCharArray());}
        var keys=KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm());keys.init(store,password.toCharArray());
        var trust=KeyStore.getInstance("PKCS12");trust.load(null,null);trust.setCertificateEntry("server",server.certificate);
        var managers=TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());managers.init(trust);
        var context=SSLContext.getInstance("TLS");context.init(keys.getKeyManagers(),managers.getTrustManagers(),null);
        return context;
    }
    private static String get(LanNode node, AutoIdentity client) throws Exception {
        return new String(new Wire.Client(client.context).get("https://localhost:"+node.port()+"/peer/index",4096));
    }
    public static void main(String[] args) throws Exception {
        Path root=Files.createTempDirectory(Path.of("local-state"),"ck11-renewal-test-");
        Path aPath=root.resolve("a"),bPath=root.resolve("b");
        var a=new AutoIdentity(aPath); var b=new AutoIdentity(bPath);
        a.trust(b.certificate);b.trust(a.certificate);
        try(var server=new LanNode("127.0.0.1",0,root.resolve("a-node"),new TlsSettings(a.context,true))){
            server.start();get(server,b);ok(true,"original mutual TLS");
        }
        renew(aPath);var renewed=new AutoIdentity(aPath);
        ok(Arrays.equals(a.certificate.getPublicKey().getEncoded(),renewed.certificate.getPublicKey().getEncoded()),"public key retained");
        ok(!Arrays.equals(a.certificate.getEncoded(),renewed.certificate.getEncoded()),"certificate changed");
        try(var server=new LanNode("127.0.0.1",0,root.resolve("a-node2"),new TlsSettings(renewed.context,true))){
            server.start();get(server,b);ok(true,"trusted renewed server");
        }
        try(var server=new LanNode("127.0.0.1",0,root.resolve("b-node"),new TlsSettings(b.context,true))){
            server.start();get(server,renewed);ok(true,"trusted renewed client");
            var unknown=new AutoIdentity(root.resolve("unknown"));
            boolean rejected=false;try{get(server,unknown);}catch(IOException expected){rejected=true;}
            ok(rejected,"untrusted client rejected");
            boolean changedKeyRejected=false;
            try { new Wire.Client(sameSubjectDifferentKey(root,a,b)).get("https://localhost:"+server.port()+"/peer/index",4096); }
            catch(IOException expected) { changedKeyRejected=true; }
            ok(changedKeyRejected,"same subject with different key rejected");
        }
        System.out.println("AUTO IDENTITY RENEWAL TESTS PASSED ("+checks+" assertions)");
    }
}
