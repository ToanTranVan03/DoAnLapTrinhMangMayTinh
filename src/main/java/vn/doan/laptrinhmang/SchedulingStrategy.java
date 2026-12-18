package vn.doan.laptrinhmang;
import java.util.*;
/** Block selection and source ranking are separate choices. Legacy planning remains unchanged. */
interface SchedulingStrategy {
    List<Integer> blocks(List<Integer> missing,ChunkPlanner planner);
    List<String> sources(int index,int round,ChunkPlanner planner,SourcePool pool);
    static SchedulingStrategy of(String mode){
        return switch(mode){case "round-robin"->new RoundRobinStrategy();case "rarest-first"->new RarestFirstStrategy();case "adaptive"->new AdaptiveStrategy();default->throw new IllegalArgumentException("Unknown scheduler");};
    }
}
final class RoundRobinStrategy implements SchedulingStrategy {
    public List<Integer> blocks(List<Integer> missing,ChunkPlanner p){return missing;}
    public List<String> sources(int i,int r,ChunkPlanner p,SourcePool pool){return p.candidates(i,r);}
}
final class RarestFirstStrategy implements SchedulingStrategy {
    public List<Integer> blocks(List<Integer> missing,ChunkPlanner p){return p.order(missing);}
    public List<String> sources(int i,int r,ChunkPlanner p,SourcePool pool){return p.candidates(i,r);}
}
final class AdaptiveStrategy implements SchedulingStrategy {
    // Fixed index order isolates source selection from rarest-block ordering.
    public List<Integer> blocks(List<Integer> missing,ChunkPlanner p){return missing;}
    public List<String> sources(int i,int r,ChunkPlanner p,SourcePool pool){return pool.order(p.knownHolders(i),i+r);}
}
