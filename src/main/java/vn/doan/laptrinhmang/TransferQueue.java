package vn.doan.laptrinhmang;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;

/** Serializes scheduling decisions, not chunk I/O; maximum four files * four workers. */
final class TransferQueue implements AutoCloseable {
    private static final class Entry {
        final DownloadJob job;
        int priority=1,workers=4,limit;
        long position,enqueued=System.currentTimeMillis(),retryAt;
        String intent="PAUSED",lastPersisted="";
        boolean recovery;
        Entry(DownloadJob job){this.job=job;position=enqueued;job.managed();}
    }
    private final TransferStore store;
    private final Map<String,Entry> entries=new LinkedHashMap<>();
    private final ScheduledExecutorService scheduler=Executors.newSingleThreadScheduledExecutor(Thread.ofPlatform().daemon().name("transfer-queue").factory());
    private volatile String error="";
    private int maxConcurrent;
    private boolean closing;
    TransferQueue(TransferStore store,Map<String,DownloadJob> jobs) throws IOException {
        this.store=store;maxConcurrent=Integer.parseInt(store.preference("maxConcurrent","2"));
        if(maxConcurrent<1||maxConcurrent>4)throw new IOException("Cấu hình concurrency không hợp lệ; giữ database");
        for(var job:jobs.values()) if(!store.known(job.manifest.id()))store.importJob(job,job.isCompleted()?"DONE":job.json().get("state").equals("CANCELLED")?"CANCELLED":"PAUSED");
        for(var row:store.queue()){
            var job=jobs.get(row.get("id"));
            if(job==null)throw new IOException("Thiếu phiên trên đĩa: "+row.get("id"));
            var e=new Entry(job);e.priority=((Number)row.get("priority")).intValue();e.position=((Number)row.get("position")).longValue();e.enqueued=((Number)row.get("enqueued_at")).longValue();
            e.limit=((Number)row.get("limit_kib")).intValue();e.workers=((Number)row.get("workers")).intValue();e.intent=(String)row.get("intent");
            if(job.isCompleted())e.intent="DONE";
            else if(e.intent.equals("DONE")){e.intent="PAUSED";e.recovery=true;} // Output missing/changed: disk wins.
            else if(e.intent.equals("READY")&&!row.get("state").equals("QUEUED")){e.intent="PAUSED";e.recovery=true;}
            else e.recovery=row.get("state").equals("RECOVERY")&&!e.intent.equals("CANCELLED");
            store.intent(job.manifest.id(),e.intent);job.configureRuntime(e.workers,e.limit);entries.put(job.manifest.id(),e);
        }
        flush();
    }
    void start(){scheduler.scheduleWithFixedDelay(this::tick,150,500,TimeUnit.MILLISECONDS);}
    synchronized Map<String,Object> add(DownloadJob job,boolean start) throws IOException {
        if(closing)throw new IllegalArgumentException("Node đang dừng");
        var existing=entries.get(job.manifest.id());
        if(existing!=null)return view(existing); // Repeated button presses do not resume paused/cancelled jobs.
        store.importJob(job,start?"READY":"PAUSED");store.intent(job.manifest.id(),start?"READY":"PAUSED");
        var e=new Entry(job);e.intent=job.isCompleted()?"DONE":start?"READY":"PAUSED";entries.put(job.manifest.id(),e);
        return view(e);
    }
    private Entry required(String id){var e=entries.get(id);if(e==null)throw new IllegalArgumentException("Không tìm thấy mục hàng đợi");return e;}
    synchronized Map<String,Object> act(String id,String action,Map<String,String> form) throws IOException {
        var e=required(id);
        switch(action){
            case "pause" -> {if(!Set.of("CANCELLED","DONE").contains(e.intent)){store.intent(id,"PAUSED");e.intent="PAUSED";e.recovery=false;e.job.pause();}}
            case "resume","retry" -> {
                if(e.intent.equals("CANCELLED"))throw new IllegalArgumentException("Phiên đã hủy; xóa phiên trước khi tạo lại");
                if(!e.job.isCompleted()){store.intent(id,"READY");e.intent="READY";e.recovery=false;e.retryAt=0;e.job.resetFailure();}
            }
            case "cancel" -> {if(e.job.isCompleted())throw new IllegalArgumentException("Tệp đã hoàn tất; chỉ bỏ khỏi danh sách");if(!e.job.isCompleted()){store.intent(id,"CANCELLED");e.intent="CANCELLED";e.recovery=false;e.job.cancel();}}
            case "configure","top" -> {
                int priority=action.equals("top")?0:Integer.parseInt(form.getOrDefault("priority",Integer.toString(e.priority)));
                int workers=Integer.parseInt(form.getOrDefault("workers",Integer.toString(e.workers)));
                int limit=Integer.parseInt(form.getOrDefault("limitKiB",Integer.toString(e.limit)));
                long position=action.equals("top")?entries.values().stream().mapToLong(x->x.position).min().orElse(0)-1:Long.parseLong(form.getOrDefault("position",Long.toString(e.position)));
                store.configure(id,priority,position,limit,workers);e.priority=priority;e.position=position;e.workers=workers;e.limit=limit;e.job.configureRuntime(workers,limit);
            }
            case "clear" -> {if(!e.job.isCompleted()&&!e.intent.equals("CANCELLED"))throw new IllegalArgumentException("Chỉ bỏ khỏi danh sách mục hoàn tất hoặc đã hủy");if(e.job.isRunning())throw new IllegalArgumentException("Chờ luồng dừng");store.snapshotAndRemove(e.job.json(),state(e));entries.remove(id);}
            default -> throw new IllegalArgumentException("Thao tác hàng đợi không hợp lệ");
        }
        return entries.containsKey(id)?view(e):Map.of("removed",true,"outputPreserved",true);
    }
    synchronized void forget(String id) throws IOException {var e=entries.get(id);if(e!=null)store.snapshotAndRemove(e.job.json(),state(e));else store.removeQueue(id);entries.remove(id);}
    synchronized void bulk(String action) throws IOException {
        for(String id:List.copyOf(entries.keySet())){
            var e=entries.get(id);
            if(action.equals("resume")&&e.intent.equals("PAUSED"))act(id,"resume",Map.of());
            else if(action.equals("pause")&&e.intent.equals("READY"))act(id,"pause",Map.of());
            else if(action.equals("clear")&&e.job.isCompleted())act(id,"clear",Map.of());
        }
    }
    synchronized void concurrency(int value) throws IOException {
        if(value<1||value>4)throw new IllegalArgumentException("Số tệp đồng thời phải từ 1 đến 4");
        store.setPreference("maxConcurrent",Integer.toString(value));maxConcurrent=value;
        // Drain extra jobs without changing user intent; they return to the ready queue.
        int count=0;for(var e:entries.values())if(e.job.isRunning()&&++count>value)e.job.pause();
    }
    private String state(Entry e){
        var raw=(String)e.job.json().get("state");
        if(e.job.isCompleted())return "COMPLETED";
        if(e.intent.equals("CANCELLED"))return "CANCELLED";
        if(e.recovery)return "RECOVERY";
        if(e.intent.equals("PAUSED"))return "PAUSED";
        if(raw.equals("ERROR")||raw.equals("FAILED"))return "FAILED";
        if(raw.equals("WAITING"))return "WAITING";
        return e.job.isRunning()?raw:"QUEUED";
    }
    private Map<String,Object> view(Entry e){
        var v=new LinkedHashMap<>(e.job.json());v.put("state",state(e));v.put("priority",e.priority);v.put("position",e.position);v.put("enqueuedAt",e.enqueued);v.put("intent",e.intent);v.put("workers",e.workers);v.put("limitKiB",e.limit);
        long speed=((Number)v.get("bytesPerSecond")).longValue(),left=e.job.manifest.size()-((Number)v.get("received")).longValue();
        v.put("etaSeconds",speed>0?(left+speed-1)/speed:-1);return v;
    }
    synchronized Map<String,Object> overlay(DownloadJob job){
        var e=entries.get(job.manifest.id());return e==null?job.json():view(e);
    }
    synchronized Map<String,Object> snapshot(){
        var list=entries.values().stream().sorted(Comparator.comparingLong(e->e.position)).map(this::view).toList();
        long rate=0,left=0;int active=0,queued=0,completed=0;
        for(var row:list){rate+=((Number)row.get("bytesPerSecond")).longValue();left+=Math.max(0,((Number)row.get("size")).longValue()-((Number)row.get("received")).longValue());if(row.get("state").equals("DOWNLOADING"))active++;if(Set.of("QUEUED","WAITING","RECOVERY","PAUSED").contains(row.get("state")))queued++;if(row.get("state").equals("COMPLETED"))completed++;}
        return Map.of("items",list,"total",list.size(),"active",active,"pending",queued,"completed",completed,"bytesPerSecond",rate,"remainingBytes",left,"maxConcurrent",maxConcurrent,"databaseError",error);
    }
    private synchronized void flush() throws IOException {
        for(var e:entries.values()){
            if(e.job.isCompleted()&&!e.intent.equals("DONE")){store.intent(e.job.manifest.id(),"DONE");e.intent="DONE";}
            var snapshot=e.job.json();String fingerprint=state(e)+Wire.json(snapshot);
            if(!fingerprint.equals(e.lastPersisted)){store.snapshot(snapshot,state(e));e.lastPersisted=fingerprint;}
        }
    }
    private void tick(){
        try{
            synchronized(this){
                if(closing)return;
                flush();error=""; // Fail closed for new starts when SQLite cannot persist.
                long now=System.currentTimeMillis();
                int slots=maxConcurrent-(int)entries.values().stream().filter(e->e.job.isRunning()).count();
                var candidates=entries.values().stream().filter(e->e.intent.equals("READY")&&!e.job.isRunning()&&!e.job.isCompleted()&&!state(e).equals("FAILED")&&e.retryAt<=now)
                    // Every 30 seconds waiting improves effective priority; oldest breaks ties.
                    .sorted(Comparator.<Entry>comparingLong(e->e.priority-Math.max(0,now-e.enqueued)/30000).thenComparingLong(e->e.position)).toList();
                for(var e:candidates){if(slots--<=0)break;e.retryAt=now+2500;e.recovery=false;e.job.start();}
            }
        }catch(Exception x){error=Objects.toString(x.getMessage(),"SQLite chưa sẵn sàng");}
    }
    public void close(){
        scheduler.shutdownNow();
        synchronized(this){closing=true;for(var e:entries.values())if(e.intent.equals("READY")&&(e.job.isRunning()||e.job.count()>0||e.job.json().get("state").equals("WAITING")))e.recovery=true;}
        try{scheduler.awaitTermination(5,TimeUnit.SECONDS);}catch(InterruptedException x){Thread.currentThread().interrupt();}
        try{flush();}catch(IOException x){error=x.getMessage();}
    }
}
