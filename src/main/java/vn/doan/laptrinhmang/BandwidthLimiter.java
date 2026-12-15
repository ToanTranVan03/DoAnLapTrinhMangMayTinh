package vn.doan.laptrinhmang;

import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;

/** One token bucket shared by all incoming chunk streams of a node. */
final class BandwidthLimiter {
    private long bytesPerSecond, lastNanos;
    private double tokens;
    synchronized void configure(long bytesPerSecond) {
        if (bytesPerSecond < 0) throw new IllegalArgumentException("Negative bandwidth limit");
        this.bytesPerSecond = bytesPerSecond;
        tokens = 0; lastNanos = System.nanoTime(); notifyAll();
    }
    /** Dùng chung token giữa các worker, chờ ngắn để cập nhật chính sách và hủy có thể có hiệu lực. */
    void acquire(int bytes, BooleanSupplier stopped) throws InterruptedException {
        int remaining = bytes;
        while (remaining > 0) {
            if (stopped.getAsBoolean() || Thread.currentThread().isInterrupted()) throw new InterruptedException("Transfer stopped");
            synchronized (this) {
                if (bytesPerSecond == 0) return;
                long now = System.nanoTime();
                double capacity = Math.max(1, Math.min(16384, bytesPerSecond / 10.0));
                tokens = Math.min(capacity, tokens + (now - lastNanos) / 1e9 * bytesPerSecond);
                lastNanos = now;
                int step = (int)Math.min(remaining, capacity);
                if (tokens >= step) { tokens -= step; remaining -= step; }
                else {
                    long wait = Math.max(1, (long)Math.ceil((step - tokens) * 1e9 / bytesPerSecond));
                    TimeUnit.NANOSECONDS.timedWait(this, Math.min(wait, 50_000_000L));
                }
            }
        }
    }
}
