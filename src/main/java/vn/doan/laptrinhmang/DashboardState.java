package vn.doan.laptrinhmang;
import java.util.*;
/** Allowlisted public-to-local-UI metadata: never copy request codes, paths, certificates or log text. */
final class DashboardState {
 static Map<String,Object> pick(Map<?,?> source,String... keys){var out=new LinkedHashMap<String,Object>();for(String k:keys)if(source.containsKey(k))out.put(k,source.get(k));return out;}
 static List<Map<String,Object>> maps(Object value){if(!(value instanceof Collection<?> c))return List.of();return c.stream().filter(Map.class::isInstance).map(v->(Map<String,Object>)v).toList();}
 // Waiting/recoverable work stays visible after its worker stops. Recent completions
 // precede old history; the eight-detail transport budget and aggregate totals stay unchanged.
 static List<Map<String,Object>> visibleJobs(Collection<Map<String,Object>> jobs){
  return jobs.stream().sorted(Comparator
   .comparingInt((Map<String,Object> j)->Boolean.TRUE.equals(j.get("running"))?0:
    Set.of("COMPLETED","CANCELLED").contains(Objects.toString(j.get("state"),""))?2:1)
   .thenComparing(Comparator.comparingLong((Map<String,Object> j)->((Number)j.getOrDefault("createdAt",0L)).longValue()).reversed())
   .thenComparing(j->Objects.toString(j.get("id"),""))).limit(8).toList();
 }
 static Map<String,Object> job(Map<String,Object> j){
  var out=pick(j,"id","name","size","chunks","chunkSize","state","running","received","completedChunks","availableForPeers","canProvideChunks","sharingEnabled","uploadedChunks","bytesPerSecond","startedAt","createdAt","completedAt","downloadedBytes","activeMillis","averageBytesPerSecond","failedRequests","scheduler","knownAvailabilitySources","historyCoverage","recoveryCount","retryRequests","failoverAttempts","processRetryRequests","processFailoverAttempts","pipeline","priority","position","enqueuedAt","intent","workers","limitKiB","etaSeconds");
  out.put("message",String.valueOf(j.get("state")));out.put("output","");out.put("events",List.of());out.put("sources",j.get("sources"));
  out.put("sourceDetails",maps(j.get("sourceDetails")).stream().limit(8).map(r->pick(r,"peer","bytes","failures","state","scope","observedAt","processBytes","processFailures")).toList());
  var bins=maps(j.get("chunkBins"));out.put("chunkBins",bins.stream().limit(256).map(r->pick(r,"from","to","total","verified","active","failed","restored","requestSources")).toList());
  var perf=(Map<?,?>)j.getOrDefault("performance",Map.of());var p=pick(perf,"networkBytes","retryBytes","processNetworkBytes","processGoodBytes","throughput","goodput","peakBytesPerSecond","algorithms","windowSeconds","scope");
  p.put("sources",maps(perf.get("sources")).stream().limit(8).map(DashboardState::source).toList());
  p.put("decisions",maps(perf.get("decisions")).stream().filter(r->"REQUEST".equals(r.get("kind"))).limit(16).map(r->pick(r,"time","kind","source","fileId","chunk","reason")).toList());
  out.put("performance",p);return out;
 }
 static Map<String,Object> source(Map<String,Object> r){return pick(r,"peer","assigned","successfulRequests","failedRequests","timeouts","invalidChunks","validChunks","validBytes","networkBytes","activeTasks","ewmaBytesPerSecond","responseMs","chunkDurationMs","errorRate","lastResponseAt","score","adaptiveScore","cooldownUntil","state");}
 static Map<String,Object> pairing(Map<String,Object> raw){
  var requests=maps(raw.get("requests")).stream().limit(64).map(r->pick(r,"id","device","name","state","incoming","expires","expiresAt","remainingAttempts","lockedUntil")).toList();
  Object trusted=raw.getOrDefault("trusted",Map.of());var ids=trusted instanceof Map<?,?> m?m.keySet().stream().map(Object::toString).toList():List.of();
  return Map.of("automatic",raw.getOrDefault("automatic",false),"requests",requests,"trustedIds",ids,"trustedCount",ids.size(),"pendingCount",requests.stream().filter(r->"PENDING".equals(r.get("state"))).count());
 }
 static void bound(Map<String,Object> state){
  // Preserve authoritative totals when details exceed transport budget; explicitly report omissions.
  if(Wire.json(state).getBytes(java.nio.charset.StandardCharsets.UTF_8).length>220000){
   for(var j:maps(state.get("jobs")))j.put("chunkBins",List.of());
   state.put("chunkDetailsOmitted",true);
  }
  if(Wire.json(state).getBytes(java.nio.charset.StandardCharsets.UTF_8).length>240000){
   state.put("devices",List.of());state.put("sources",List.of());state.put("detailsOmitted",true);
  }
  if(Wire.json(state).getBytes(java.nio.charset.StandardCharsets.UTF_8).length>245000){
   state.put("jobs",List.of());state.put("queue",Map.of());state.put("shared",List.of());state.put("detailsOmitted",true);
  }
 }
}
