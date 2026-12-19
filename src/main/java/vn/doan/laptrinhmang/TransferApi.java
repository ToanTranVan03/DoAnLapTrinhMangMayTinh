package vn.doan.laptrinhmang;

import java.awt.Desktop;
import java.io.*;
import java.nio.file.*;
import java.util.*;

/** Local-admin queue/history service. Transport authentication stays in LanNode. */
final class TransferApi {
    private final TransferStore store;
    private final TransferQueue queue;
    private final Map<String,DownloadJob> jobs;
    TransferApi(TransferStore store,TransferQueue queue,Map<String,DownloadJob> jobs){this.store=store;this.queue=queue;this.jobs=jobs;}
    Object get(String path,Map<String,String> query) throws IOException {
        return switch(path){
            case "/api/queue" -> queue.snapshot();
            case "/api/history" -> store.history(query);
            case "/api/history/detail" -> store.detail(required(query,"id"));
            case "/api/database" -> store.health();
            default -> throw new IllegalArgumentException("Không có API");
        };
    }
    Object post(String path,Map<String,String> form) throws IOException {
        switch(path){
            case "/api/queue/action":return queue.act(required(form,"id"),required(form,"action"),form);
            case "/api/queue/bulk":queue.bulk(required(form,"action"));return queue.snapshot();
            case "/api/queue/settings":queue.concurrency(Integer.parseInt(required(form,"maxConcurrent")));return queue.snapshot();
            case "/api/history/delete":store.hideHistory(required(form,"id"));return Map.of("historyRemoved",true,"fileDeleted",false);
            case "/api/history/open":{
                var job=jobs.get(required(form,"id"));if(job==null||!job.isCompleted())throw new IllegalArgumentException("Không có tệp hoàn tất");
                Path parent=receivedFolder(job);
                if(!Desktop.isDesktopSupported()||!Desktop.getDesktop().isSupported(Desktop.Action.OPEN))throw new IOException("Máy không hỗ trợ mở thư mục; xem đường dẫn trong chi tiết");
                Desktop.getDesktop().open(parent.toFile());return Map.of("opened",true);
            }
            default:throw new IllegalArgumentException("Không có API");
        }
    }
    // Compare canonical paths on both sides: a portable runtime may use an ASCII junction alias.
    static Path receivedFolder(DownloadJob job) throws IOException {
        Path parent=job.output.toAbsolutePath().normalize().getParent().toRealPath();
        if(!parent.equals(job.directory.getParent().getParent().resolve("downloads").toRealPath())
                ||Files.isSymbolicLink(job.output)||!Files.isRegularFile(job.output))
            throw new IOException("Đường dẫn không hợp lệ");
        return parent;
    }
    String export(Map<String,String> query,boolean csv) throws IOException {
        var q=new HashMap<>(query);q.put("limit","100");var all=new ArrayList<Object>();
        for(int page=1;page<=10000;page++){q.put("page",Integer.toString(page));var data=store.history(q);var items=(List<?>)data.get("items");all.addAll(items);if(all.size()>=((Number)data.get("total")).longValue())break;if(all.size()>100000)throw new IllegalArgumentException("Lọc khoảng ngày nhỏ hơn trước khi xuất");}
        if(!csv)return Wire.json(Map.of("exportedAt",System.currentTimeMillis(),"items",all));
        var out=new StringBuilder("\ufeffid,name,size,state,createdAt,startedAt,completedAt,activeMillis,averageBytesPerSecond,retryRequests,failoverAttempts,recoveredChunks,sha256Valid\r\n");
        for(Object o:all){var row=(Map<?,?>)o;boolean first=true;for(String key:List.of("id","name","size","state","createdAt","startedAt","completedAt","activeMillis","averageBytesPerSecond","retryRequests","failoverAttempts","recoveredChunks","sha256Valid")){
            if(!first)out.append(',');first=false;String v=Objects.toString(row.get(key),"");
            if(v.matches("^[=+@\\-\\t\\r].*"))v="'"+v;out.append('"').append(v.replace("\"","\"\"")).append('"');
        }out.append("\r\n");}return out.toString();
    }
    private static String required(Map<String,String> f,String k){String v=f.get(k);if(v==null||v.isBlank())throw new IllegalArgumentException("Thiếu "+k);return v;}
}
