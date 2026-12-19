package vn.doan.laptrinhmang;

import java.io.*;
import java.nio.file.*;
import java.util.*;

/** Persistent per-node transfer choices; defaults work with existing data directories. */
final class TransferPolicy {
    private record Settings(int limit, String scheduler) {}
    private volatile Settings settings = new Settings(0, "rarest-first");
    final RealtimeEvents realtime = new RealtimeEvents();
    final SourcePool sources=new SourcePool();
    final BandwidthLimiter limiter = new BandwidthLimiter();
    private final Path file;
    TransferPolicy() { file = null; }
    TransferPolicy(Path root) throws IOException {
        file = root.resolve("settings.properties");
        if (Files.exists(file)) {
            var p = new Properties();
            try (var in = Files.newInputStream(file)) { p.load(in); }
            try { settings = validated(Integer.parseInt(p.getProperty("downloadLimitKiB", "0")), p.getProperty("scheduler", "rarest-first")); }
            catch (IllegalArgumentException e) { throw new IOException("Invalid saved transfer settings", e); }
        }
        limiter.configure(settings.limit * 1024L);
    }
    private static Settings validated(int limit, String scheduler) {
        if (limit < 0 || limit > 1048576) throw new IllegalArgumentException("Giới hạn phải từ 0 đến 1048576 KiB/s; 0 là không giới hạn");
        if (!Set.of("rarest-first", "round-robin","adaptive").contains(scheduler)) throw new IllegalArgumentException("Thuật toán phải là rarest-first, round-robin hoặc adaptive");
        return new Settings(limit, scheduler);
    }
    synchronized Map<String, Object> update(int limit, String scheduler) throws IOException {
        var next = validated(limit, scheduler);
        var p = new Properties(); p.setProperty("downloadLimitKiB", Integer.toString(limit)); p.setProperty("scheduler", scheduler);
        var bytes = new ByteArrayOutputStream(); p.store(bytes, "LAN transfer settings");
        if (file != null) Wire.atomicWrite(file, bytes.toByteArray());
        var previous=settings; settings = next; limiter.configure(limit * 1024L);
        if(!previous.equals(next))realtime.publish("SETTINGS_CHANGED","",json());
        return json();
    }
    String scheduler() { return settings.scheduler; }
    Map<String, Object> json() {
        var snapshot = settings;
        return Map.of("downloadLimitKiB", snapshot.limit, "scheduler", snapshot.scheduler);
    }
}
