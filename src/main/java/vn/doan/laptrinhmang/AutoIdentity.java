package vn.doan.laptrinhmang;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.security.*;
import java.security.cert.*;
import java.util.*;
import java.util.concurrent.TimeUnit;
import javax.net.ssl.*;

/** Per-data-directory key generation and application-only trust. No Windows certificate installation. */
final class AutoIdentity {
    final Path directory;
    final java.security.cert.X509Certificate certificate;
    final SSLContext context;
    private final KeyManager[] keyManagers;
    private final char[] password;
    private final Path trustFile;
    private volatile X509TrustManager delegate;
    private List<X509Certificate> pinnedCertificates = List.of();
    AutoIdentity(Path root) throws Exception {
        Files.createDirectories(root);
        NodeIdentity id=new NodeIdentity(root);
        directory=root.resolve("security");
        Files.createDirectories(directory);
        protect(directory,true);
        Path secret=directory.resolve("password.txt");
        if(!Files.exists(secret)) {
            String value=Base64.getUrlEncoder().withoutPadding().encodeToString(random(32));
            Files.writeString(secret,value,StandardCharsets.US_ASCII,StandardOpenOption.CREATE_NEW);
            protect(secret,false);
        }
        password=Files.readString(secret,StandardCharsets.US_ASCII).toCharArray();
        if(password.length<32)throw new IOException("Cấu hình bảo mật cục bộ không hợp lệ");
        Path store=directory.resolve("node.p12");
        if(!Files.exists(store)) {
            Path tool=Path.of(System.getProperty("java.home"),"bin","keytool.exe");
            if(!Files.isRegularFile(tool))throw new IOException("Runtime cần có keytool để khởi tạo danh tính riêng");
            var names=new LinkedHashSet<String>();names.add("dns:localhost");names.add("ip:127.0.0.1");
            for(var adapter:Collections.list(NetworkInterface.getNetworkInterfaces()))if(adapter.isUp())
                for(var addr:Collections.list(adapter.getInetAddresses()))
                    if(addr instanceof Inet4Address && names.size()<18)names.add("ip:"+addr.getHostAddress());
            Path temp=directory.resolve("node.creating.p12");
            if(Files.exists(temp))throw new IOException("Lần tạo khóa trước chưa hoàn tất; hãy kiểm tra security/node.creating.p12");
            var process=new ProcessBuilder(tool.toString(),"-genkeypair","-alias","node","-keyalg","EC",
                    "-groupname","secp256r1","-validity","3650","-dname","CN=LAN-"+id.deviceId,
                    "-ext","SAN="+String.join(",",names),"-storetype","PKCS12","-keystore",temp.getFileName().toString(),
                    "-storepass:env","LAN_AUTO_STORE_PASS","-keypass:env","LAN_AUTO_STORE_PASS").directory(directory.toFile()).redirectErrorStream(true);
            process.environment().put("LAN_AUTO_STORE_PASS",new String(password));
            var running=process.start();
            if(!running.waitFor(30,TimeUnit.SECONDS)){running.destroyForcibly();throw new IOException("Quá thời gian tạo khóa riêng");}
            running.getInputStream().close();
            if(running.exitValue()!=0)throw new IOException("Không thể tạo khóa riêng cho node");
            protect(temp,false);
            Files.move(temp,store,StandardCopyOption.ATOMIC_MOVE);
        }
        var keys=KeyStore.getInstance("PKCS12");
        try(var input=Files.newInputStream(store)){keys.load(input,password);}
        X509Certificate loaded=(X509Certificate)keys.getCertificate("node");
        loaded.verify(loaded.getPublicKey());
        if(!loaded.getSubjectX500Principal().getName().equals("CN=LAN-"+id.deviceId))
            throw new IOException("Khóa trong security không thuộc kho dữ liệu này. Không sao chép khóa giữa các node.");
        var sans=new LinkedHashSet<String>();sans.add("dns:localhost");sans.add("ip:127.0.0.1");
        for(var adapter:Collections.list(NetworkInterface.getNetworkInterfaces()))if(adapter.isUp())
            for(var addr:Collections.list(adapter.getInetAddresses()))
                if(addr instanceof Inet4Address && sans.size()<18)sans.add("ip:"+addr.getHostAddress());
        var currentNames=new HashSet<String>();
        var certNames=loaded.getSubjectAlternativeNames();
        if(certNames!=null)for(var name:certNames) {
            if(name.get(0).equals(7))currentNames.add("ip:"+name.get(1));
            if(name.get(0).equals(2))currentNames.add("dns:"+name.get(1));
        }
        if(!currentNames.containsAll(sans) || loaded.getNotAfter().getTime()<System.currentTimeMillis()+86_400_000L) {
            Path renewal=directory.resolve("node.renewing.p12");
            if(Files.exists(renewal))throw new IOException("Lần gia hạn trước chưa hoàn tất; cần kiểm tra security/node.renewing.p12");
            Files.copy(store,renewal);
            try {
                var process=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","keytool.exe").toString(),
                        "-selfcert","-alias","node","-keystore",renewal.getFileName().toString(),"-storetype","PKCS12",
                        "-storepass:env","LAN_AUTO_STORE_PASS","-keypass:env","LAN_AUTO_STORE_PASS",
                        "-validity","3650","-ext","SAN="+String.join(",",sans)).directory(directory.toFile()).redirectErrorStream(true);
                process.environment().put("LAN_AUTO_STORE_PASS",new String(password));
                var running=process.start();
                if(!running.waitFor(30,TimeUnit.SECONDS)){running.destroyForcibly();throw new IOException("Quá thời gian gia hạn chứng thư");}
                running.getInputStream().close();
                if(running.exitValue()!=0)throw new IOException("Không thể gia hạn chứng thư với địa chỉ mạng mới");
                var renewed=KeyStore.getInstance("PKCS12");
                try(var input=Files.newInputStream(renewal)){renewed.load(input,password);}
                var replacement=(X509Certificate)renewed.getCertificate("node");
                replacement.checkValidity();replacement.verify(loaded.getPublicKey());
                if(!Arrays.equals(replacement.getPublicKey().getEncoded(),loaded.getPublicKey().getEncoded()))
                    throw new IOException("Gia hạn không được thay khóa danh tính");
                protect(renewal,false);
                Files.move(renewal,store,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);
                keys=renewed;loaded=replacement;
            } finally{Files.deleteIfExists(renewal);}
        }
        loaded.checkValidity();certificate=loaded;
        var manager=KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm());
        manager.init(keys,password);keyManagers=manager.getKeyManagers();
        trustFile=directory.resolve("trusted.p12");
        if(!Files.exists(trustFile)) {
            var trusted=KeyStore.getInstance("PKCS12");trusted.load(null,password);
            trusted.setCertificateEntry("self",certificate);save(trusted);
        }
        var ownTrust=KeyStore.getInstance("PKCS12");
        try(var input=Files.newInputStream(trustFile)){ownTrust.load(input,password);}
        ownTrust.setCertificateEntry("self",certificate);save(ownTrust);
        reload();
        context=SSLContext.getInstance("TLS");
        context.init(keyManagers,new TrustManager[]{new X509TrustManager(){
            public X509Certificate[] getAcceptedIssuers(){return delegate.getAcceptedIssuers();}
            public void checkClientTrusted(X509Certificate[] chain,String auth) throws CertificateException {
                try { delegate.checkClientTrusted(chain,auth); }
                catch (CertificateException denied) { checkRenewedPeer(chain,auth,true,denied); }
            }
            public void checkServerTrusted(X509Certificate[] chain,String auth) throws CertificateException {
                try { delegate.checkServerTrusted(chain,auth); }
                catch (CertificateException denied) { checkRenewedPeer(chain,auth,false,denied); }
            }
        }},null);
    }
    // A renewed self-signed leaf may retain an explicitly pinned key and subject.
    // Revalidate it with the standard PKIX trust manager; never accept a new key.
    private synchronized void checkRenewedPeer(X509Certificate[] chain,String auth,boolean client,
                                               CertificateException denied) throws CertificateException {
        if (chain == null || chain.length != 1 || chain[0] == null) throw denied;
        try {
            var peer=chain[0];
            peer.checkValidity();
            if (!peer.getSubjectX500Principal().equals(peer.getIssuerX500Principal())) throw denied;
            peer.verify(peer.getPublicKey());
            boolean matched=false;
            for(var trusted:pinnedCertificates) {
                if(trusted.getSubjectX500Principal().equals(peer.getSubjectX500Principal())
                    && MessageDigest.isEqual(trusted.getPublicKey().getEncoded(),peer.getPublicKey().getEncoded())) {
                    matched=true;break;
                }
            }
            if(!matched) throw denied;
            var temporary=KeyStore.getInstance("PKCS12");
            temporary.load(null,null);
            temporary.setCertificateEntry("renewed",peer);
            var factory=TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());
            factory.init(temporary);
            var manager=Arrays.stream(factory.getTrustManagers()).filter(X509TrustManager.class::isInstance)
                    .map(X509TrustManager.class::cast).findFirst().orElseThrow();
            if(client)manager.checkClientTrusted(chain,auth);else manager.checkServerTrusted(chain,auth);
        } catch (GeneralSecurityException | IOException invalid) {
            throw denied;
        }
    }
    private static byte[] random(int count){byte[] data=new byte[count];new SecureRandom().nextBytes(data);return data;}
    private static void protect(Path path,boolean directory) throws IOException {
        var acl=Files.getFileAttributeView(path,AclFileAttributeView.class);
        if(acl!=null) {
            var builder=AclEntry.newBuilder().setType(AclEntryType.ALLOW).setPrincipal(Files.getOwner(path))
                    .setPermissions(EnumSet.allOf(AclEntryPermission.class));
            if(directory)builder.setFlags(AclEntryFlag.DIRECTORY_INHERIT,AclEntryFlag.FILE_INHERIT);
            acl.setAcl(List.of(builder.build()));
        } else {
            var posix=Files.getFileAttributeView(path,PosixFileAttributeView.class);
            if(posix!=null)posix.setPermissions(PosixFilePermissions.fromString(directory?"rwx------":"rw-------"));
        }
    }
    private void save(KeyStore store) throws Exception {
        var bytes=new ByteArrayOutputStream();store.store(bytes,password);Wire.atomicWrite(trustFile,bytes.toByteArray());protect(trustFile,false);
    }
    private synchronized void reload() throws Exception {
        var store=KeyStore.getInstance("PKCS12");
        try(var input=Files.newInputStream(trustFile)){store.load(input,password);}
        var certificates=new ArrayList<X509Certificate>();
        for(var aliases=store.aliases();aliases.hasMoreElements();) {
            var cert=store.getCertificate(aliases.nextElement());
            if(cert instanceof X509Certificate x509)certificates.add(x509);
        }
        var tm=TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());tm.init(store);
        delegate=Arrays.stream(tm.getTrustManagers()).filter(X509TrustManager.class::isInstance).map(X509TrustManager.class::cast).findFirst().orElseThrow();
        pinnedCertificates=List.copyOf(certificates);
    }
    synchronized void trust(X509Certificate peer) throws Exception {
        peer.checkValidity();peer.verify(peer.getPublicKey());
        var store=KeyStore.getInstance("PKCS12");
        try(var input=Files.newInputStream(trustFile)){store.load(input,password);}
        store.setCertificateEntry(TrustedDevices.fingerprint(peer),peer);save(store);reload();
        // Existing sessions must not bypass the updated trust material.
        var sessions=context.getClientSessionContext().getIds();
        while(sessions.hasMoreElements()){var session=context.getClientSessionContext().getSession(sessions.nextElement());if(session!=null)session.invalidate();}
    }
}
