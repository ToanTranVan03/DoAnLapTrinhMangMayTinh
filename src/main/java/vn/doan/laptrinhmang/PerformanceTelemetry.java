package vn.doan.laptrinhmang;
import java.util.*;
/** Bounded per-job, process-window payload counters; disk recovery is reported separately. */
final class PerformanceTelemetry {
    private static final class Bucket {long time,body,good;Bucket(long t){time=t;}}
    RealtimeEvents realtime;
    final Map<String,SourceMetrics> sources=new LinkedHashMap<>();
    private final Deque<Bucket> samples=new ArrayDeque<>();
    private final Deque<Map<String,Object>> events=new ArrayDeque<>();
    private final Set<String> algorithms=new LinkedHashSet<>();
    long network,retryBytes,processNetwork,processGood,firstSample,peak;
    boolean measured;
    synchronized SourceMetrics source(String p){return sources.computeIfAbsent(p,k->new SourceMetrics());}
    private void sample(long bytes,long good){
        long now=System.currentTimeMillis(),key=now/100;if(firstSample==0)firstSample=now;
        if(samples.isEmpty()||samples.getLast().time!=key)samples.addLast(new Bucket(key));
        samples.getLast().body+=bytes;samples.getLast().good+=good;
        while(!samples.isEmpty()&&samples.getFirst().time<key-50)samples.removeFirst();
        if(now-firstSample>=1000){measured=true;peak=Math.max(peak,rate(false,now,1000));}
    }
    synchronized void bytes(String peer,int n,boolean retry){network+=n;processNetwork+=n;if(retry)retryBytes+=n;source(peer).bytes(n);sample(n,0);}
    synchronized void accepted(int n){processGood+=n;sample(0,n);}
    private long rate(boolean good,long now,int window){long sum=0;for(var b:samples)if(b.time*100>=now-window)sum+=good?b.good:b.body;return sum*1000/window;}
    synchronized void event(String kind,String peer,String file,int chunk,String reason){
        var e=new LinkedHashMap<String,Object>();e.put("time",System.currentTimeMillis());e.put("kind",kind);e.put("source",peer);e.put("fileId",file);e.put("chunk",chunk);e.put("reason",reason==null?"":reason.substring(0,Math.min(512,reason.length())));
        events.addFirst(e);while(events.size()>128)events.removeLast();
        if(realtime!=null)realtime.observed(kind,peer,file,chunk,reason);
    }
    synchronized void algorithm(String value){algorithms.add(value);}
    synchronized Map<String,Object> json(SourcePool pool){
        long now=System.currentTimeMillis();var list=new ArrayList<Object>();
        for(var e:sources.entrySet()){var row=new LinkedHashMap<>(e.getValue().json(now));row.put("peer",e.getKey());row.put("adaptiveScore",pool.metrics(e.getKey()).score());row.put("state",pool.metrics(e.getKey()).json(now).get("state"));list.add(row);}
        var m=new LinkedHashMap<String,Object>();m.put("networkBytes",network);m.put("retryBytes",retryBytes);m.put("processNetworkBytes",processNetwork);m.put("processGoodBytes",processGood);
        m.put("throughput",rate(false,now,5000));m.put("goodput",rate(true,now,5000));m.put("peakBytesPerSecond",measured?peak:null);
        m.put("algorithms",List.copyOf(algorithms));m.put("sources",list);m.put("decisions",List.copyOf(events));m.put("windowSeconds",5);m.put("scope","HTTP payload bytes, process rolling windows; disk recovery excluded; not TCP wire throughput");return m;
    }

    synchronized void save(Properties p){
        p.setProperty("perf.sources",Integer.toString(sources.size()));int i=0;
        for(var entry:sources.entrySet()){
            String prefix="perf.source."+(i++)+".";
            p.setProperty(prefix+"peer",entry.getKey());var v=entry.getValue();
            synchronized(v){
                long[] n={v.assigned,v.successes,v.failures,v.timeouts,v.invalid,v.validBytes,v.networkBytes,v.lastResponse};
                for(int k=0;k<n.length;k++)p.setProperty(prefix+k,Long.toString(n[k]));
                double[] d={v.speed,v.headerMs,v.durationMs,v.deviation};for(int k=0;k<d.length;k++)p.setProperty(prefix+"d"+k,Double.toString(d[k]));
            }
        }
        i=0;for(var event:events){String prefix="perf.event."+(i++)+".";for(var entry:event.entrySet())p.setProperty(prefix+entry.getKey(),entry.getValue().toString());}
        p.setProperty("perf.events",Integer.toString(i));
    }
    synchronized void restore(Properties p){
        try{
            int count=Integer.parseInt(p.getProperty("perf.sources","0"));if(count<0||count>32)return;
            for(int i=0;i<count;i++){
                String prefix="perf.source."+i+".";String peer=Wire.peer(p.getProperty(prefix+"peer"));var v=new SourceMetrics();long[] n=new long[8];double[] d=new double[4];
                for(int k=0;k<n.length;k++){n[k]=Long.parseLong(p.getProperty(prefix+k,"0"));if(n[k]<0)throw new IllegalArgumentException();}
                for(int k=0;k<d.length;k++){d[k]=Double.parseDouble(p.getProperty(prefix+"d"+k,"0"));if(!Double.isFinite(d[k])||d[k]<0)throw new IllegalArgumentException();}
                v.assigned=n[0];v.successes=n[1];v.failures=n[2];v.timeouts=n[3];v.invalid=n[4];v.validBytes=n[5];v.networkBytes=n[6];v.lastResponse=n[7];v.speed=d[0];v.headerMs=d[1];v.durationMs=d[2];v.deviation=d[3];sources.put(peer,v);
            }
            int total=Integer.parseInt(p.getProperty("perf.events","0"));if(total<0||total>128)return;
            for(int i=0;i<total;i++){String prefix="perf.event."+i+".";var e=new LinkedHashMap<String,Object>();e.put("time",Long.parseLong(p.getProperty(prefix+"time")));e.put("chunk",Integer.parseInt(p.getProperty(prefix+"chunk")));for(String key:List.of("kind","source","fileId","reason"))e.put(key,p.getProperty(prefix+key,""));events.addLast(e);}
        }catch(Exception invalid){sources.clear();events.clear();}
    }
}
