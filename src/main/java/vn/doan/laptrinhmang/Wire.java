package vn.doan.laptrinhmang;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javax.net.ssl.*;
import java.util.function.BooleanSupplier;

/** Explicit wire helpers; no Java object deserialization or third-party runtime. */
final class Wire {
    record Client(SSLContext context, BandwidthLimiter limiter) {
        Client(SSLContext context) { this(context, null); }
        byte[] get(String url, int maxBytes) throws IOException, InterruptedException {
            return get(url, maxBytes, () -> false);
        }
        byte[] get(String url, int maxBytes, BooleanSupplier stopped) throws IOException, InterruptedException {
            if (context != null && !"https".equals(URI.create(url).getScheme()))
                throw new IOException("HTTPS node refuses an unencrypted peer");
            return Wire.get(url, maxBytes, context, URI.create(url).getPath().equals("/peer/chunk") ? limiter : null, stopped);
        }
    }
    static byte[] get(String url, int maxBytes) throws IOException, InterruptedException {
        return get(url, maxBytes, null, null, () -> false);
    }
    /** Nhận có giới hạn, giữ kiểm tra TLS và luôn đóng tài nguyên. Timeout không phải hạn chót toàn phiên. */
    private static byte[] get(String url, int maxBytes, SSLContext context, BandwidthLimiter limiter, BooleanSupplier stopped) throws IOException, InterruptedException {
        if (Thread.currentThread().isInterrupted()) throw new InterruptedException();
        var connection = (HttpURLConnection) URI.create(url).toURL().openConnection();
        if (connection instanceof HttpsURLConnection secure && context != null)
            secure.setSSLSocketFactory(context.getSocketFactory());
        // Keep the default hostname verifier: a trusted certificate must also match the URL.
        connection.setConnectTimeout(2000); connection.setReadTimeout(6000);
        connection.setInstanceFollowRedirects(false);
        try {
            if (connection.getResponseCode() != 200) throw new IOException("HTTP " + connection.getResponseCode());
            try (var body = connection.getInputStream()) {
                byte[] bytes;
                if (limiter == null) bytes = body.readNBytes(maxBytes + 1);
                else {
                    var out = new ByteArrayOutputStream(); byte[] buffer = new byte[16384];
                    while (out.size() <= maxBytes) {
                        if (stopped.getAsBoolean()) throw new InterruptedException("Transfer stopped");
                        int n = body.read(buffer, 0, Math.min(buffer.length, maxBytes + 1 - out.size()));
                        if (n == -1) break;
                        limiter.acquire(n, stopped); out.write(buffer, 0, n);
                    }
                    bytes = out.toByteArray();
                }
                if (bytes.length > maxBytes) throw new IOException("Phản hồi vượt giới hạn");
                return bytes;
            }
        } finally { connection.disconnect(); }
    }
    static String peer(String value) {
        var uri = URI.create(value.strip());
        if (!("http".equals(uri.getScheme()) || "https".equals(uri.getScheme())) || uri.getHost() == null || uri.getUserInfo() != null
                || uri.getQuery() != null || uri.getFragment() != null
                || !(uri.getPath().isEmpty() || uri.getPath().equals("/"))
                || uri.getPort() < 1 || uri.getPort() > 65535)
            throw new IllegalArgumentException("Nhập http://IP:port hoặc https://IP:port");
        return uri.getScheme() + "://" + uri.getRawAuthority();
    }
    static Map<String, String> form(String value) {
        var result = new HashMap<String, String>();
        if (value == null || value.isEmpty()) return result;
        for (String pair : value.split("&")) {
            var parts = pair.split("=", 2);
            result.put(URLDecoder.decode(parts[0], StandardCharsets.UTF_8),
                    parts.length == 2 ? URLDecoder.decode(parts[1], StandardCharsets.UTF_8) : "");
        }
        return result;
    }
    static void atomicWrite(Path target, byte[] data) throws IOException {
        Path temp = Files.createTempFile(target.getParent(), ".writing-", ".tmp");
        try {
            Files.write(temp, data);
            // Windows có thể khóa đích ngắn hạn khi công cụ khác đang đọc/quét.
            for (int attempt = 0; ; attempt++) {
                try {
                    try { Files.move(temp, target, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING); }
                    catch (AtomicMoveNotSupportedException e) { Files.move(temp, target, StandardCopyOption.REPLACE_EXISTING); }
                    break;
                } catch (AccessDeniedException e) {
                    if (attempt >= 4) throw e;
                    try { Thread.sleep(10L * (attempt + 1)); }
                    catch (InterruptedException interrupted) {
                        Thread.currentThread().interrupt();
                        throw new InterruptedIOException("Atomic write interrupted");
                    }
                }
            }
        } finally { Files.deleteIfExists(temp); }
    }
    static String json(Object value) {
        if (value == null) return "null";
        if (value instanceof Number || value instanceof Boolean) return value.toString();
        if (value instanceof Map<?, ?> map) {
            var out = new StringJoiner(",", "{", "}");
            map.forEach((k, v) -> out.add(json(k.toString()) + ":" + json(v))); return out.toString();
        }
        if (value instanceof Collection<?> list) {
            var out = new StringJoiner(",", "[", "]"); list.forEach(v -> out.add(json(v))); return out.toString();
        }
        var out = new StringBuilder("\"");
        for (char c : value.toString().toCharArray()) {
            switch (c) {
                case '"' -> out.append("\\\""); case '\\' -> out.append("\\\\");
                case '\n' -> out.append("\\n"); case '\r' -> out.append("\\r"); case '\t' -> out.append("\\t");
                default -> { if (c < 32) out.append(String.format("\\u%04x", (int)c)); else out.append(c); }
            }
        }
        return out.append('"').toString();
    }
}
