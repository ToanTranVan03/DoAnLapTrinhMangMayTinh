package vn.doan.laptrinhmang;

import java.io.*;
import java.math.BigInteger;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.bouncycastle.crypto.agreement.jpake.*;

/** Bounded encoding for the published BC J-PAKE payloads; no Java deserialization. */
final class PakeWire {
    static String one(JPAKERound1Payload p) throws IOException {
        var bytes=new ByteArrayOutputStream();
        try(var out=new DataOutputStream(bytes)){
            out.writeUTF(p.getParticipantId());number(out,p.getGx1());number(out,p.getGx2());
            for(var n:p.getKnowledgeProofForX1())number(out,n);
            for(var n:p.getKnowledgeProofForX2())number(out,n);
        }
        return Base64.getEncoder().encodeToString(bytes.toByteArray());
    }
    static JPAKERound1Payload one(String text) throws IOException {
        try(var in=input(text)){
            var p=new JPAKERound1Payload(in.readUTF(),number(in),number(in),
                    new BigInteger[]{number(in),number(in)},new BigInteger[]{number(in),number(in)});
            end(in);return p;
        }
    }
    static String two(JPAKERound2Payload p) throws IOException {
        var bytes=new ByteArrayOutputStream();
        try(var out=new DataOutputStream(bytes)){
            out.writeUTF(p.getParticipantId());number(out,p.getA());
            for(var n:p.getKnowledgeProofForX2s())number(out,n);
        }
        return Base64.getEncoder().encodeToString(bytes.toByteArray());
    }
    static JPAKERound2Payload two(String text) throws IOException {
        try(var in=input(text)){
            var p=new JPAKERound2Payload(in.readUTF(),number(in),new BigInteger[]{number(in),number(in)});
            end(in);return p;
        }
    }
    static String three(JPAKERound3Payload p) throws IOException {
        var bytes=new ByteArrayOutputStream();
        try(var out=new DataOutputStream(bytes)){out.writeUTF(p.getParticipantId());number(out,p.getMacTag());}
        return Base64.getEncoder().encodeToString(bytes.toByteArray());
    }
    static JPAKERound3Payload three(String text) throws IOException {
        try(var in=input(text)){
            var p=new JPAKERound3Payload(in.readUTF(),number(in));end(in);return p;
        }
    }
    private static void number(DataOutputStream out,BigInteger value) throws IOException {
        byte[] bytes=value.toByteArray();
        if(bytes.length>400)throw new IOException("J-PAKE value too long");
        out.writeShort(bytes.length);out.write(bytes);
    }
    private static BigInteger number(DataInputStream in) throws IOException {
        int length=in.readUnsignedShort();
        if(length<1 || length>400)throw new IOException("Invalid J-PAKE value size");
        byte[] bytes=in.readNBytes(length);
        if(bytes.length!=length)throw new EOFException();
        return new BigInteger(bytes);
    }
    private static DataInputStream input(String text) throws IOException {
        if(text.length()>12_000)throw new IOException("J-PAKE payload too long");
        try {
            byte[] data=Base64.getDecoder().decode(text);
            return new DataInputStream(new ByteArrayInputStream(data));
        } catch(IllegalArgumentException invalid){throw new IOException("Invalid payload encoding");}
    }
    private static void end(DataInputStream in) throws IOException {if(in.read()!=-1)throw new IOException("Trailing J-PAKE data");}
    static String form(Map<String,String> values) {
        var out=new StringJoiner("&");
        values.forEach((k,v)->out.add(URLEncoder.encode(k,StandardCharsets.UTF_8)+"="+URLEncoder.encode(v,StandardCharsets.UTF_8)));
        return out.toString();
    }
    static Map<String,String> call(String endpoint,String operation,Map<String,String> values) throws IOException {
        var url=URI.create(endpoint+"/bootstrap/"+operation).toURL();
        var connection=(HttpURLConnection)url.openConnection();
        connection.setInstanceFollowRedirects(false);
        connection.setConnectTimeout(2000);connection.setReadTimeout(6000);
        connection.setRequestMethod("POST");connection.setDoOutput(true);
        connection.setRequestProperty("Content-Type","application/x-www-form-urlencoded");
        try {
            try(var out=connection.getOutputStream()){out.write(form(values).getBytes(StandardCharsets.UTF_8));}
            int status=connection.getResponseCode();
            if(status!=200) {
                if(status==429)throw new PairingGuard.Limited(60_000);
                throw new IOException("Đối tác không hoàn tất ghép nối (HTTP "+status+"). Kiểm tra mã, thời hạn và kết nối.");
            }
            try(var in=connection.getInputStream()){
                byte[] data=in.readNBytes(32769);
                if(data.length>32768)throw new IOException("Bootstrap response too large");
                return Wire.form(new String(data,StandardCharsets.UTF_8));
            }
        } finally {connection.disconnect();}
    }
}
