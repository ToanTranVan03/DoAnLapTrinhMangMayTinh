package vn.doan.laptrinhmang;

import java.io.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Durable grant generations and revocation outbox. Revocation is recorded before pin removal. */
final class TrustJournal {
    record Grant(String device,String endpoint,String fingerprint,String generation,String state) {}
    private final Path file;
    private final Properties values=new Properties();
    TrustJournal(Path root) throws IOException {
        file=root.resolve("trust-journal.properties");
        if(Files.exists(file)) {
            try(var in=Files.newBufferedReader(file)){values.load(in);}
            catch(IllegalArgumentException invalid){throw new IOException("Invalid trust journal",invalid);}
            try { for(String key:values.stringPropertyNames()) parse(key,values.getProperty(key)); }
            catch(IllegalArgumentException invalid){throw new IOException("Invalid trust journal entry",invalid);}
        }
    }
    private static Grant parse(String id,String value) {
        UUID.fromString(id);String[] fields=value.split("\\|",-1);
        if(fields.length!=4 || !fields[1].matches("[a-f0-9]{64}") || !Set.of("ACTIVE","PENDING","REVOKED").contains(fields[3]))
            throw new IllegalArgumentException("Invalid grant");
        if(!fields[0].isEmpty()) Wire.peer(fields[0]);
        UUID.fromString(fields[2]);
        return new Grant(id,fields[0],fields[1],fields[2],fields[3]);
    }
    synchronized Grant get(String id) {
        String value=values.getProperty(id);return value==null?null:parse(id,value);
    }
    synchronized List<Grant> snapshot() {
        return values.stringPropertyNames().stream().map(this::get).toList();
    }
    synchronized boolean denies(String pin) {
        return snapshot().stream().anyMatch(g->g.fingerprint.equals(pin) && !g.state.equals("ACTIVE"));
    }
    synchronized void put(Grant grant) throws IOException {
        String value=grant.endpoint+"|"+grant.fingerprint+"|"+grant.generation+"|"+grant.state;
        parse(grant.device,value);
        Properties next=new Properties();next.putAll(values);next.setProperty(grant.device,value);
        var text=new StringWriter();next.store(text,"Public grant generations and revocation status");
        Wire.atomicWrite(file,text.toString().getBytes(StandardCharsets.UTF_8));
        values.clear();values.putAll(next);
    }
}
