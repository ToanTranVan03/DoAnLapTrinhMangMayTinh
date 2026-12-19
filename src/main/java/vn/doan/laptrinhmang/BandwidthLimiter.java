package vn.doan.laptrinhmang;
import java.util.*;import java.util.concurrent.TimeUnit;import java.util.function.BooleanSupplier;
/** Token bucket with round-robin flow admission. Flow is a file, not a worker. */
final class BandwidthLimiter {
    private long bytesPerSecond,lastNanos;private double tokens;
    private static final class Ticket {}
    private final Map<String,Deque<Ticket>> queues=new HashMap<>();
    private final Deque<String> turns=new ArrayDeque<>();
    synchronized void configure(long value){if(value<0)throw new IllegalArgumentException("Negative bandwidth limit");bytesPerSecond=value;tokens=0;lastNanos=System.nanoTime();notifyAll();}
    private double capacity(){return Math.max(1,Math.min(65536,bytesPerSecond/10.0));}
    synchronized void refund(int n){if(bytesPerSecond>0){tokens=Math.min(capacity(),tokens+Math.max(0,n));notifyAll();}}
    void acquire(int bytes,BooleanSupplier stopped)throws InterruptedException{acquire(bytes,stopped,"default");}
    void acquire(int bytes,BooleanSupplier stopped,String flow)throws InterruptedException{
        int left=bytes;
        while(left>0){
            synchronized(this){
                if(bytesPerSecond==0)return;
                var ticket=new Ticket();var q=queues.computeIfAbsent(flow,k->{turns.addLast(k);return new ArrayDeque<>();});q.addLast(ticket);
                try{
                    while(true){
                        if(stopped.getAsBoolean()||Thread.currentThread().isInterrupted())throw new InterruptedException("Transfer stopped");
                        if(bytesPerSecond==0)return;
                        long now=System.nanoTime();tokens=Math.min(capacity(),tokens+(now-lastNanos)/1e9*bytesPerSecond);lastNanos=now;
                        int step=(int)Math.min(16384,Math.min(left,capacity()));
                        if(flow.equals(turns.peekFirst())&&queues.get(flow).peekFirst()==ticket&&tokens>=step){tokens-=step;left-=step;break;}
                        long waitNanos=flow.equals(turns.peekFirst())&&queues.get(flow).peekFirst()==ticket?Math.max(1,(long)Math.ceil((step-tokens)*1e9/bytesPerSecond)):50_000_000L;
                        TimeUnit.NANOSECONDS.timedWait(this,Math.min(50_000_000L,waitNanos));
                    }
                }finally{
                    var items=queues.get(flow);if(items!=null){items.remove(ticket);turns.remove(flow);if(items.isEmpty())queues.remove(flow);else turns.addLast(flow);}notifyAll();
                }
            }
        }
    }
}
