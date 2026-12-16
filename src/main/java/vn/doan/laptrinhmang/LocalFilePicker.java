package vn.doan.laptrinhmang;

import java.awt.*;
import java.io.IOException;
import java.nio.file.*;
import java.util.Map;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;

/** Local desktop only. Selection never changes the sharing registry. */
final class LocalFilePicker {
    private final AtomicBoolean busy = new AtomicBoolean();
    private volatile FileDialog current;
    private volatile boolean closed;

    Map<String, Object> choose() throws InterruptedException {
        if (closed || GraphicsEnvironment.isHeadless())
            throw new IllegalArgumentException("Máy không có giao diện đồ họa. Hãy nhập đường dẫn thủ công.");
        if (!busy.compareAndSet(false, true))
            throw new IllegalArgumentException("Đã có cửa sổ chọn tệp đang mở trên máy này.");
        var reply = new CompletableFuture<Path>();
        try {
            EventQueue.invokeLater(() -> {
                try {
                    if (closed) { reply.complete(null); return; }
                    current = new FileDialog((Frame) null, "LAN Transfer - Chọn tệp", FileDialog.LOAD);
                    current.setMultipleMode(false);
                    current.setAlwaysOnTop(true);
                    current.setVisible(true);
                    reply.complete(current.getFile() == null ? null : Path.of(current.getDirectory(), current.getFile()));
                } catch (RuntimeException | AWTError ex) {
                    reply.completeExceptionally(ex);
                } finally {
                    if (current != null) current.dispose();
                    current = null;
                    busy.set(false);
                }
            });
        } catch (RuntimeException | AWTError ex) {
            busy.set(false);
            throw unavailable();
        }
        try {
            return describe(reply.get());
        } catch (ExecutionException ex) {
            throw unavailable();
        }
    }

    private static IllegalArgumentException unavailable() {
        return new IllegalArgumentException("Không mở được cửa sổ chọn tệp. Hãy nhập đường dẫn thủ công.");
    }

    static Map<String, Object> describe(Path file) {
        if (file == null) return Map.of("cancelled", true);
        try {
            var path = file.toRealPath();
            if (Files.isRegularFile(path) && Files.isReadable(path))
                return Map.of("path", path.toString(), "name", path.getFileName().toString(), "size", Files.size(path));
        } catch (IOException | SecurityException ignored) {
            // Do not expose OS details.
        }
        throw new IllegalArgumentException("Tệp không còn tồn tại hoặc không có quyền đọc. Hãy chọn lại.");
    }

    void close() {
        closed = true;
        if (busy.get()) EventQueue.invokeLater(() -> { if (current != null) current.dispose(); });
    }
}
