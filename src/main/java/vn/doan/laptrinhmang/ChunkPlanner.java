package vn.doan.laptrinhmang;

import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import java.util.function.BooleanSupplier;

/** Refreshes peer hints and prioritizes blocks with the fewest known copies. */
final class ChunkPlanner {
    private record Source(String url, Availability available) {}
    private final List<Source> sources;
    private ChunkPlanner(List<Source> sources) { this.sources = List.copyOf(sources); }
    static ChunkPlanner fallback(List<String> peers) {
        return new ChunkPlanner(peers.stream().map(p -> new Source(p, null)).toList());
    }
    /** Hỏi snapshot song song. Nguồn legacy vẫn được thử nhưng mọi chunk nhận phải kiểm hash. */
    static ChunkPlanner refresh(List<String> peers, Manifest manifest, Wire.Client client,
                                ExecutorService tasks, BooleanSupplier stopped) throws InterruptedException {
        return refreshObserved(peers,manifest,client,tasks,stopped,null);
    }
    private static ChunkPlanner refreshObserved(List<String> peers,Manifest manifest,Wire.Client client,ExecutorService tasks,BooleanSupplier stopped,SourcePool pool)throws InterruptedException{
        var queries = new ArrayList<Callable<Source>>();
        for (String peer : peers) queries.add(() -> {
            try {
                byte[] bytes = client.get(peer + "/peer/availability?id=" + manifest.id() + "&format=bitmap", 33000, stopped);
                return new Source(peer, Availability.decode(new String(bytes, StandardCharsets.UTF_8), manifest));
            } catch (java.io.IOException | IllegalArgumentException e) {
                if(pool!=null)pool.metadataFailure(peer,e);
                // Legacy peers may not expose this format. Still verify any chunk they return.
                return new Source(peer, null);
            }
        });
        var result = new ArrayList<Source>();
        for (var future : tasks.invokeAll(queries)) {
            try { result.add(future.get()); }
            catch (ExecutionException e) {
                if (e.getCause() instanceof InterruptedException) throw new InterruptedException("Discovery stopped");
                throw new IllegalStateException(e.getCause());
            }
        }
        return new ChunkPlanner(result);
    }
    List<String> knownHolders(int index){return sources.stream().filter(s->s.available!=null&&s.available.has(index)).map(Source::url).toList();}
    static ChunkPlanner refresh(List<String> peers,Manifest m,Wire.Client c,ExecutorService tasks,BooleanSupplier stopped,SourcePool pool)throws InterruptedException{
        return refreshObserved(peers,m,c,tasks,stopped,pool);
    }
    int knownSources() { return (int)sources.stream().filter(s -> s.available != null).count(); }
    private int copies(int index) { return (int)sources.stream().filter(s -> s.available != null && s.available.has(index)).count(); }
    List<Integer> order(List<Integer> missing) {
        boolean unknown = sources.stream().anyMatch(s -> s.available == null);
        return missing.stream().filter(i -> unknown || copies(i) > 0)
                .sorted(Comparator.<Integer>comparingInt(i -> copies(i) == 0 ? Integer.MAX_VALUE : copies(i)).thenComparingInt(i -> i)).toList();
    }
    List<String> candidates(int index, int round) {
        var known = new ArrayList<String>(); var unknown = new ArrayList<String>();
        for (var source : sources) {
            if (source.available == null) unknown.add(source.url);
            else if (source.available.has(index)) known.add(source.url);
        }
        // Rotate equally available sources; uncertain legacy peers are used after known holders.
        if (!known.isEmpty()) Collections.rotate(known, -Math.floorMod(index + round, known.size()));
        if (!unknown.isEmpty()) Collections.rotate(unknown, -Math.floorMod(index + round, unknown.size()));
        known.addAll(unknown); return known;
    }
}
