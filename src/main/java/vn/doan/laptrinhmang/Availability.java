package vn.doan.laptrinhmang;

import java.util.*;

/** Compact bounded snapshot. It is a scheduling hint, never a substitute for hashing. */
record Availability(String id, int total, BitSet chunks) {
    Availability {
        chunks = (BitSet)chunks.clone();
        if (!Manifest.isHash(id) || total < 0 || total > Manifest.MAX_SIZE / Manifest.CHUNK_SIZE || chunks.length() > total)
            throw new IllegalArgumentException("Invalid availability snapshot");
    }
    @Override public BitSet chunks() { return (BitSet)chunks.clone(); }
    boolean has(int index) { return chunks.get(index); }
    String encode() {
        return "LANFILE-AVAIL/1\n" + id + "\n" + total + "\n" + Base64.getEncoder().encodeToString(chunks.toByteArray()) + "\n";
    }
    static Availability decode(String text, Manifest expected) {
        String[] lines = text.split("\n", -1);
        if (lines.length != 5 || !lines[0].equals("LANFILE-AVAIL/1") || !lines[1].equals(expected.id())
                || !lines[2].equals(Integer.toString(expected.hashes().size())) || !lines[4].isEmpty())
            throw new IllegalArgumentException("Invalid availability identity or format");
        return new Availability(lines[1], expected.hashes().size(), BitSet.valueOf(Base64.getDecoder().decode(lines[3])));
    }
}
