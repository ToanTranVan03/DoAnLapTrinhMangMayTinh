package vn.doan.laptrinhmang;

import java.io.*;
import java.nio.file.*;
import java.sql.*;
import java.util.*;

/** Per-node metadata only. Checkpoint/chunk files remain the recovery authority. */
final class TransferStore implements AutoCloseable {
    final Path file;
    private final String url;
    private interface Work<T> { T run(Connection c) throws SQLException; }
    TransferStore(Path root) throws IOException {
        file=root.resolve("transfers.db").toAbsolutePath();
        if(Files.isSymbolicLink(file))throw new IOException("Database không được là liên kết");
        url="jdbc:sqlite:"+file;
        try {
            Class.forName("org.sqlite.JDBC");
            transact(c->{
                try(var s=c.createStatement()){
                    int version;try(var rs=s.executeQuery("PRAGMA user_version")){version=rs.getInt(1);}
                    if(version>4)throw new SQLException("Database thuộc phiên bản mới hơn; giữ nguyên dữ liệu");
                    if(version<1){
                        s.executeUpdate("CREATE TABLE transfers(id TEXT PRIMARY KEY,name TEXT NOT NULL,size INTEGER NOT NULL,manifest TEXT NOT NULL,state TEXT NOT NULL,created_at INTEGER NOT NULL,updated_at INTEGER NOT NULL,completed_at INTEGER NOT NULL DEFAULT 0,active_ms INTEGER NOT NULL DEFAULT 0,received INTEGER NOT NULL DEFAULT 0,chunks INTEGER NOT NULL DEFAULT 0,recovered INTEGER NOT NULL DEFAULT 0,retries INTEGER NOT NULL DEFAULT 0,failovers INTEGER NOT NULL DEFAULT 0,output TEXT NOT NULL DEFAULT '',message TEXT NOT NULL DEFAULT '',sha_valid INTEGER NOT NULL DEFAULT 0,history_visible INTEGER NOT NULL DEFAULT 1)");
                        s.executeUpdate("CREATE TABLE queue(id TEXT PRIMARY KEY REFERENCES transfers(id) ON DELETE CASCADE,priority INTEGER NOT NULL CHECK(priority BETWEEN 0 AND 2),position INTEGER NOT NULL,enqueued_at INTEGER NOT NULL,intent TEXT NOT NULL CHECK(intent IN ('READY','PAUSED','CANCELLED','DONE')),limit_kib INTEGER NOT NULL DEFAULT 0,workers INTEGER NOT NULL DEFAULT 4)");
                        s.executeUpdate("CREATE TABLE sources(transfer_id TEXT NOT NULL REFERENCES transfers(id) ON DELETE CASCADE,endpoint TEXT NOT NULL,blocks INTEGER NOT NULL,bytes INTEGER NOT NULL,failures INTEGER NOT NULL,PRIMARY KEY(transfer_id,endpoint))");
                        s.executeUpdate("CREATE TABLE events(seq INTEGER PRIMARY KEY AUTOINCREMENT,transfer_id TEXT NOT NULL REFERENCES transfers(id) ON DELETE CASCADE,time INTEGER NOT NULL,kind TEXT NOT NULL,detail TEXT NOT NULL,UNIQUE(transfer_id,detail))");
                        s.executeUpdate("CREATE TABLE preferences(key TEXT PRIMARY KEY,value TEXT NOT NULL)");
                        s.executeUpdate("PRAGMA user_version=1");
                    }
                    if(version<2){
                        s.executeUpdate("CREATE INDEX IF NOT EXISTS transfer_history_filter ON transfers(history_visible,state,updated_at)");
                        s.executeUpdate("CREATE TABLE IF NOT EXISTS node_metadata(device_id TEXT PRIMARY KEY,name TEXT NOT NULL,updated_at INTEGER NOT NULL)");
                        s.executeUpdate("PRAGMA user_version=2");
                    }
                    if(version<3){
                        boolean exists=false;
                        try(var rs=s.executeQuery("PRAGMA table_info(transfers)")){while(rs.next())if(rs.getString("name").equals("started_at"))exists=true;}
                        if(!exists)s.executeUpdate("ALTER TABLE transfers ADD COLUMN started_at INTEGER NOT NULL DEFAULT 0");
                        s.executeUpdate("PRAGMA user_version=3");
                    }
                    if(version<4){
                        s.executeUpdate("CREATE TABLE IF NOT EXISTS transfer_metrics(id TEXT PRIMARY KEY REFERENCES transfers(id) ON DELETE CASCADE,json TEXT NOT NULL CHECK(json_valid(json)))");
                        s.executeUpdate("PRAGMA user_version=4");
                    }
                }
                return null;
            });
            try(var c=open();var s=c.createStatement()){
                s.execute("PRAGMA journal_mode=WAL");
                try(var rs=s.executeQuery("PRAGMA quick_check")){if(!rs.next()||!"ok".equals(rs.getString(1)))throw new SQLException("SQLite quick_check thất bại; không xóa database");}
            }
        }catch(Exception e){throw new IOException("Không mở được SQLite; database được giữ nguyên: "+e.getMessage(),e);}
    }
    private Connection open() throws SQLException {
        var c=DriverManager.getConnection(url);
        try(var s=c.createStatement()){s.execute("PRAGMA busy_timeout=1000");s.execute("PRAGMA foreign_keys=ON");s.execute("PRAGMA synchronous=FULL");}
        catch(SQLException e){c.close();throw e;}
        org.sqlite.Function.create(c,"unicode_lower",new org.sqlite.Function(){
            @Override protected void xFunc() throws SQLException {String value=value_text(0);result(value==null?"":java.text.Normalizer.normalize(value,java.text.Normalizer.Form.NFC).toLowerCase(Locale.ROOT));}
        });
        return c;
    }
    private synchronized <T> T transact(Work<T> work) throws IOException {
        for(int i=0;;i++){
            try(var c=open()){
                c.setAutoCommit(false);
                try {T value=work.run(c);c.commit();return value;}
                catch(SQLException e){c.rollback();throw e;}
            }catch(SQLException e){
                if((e.getErrorCode()==5||e.getErrorCode()==6)&&i<2){
                    try{Thread.sleep(40L*(i+1));}catch(InterruptedException x){Thread.currentThread().interrupt();throw new IOException(x);}
                }else throw new IOException("SQLite chưa sẵn sàng; giữ checkpoint: "+e.getMessage(),e);
            }
        }
    }
    boolean known(String id) throws IOException {return transact(c->{try(var s=c.prepareStatement("SELECT 1 FROM transfers WHERE id=?")){s.setString(1,id);try(var rs=s.executeQuery()){return rs.next();}}});}
    void importJob(DownloadJob job,String intent) throws IOException {
        var m=job.manifest;
        transact(c->{
            try(var s=c.prepareStatement("INSERT OR IGNORE INTO transfers(id,name,size,manifest,state,created_at,updated_at) VALUES(?,?,?,?,?,?,?)")){
                long now=System.currentTimeMillis();
                s.setString(1,m.id());s.setString(2,m.name());s.setLong(3,m.size());s.setString(4,m.encode());s.setString(5,"RECOVERY");s.setLong(6,((Number)job.json().get("createdAt")).longValue());s.setLong(7,now);s.executeUpdate();
            }
            try(var s=c.prepareStatement("INSERT OR IGNORE INTO queue(id,priority,position,enqueued_at,intent) VALUES(?,1,?,?,?)")){
                s.setString(1,m.id());s.setLong(2,System.currentTimeMillis());s.setLong(3,System.currentTimeMillis());s.setString(4,intent);s.executeUpdate();
            }
            return null;
        });
    }
    List<Map<String,Object>> queue() throws IOException {
        return transact(c->{var rows=new ArrayList<Map<String,Object>>();
            try(var s=c.prepareStatement("SELECT q.*,t.manifest,t.state,t.output FROM queue q JOIN transfers t ON q.id=t.id ORDER BY q.position,q.id");var rs=s.executeQuery()){
                while(rs.next()){var row=new LinkedHashMap<String,Object>();for(String k:List.of("id","manifest","intent","state","output"))row.put(k,rs.getString(k));
                    for(String k:List.of("priority","position","enqueued_at","limit_kib","workers"))row.put(k,rs.getLong(k));rows.add(row);}
            }return rows;});
    }
    void intent(String id,String intent) throws IOException {
        transact(c->{try(var s=c.prepareStatement("UPDATE queue SET intent=? WHERE id=?")){s.setString(1,intent);s.setString(2,id);s.executeUpdate();}return null;});
    }
    void configure(String id,int priority,long position,int limit,int workers) throws IOException {
        if(priority<0||priority>2||limit<0||limit>1048576||workers<1||workers>4)throw new IllegalArgumentException("Ưu tiên 0–2, luồng 1–4, giới hạn 0–1048576 KiB/s");
        transact(c->{try(var s=c.prepareStatement("UPDATE queue SET priority=?,position=?,limit_kib=?,workers=? WHERE id=?")){
            s.setInt(1,priority);s.setLong(2,position);s.setInt(3,limit);s.setInt(4,workers);s.setString(5,id);s.executeUpdate();}return null;});
    }
    void setPreference(String key,String value) throws IOException {transact(c->{try(var s=c.prepareStatement("INSERT INTO preferences VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value")){s.setString(1,key);s.setString(2,value);s.executeUpdate();}return null;});}
    String preference(String key,String fallback) throws IOException {return transact(c->{try(var s=c.prepareStatement("SELECT value FROM preferences WHERE key=?")){s.setString(1,key);try(var rs=s.executeQuery()){return rs.next()?rs.getString(1):fallback;}}});}
    void node(String device,String name) throws IOException {transact(c->{try(var s=c.prepareStatement("INSERT INTO node_metadata VALUES(?,?,?) ON CONFLICT(device_id) DO UPDATE SET name=excluded.name,updated_at=excluded.updated_at")){s.setString(1,device);s.setString(2,name);s.setLong(3,System.currentTimeMillis());s.executeUpdate();}return null;});}
    private static long n(Map<String,Object> m,String key){return ((Number)m.getOrDefault(key,0)).longValue();}
    void snapshot(Map<String,Object> job,String state) throws IOException {
        transact(c->{writeSnapshot(c,job,state);return null;});
    }
    private void writeSnapshot(Connection c,Map<String,Object> job,String state) throws SQLException {
            String id=(String)job.get("id");
            try(var s=c.prepareStatement("UPDATE transfers SET state=?,updated_at=?,completed_at=?,active_ms=?,received=?,chunks=?,recovered=?,retries=?,failovers=?,output=?,message=?,sha_valid=?,started_at=? WHERE id=?")){
                s.setString(1,state);s.setLong(2,System.currentTimeMillis());s.setLong(3,n(job,"completedAt"));s.setLong(4,n(job,"activeMillis"));s.setLong(5,n(job,"received"));s.setLong(6,n(job,"completedChunks"));
                long restored=0;
                for(Object b:(List<?>)job.get("chunkBins")){var bin=(Map<?,?>)b;restored+=((Number)bin.get("restored")).longValue();}
                s.setLong(7,restored);s.setLong(8,n(job,"retryRequests"));s.setLong(9,n(job,"failoverAttempts"));s.setString(10,(String)job.get("output"));s.setString(11,(String)job.get("message"));s.setBoolean(12,state.equals("COMPLETED"));s.setLong(13,n(job,"startedAt"));s.setString(14,id);s.executeUpdate();
            }
            if(job.containsKey("performance"))try(var s=c.prepareStatement("INSERT INTO transfer_metrics VALUES(?,?) ON CONFLICT(id) DO UPDATE SET json=excluded.json")){s.setString(1,id);s.setString(2,Wire.json(job.get("performance")));s.executeUpdate();}
            var blocks=(Map<?,?>)job.get("sources");
            for(Object item:(List<?>)job.get("sourceDetails")){
                var v=(Map<?,?>)item;String peer=(String)v.get("peer");
                try(var s=c.prepareStatement("INSERT INTO sources VALUES(?,?,?,?,?) ON CONFLICT(transfer_id,endpoint) DO UPDATE SET blocks=excluded.blocks,bytes=excluded.bytes,failures=excluded.failures")){
                    s.setString(1,id);s.setString(2,peer);s.setLong(3,blocks.containsKey(peer)?((Number)blocks.get(peer)).longValue():0);
                    s.setLong(4,((Number)v.get("bytes")).longValue());s.setLong(5,((Number)v.get("failures")).longValue());s.executeUpdate();
                }
            }
            for(Object value:(List<?>)job.get("events")){
                String event=value.toString();String kind=event.contains("[RECOVERY]")?"RECOVERY":event.contains("[WAITING]")?"WAITING":event.contains("[REQUEST]")?"REQUEST":event.toLowerCase(Locale.ROOT).contains("lỗi")?"ERROR":"TRANSFER";
                try(var s=c.prepareStatement("INSERT OR IGNORE INTO events(transfer_id,time,kind,detail) VALUES(?,?,?,?)")){s.setString(1,id);long observed=0;try{observed=java.time.Instant.parse(event.split(" ",2)[0]).toEpochMilli();}catch(Exception ignored){}s.setLong(2,observed);s.setString(3,kind);s.setString(4,event);s.executeUpdate();}
            }
    }

