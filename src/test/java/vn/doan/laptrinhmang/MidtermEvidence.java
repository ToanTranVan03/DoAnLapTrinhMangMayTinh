package vn.doan.laptrinhmang;

import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.*;
import java.util.*;
import java.util.regex.*;

/** Reproducible demonstration measurements, not a performance claim about physical LAN. */
public final class MidtermEvidence {
    record Measurement(String label, double seconds, long bytes, int a, int b, String hash, String snapshot) {}
    private static Measurement measure(Path root, String label, Manifest file, String a, String b) throws Exception {
        try (var receiver = new LanNode("127.0.0.1", 0, root.resolve(label))) {
            receiver.start();
            IntegrationTest.peers(receiver, b == null ? new String[]{a} : new String[]{a, b});
            long start = System.nanoTime();
            IntegrationTest.download(receiver, file);
            IntegrationTest.completed(receiver, label);
            double seconds = (System.nanoTime() - start) / 1e9;
            IntegrationTest.verifyOutput(receiver, file);
            String snapshot = IntegrationTest.status(receiver);
            int fromA = count(snapshot, a), fromB = b == null ? 0 : count(snapshot, b);
            if (fromA <= 0 || (b != null && fromB <= 0) || fromA + fromB != file.hashes().size())
                throw new AssertionError("Expected verified chunks from the configured sources: " + snapshot);
            Files.writeString(root.resolve(label + "-status.json"), snapshot, StandardCharsets.UTF_8);
            return new Measurement(label, seconds, file.size(), fromA, fromB, file.id(), snapshot);
        }
    }
    private static int count(String json, String source) {
        var match = Pattern.compile(Pattern.quote("\"" + source + "\":") + "(\\d+)").matcher(json);
        return match.find() ? Integer.parseInt(match.group(1)) : 0;
    }
    public static void main(String[] args) throws Exception {
        Path root = Files.createTempDirectory(Path.of("target").toAbsolutePath(), "midterm-evidence-");
        Path file = IntegrationTest.create(root, "evidence.bin", 16 * Manifest.CHUNK_SIZE + 17);
        var measurements = new ArrayList<Measurement>();
        try (var a = new LanNode("127.0.0.1", 0, root.resolve("source-a"));
             var b = new LanNode("127.0.0.1", 0, root.resolve("source-b"))) {
            a.start(); b.start();
            Manifest m = a.addShare(file, true); b.addShare(file, true);
            measurements.add(measure(root, "single-source", m, IntegrationTest.base(a), null));
            measurements.add(measure(root, "two-sources", m, IntegrationTest.base(a), IntegrationTest.base(b)));
        }
        StringBuilder csv = new StringBuilder("case,bytes,seconds,MiB_per_second,source_a_chunks,source_b_chunks,sha256\n");
        StringBuilder md = new StringBuilder("# Minh chứng truyền tệp cho báo cáo giữa kỳ\n\n");
        md.append("Thời điểm chạy: ").append(ZonedDateTime.now(ZoneId.of("Asia/Ho_Chi_Minh"))).append(".\n\n")
            .append("Môi trường: ").append(System.getProperty("os.name")).append(", Java ")
            .append(System.getProperty("java.version")).append(". HTTP loopback 127.0.0.1, các node trong cùng JVM.\n\n")
            .append("Tệp mẫu sinh tự động: 16 MiB + 17 byte, 17 khối. Kiểm tra SHA-256 toàn tệp nhận so với bản gốc.\n\n")
            .append("| Trường hợp | Byte | Giây | MiB/s | Khối từ A | Khối từ B | Hash |\n")
            .append("|---|---:|---:|---:|---:|---:|---|\n");
        for (var m : measurements) {
            double rate = m.bytes / 1048576.0 / m.seconds;
            csv.append(String.format(Locale.ROOT, "%s,%d,%.6f,%.6f,%d,%d,%s%n", m.label, m.bytes, m.seconds, rate, m.a, m.b, m.hash));
            md.append(String.format(Locale.ROOT, "| %s | %d | %.3f | %.2f | %d | %d | Khớp |%n", m.label, m.bytes, m.seconds, rate, m.a, m.b));
        }
        md.append("\nSHA-256 chung: `").append(measurements.getFirst().hash).append("`.\n\n")
            .append("Thời gian tính từ yêu cầu bắt đầu tải đến khi API xác nhận COMPLETED, bao gồm ghi khối, ghép và xác minh hash. Không bao gồm chuẩn bị tệp và công bố nguồn.\n\n")
            .append("**Giới hạn:** mỗi trường hợp chạy một lần, một nguồn chạy trước hai nguồn, có ảnh hưởng cache/khởi động JVM. Đây là minh chứng chức năng đo trên máy hiện tại, không phải benchmark LAN thật hoặc bằng chứng hai nguồn luôn nhanh hơn. Không suy ra tốc độ mạng Wi-Fi từ bảng này.\n\n")
            .append("Dữ liệu gốc và JSON trạng thái: `").append(root).append("`.\n\n")
            .append("Chạy lại: `powershell -NoProfile -ExecutionPolicy Bypass -File midterm-check.ps1`.\n")
            .append("Các tình huống mất nguồn, khối sai và khởi động lại được kiểm tra riêng bằng 35 kiểm tra tích hợp, xem KET_QUA_KIEM_THU.md.\n");
        Files.writeString(root.resolve("measurements.csv"), csv, StandardCharsets.UTF_8);
        Files.writeString(Path.of("docs/MINH_CHUNG_THUC_NGHIEM.md"), md, StandardCharsets.UTF_8);
        Files.writeString(Path.of("docs/MINH_CHUNG_THUC_NGHIEM.csv"), csv, StandardCharsets.UTF_8);
        System.out.println("PASS: one-source and two-source measurements; output hashes and source contribution verified.");
        System.out.println("Report: docs/MINH_CHUNG_THUC_NGHIEM.md | raw data: " + root);
    }
}
