package vn.doan.laptrinhmang;

import java.nio.file.Path;
import java.util.*;

public final class Main {
    public static void main(String[] args) throws Exception {
        var options = new HashMap<String, String>();
        for (int i = 0; i < args.length; i += 2) {
            if (i + 1 >= args.length || !args[i].matches("--(port|data|bind|tls-keystore|tls-truststore|tls-client-auth)")) {
                System.err.println("Usage: java -jar target/lan-transfer.jar [--port 8080] [--data data] [--bind 0.0.0.0]"
                        + " [--tls-keystore node.p12 --tls-truststore trusted.p12 --tls-client-auth true|false]");
                System.exit(2);
            }
            if (options.putIfAbsent(args[i], args[i + 1]) != null)
                throw new IllegalArgumentException("Duplicate option: " + args[i]);
        }
        TlsSettings tls = tlsSettings(options);
        var node = new LanNode(options.getOrDefault("--bind", "0.0.0.0"),
                Integer.parseInt(options.getOrDefault("--port", "8080")),
                Path.of(options.getOrDefault("--data", "data")), tls);
        Runtime.getRuntime().addShutdownHook(new Thread(node::close));
        node.start();
        System.out.println("LAN Transfer | " + node.scheme() + "://localhost:" + node.port());
        System.out.println("Data: " + node.root());
        System.out.println("Control panel: open on this computer. Peer endpoints: available on LAN.");
        if (tls != null) System.out.println("TLS enabled; client certificate required: " + tls.requireClientCertificate());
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
