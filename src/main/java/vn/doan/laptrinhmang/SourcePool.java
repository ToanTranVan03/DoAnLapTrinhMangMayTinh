package vn.doan.laptrinhmang;
import java.util.*;import java.io.*;import java.net.*;import javax.net.ssl.*;import java.util.function.BooleanSupplier;
/** Node-wide source capacity; shared across all files. Authorization is still enforced by Wire/mTLS. */
final class SourcePool {
    private final LinkedHashMap<String,SourceMetrics> values=new LinkedHashMap<>();
    private final Map<String,Long> missing=new LinkedHashMap<>();
    private long choices;
    private final Set<String> activeFiles=new HashSet<>();
    private final Map<String,Integer> perFile=new HashMap<>();
    private final ThreadLocal<String> explanation=new ThreadLocal<>();
    synchronized void jobStarted(String file){activeFiles.add(file);}
    synchronized void jobEnded(String file){activeFiles.remove(file);notifyAll();}
    String explanation(){String value=explanation.get();explanation.remove();return value==null?"No eligible source":value;}
    synchronized SourceMetrics metrics(String peer){
        var v=values.get(peer);if(v!=null)return v;
        if(values.size()>=128){var i=values.entrySet().iterator();while(i.hasNext()){if(i.next().getValue().active==0){i.remove();break;}}}
        v=new SourceMetrics();values.put(peer,v);return v;
    }
    synchronized List<Map<String,Object>> snapshot(){
        long now=System.currentTimeMillis();var rows=new ArrayList<Map<String,Object>>();
        for(var entry:values.entrySet()){var row=new LinkedHashMap<String,Object>(entry.getValue().json(now));row.put("peer",entry.getKey());rows.add(row);}
        return rows;
    }
    synchronized boolean available(String peer){return metrics(peer).ready(System.currentTimeMillis());}
    synchronized void resetAuthorization(){values.values().forEach(v->{synchronized(v){v.denied=false;v.cooldown=0;v.consecutive=0;}});notifyAll();}
    synchronized void metadataFailure(String peer,Exception e){if(kind(e).equals("AUTH"))metrics(peer).denied=true;}
    synchronized List<String> order(List<String> holders,int index){
        long now=System.currentTimeMillis();var usable=holders.stream().filter(this::available).toList();
        if(usable.isEmpty())return usable;
        var result=new ArrayList<>(usable);choices++;
        // Probe the longest-unselected eligible source periodically, including new/recovered sources.
        String probe=usable.stream().min(Comparator.comparingLong(p->metrics(p).lastAssigned)).orElseThrow();
        result.sort(Comparator.<String>comparingDouble(p->metrics(p).score()).reversed().thenComparing(p->p));
        String best=result.getFirst();
        if(choices%8==1||metrics(probe).assigned==0){explanation.set("Probe least recently assigned eligible holder");result.remove(probe);result.addFirst(probe);}
        else{
            explanation.set("EWMA/reliability/load score; rotate ties within 0.05");
            // Equivalent sources rotate; retain incumbent within 5% to reduce oscillation.
            double top=metrics(best).score();var equivalent=result.stream().filter(p->top-metrics(p).score()<.05).toList();
            if(equivalent.size()>1){String selected=equivalent.get(Math.floorMod(index,equivalent.size()));result.remove(selected);result.addFirst(selected);}
        }
        return result;
    }
    synchronized String acquire(List<String> ranked,String file,int index,BooleanSupplier stopped) throws InterruptedException {
String ranking=explanation.get();if(ranking==null)ranking="Legacy candidate rotation";
        while(!stopped.getAsBoolean()){
            boolean eligible=false;long now=System.currentTimeMillis();var skipped=new ArrayList<String>();
            for(String peer:ranked){
                var v=metrics(peer);String key=file+":"+index+":"+peer;
                if(!v.ready(now)||missing.getOrDefault(key,0L)>now){skipped.add(peer+": authorization/backoff/missing gate");continue;}
                eligible=true;String allocation=peer+"|"+file;
                int fileCap=activeFiles.size()>1?1:2;
                if(v.active<2&&perFile.getOrDefault(allocation,0)<fileCap){
                    explanation.set(ranking+"; chosen "+peer+" score="+String.format(java.util.Locale.ROOT,"%.4f",v.score())+" active="+v.active+"; skipped="+skipped);
                    v.begin(now);perFile.merge(allocation,1,Integer::sum);return peer;
                }skipped.add(peer+": source cap or another file needs a slot");
            }
            if(!eligible){explanation.set("No permitted/ready holder; "+skipped);return null;}
            wait(25);
        }throw new InterruptedException("Transfer stopped");
    }
    synchronized void finish(String peer,String file,int index,boolean valid,int bytes,double duration,String kind){
        String allocation=peer+"|"+file;perFile.computeIfPresent(allocation,(k,v)->v<=1?null:v-1);
        long now=System.currentTimeMillis();metrics(peer).end(valid,bytes,duration,kind,now);
        if(kind.equals("MISSING")){missing.entrySet().removeIf(e->e.getValue()<now);if(missing.size()>2048)missing.clear();missing.put(file+":"+index+":"+peer,now+4000);}
        notifyAll();
    }
    static String kind(Exception error){
        boolean tls=false,transport=false,timeout=false;
        for(Throwable cause=error;cause!=null;cause=cause.getCause()){
            if(cause instanceof java.security.cert.CertificateException||cause instanceof Wire.AuthFailure||cause instanceof SSLPeerUnverifiedException)return "AUTH";
            tls|=cause instanceof SSLException;transport|=cause instanceof SocketException||cause instanceof EOFException;
            timeout|=cause instanceof SocketTimeoutException;
        }
        if(error instanceof Wire.HttpFailure http){if(http.status==401||http.status==403)return "AUTH";if(http.status==404||http.status==410)return "MISSING";if(http.status==429||http.status==503)return "BUSY";}
        if(timeout)return "TIMEOUT";
        if(transport)return "IO";
        if(tls)return "AUTH";
        if(error instanceof InterruptedException)return "CANCELLED";
        return "IO";
    }
}
