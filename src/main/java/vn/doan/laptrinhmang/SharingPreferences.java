package vn.doan.laptrinhmang;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

/** A disabled original path stays disabled even if its contents change on disk. */
final class SharingPreferences {
    private record Values(Set<String> ids, Set<Path> paths) {}
    private volatile Values values = new Values(Set.of(), Set.of());
    private final Path file;
    SharingPreferences(Path root) throws IOException {
        file = root.resolve("sharing.properties");
        var ids = new HashSet<String>(); var paths = new HashSet<Path>();
        try {
            if (Files.exists(file)) {
                var p = new Properties(); try (var in = Files.newInputStream(file)) { p.load(in); }
                if (!"1".equals(p.getProperty("format"))) throw new IllegalArgumentException("Invalid sharing settings version");
                for (String key : p.stringPropertyNames()) {
                    if (key.equals("format")) continue;
                    if (!p.getProperty(key).equals("disabled")) throw new IllegalArgumentException("Invalid sharing setting");
                    if (key.startsWith("id.") && Manifest.isHash(key.substring(3))) ids.add(key.substring(3));
                    else if (key.startsWith("path.")) paths.add(Path.of(new String(Base64.getUrlDecoder().decode(key.substring(5)), StandardCharsets.UTF_8)).toAbsolutePath().normalize());
                    else throw new IllegalArgumentException("Invalid sharing setting key");
                }
            } else if (Files.exists(root.resolve("unshared.txt"))) {
                for (String id : Files.readAllLines(root.resolve("unshared.txt"))) {
                    if (id.isBlank()) continue;
                    if (!Manifest.isHash(id)) throw new IllegalArgumentException("Invalid sharing ID");
                    ids.add(id);
                }
            }
        } catch (IllegalArgumentException e) { throw new IOException("Invalid saved sharing preferences", e); }
        values = new Values(Set.copyOf(ids), Set.copyOf(paths));
    }
    boolean enabled(String id, Path path) {
        var snapshot = values;
        return !snapshot.ids.contains(id) && (path == null || !snapshot.paths.contains(path));
    }
    synchronized void set(String id, Path path, boolean enabled) throws IOException {
        var ids = new TreeSet<>(values.ids); var paths = new HashSet<>(values.paths);
        if (enabled) { ids.remove(id); if (path != null) paths.remove(path); }
        else { ids.add(id); if (path != null) paths.add(path); }
        var p = new Properties(); p.setProperty("format", "1");
        ids.forEach(value -> p.setProperty("id." + value, "disabled"));
        paths.forEach(value -> p.setProperty("path." + Base64.getUrlEncoder().withoutPadding().encodeToString(value.toString().getBytes(StandardCharsets.UTF_8)), "disabled"));
        var out = new ByteArrayOutputStream(); p.store(out, "LAN sharing preferences"); Wire.atomicWrite(file, out.toByteArray());
        values = new Values(Set.copyOf(ids), Set.copyOf(paths));
    }
}
