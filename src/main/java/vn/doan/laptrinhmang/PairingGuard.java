package vn.doan.laptrinhmang;

import java.io.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.util.*;

/** Durable, bounded abuse controls. Values contain public identities and timestamps only. */
final class PairingGuard {
    static final long LOCK_MILLIS = 60_000;
    private static final long WINDOW = 60_000;
    private static final long REPLAY_WINDOW = 600_000;
    private final Clock clock;
    private final Path file;
    private final Properties state = new Properties();
    static final class Limited extends IllegalArgumentException {
        final long retryAfterSeconds;
        Limited(long milliseconds) {
            super("Tạm giới hạn ghép nối. Hãy thử lại sau " + Math.max(1,(milliseconds+999)/1000) + " giây.");
            retryAfterSeconds=Math.max(1,(milliseconds+999)/1000);
        }
    }
    PairingGuard(Path root,Clock clock) throws IOException {
        this.clock=clock;
        file=root.resolve("pairing-security.properties");
        if (Files.exists(file)) {
            try (var in=Files.newBufferedReader(file)) { state.load(in); }
            catch (IllegalArgumentException invalid) { throw new IOException("Invalid pairing security state",invalid); }
            for (String key:state.stringPropertyNames()) {
                try { Long.parseLong(state.getProperty(key)); }
                catch (NumberFormatException invalid) { throw new IOException("Invalid pairing security counter",invalid); }
            }
        }
    }
    private long value(String key) { return Long.parseLong(state.getProperty(key,"0")); }
    private void save() throws IOException {
        var text=new StringWriter();state.store(text,"Pairing limits; no secrets");
        Wire.atomicWrite(file,text.toString().getBytes(StandardCharsets.UTF_8));
    }
    synchronized List<Map<String,Object>> locks() {
        return state.stringPropertyNames().stream().filter(k->k.startsWith("lock.") && value(k)>clock.millis())
                .map(k->Map.<String,Object>of("peer",k.substring(5),"until",value(k))).toList();
    }
    synchronized long lockedUntil(String peer) { return value("lock."+peer); }
    synchronized int remaining(String peer) {
        if (clock.millis()-value("failWindow."+peer)>=120_000) return 3;
        if(lockedUntil(peer)>0 && lockedUntil(peer)<=clock.millis())return 3;
        return Math.max(0,3-(int)value("failCount."+peer));
    }
    synchronized void check(String peer) {
        long remaining=lockedUntil(peer)-clock.millis();
        if (remaining>0) throw new Limited(remaining);
        if(lockedUntil(peer)>0) {
            state.remove("lock."+peer);state.remove("failCount."+peer);state.remove("failWindow."+peer);
        }
    }
    synchronized void request(String peer,String id) throws IOException {
        check(peer);
        long now=clock.millis();
        if (value("seen."+id)>now) throw new IllegalArgumentException("Yêu cầu này đã được sử dụng.");
        state.keySet().removeIf(k->k.toString().startsWith("seen.") && value(k.toString())<=now);
        // Peer records age out only after their rate/lock windows have passed.
        var expiredPeers=new ArrayList<String>();
        for (String key:state.stringPropertyNames())
            if(key.startsWith("window.") && now-value(key)>REPLAY_WINDOW) expiredPeers.add(key.substring(7));
        for(String old:expiredPeers)
            for(String prefix:List.of("window.","count.","lock.","failWindow.","failCount.")) state.remove(prefix+old);
        long peers=state.stringPropertyNames().stream().filter(k->k.startsWith("window.")).count();
        if(value("window."+peer)==0 && peers>=128) throw new Limited(WINDOW);
        if(state.stringPropertyNames().stream().filter(k->k.startsWith("seen.")).count()>=512) throw new Limited(WINDOW);
        checkQuota(peer,3,now);
        checkQuota("GLOBAL",12,now);
        increment(peer,now);increment("GLOBAL",now);
        state.setProperty("seen."+id,Long.toString(now+REPLAY_WINDOW));
        save();
    }
    private void checkQuota(String peer,int limit,long now) {
        long start=value("window."+peer);
        if(now-start<WINDOW && value("count."+peer)>=limit) throw new Limited(WINDOW-(now-start));
    }
    private void increment(String peer,long now) {
        if(now-value("window."+peer)>=WINDOW) {
            state.setProperty("window."+peer,Long.toString(now));state.setProperty("count."+peer,"0");
        }
        state.setProperty("count."+peer,Long.toString(value("count."+peer)+1));
    }
    synchronized boolean failure(String peer) throws IOException {
        check(peer);long now=clock.millis();
        if(now-value("failWindow."+peer)>=120_000) {
            state.setProperty("failWindow."+peer,Long.toString(now));state.setProperty("failCount."+peer,"0");
        }
        long count=value("failCount."+peer)+1;state.setProperty("failCount."+peer,Long.toString(count));
        if(count>=3) state.setProperty("lock."+peer,Long.toString(now+LOCK_MILLIS));
        save();return count>=3;
    }
    synchronized void success(String peer) throws IOException {
        state.remove("failWindow."+peer);state.remove("failCount."+peer);state.remove("lock."+peer);save();
    }
}
