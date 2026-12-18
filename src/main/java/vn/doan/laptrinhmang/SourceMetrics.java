package vn.doan.laptrinhmang;
import java.util.*;
/** Application request observations, not TCP RTT. No identity or access grant is inferred. */
final class SourceMetrics {
    long assigned,successes,failures,timeouts,invalid,validBytes,networkBytes,lastResponse,lastAssigned,cooldown;
    int active,consecutive;
    boolean denied;
    double speed,headerMs,durationMs,deviation;
    synchronized void begin(long now){assigned++;active++;lastAssigned=now;}
    synchronized void header(double ms,long now){headerMs=ewma(headerMs,ms);lastResponse=now;}
    synchronized void bytes(int n){networkBytes+=n;}
    synchronized void end(boolean valid,int bytes,double millis,String kind,long now){
        active=Math.max(0,active-1);
        if(kind.equals("CANCELLED"))return;
        if(valid){
            successes++;validBytes+=bytes;double measured=bytes*1000.0/Math.max(.001,millis);
            deviation=ewma(deviation,speed==0?0:Math.abs(measured-speed)/Math.max(1,speed));
            speed=ewma(speed,measured);durationMs=ewma(durationMs,millis);consecutive=0;cooldown=0;lastResponse=now;
        }else{
            failures++;if(kind.equals("TIMEOUT"))timeouts++;if(kind.equals("INVALID"))invalid++;
            consecutive=Math.min(6,consecutive+1);denied|=kind.equals("AUTH");
            cooldown=now+Math.min(8000,250L<<(consecutive-1));
        }
    }
    static double ewma(double previous,double observed){return previous==0?observed:.25*observed+.75*previous;}
    synchronized double score(){
        double capacity=speed<=0?.5:speed/(speed+4*1024*1024.0);
        double latency=headerMs<=0?.5:1/(1+headerMs/100);
        double reliability=(successes+1.0)/(successes+failures+2.0);
        double load=1/(1.0+active),stability=1/(1+deviation),recent=1/(1.0+consecutive);
        return .35*capacity+.15*latency+.20*reliability+.15*load+.05*stability+.10*recent;
    }
    synchronized boolean ready(long now){return !denied&&cooldown<=now;}
    synchronized Map<String,Object> json(long now){
        var m=new LinkedHashMap<String,Object>();m.put("assigned",assigned);m.put("successfulRequests",successes);m.put("failedRequests",failures);
        m.put("timeouts",timeouts);m.put("invalidChunks",invalid);m.put("validChunks",successes);m.put("validBytes",validBytes);m.put("networkBytes",networkBytes);
        m.put("activeTasks",active);m.put("ewmaBytesPerSecond",successes==0?null:Math.round(speed));m.put("responseMs",lastResponse==0?null:headerMs);
        m.put("chunkDurationMs",successes==0?null:durationMs);m.put("errorRate",successes+failures==0?null:failures/(double)(successes+failures));
        m.put("lastResponseAt",lastResponse);m.put("score",score());m.put("cooldownUntil",cooldown);m.put("state",denied?"AUTH_DENIED":active>0?"ACTIVE":cooldown>now?"BACKOFF":lastResponse==0?"UNOBSERVED":"RESPONDED");
        m.put("measurement","application chunk requests; response time includes connection/TLS/server, not network RTT");return m;
    }
}
