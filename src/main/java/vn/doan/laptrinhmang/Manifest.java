package vn.doan.laptrinhmang;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;

/** Immutable metadata. Identity is SHA-256 of the complete file. */
public record Manifest(String id, String name, long size, int chunkSize, List<String> hashes) {
    public static final int CHUNK_SIZE = 1024 * 1024;
    public static final long MAX_SIZE = 100L * 1024 * 1024 * 1024;
    public Manifest {
        hashes = List.copyOf(hashes);
        if (!isHash(id) || name == null || name.isBlank() || name.length() > 255
                || name.contains("/") || name.contains("\\") || name.contains(":")
                || name.equals(".") || name.equals("..") || name.chars().anyMatch(c -> c < 32)
                || size < 0 || size > MAX_SIZE || chunkSize != CHUNK_SIZE
                || hashes.size() != (size + chunkSize - 1) / chunkSize
                || hashes.stream().anyMatch(h -> !isHash(h))) {
            throw new IllegalArgumentException("Manifest không hợp lệ");
        }
    }
    public static boolean isHash(String value) { return value != null && value.matches("[0-9a-f]{64}"); }
    public static MessageDigest digest() {
        try { return MessageDigest.getInstance("SHA-256"); }
        catch (NoSuchAlgorithmException e) { throw new IllegalStateException(e); }
    }
    public static String hash(byte[] data) { return HexFormat.of().formatHex(digest().digest(data)); }
    public static String hashFile(Path file) throws IOException {
        var md = digest();
        try (var in = Files.newInputStream(file)) {
            byte[] buf = new byte[64 * 1024];
            for (int n; (n = in.read(buf)) != -1;) md.update(buf, 0, n);
        }
        return HexFormat.of().formatHex(md.digest());
    }
    public static Manifest create(Path file) throws IOException {
        long size = Files.size(file);
        var time = Files.getLastModifiedTime(file);
        if (size > MAX_SIZE) throw new IOException("Tệp vượt quá giới hạn 100 GiB");
        var full = digest(); var hashes = new ArrayList<String>();
        try (var in = Files.newInputStream(file)) {
            for (byte[] block; (block = in.readNBytes(CHUNK_SIZE)).length > 0;) {
                hashes.add(hash(block)); full.update(block);
            }
        }
        if (Files.size(file) != size || !time.equals(Files.getLastModifiedTime(file)))
            throw new IOException("Tệp đang thay đổi, hãy chia sẻ lại khi ghi xong");
        return new Manifest(HexFormat.of().formatHex(full.digest()), file.getFileName().toString(), size, CHUNK_SIZE, hashes);
    }
    public int length(int index) {
        if (index < 0 || index >= hashes.size()) throw new IllegalArgumentException("Sai chỉ số khối");
        return (int) Math.min(chunkSize, size - (long) index * chunkSize);
    }
    public String encode() {
        return "LANFILE/1\n" + id + "\n" + Base64.getEncoder().encodeToString(name.getBytes(StandardCharsets.UTF_8))
                + "\n" + size + "\n" + chunkSize + "\n" + String.join("\n", hashes) + "\n";
    }
    public static Manifest decode(String text) {
        String[] lines = text.split("\n");
        if (lines.length < 5 || !lines[0].equals("LANFILE/1")) throw new IllegalArgumentException("Sai phiên bản manifest");
        return new Manifest(lines[1], new String(Base64.getDecoder().decode(lines[2]), StandardCharsets.UTF_8),
                Long.parseLong(lines[3]), Integer.parseInt(lines[4]), Arrays.asList(lines).subList(5, lines.length));
    }
    public Map<String, Object> json() {
        return Map.of("id", id, "name", name, "size", size, "chunks", hashes.size(), "chunkSize", chunkSize);
    }
}
