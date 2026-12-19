package vn.doan.laptrinhmang;

import java.nio.file.*;
import java.io.*;
import java.util.*;
import static java.nio.file.StandardCopyOption.*;

final class NodeIdentity {
    final UUID deviceId;
    final UUID instanceId = UUID.randomUUID();
    private volatile String name;
    private final Path config;
    NodeIdentity(Path root) throws IOException {
        config = root.resolve("device.properties");
        Properties values = new Properties();
        if (Files.exists(config)) try (var in = Files.newBufferedReader(config)) {
            values.load(in);
        } catch (IllegalArgumentException malformed) { values.clear(); }
        UUID id;
        try { id = UUID.fromString(values.getProperty("deviceId", "")); }
        catch (IllegalArgumentException missing) { id = UUID.randomUUID(); }
        deviceId = id;
        String fallback = "LAN-" + id.toString().substring(0, 8);
        try { name = validate(values.getProperty("displayName", fallback)); }
        catch (IllegalArgumentException invalid) { name = fallback; }
        if (!id.toString().equals(values.getProperty("deviceId")) || !name.equals(values.getProperty("displayName"))) rename(name);
    }
    static String validate(String raw) {
        String value = raw.strip();
        if (value.isEmpty() || value.codePointCount(0,value.length()) > 48 ||
                !value.matches("[\\p{L}\\p{M}\\p{N} ._()-]+"))
            throw new IllegalArgumentException("Tên thiết bị cần 1–48 chữ, số, khoảng trắng hoặc dấu . _ ( ) -");
        return value;
    }
    String name() { return name; }
    synchronized void rename(String requested) throws IOException {
        String value = validate(requested);
        Properties props = new Properties();
        props.setProperty("deviceId", deviceId.toString());
        props.setProperty("displayName", value);
        Path tmp = Files.createTempFile(config.getParent(),"device-", ".tmp");
        try {
            try (var out = Files.newBufferedWriter(tmp)) { props.store(out, null); }
            try { Files.move(tmp, config, ATOMIC_MOVE, REPLACE_EXISTING); }
            catch (AtomicMoveNotSupportedException e) { Files.move(tmp, config, REPLACE_EXISTING); }
            name = value;
        } finally { Files.deleteIfExists(tmp); }
    }
}
