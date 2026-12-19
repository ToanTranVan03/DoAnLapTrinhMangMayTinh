package vn.doan.laptrinhmang;

import java.nio.file.Path;
import java.util.*;

public final class Main {
    public static void main(String[] args) throws Exception {
        var options = new HashMap<String, String>();
        for (int i = 0; i < args.length; i += 2) {
            if (i + 1 >= args.length || !args[i].matches("--(port|data|bind|tls-keystore|tls-truststore|tls-client-auth|auto-secure)")) {
                System.err.println("Usage: java -jar target/lan-transfer.jar [--port 8080] [--data data] [--bind 0.0.0.0]"
                        + " [--tls-keystore node.p12 --tls-truststore trusted.p12 --tls-client-auth true|false]");
                System.exit(2);
            }
            if (options.putIfAbsent(args[i], args[i + 1]) != null)
                throw new IllegalArgumentException("Duplicate option: " + args[i]);
        }
        String automatic=options.getOrDefault("--auto-secure","false");
        if(!Set.of("true","false").contains(automatic))throw new IllegalArgumentException("--auto-secure cần true hoặc false");
        if(automatic.equals("true")) {
            if(options.keySet().stream().anyMatch(k->k.startsWith("--tls-")))
                throw new IllegalArgumentException("Chọn cấu hình tự động hoặc chứng thư quản lý riêng");
            startAutomatic(options);return;
        }
        TlsSettings tls = tlsSettings(options);
        var node = new LanNode(options.getOrDefault("--bind", "0.0.0.0"),
                Integer.parseInt(options.getOrDefault("--port", "8080")),
                Path.of(options.getOrDefault("--data", "data")), tls);
        Runtime.getRuntime().addShutdownHook(new Thread(node::close));
        node.shutdownAction(()->System.exit(0));
        node.start();
        System.out.println("LAN Transfer | " + node.scheme() + "://localhost:" + node.port());
        System.out.println("Data: " + node.root());
        System.out.println("Control panel: open on this computer. Peer endpoints: available on LAN.");
        if (tls != null) System.out.println("TLS enabled; client certificate required: " + tls.requireClientCertificate());
    }
    private static void startAutomatic(Map<String,String> options) throws Exception {
        int admin=Integer.parseInt(options.getOrDefault("--port","8080"));
        if(admin<1 || admin>45535)throw new IllegalArgumentException("Cổng quản trị cần từ 1 đến 45535");
        int secure=admin+10000,bootstrap=admin+20000;
        Path data=Path.of(options.getOrDefault("--data","data")).toAbsolutePath().normalize();
        var keys=new AutoIdentity(data);
        String bind=options.getOrDefault("--bind","0.0.0.0");
        var node=new LanNode(bind,secure,data,new TlsSettings(keys.context,true));
        LocalAdminGateway gateway=null;
        try {
            node.automatic(keys,bind,bootstrap);
            gateway=new LocalAdminGateway(admin,secure,keys.context);
            node.shutdownAction(()->System.exit(0));
            node.start();gateway.start();
        } catch(Exception failed) {
            if(gateway!=null)gateway.close();node.close();throw failed;
        }
        final var control=gateway;
        Runtime.getRuntime().addShutdownHook(new Thread(()->{control.close();node.close();}));
        System.out.println("LAN Transfer Pro – Nhóm 6");
        System.out.println("Quản trị trên máy này: http://localhost:"+admin);
        System.out.println("Truyền tệp: HTTPS/mTLS cổng "+secure+"; UDP discovery cùng cổng.");
        System.out.println("Ghép nối J-PAKE: cổng "+bootstrap+". Hãy đối chiếu mã trên hai máy.");
    }
    static TlsSettings tlsSettings(Map<String, String> options) throws Exception {
        TlsSettings tls = null;
        boolean hasTls = options.keySet().stream().anyMatch(k -> k.startsWith("--tls-"));
        if (hasTls) {
            if (!options.containsKey("--tls-keystore") || !options.containsKey("--tls-truststore"))
                throw new IllegalArgumentException("HTTPS requires both --tls-keystore and --tls-truststore");
            String auth = options.getOrDefault("--tls-client-auth", "false");
            if (!Set.of("true", "false").contains(auth)) throw new IllegalArgumentException("--tls-client-auth must be true or false");
            char[] password = Objects.toString(System.getenv("LAN_TLS_PASSWORD"), "").toCharArray();
            try { tls = TlsSettings.load(Path.of(options.get("--tls-keystore")),
                    Path.of(options.get("--tls-truststore")), password, Boolean.parseBoolean(auth)); }
            finally { Arrays.fill(password, '\0'); }
        }
        return tls;
    }
}
