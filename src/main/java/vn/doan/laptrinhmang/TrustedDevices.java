package vn.doan.laptrinhmang;

import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.security.cert.*;
import java.util.*;

/** Explicit public-certificate pins. No private keys or pairing secrets are stored here. */
final class TrustedDevices {
    private final Path file;
    private final Properties pins = new Properties();
    TrustedDevices(Path root) throws IOException {
        file = root.resolve("trusted-devices.properties");
        if (Files.exists(file)) {
            try (var in = Files.newBufferedReader(file)) { pins.load(in); }
            catch (IllegalArgumentException invalid) { throw new IOException("Invalid trust configuration", invalid); }
            for (String id : pins.stringPropertyNames()) {
                try { UUID.fromString(id); }
                catch (IllegalArgumentException invalid) { throw new IOException("Invalid trusted device ID", invalid); }
                if (!pins.getProperty(id).matches("[a-f0-9]{64}")) throw new IOException("Invalid certificate pin");
            }
        }
    }
    static String fingerprint(X509Certificate certificate) throws CertificateEncodingException {
        try { return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(certificate.getPublicKey().getEncoded())); }
        catch (NoSuchAlgorithmException impossible) { throw new AssertionError(impossible); }
    }
    synchronized boolean matches(UUID deviceId, X509Certificate certificate) throws CertificateEncodingException {
        String pin = pins.getProperty(deviceId.toString());
        return pin != null && MessageDigest.isEqual(pin.getBytes(java.nio.charset.StandardCharsets.US_ASCII),
                fingerprint(certificate).getBytes(java.nio.charset.StandardCharsets.US_ASCII));
    }
    synchronized boolean contains(X509Certificate certificate) throws CertificateException {
        certificate.checkValidity();
        return pins.containsValue(fingerprint(certificate));
    }
    synchronized Map<String,String> snapshot() {
        var result = new TreeMap<String,String>();
        for (String key : pins.stringPropertyNames()) result.put(key,pins.getProperty(key));
        return Collections.unmodifiableMap(result);
    }
    /** Caller must first validate the TLS chain and obtain explicit local confirmation. */
    synchronized void approve(UUID deviceId,X509Certificate certificate) throws IOException,CertificateException {
        certificate.checkValidity();
        Properties next = new Properties(); next.putAll(pins);
        next.setProperty(deviceId.toString(),fingerprint(certificate));
        save(next);
    }
    synchronized void revoke(UUID deviceId) throws IOException {
        Properties next = new Properties(); next.putAll(pins); next.remove(deviceId.toString()); save(next);
    }
    private void save(Properties next) throws IOException {
        Path temp = Files.createTempFile(file.getParent(),"trust-", ".tmp");
        try {
            try(var out=Files.newBufferedWriter(temp)) { next.store(out,"Public key pins"); }
            try { Files.move(temp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING); }
            catch(AtomicMoveNotSupportedException unsupported) { Files.move(temp,file,StandardCopyOption.REPLACE_EXISTING); }
            pins.clear(); pins.putAll(next);
        } finally { Files.deleteIfExists(temp); }
    }
}