    void snapshotAndRemove(Map<String,Object> job,String state) throws IOException {
        transact(c->{
            writeSnapshot(c,job,state);
            try(var q=c.prepareStatement("DELETE FROM queue WHERE id=?")){q.setString(1,job.get("id").toString());q.executeUpdate();}
            return null;
        });
    }
    Map<String,Object> history(Map<String,String> q) throws IOException {
        int page=Integer.parseInt(q.getOrDefault("page","1")),limit=Integer.parseInt(q.getOrDefault("limit","20"));
        if(page<1||page>100000||limit<1||limit>100)throw new IllegalArgumentException("Phân trang không hợp lệ");
        String sort=Map.of("name","name","size","size","createdAt","created_at","startedAt","started_at","updatedAt","updated_at").getOrDefault(q.getOrDefault("sort","updatedAt"),"updated_at");
        boolean asc=q.getOrDefault("order","desc").equals("asc");
        long from=Long.parseLong(q.getOrDefault("from","0")),to=Long.parseLong(q.getOrDefault("to",Long.toString(Long.MAX_VALUE)));
        String name=java.text.Normalizer.normalize(q.getOrDefault("name",""),java.text.Normalizer.Form.NFC).toLowerCase(Locale.ROOT),state=q.getOrDefault("state",""),device=q.getOrDefault("device","");
        String where=" WHERE history_visible=1 AND unicode_lower(name) LIKE ? ESCAPE '\\' AND (?='' OR state=?) AND updated_at BETWEEN ? AND ? AND (?='' OR EXISTS(SELECT 1 FROM sources s WHERE s.transfer_id=transfers.id AND s.endpoint LIKE ? ESCAPE '\\'))";
        return transact(c->{
            var rows=new ArrayList<Object>();long total;
            try(var s=c.prepareStatement("SELECT count(*) FROM transfers"+where)){filters(s,name,state,from,to,device);try(var rs=s.executeQuery()){total=rs.getLong(1);}}
            try(var s=c.prepareStatement("SELECT *, (SELECT count(*) FROM sources WHERE transfer_id=transfers.id AND blocks>0) AS source_count FROM transfers"+where+" ORDER BY "+sort+(asc?" ASC":" DESC")+",id LIMIT ? OFFSET ?")){
                filters(s,name,state,from,to,device);s.setInt(8,limit);s.setLong(9,(long)(page-1)*limit);
                try(var rs=s.executeQuery()){while(rs.next()){
                    var row=new LinkedHashMap<String,Object>();
                    for(String key:List.of("id","name","state","output","message"))row.put(key,rs.getString(key));
                    String[] columns={"size","started_at","created_at","updated_at","completed_at","active_ms","received","chunks","recovered","retries","failovers"};
                    String[] keys={"size","startedAt","createdAt","updatedAt","completedAt","activeMillis","received","completedChunks","recoveredChunks","retryRequests","failoverAttempts"};
                    for(int i=0;i<keys.length;i++)row.put(keys[i],rs.getLong(columns[i]));
                    row.put("sourceCount",rs.getLong("source_count"));row.put("sha256Valid",rs.getBoolean("sha_valid"));long active=rs.getLong("active_ms");row.put("averageBytesPerSecond",active==0?0:(long)(rs.getLong("received")*1000.0/active));
                    rows.add(row);
                }}
            }
            return Map.of("items",rows,"total",total,"page",page,"limit",limit);
        });
    }
    private static String like(String s){return "%"+s.replace("\\","\\\\").replace("%","\\%").replace("_","\\_")+"%";}
    private static void filters(PreparedStatement s,String name,String state,long from,long to,String device) throws SQLException {
        s.setString(1,like(name));s.setString(2,state);s.setString(3,state);s.setLong(4,from);s.setLong(5,to);s.setString(6,device);s.setString(7,like(device));
    }
    Map<String,Object> detail(String id) throws IOException {
        return transact(c->{var sources=new ArrayList<Object>();var events=new ArrayList<Object>();
            try(var s=c.prepareStatement("SELECT * FROM sources WHERE transfer_id=? ORDER BY endpoint")){s.setString(1,id);try(var rs=s.executeQuery()){while(rs.next())sources.add(Map.of("endpoint",rs.getString("endpoint"),"blocks",rs.getLong("blocks"),"bytes",rs.getLong("bytes"),"failures",rs.getLong("failures")));}}
            try(var s=c.prepareStatement("SELECT time,kind,detail FROM events WHERE transfer_id=? ORDER BY seq DESC LIMIT 200")){s.setString(1,id);try(var rs=s.executeQuery()){while(rs.next())events.add(Map.of("time",rs.getLong(1),"kind",rs.getString(2),"detail",rs.getString(3)));}}
            var receiver=new ArrayList<Object>();
            try(var s=c.prepareStatement("SELECT device_id,name FROM node_metadata");var rs=s.executeQuery()){while(rs.next())receiver.add(Map.of("deviceId",rs.getString(1),"name",rs.getString(2)));}
            var session=new LinkedHashMap<String,Object>();
            try(var s=c.prepareStatement("SELECT * FROM transfers WHERE id=?")){s.setString(1,id);try(var rs=s.executeQuery()){if(rs.next()){
                for(String key:List.of("id","name","state","output","message"))session.put(key,rs.getString(key));
                String[] columns={"size","created_at","started_at","completed_at","active_ms","received","chunks","recovered","retries","failovers"};
                String[] keys={"size","createdAt","startedAt","completedAt","activeMillis","received","completedChunks","recoveredChunks","retryRequests","failoverAttempts"};
                for(int i=0;i<keys.length;i++)session.put(keys[i],rs.getLong(columns[i]));session.put("sha256Valid",rs.getBoolean("sha_valid"));
            }}}
            Object perf=Map.of();
            try(var s=c.prepareStatement("SELECT json FROM transfer_metrics WHERE id=? AND json_valid(json)")){s.setString(1,id);try(var rs=s.executeQuery()){if(rs.next())perf=new Wire.RawJson(rs.getString(1));}}
            return Map.of("id",id,"session",session,"performance",perf,"sources",sources,"events",events,"receiver",receiver);
        });
    }
    void removeQueue(String id) throws IOException {transact(c->{try(var s=c.prepareStatement("DELETE FROM queue WHERE id=?")){s.setString(1,id);s.executeUpdate();}return null;});}
    void hideHistory(String id) throws IOException {transact(c->{try(var s=c.prepareStatement("UPDATE transfers SET history_visible=0 WHERE id=?")){s.setString(1,id);s.executeUpdate();}return null;});}
    Map<String,Object> health() throws IOException {return transact(c->{
        String version,integrity;
        try(var s=c.prepareStatement("SELECT sqlite_version()");var rs=s.executeQuery()){version=rs.getString(1);}
        try(var s=c.createStatement();var rs=s.executeQuery("PRAGMA quick_check")){integrity=rs.getString(1);}
        return Map.of("integrity",integrity,"schemaVersion",4,"sqliteVersion",version,"databaseBytes",Files.exists(file)?file.toFile().length():0);
    });}
    public void close(){}
}
