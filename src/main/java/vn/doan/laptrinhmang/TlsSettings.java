package vn.doan.laptrinhmang;

import java.io.*;
import java.nio.file.*;
import java.security.*;
import javax.net.ssl.*;

/** Per-node key/trust configuration. Never changes JVM-wide TLS defaults. */
public record TlsSettings(SSLContext context, boolean requireClientCertificate) {
    public TlsSettings {
        java.util.Objects.requireNonNull(context);
    }
    public static TlsSettings load(Path keyStore, Path trustStore, char[] password,
                                   boolean requireClientCertificate) throws IOException, GeneralSecurityException {
        if (password == null || password.length == 0)
            throw new IllegalArgumentException("Set LAN_TLS_PASSWORD before starting HTTPS");
        var keys = KeyStore.getInstance("PKCS12");
        try (var in = Files.newInputStream(keyStore)) { keys.load(in, password); }
        boolean privateKey = false;
        for (var aliases = keys.aliases(); aliases.hasMoreElements();) {
            if (keys.isKeyEntry(aliases.nextElement())) privateKey = true;
        }
        if (!privateKey) throw new KeyStoreException("Keystore has no private key");
        var km = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm());
        km.init(keys, password);
        var trusted = KeyStore.getInstance("PKCS12");
        try (var in = Files.newInputStream(trustStore)) { trusted.load(in, password); }
        var tm = TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());
        tm.init(trusted);
        var context = SSLContext.getInstance("TLS");
        context.init(km.getKeyManagers(), tm.getTrustManagers(), null);
        return new TlsSettings(context, requireClientCertificate);
    }
}
