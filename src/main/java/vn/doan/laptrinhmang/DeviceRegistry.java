package vn.doan.laptrinhmang;

import java.time.Clock;
import java.util.*;

final class DeviceRegistry {
    record Peer(String deviceId,String instanceId,String name,String endpoint,int version) {}
    private record Entry(Peer peer,long first,long last,boolean restarted) {}
    private final List<Entry> entries = new ArrayList<>();
    private final Clock clock;
    private final int limit;
    DeviceRegistry(Clock clock,int limit) { this.clock=clock; this.limit=limit; }
    synchronized void observe(Peer peer) {
        long now=clock.millis();
        // Match a known session first, even when an older colliding entry has expired.
        for (int i=0;i<entries.size();i++) {
            Entry old=entries.get(i);
            if (old.peer.deviceId.equals(peer.deviceId) && old.peer.instanceId.equals(peer.instanceId)) {
                entries.set(i,new Entry(peer,old.first,now,old.restarted));
                return;
            }
        }
        for (int i=0;i<entries.size();i++) {
            Entry old=entries.get(i);
            if (!old.peer.deviceId.equals(peer.deviceId)) continue;
            boolean restart=!old.peer.instanceId.equals(peer.instanceId);
            if (restart && !old.peer.endpoint.equals(peer.endpoint) && now-old.last<30000) continue;
            entries.set(i,new Entry(peer,old.first,now,old.restarted || restart));
            return;
        }
        // At capacity preserve all existing entries, including devices serving active jobs.
        if (entries.size()<limit) entries.add(new Entry(peer,now,now,false));
    }
    synchronized List<Map<String,Object>> snapshot() {
        long now=clock.millis();
        return entries.stream().map(e -> {
            long age=now-e.last;
            boolean conflict=age<30000 && entries.stream().anyMatch(other -> other!=e && now-other.last<30000 &&
                    other.peer.deviceId.equals(e.peer.deviceId));
            return Map.<String,Object>of("deviceId",e.peer.deviceId,"instanceId",e.peer.instanceId,"name",e.peer.name,
                    "endpoint",e.peer.endpoint,"version",e.peer.version,"first",e.first,"last",e.last,"restarted",e.restarted,
                    "collision",conflict,"status",age<20000?"ONLINE":age<30000?"STALE":"EXPIRED");
        }).toList();
    }
}
