package vn.doan.laptrinhmang;

import com.sun.net.httpserver.*;
import java.io.*;
import java.net.*;
import java.net.http.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;
import javax.net.ssl.*;

/** Local browser administration only; peer data continues through the verified mTLS server. */
final class LocalAdminGateway implements AutoCloseable {
    private final HttpServer server;
    private final int securePort;
    private final Semaphore eventSlots=new Semaphore(8);
    private final HttpClient client;
    private final ExecutorService tasks=Executors.newVirtualThreadPerTaskExecutor();
    LocalAdminGateway(int port,int securePort,SSLContext context) throws IOException {
        this.securePort=securePort;
        client=HttpClient.newBuilder().sslContext(context).connectTimeout(Duration.ofSeconds(2)).followRedirects(HttpClient.Redirect.NEVER).build();
        server=HttpServer.create(new InetSocketAddress("127.0.0.1",port),16);
        server.setExecutor(tasks);server.createContext("/",this::handle);
    }
    void start(){server.start();}
    private void handle(HttpExchange ex) throws IOException {
        try {
            String host=ex.getRequestHeaders().getFirst("Host");
            if(!ex.getRemoteAddress().getAddress().isLoopbackAddress() ||
                    !Set.of("localhost:"+server.getAddress().getPort(),"127.0.0.1:"+server.getAddress().getPort()).contains(Objects.toString(host,""))) {
                send(ex,403,"Trang quản trị chỉ dùng trên máy này");return;
            }
            String path=ex.getRequestURI().getPath();
            if(ex.getRequestURI().isAbsolute() || !(path.equals("/") || path.startsWith("/api/") || path.startsWith("/favicon") || path.startsWith("/assets/"))) {
                send(ex,404,"Không có tài nguyên");return;
            }
            if(!Set.of("GET","POST").contains(ex.getRequestMethod())){send(ex,405,"Phương thức không hợp lệ");return;}
            if(ex.getRequestMethod().equals("POST") &&
                    !List.of("http://"+host).equals(ex.getRequestHeaders().get("Origin"))) {
                send(ex,403,"Origin không hợp lệ");return;
            }
            boolean stream=path.equals("/api/events");
            String origin=ex.getRequestHeaders().getFirst("Origin");
            if(path.startsWith("/api/") && origin!=null &&
                !List.of("http://"+host).equals(ex.getRequestHeaders().get("Origin"))){send(ex,403,"Same-origin required");return;}
            if(stream&&(ex.getRequestURI().getRawQuery()!=null||"cross-site".equals(ex.getRequestHeaders().getFirst("Sec-Fetch-Site"))||
                (origin!=null&&!origin.equals("http://"+host)))){send(ex,403,"Same-origin required");return;}
            if(stream&&!eventSlots.tryAcquire()){send(ex,503,"Too many event streams");return;}
            try{
            byte[] request=ex.getRequestBody().readNBytes(32769);
            if(request.length>32768){send(ex,413,"Yêu cầu quá lớn");return;}
            var requestBuilder=HttpRequest.newBuilder(URI.create("https://127.0.0.1:"+securePort+ex.getRequestURI()))
                    ;
            if(!stream)requestBuilder.timeout(Duration.ofSeconds(15));
            for(String header:List.of("X-Lan-Token","Content-Type","Last-Event-ID")) {
                String value=ex.getRequestHeaders().getFirst(header);
                if(value!=null)requestBuilder.header(header,value);
            }
            requestBuilder.header("Origin","https://127.0.0.1:"+securePort);
            // Preserve browser metadata: the backend must enforce its own fetch-site guards.
            String fetchSite=ex.getRequestHeaders().getFirst("Sec-Fetch-Site");
            if(fetchSite!=null)requestBuilder.header("Sec-Fetch-Site",fetchSite);
            if(ex.getRequestMethod().equals("POST"))requestBuilder.POST(HttpRequest.BodyPublishers.ofByteArray(request));
            else requestBuilder.GET();
            var response=client.send(requestBuilder.build(),HttpResponse.BodyHandlers.ofInputStream());
            if(stream&&response.statusCode()==200&&response.headers().firstValue("Content-Type").orElse("").startsWith("text/event-stream")){
                ex.getResponseHeaders().set("Content-Type","text/event-stream; charset=utf-8");
                ex.getResponseHeaders().set("Cache-Control","no-store");
                ex.getResponseHeaders().set("X-Content-Type-Options","nosniff");
                ex.sendResponseHeaders(200,0);
                try(var input=response.body();var output=ex.getResponseBody()){
                    byte[] buffer=new byte[8192];int n;
                    while((n=input.read(buffer))!=-1){output.write(buffer,0,n);output.flush();}
                }return;
            }
            // Legacy single-response reader only. The web UI requests bounded pages.
            if(path.equals("/api/replay/frames") && ex.getRequestMethod().equals("GET") && response.statusCode()==200){
                try(var input=response.body()){
                    long length=response.headers().firstValueAsLong("Content-Length").orElse(-1);
                    if(length<1||length>SessionArchive.MAX_RESPONSE){
                        send(ex,413,"Kích thước phản hồi Replay không hợp lệ.");return;
                    }
                    for(String header:List.of("Content-Type","Content-Security-Policy","Cache-Control","X-Content-Type-Options","Retry-After"))
                        response.headers().firstValue(header).ifPresent(value->ex.getResponseHeaders().set(header,value));
                    ex.sendResponseHeaders(200,length);
                    try(var output=ex.getResponseBody()){
                        byte[] buffer=new byte[16384];
                        while(length>0){
                            int n=input.read(buffer,0,(int)Math.min(length,buffer.length));
                            if(n<0)break; // HTTP client detects premature EOF against Content-Length
                            output.write(buffer,0,n);length-=n;
                        }
                    }catch(IOException disconnected){return;}
                }
                return;
            }
            byte[] body;
            try(var input=response.body()){body=input.readNBytes(8*1024*1024+1);}
            if(body.length>8*1024*1024){send(ex,502,"Phản hồi quá lớn");return;}
            for(String header:List.of("Content-Type","Content-Security-Policy","Cache-Control","X-Content-Type-Options","Retry-After")){
                response.headers().firstValue(header).ifPresent(value->ex.getResponseHeaders().set(header,value));
            }
            ex.sendResponseHeaders(response.statusCode(),body.length==0?-1:body.length);
            if(body.length>0)ex.getResponseBody().write(body);
            }finally{if(stream)eventSlots.release();}
        } catch(Exception failed){send(ex,502,"Không kết nối được dịch vụ bảo mật cục bộ. Kiểm tra nhật ký node.");}
        finally{ex.close();}
    }
    private static void send(HttpExchange ex,int status,String text) throws IOException {
        byte[] data=Wire.json(Map.of("error",text)).getBytes(java.nio.charset.StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type","application/json; charset=utf-8");
        ex.getResponseHeaders().set("Cache-Control","no-store");
        ex.sendResponseHeaders(status,data.length);ex.getResponseBody().write(data);
    }
    public void close(){server.stop(0);tasks.shutdownNow();client.close();}
}
