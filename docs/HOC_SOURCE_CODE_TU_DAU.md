# Học source code từ đầu

Dành cho sinh viên đã biết Java cơ bản. Đọc theo thứ tự, chạy bài nhỏ rồi tự nói lại trước khi xem đáp án. Các đoạn code được trích trực tiếp từ repository hiện tại, không phải pseudocode. Số dòng tương đối trong lời giải ứng với code block ngay trước nó; đường dẫn có anchor tới source.

Mốc source đang học: commit b6f0a80. Đợt này không sửa mã ứng dụng. Kết quả 342 assertion là mốc clean build đã xác minh khi phát hành; phép đo 10 MiB mới là bằng chứng riêng, không cộng vào tổng đó.

Mỗi buổi nên học 2–3 bài. Luôn trả lời bốn câu: ai gọi, gửi/nhận dữ liệu gì, kiểm tra gì, thất bại xử lý ở đâu. Không cần học thuộc toàn bộ source.

## Bản đồ luồng

~~~text
Main → LanNode (server + quản trị + peer API)
UI → /api/download → DownloadJob.run → ChunkPlanner → Wire.Client
Nguồn LanNode.handlePeer → HTTP body → Wire → kiểm hash → atomicWrite
Đủ khối → assemble → hash toàn tệp → output → có thể chia sẻ lại
PeerDiscovery dùng UDP để tìm URL trước luồng HTTP
~~~

## Bài 1. Tổng quan kiến trúc project

### Kiến thức cần nắm

Một node là một chương trình vừa cung cấp vừa nhận dữ liệu. LanNode quản lý server/danh mục/phiên, DownloadJob xử lý một tệp, Wire gọi HTTP, Manifest mô tả nội dung, PeerDiscovery tìm URL, ChunkPlanner chọn khối và nguồn. TransferPolicy giữ cấu hình; limiter điều tiết byte. Không có tracker hay database ngoài.

### Biến và tham số

root là kho node; downloads chứa tệp cuối, transfers chứa chunk/trạng thái; sharing giữ bật/ngừng chia sẻ; policy giữ cap/lịch; client dùng SSLContext và limiter chung.

### Thứ tự gọi hàm

Main.main → LanNode constructor → cấu hình/client/restore → HTTP server và discovery → start.

### Code thật và giải thích từng dòng

Trích [LanNode.java, dòng 50](../src/main/java/vn/doan/laptrinhmang/LanNode.java#L50):

~~~java
        downloads = this.root.resolve("downloads"); transfers = this.root.resolve("transfers");
        Files.createDirectories(downloads); Files.createDirectories(transfers); Files.createDirectories(this.root.resolve("shared"));
        sharing = new SharingPreferences(this.root);
        policy = new TransferPolicy(this.root);
        client = new Wire.Client(tls == null ? null : tls.context(), policy.limiter);
~~~

- Dòng 1 (source 50): Tạo hai đường dẫn con từ root đã chuẩn hóa.
- Dòng 2 (source 51): Tạo downloads, transfers và shared nếu chưa có.
- Dòng 3 (source 52): Đọc tùy chọn chia sẻ được lưu.
- Dòng 4 (source 53): Đọc cấu hình lịch/tốc độ hoặc mặc định.
- Dòng 5 (source 54): Client gắn TLS nếu có và cùng limiter của node.

### Ví dụ cụ thể

A/B/R cùng JAR nhưng ba kho khác nhau. Cùng tên tệp chưa đủ gộp nguồn; phải cùng SHA-256.

### Thực hành

Vẽ A/B/R; ghi rõ đối tượng nào quản lý một node, đối tượng nào quản lý một phiên.

### Tự kiểm tra

**Câu 1:** Hai tiến trình có nên dùng chung root không?

**Đáp án:** Không. Không có phối hợp ghi trạng thái giữa các tiến trình; mỗi node cần data riêng.

**Câu 2:** DownloadJob và LanNode có quan hệ một-một không?

**Đáp án:** Không. Một LanNode quản lý nhiều DownloadJob; mỗi DownloadJob xử lý một nội dung tệp trong kho node.

## Bài 2. Chương trình khởi động từ Main.java

### Kiến thức cần nắm

main nhận String[] theo cặp cờ/giá trị. Parser từ chối cờ lạ, thiếu giá trị hoặc lặp. tlsSettings chỉ tạo TLS khi có cấu hình hợp lệ. Main dựng vòng đời, không trực tiếp tải từng chunk. Server tiếp tục hoạt động sau dòng in cuối nhờ tài nguyên server.

### Biến và tham số

options là map cấu hình, node quản lý vòng đời, bind là địa chỉ lắng nghe, port là cổng, data là kho. Port 0 trong phép đo xin OS chọn cổng trống; demo dùng cổng cố định.

### Thứ tự gọi hàm

parse → tlsSettings → new LanNode → shutdown hook → start → in URL thực.

### Code thật và giải thích từng dòng

Trích [Main.java, dòng 19](../src/main/java/vn/doan/laptrinhmang/Main.java#L19):

~~~java
        var node = new LanNode(options.getOrDefault("--bind", "0.0.0.0"),
                Integer.parseInt(options.getOrDefault("--port", "8080")),
                Path.of(options.getOrDefault("--data", "data")), tls);
        Runtime.getRuntime().addShutdownHook(new Thread(node::close));
        node.start();
        System.out.println("LAN Transfer | " + node.scheme() + "://localhost:" + node.port());
        System.out.println("Data: " + node.root());
~~~

- Dòng 1 (source 19): Bắt đầu dựng node với bind từ options.
- Dòng 2 (source 20): Đọc cổng, mặc định 8080.
- Dòng 3 (source 21): Chọn data mặc định và truyền tls.
- Dòng 4 (source 22): Đăng ký close khi JVM shutdown bình thường.
- Dòng 5 (source 23): Khởi động HTTP server.
- Dòng 6 (source 24): In scheme/cổng thật sau bind.
- Dòng 7 (source 25): In root để nhận diện dữ liệu đang dùng.

### Ví dụ cụ thể

Chạy --port 8083 --bind 127.0.0.1 --data demo-data/R. BindException nghĩa cổng bận; không có nghĩa javac thất bại.

### Thực hành

Chạy một node ở cổng trống bằng JAR, chỉ đúng URL/root trong stdout; dừng bằng Ctrl+C.

### Tự kiểm tra

**Câu 1:** Shutdown hook có luôn chạy khi mất điện không?

**Đáp án:** Không. Nó giúp dừng JVM bình thường, không bảo đảm với mất điện hay cưỡng bức kill.

**Câu 2:** Nếu bỏ --data thì kho nào được dùng?

**Đáp án:** Main dùng mặc định thư mục data, được hiểu tương đối theo thư mục đang chạy.

## Bài 3. Tạo HTTP Server trong LanNode.java

### Kiến thức cần nắm

Nhánh HTTP dùng HttpServer.create(new InetSocketAddress(bind,port),32); 32 là backlog đề xuất, không phải số worker. Nhánh TLS dùng HttpsServer và configurator riêng. Context / đưa request vào handle; handle phân loại /peer/ với /api/ và kiểm quyền quản trị.

### Biến và tham số

server là HTTP(S) server; tasks là executor virtual thread; this::handle là method reference; listener là UDP service; listenerMessage là trạng thái discovery.

### Thứ tự gọi hàm

constructor → tạo HTTP(S) → executor/context → discovery → start → handle → handlePeer hoặc admin switch.

### Code thật và giải thích từng dòng

Trích [LanNode.java, dòng 69](../src/main/java/vn/doan/laptrinhmang/LanNode.java#L69):

~~~java
        server.setExecutor(tasks); server.createContext("/", this::handle);
        PeerDiscovery listener = null;
        String listenerMessage = "UDP discovery ready";
        try { listener = new PeerDiscovery(bind, port(), scheme()); }
~~~

- Dòng 1 (source 69): Gắn executor và route gốc vào handle.
- Dòng 2 (source 70): Khai báo listener chưa khởi tạo.
- Dòng 3 (source 71): Thông điệp sẵn sàng dự kiến, sẽ đổi nếu lỗi.
- Dòng 4 (source 72): Thử bind UDP cùng số cổng thực và truyền scheme.

### Ví dụ cụ thể

GET /peer/manifest trả metadata. POST /api/share chỉ chấp nhận loopback+Host+token hợp lệ.

### Thực hành

Chỉ route peer và route quản trị trong handle; giải thích vì sao truy cập admin từ LAN bị chặn.

### Tự kiểm tra

**Câu 1:** TCP port mở có đủ chứng minh UDP chạy không?

**Đáp án:** Không. Hai giao thức bind độc lập. Cần kiểm trạng thái discovery và nhận phản hồi UDP thật.

**Câu 2:** Vì sao backlog32 không có nghĩa32 lượt tải?

**Đáp án:** Đó là tham số hàng đợi kết nối cho HTTP server. Quota phiên tải và worker được kiểm ở logic node/job riêng.

## Bài 4. HTTP Client trong Wire.java

### Kiến thức cần nắm

Wire.Client giữ cấu hình riêng node. get không theo redirect, chỉ nhận 200, giới hạn body và đóng tài nguyên trong finally. Chunk đọc từng buffer 16 KiB rồi chờ token; metadata không dùng limiter chunk. HttpsURLConnection giữ hostname verifier mặc định.

### Biến và tham số

url là đích; maxBytes chặn body quá lớn; stopped là BooleanSupplier cho pause/cancel; connection là kết nối HTTP(S). Timeout đọc đo mỗi lần chờ mạng, không phải hạn chót cả tệp.

### Thứ tự gọi hàm

fetchObserved → client.get → Wire.get → status/body → limiter nếu chunk → byte[] → kiểm size/hash.

### Code thật và giải thích từng dòng

Trích [Wire.java, dòng 34](../src/main/java/vn/doan/laptrinhmang/Wire.java#L34):

~~~java
        connection.setConnectTimeout(2000); connection.setReadTimeout(6000);
        connection.setInstanceFollowRedirects(false);
        try {
            if (connection.getResponseCode() != 200) throw new IOException("HTTP " + connection.getResponseCode());
            try (var body = connection.getInputStream()) {
~~~

- Dòng 1 (source 34): Đặt connect 2000 ms và read 6000 ms.
- Dòng 2 (source 35): Tắt tự động theo redirect.
- Dòng 3 (source 36): Bắt đầu try với disconnect ở finally phía dưới.
- Dòng 4 (source 37): HTTP khác 200 trở thành IOException.
- Dòng 5 (source 38): Mở stream body bằng try-with-resources để tự đóng.

### Ví dụ cụ thể

Index 3 của mẫu 10 MiB trả 1 MiB qua nhiều lần read và nhiều TCP segment. Body vượt giới hạn bị từ chối.

### Thực hành

Đi từ URL chunk tới chỗ check status, body limit, hash; phân biệt timeout socket và chờ limiter.

### Tự kiểm tra

**Câu 1:** Cap có tính mọi byte ở card mạng không?

**Đáp án:** Không. Đây là điều tiết body chunk ở ứng dụng; metadata, header, TLS và bộ đệm mạng không phải thước đo đó.

**Câu 2:** Body quá maxBytes được xử lý thế nào?

**Đáp án:** Wire đọc có giới hạn maxBytes+1 để phát hiện vượt, rồi ném IOException; DownloadJob xử lý như lỗi nguồn.

## Bài 5. UDP Discovery trong PeerDiscovery.java

### Kiến thức cần nắm

R gửi nonce tới loopback và broadcast IPv4 của adapter hoạt động trên tập cổng chọn. find nhận khoảng 1,2 giây; receive timeout 150 ms; tối đa 32 cổng. Listener kiểm mẫu request rồi đáp nonce, cổng, instance, scheme. R kiểm nonce và source port, loại chính mình, gộp theo instance.

### Biến và tham số

packet chứa vùng byte và địa chỉ/cổng nguồn; REQUEST/RESPONSE là tiền tố; nonce 32 hex ghép lượt tìm; instance nhận diện process; scheme không xác thực peer.

### Thứ tự gọi hàm

findPeers UI → /api/discover-peers → find/send → listen/receive/send reply → kiểm/gộp → Lưu nguồn.

### Code thật và giải thích từng dòng

Trích [PeerDiscovery.java, dòng 29](../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java#L29):

~~~java
                var packet = new DatagramPacket(bytes, bytes.length); socket.receive(packet);
                String text = new String(packet.getData(), packet.getOffset(), packet.getLength(), StandardCharsets.US_ASCII);
                if (!text.matches("LANFILE-DISCOVER/1 [0-9a-f]{32}")) continue;
                byte[] reply = (RESPONSE + text.substring(REQUEST.length()) + " " + socket.getLocalPort() + " " + instance + (scheme.equals("https") ? " https" : "")).getBytes(StandardCharsets.US_ASCII);
~~~

- Dòng 1 (source 29): Dùng buffer 128 byte và chờ datagram.
- Dòng 2 (source 30): Chỉ giải mã vùng offset/length của gói bằng ASCII.
- Dòng 3 (source 31): Bỏ request sai tiền tố hoặc nonce.
- Dòng 4 (source 32): Tạo reply mang nonce nhận được, cổng, instance và https nếu bật.

### Ví dụ cụ thể

R tìm 8081,8082,8083 thấy A/B. Nếu UDP bị chặn, nhập URL tay vẫn tải được nhưng không chứng minh discovery.

### Thực hành

Chạy Tìm node với ba cổng demo, ghi URL thực; không coi nhập URL tay là discovery.

### Tự kiểm tra

**Câu 1:** Nonce có phải chữ ký số không?

**Đáp án:** Không. Nó không bảo đảm danh tính hay chống giả mạo đầy đủ. TLS mới kiểm danh tính kết nối dữ liệu theo trust.

**Câu 2:** TCP8081 và UDP8081 có xung đột vì cùng số không?

**Đáp án:** Không chỉ vì cùng số. TCP/UDP có không gian socket riêng; mỗi binding vẫn có thể bận độc lập.

## Bài 6. Manifest và SHA-256

### Kiến thức cần nắm

Manifest là bản đồ, không phải toàn byte tệp. create đọc từng block, hash block rồi cập nhật full bằng chính byte gốc. Sau đó kiểm size/mtime để phát hiện thay đổi. SHA-256 là digest 32 byte, thường hiện 64 hex; không mã hóa và không chứng thực ai gửi.

### Biến và tham số

file là Path, size là byte, time là mtime, full là digest toàn tệp, hashes là danh sách hash chunk, block là byte[] mỗi lượt.

### Thứ tự gọi hàm

addShare → Manifest.create → digest/hash → record bất biến → encode → peer manifest → receiver decode và kiểm ID.

### Code thật và giải thích từng dòng

Trích [Manifest.java, dòng 42](../src/main/java/vn/doan/laptrinhmang/Manifest.java#L42):

~~~java
        var full = digest(); var hashes = new ArrayList<String>();
        try (var in = Files.newInputStream(file)) {
            for (byte[] block; (block = in.readNBytes(CHUNK_SIZE)).length > 0;) {
                hashes.add(hash(block)); full.update(block);
            }
~~~

- Dòng 1 (source 42): Tạo digest toàn tệp và danh sách digest khối.
- Dòng 2 (source 43): Mở stream và bảo đảm đóng khi ra khỏi try.
- Dòng 3 (source 44): Đọc tối đa CHUNK_SIZE; dừng khi block rỗng.
- Dòng 4 (source 45): Lưu hash block, đồng thời cập nhật full bằng byte block.
- Dòng 5 (source 46): Kết thúc thân vòng đọc, không dùng chuỗi hash làm byte đầu vào full.

### Ví dụ cụ thể

10 MiB tạo 10 hash chunk. Đổi tên mà giữ byte không đổi ID; cùng tên nhưng khác byte thường khác ID.

### Thực hành

Đổi tên bản sao một tệp, băm bằng Get-FileHash và giải thích vì sao ID không đổi.

### Tự kiểm tra

**Câu 1:** Hash toàn tệp có tính bằng nối hash chunk không?

**Đáp án:** Không. full.update nhận byte nội dung theo thứ tự. Danh sách hash chỉ phục vụ kiểm từng chunk.

**Câu 2:** Cùng tên nhưng khác byte có được gộp nguồn không?

**Đáp án:** Không theo tên. ID SHA-256 toàn nội dung mới được dùng để gộp; manifest cũng phải phù hợp.

## Bài 7. Chia tệp thành chunk

### Kiến thức cần nắm

Số khối là phép chia làm tròn lên (size+chunkSize-1)/chunkSize. Offset=index*chunkSize, khối cuối lấy phần còn lại. Chunk là đơn vị logic, không phải packet. Tệp rỗng có 0 khối nhưng vẫn có hash toàn tệp.

### Biến và tham số

index bắt đầu 0; hashes.size là số khối; size là long; chunkSize=1048576. Ép long trước nhân tránh tràn int khi tính offset lớn.

### Thứ tự gọi hàm

Manifest kiểm số hash → run chọn index → length(index) → đọc offset → receiver kiểm length.

### Code thật và giải thích từng dòng

Trích [Manifest.java, dòng 52](../src/main/java/vn/doan/laptrinhmang/Manifest.java#L52):

~~~java
    public int length(int index) {
        if (index < 0 || index >= hashes.size()) throw new IllegalArgumentException("Sai chỉ số khối");
        return (int) Math.min(chunkSize, size - (long) index * chunkSize);
    }
~~~

- Dòng 1 (source 52): Khai báo method trả chiều dài thật.
- Dòng 2 (source 53): Từ chối index âm hoặc ngoài số hash.
- Dòng 3 (source 54): Lấy min giữa 1 MiB và byte còn lại, offset dùng long.
- Dòng 4 (source 55): Kết thúc method; kết quả int vì tối đa 1 MiB.

### Ví dụ cụ thể

10 MiB có 0..9, đều 1 MiB. 10 MiB+17 byte có index 10 dài 17 byte.

### Thực hành

Tính bằng tay số khối và chiều dài cuối của 10 MiB+17 byte, đối chiếu length.

### Tự kiểm tra

**Câu 1:** Nguồn trả khối cuối 1 MiB thay vì 17 byte thì sao?

**Đáp án:** fetchObserved kiểm độ dài thất bại, không đánh dấu done và thử nguồn khác.

**Câu 2:** Tệp10 MiB+17 byte có bao nhiêu khối?

**Đáp án:** 11 khối: index0..9 dài1 MiB, index10 dài17 byte; phép chia làm tròn lên.

## Bài 8. Chọn khối và nguồn trong ChunkPlanner.java

### Kiến thức cần nắm

Tách chọn khối với chọn nguồn. rarest-first hỏi availability, đếm copies, xếp ít bản sao trước và đồng hạng theo index. candidates lọc nguồn biết có khối, xoay theo index+round; nguồn unknown xếp sau. round-robin dùng fallback và không gọi order, nên có thể thử nguồn chưa có khối.

### Biến và tham số

missing là index thiếu; sources là URL và snapshot/null; unknown cho biết có nguồn chưa rõ; copies là số bản sao đã biết; round là lượt lập lịch.

### Thứ tự gọi hàm

run → rarest?refresh:fallback → order chỉ cho rarest → candidates → fetchObserved.

### Code thật và giải thích từng dòng

Trích [ChunkPlanner.java, dòng 42](../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java#L42):

~~~java
        boolean unknown = sources.stream().anyMatch(s -> s.available == null);
        return missing.stream().filter(i -> unknown || copies(i) > 0)
                .sorted(Comparator.<Integer>comparingInt(i -> copies(i) == 0 ? Integer.MAX_VALUE : copies(i)).thenComparingInt(i -> i)).toList();
    }
~~~

- Dòng 1 (source 42): Kiểm có nguồn chưa rõ, không kết luận nguồn không có khối.
- Dòng 2 (source 43): Giữ khối có bản sao biết được hoặc còn unknown đáng thử.
- Dòng 3 (source 44): Xếp copies tăng dần; copies=0 đẩy cuối nếu vẫn có unknown, đồng hạng theo index.
- Dòng 4 (source 45): Kết thúc order; candidates là bước chọn nguồn riêng.

### Ví dụ cụ thể

A có 0..3, B có 0..9: rarest ưu tiên 4..9; round thường bắt đầu 0..3. Hai nguồn đầy đủ thì ảnh màu có thể gần giống.

### Thực hành

Đọc nguồn một phần trong minh chứng thật, dự đoán tập bốn khối đầu của hai lịch.

### Tự kiểm tra

**Câu 1:** Availability có thay được kiểm hash không?

**Đáp án:** Không. Snapshot có thể cũ/sai; mọi chunk vẫn phải kiểm size/hash.

**Câu 2:** A có0..3, B có0..9, khối nào hiếm hơn?

**Đáp án:** 4..9 có một bản sao đã biết; 0..3 có hai. Rarest ưu tiên nhóm4..9, đồng hạng theo index khi lập kế hoạch.

## Bài 9. Tải song song trong DownloadJob.java

### Kiến thức cần nắm

Executor virtual thread cho phép nhiều yêu cầu chờ I/O mà không bắt mỗi yêu cầu giữ một platform thread riêng. Code vẫn chủ động giới hạn bốn khối mỗi batch và bốn phiên tải của node. invokeAll đợi các task trong batch, rồi chương trình checkpoint và lập kế hoạch tiếp. Không phải cứ nhiều thread là tốc độ tăng tuyến tính.

### Biến và tham số

missing là danh sách khối thiếu, offset là đầu batch, k duyệt tối đa bốn index, index là biến riêng được lambda capture, batch là List<Callable<Boolean>>, future chứa kết quả hoặc lỗi worker, any cho biết có ít nhất một khối thành công.

### Thứ tự gọi hàm

run → tạo batch → tasks.invokeAll → fetch → Wire.get → kiểm hash/atomicWrite → future.get → checkpoint.

### Code thật và giải thích từng dòng

Trích [DownloadJob.java, dòng 197](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L197):

~~~java
                    var batch = new ArrayList<Callable<Boolean>>();
                    for (int k = offset; k < Math.min(offset + 4, missing.size()); k++) {
                        int index = missing.get(k); batch.add(() -> fetch(index, planner.candidates(index, round)));
                    }
                    boolean any = false;
                    for (var future : tasks.invokeAll(batch)) any |= future.get();
                    checkpoint();
~~~

- Dòng 1 (source 197): Tạo danh sách task cho batch hiện tại.
- Dòng 2 (source 198): Duyệt không quá bốn khối và không quá số còn thiếu.
- Dòng 3 (source 199): Chốt index của task rồi tạo Callable gọi fetch với nguồn ứng viên.
- Dòng 4 (source 200): Kết thúc vòng tạo task.
- Dòng 5 (source 201): Ban đầu batch chưa có khối thành công.
- Dòng 6 (source 202): invokeAll chạy các task; future.get nhận boolean và có thể ném lỗi; OR tích lũy any.
- Dòng 7 (source 203): Lưu checkpoint sau batch, không phải transaction chung mọi byte.

### Ví dụ cụ thể

Batch đầu chứa 0,1,2,3 nhưng 2 có thể xong trước 0. done[index] và số liệu nguồn được cập nhật trong synchronized; assemble vẫn ghép theo index.

### Thực hành

Đánh dấu nơi tạo task, nơi chờ kết quả và nơi cập nhật done dưới monitor.

### Tự kiểm tra

**Câu 1:** Vì sao không ghép ngay theo thứ tự worker hoàn thành?

**Đáp án:** Thứ tự hoàn thành không phải thứ tự byte. Ghi chunk riêng theo index rồi ghép tăng dần giữ nội dung đúng.

**Câu 2:** invokeAll có nghĩa mọi worker hoàn thành đúng thứ tự không?

**Đáp án:** Không. Nó đợi tập task; thứ tự send/complete có thể khác. Code lưu từng index và assemble theo index.

## Bài 10. Lưu checkpoint và phục hồi

### Kiến thức cần nắm

Chunk hợp lệ được lưu riêng, manifest và peers giữ thông tin phiên, statistics.properties giữ thống kê. Checkpoint không chỉ là một con số phần trăm. Khi tạo DownloadJob hoặc explicit resume, validateSaved đọc từng chunk, kiểm size/hash và loại khối hỏng; file cuối đúng hash cũng có thể phục hồi trạng thái hoàn tất sau khi đã dọn chunk.

### Biến và tham số

p là Properties để serialize; createdAt/completedAt là thời điểm, downloadedBytes là byte hợp lệ tích lũy, activeMillis gồm thời gian phiên chạy cả khi WAITING, failedRequests là số lỗi. sourceBlocks được lưu với URL mã hóa Base64 để làm key, không phải mã hóa bảo mật.

### Thứ tự gọi hàm

fetchObserved → atomicWrite chunk → run.checkpoint → shutdown → restore/DownloadJob constructor → validateSaved/restoreStatistics → PAUSED → start/run.

### Code thật và giải thích từng dòng

Trích [DownloadJob.java, dòng 351](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L351):

~~~java
        var p = new Properties(); p.setProperty("format", "1");
        p.setProperty("createdAt", Long.toString(createdAt)); p.setProperty("completedAt", Long.toString(completedAt));
        p.setProperty("downloadedBytes", Long.toString(totalDownloadedBytes)); p.setProperty("activeMillis", Long.toString(elapsedMillis()));
        p.setProperty("failedRequests", Long.toString(failedRequests)); p.setProperty("uploadedChunks", Integer.toString(uploadedBlocks.get()));
        sourceBlocks.forEach((peer, n) -> p.setProperty("source." + Base64.getUrlEncoder().withoutPadding().encodeToString(peer.getBytes(StandardCharsets.UTF_8)), Integer.toString(n.get())));
        p.setProperty("telemetryVersion", "2"); p.setProperty("historyCoverage", historyCoverage);
~~~

- Dòng 1 (source 351): Tạo properties và ghi version định dạng cơ sở.
- Dòng 2 (source 352): Lưu mốc tạo/hoàn tất.
- Dòng 3 (source 353): Lưu byte tích lũy và thời gian hoạt động tới hiện tại.
- Dòng 4 (source 354): Lưu lỗi yêu cầu và số khối đã phục vụ.
- Dòng 5 (source 355): Lưu số khối theo nguồn, URL được Base64 URL-safe làm tên key.
- Dòng 6 (source 356): Ghi telemetryVersion và historyCoverage; các dòng sau lưu retry/failover/bitmap.

### Ví dụ cụ thể

Đã có chunk 0,1,3. Sau restart, nếu 1 bị hỏng thì chỉ 0,3 được công nhận; phần thiếu được tải lại. Không chỉnh file khi node đang chạy.

### Thực hành

Pause một lượt thử, ghi số khối, RestartR cùng data rồi đối chiếu trước/sau; chỉ đọc checkpoint.

### Tự kiểm tra

**Câu 1:** Vì sao số byte lịch sử có thể khác byte hiện có?

**Đáp án:** Lịch sử đếm dữ liệu từng nhận hợp lệ; một chunk về sau mất/hỏng có thể phải nhận lại. historyCoverage báo giới hạn, không có fsync/transaction chung để hứa tuyệt đối khi mất điện.

**Câu 2:** Restore có tin nguyên phần trăm cũ không?

**Đáp án:** Không. validateSaved đọc lại chunk và kiểm length/hash; chỉ dữ liệu hợp lệ mới được công nhận done.

## Bài 11. Ghép và xác minh toàn bộ tệp

### Kiến thức cần nắm

Đủ done không có nghĩa bỏ bước kiểm cuối. assemble tạo assembled.tmp, copy các tệp chunk theo index tăng dần rồi kiểm size và SHA-256 toàn nội dung. Chỉ sau kiểm tra và thao tác chuyển tệp thành công mới gán COMPLETED. Nếu output cùng tên đã tồn tại khác hash thì báo lỗi để không ghi đè tùy tiện.

### Biến và tham số

directory là thư mục phiên, temp là file ghép tạm, out là OutputStream, done.length là số chunk, block(i) trả Path chunk, output là tệp cuối có tiền tố ID, manifest.id là hash kỳ vọng.

### Thứ tự gọi hàm

run thấy missing rỗng → assemble → copy0..n-1 → hashFile → kiểm output → move → COMPLETED/checkpoint.

### Code thật và giải thích từng dòng

Trích [DownloadJob.java, dòng 273](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L273):

~~~java
        state = "VERIFYING"; message = "Ghép khối và kiểm tra SHA-256 toàn tệp";
        Path temp = directory.resolve("assembled.tmp");
        try (var out = Files.newOutputStream(temp)) {
            for (int i = 0; i < done.length; i++) Files.copy(block(i), out);
        }
        if (Files.size(temp) != manifest.size() || !Manifest.hashFile(temp).equals(manifest.id()))
            throw new IOException("SHA-256 toàn tệp không khớp. Kiểm tra nguồn và tiếp tục để xác minh lại khối.");
        synchronized (this) {
~~~

- Dòng 1 (source 273): Chuyển trạng thái kiểm cuối và thông điệp.
- Dòng 2 (source 274): Tạo Path assembled.tmp trong phiên.
- Dòng 3 (source 275): Mở stream file ghép, đóng tự động.
- Dòng 4 (source 276): Copy chunk theo i tăng dần, không theo completion order.
- Dòng 5 (source 277): Đóng stream trước khi kiểm hash.
- Dòng 6 (source 278): So sánh cả size và SHA-256 với manifest.
- Dòng 7 (source 279): Sai thì ném IOException, không đánh dấu hoàn tất.
- Dòng 8 (source 280): Vào monitor để xử lý cancel/output và chuyển tệp ở phần sau.

### Ví dụ cụ thể

10 khối 1 MiB được ghép thành 10485760 byte. Tính Get-FileHash riêng để so với ID; hash UI chỉ là metadata nếu không đọc tệp cuối độc lập.

### Thực hành

Lấy đường dẫn output thật và so Get-FileHash với ID nguồn; không dùng hash của phiên khác.

### Tự kiểm tra

**Câu 1:** Nếu các chunk đúng hash rồi tại sao cần hash toàn tệp?

**Đáp án:** Kiểm cuối phát hiện sai thứ tự ghép, lỗi I/O hoặc không khớp ID toàn nội dung; hai lớp kiểm phục vụ hai giai đoạn khác nhau.

**Câu 2:** assembled.tmp được công bố là tệp hoàn tất ngay khi tạo không?

**Đáp án:** Không. Phải copy đủ, kiểm size/hash và chuyển output thành công, sau đó mới COMPLETED.

## Bài 12. HTTPS và mTLS

### Kiến thức cần nắm

TLS thêm bảo mật đường truyền cho HTTP, không thay logic chia khối. KeyManagerFactory dùng khóa/chứng thư của node, TrustManagerFactory dùng kho tin cậy. SAN phải khớp IP/DNS URL. Khi bật mTLS, LanNode.setNeedClientAuth yêu cầu thêm chứng thư khách và server kiểm trust của client.

### Biến và tham số

keyStore/trustStore là Path PKCS12, password là char[] do môi trường/câu hỏi ẩn cung cấp, km/tm là manager factories, context là SSLContext riêng, requireClientCertificate là cờ mTLS. Main xóa mảng password sau khi nạp.

### Thứ tự gọi hàm

Main.tlsSettings → TlsSettings.load → SSLContext.init → LanNode HttpsConfigurator → Wire.Client SSLSocketFactory → trust/hostname check.

### Code thật và giải thích từng dòng

Trích [TlsSettings.java, dòng 30](../src/main/java/vn/doan/laptrinhmang/TlsSettings.java#L30):

~~~java
        var context = SSLContext.getInstance("TLS");
        context.init(km.getKeyManagers(), tm.getTrustManagers(), null);
        return new TlsSettings(context, requireClientCertificate);
~~~

- Dòng 1 (source 30): Xin SSLContext hỗ trợ họ giao thức TLS.
- Dòng 2 (source 31): Khởi tạo bằng key managers và trust managers, SecureRandom mặc định qua null.
- Dòng 3 (source 32): Trả cấu hình gồm context và cờ yêu cầu client certificate.

### Ví dụ cụ thể

A/B dùng chứng thư riêng với SAN đúng IP. Chỉ trao đổi .cer công khai; không gửi .p12/mật khẩu. UI trình duyệt trong mTLS cũng cần chứng thư client phù hợp.

### Thực hành

Chỉ nơi kiểm trust, hostname và yêu cầu chứng thư khách; mô tả cách trao đổi .cer an toàn.

### Tự kiểm tra

**Câu 1:** Tắt hostname verifier có phải cách sửa lỗi SAN không?

**Đáp án:** Không. Tạo chứng thư đúng SAN và cấu hình trust đúng; không hạ bảo vệ hoặc tự chuyển HTTP để che lỗi.

**Câu 2:** Trust đúng nhưng URL không khớp SAN có được nhận không?

**Đáp án:** Không. Wire giữ hostname verifier mặc định; cần chứng thư có SAN đúng IP/DNS URL.

## Bài 13. Giới hạn băng thông

### Kiến thức cần nắm

Một token bucket dùng chung mọi worker tải chunk của node. Settings KiB/s nhân 1024 thành byte/s. configure đặt token=0 và cập nhật đồng hồ; acquire tiêu token theo các bước nhỏ. Nếu cap=0 thì trả ngay. Wire đọc body trước rồi đợi token mới chấp nhận vào buffer kết quả; đây không phải thiết bị shaper đo mọi byte ngoài card mạng.

### Biến và tham số

bytesPerSecond là cap byte/s; tokens là double số token; lastNanos/now là đồng hồ monotonic; remaining là byte còn phải tiêu; capacity giới hạn bucket tối đa 16384 và khoảng 1/10 giây ở cap thấp; step là phần byte mỗi lượt; stopped cho pause/cancel.

### Thứ tự gọi hàm

settings POST → TransferPolicy.update → limiter.configure → Wire đọc chunk → acquire → timedWait rồi kiểm lại → trả byte[] → verified sessionBytes.

### Code thật và giải thích từng dòng

Trích [BandwidthLimiter.java, dòng 23](../src/main/java/vn/doan/laptrinhmang/BandwidthLimiter.java#L23):

~~~java
                double capacity = Math.max(1, Math.min(16384, bytesPerSecond / 10.0));
                tokens = Math.min(capacity, tokens + (now - lastNanos) / 1e9 * bytesPerSecond);
                lastNanos = now;
                int step = (int)Math.min(remaining, capacity);
                if (tokens >= step) { tokens -= step; remaining -= step; }
                else {
~~~

- Dòng 1 (source 23): Tính dung lượng bucket: ít nhất 1 byte, tối đa 16 KiB và có giới hạn theo cap.
- Dòng 2 (source 24): Nạp token theo thời gian đã trôi, không vượt capacity.
- Dòng 3 (source 25): Cập nhật mốc nạp token.
- Dòng 4 (source 26): Mỗi bước tiêu tối đa capacity hoặc remaining.
- Dòng 5 (source 27): Đủ token thì trừ token và remaining trong cùng monitor.
- Dòng 6 (source 28): Thiếu token đi vào nhánh chờ; công thức thời gian nằm ở dòng kế tiếp.

### Ví dụ cụ thể

1024 KiB/s=1048576 B/s=1 MiB/s; 2048=2 MiB/s. WAITING vẫn làm mẫu số thời gian tăng nên tốc độ trung bình giảm. Không nhân cap lên bốn chỉ vì có bốn worker.

### Thực hành

Đổi cap trên UI và bấm Lưu, đọc giá trị backend; tính KiB/s sang MiB/s trước khi xem số đo.

### Tự kiểm tra

**Câu 1:** Tại sao số tức thời ở card mạng có thể khác cap?

**Đáp án:** Socket/TLS/OS có bộ đệm và overhead, đọc trước rồi chờ token. So bằng payload được chấp nhận trên cửa sổ đủ dài; không suy từ một spike hay ảnh khác cấu hình.

**Câu 2:** Cap1024 có thành4096 vì bốn worker không?

**Đáp án:** Không. Tất cả worker chia sẻ cùng token bucket1024 KiB/s của node; không có bucket riêng mỗi worker.

## Bài 14. Frontend giao tiếp backend

### Kiến thức cần nắm

Frontend không mở socket TCP thô. fetch gọi HTTP API của chính node đang mở trong tab; api helper thêm token và encode form. refresh poll khoảng 1200 ms, nên API thay trạng thái trước ảnh UI một nhịp là bình thường. UI không giả lập chunk; nó nhận job JSON từ backend và vẽ bins tối đa 256 ô.

### Biến và tham số

path là tên API tương đối, data là object form hoặc undefined, r là Response, result là JSON đã parse, TOKEN do server thay vào HTML theo lần chạy, URLSearchParams mã hóa body. Token không nằm cố định trong source __TOKEN__.

### Thứ tự gọi hàm

submit → preventDefault/action → api fetch → LanNode.handle → cập nhật backend → refresh → renderNetwork/renderChunks.

### Code thật và giải thích từng dòng

Trích [index.html, dòng 28](../src/main/resources/web/index.html#L28):

~~~javascript
async function api(path,data){const r=await fetch('/api/'+path,{method:data===undefined?'GET':'POST',headers:{'X-Lan-Token':TOKEN,'Content-Type':'application/x-www-form-urlencoded'},body:data===undefined?undefined:new URLSearchParams(data)});const result=await r.json();if(!r.ok)throw Error(result.error||'HTTP '+r.status);return result}
~~~

- Dòng 1 (source 28): Hàm nhận path/data; chọn GET nếu undefined, POST nếu có form; fetch thêm TOKEN và Content-Type; await JSON; r.ok=false ném error; thành công trả result. Các biến đều chỉ sống trong lời gọi này.

### Ví dụ cụ thể

Bấm Lưu giới hạn: gửi scheduler và downloadLimitKiB; chờ thành công rồi UI poll. Chỉ chọn dropdown mà chưa bấm Lưu thì backend chưa đổi.

### Thực hành

Xem Network trong DevTools khi Lưu nguồn; chỉ method, URL, form và response; không chụp token để công khai.

### Tự kiểm tra

**Câu 1:** Đang WAITING trên API mà ảnh còn Đang tải có phải lỗi logic ngay không?

**Đáp án:** Chưa. Phải đợi chu kỳ poll, kiểm DOM rồi chụp. Phiên chụp đã sửa chờ DOM, không vẽ chữ giả lên ảnh.

**Câu 2:** Chọn dropdown mà chưa bấm Lưu có đổi backend không?

**Đáp án:** Không. Form submit mới POST settings; sau thành công refresh lấy cấu hình/trạng thái thực.

## Bài 15. Kiểm thử và benchmark

### Kiến thức cần nắm

Bảy chương trình main kiểm thử được gắn vào Maven test phase và build.ps1 -Test. check tăng số assertion rồi ném AssertionError nếu sai. Benchmark khác test: chạy nguồn A/B/A+B nhiều lượt, receiver/data riêng, kiểm SHA-256 độc lập và chỉ cho so sánh hợp lệ khi có đóng góp nguồn phù hợp.

### Biến và tham số

value là điều kiện, message giải thích lỗi, assertions là bộ đếm. Benchmark.Config chứa hai URL/ID/runs/timeout/cap/lịch/cases/output/TLS; Trial có thời gian, hash thật và số chunk A/B. Không dùng số assertion làm số test case.

### Thứ tự gọi hàm

mvn test hoặc build.ps1 -Test → từng main → check; benchmark CLI → Config → run → remote manifest → trial → completed/hash → summary/JSON/CSV.

### Code thật và giải thích từng dòng

Trích [IntegrationTest.java, dòng 19](../src/test/java/vn/doan/laptrinhmang/IntegrationTest.java#L19):

~~~java
    static void check(boolean value, String message) { assertions++; if (!value) throw new AssertionError(message); }
~~~

- Dòng 1 (source 19): Mỗi check tăng bộ đếm; nếu value=false ném AssertionError với message. Một ca có thể gọi check nhiều lần.

### Ví dụ cụ thể

Mốc 342=35+55+47+66+59+20+60. Một trial cố ý FAIL trong DeploymentTest kiểm tra báo cáo lỗi, không làm suite thất bại nếu đúng kỳ vọng. Số 9/9 loopback dùng mẫu 3 MiB+17, khác phép đo 10 MiB lần này.

### Thực hành

Đọc log BUILD SUCCESS và tổng bảy suite; mở JSON benchmark và kiểm hash/contributionEligibility.

### Tự kiểm tra

**Câu 1:** Làm thế nào biết benchmark không chỉ nhận từ một nguồn dù cấu hình hai URL?

**Đáp án:** Đọc chunksA/chunksB và comparisonEligible, cùng hash đầu ra. Thành công tải không tự động là so sánh đa nguồn hợp lệ.

**Câu 2:** Một trial FAIL có luôn làm DeploymentTest thất bại không?

**Đáp án:** Không. Có trial cố ý lỗi để kiểm báo cáo. Phải xem assertion kỳ vọng, kết luận suite và exit code.

## Đọc sâu sau 15 bài

- [Mô phỏng 10 MiB](MO_PHONG_TRUYEN_TEP_10_MIB.md): theo một tệp qua lỗi nguồn và restart.
- [Kiểm chứng limiter và hai lịch](KIEM_CHUNG_KY_THUAT_TRUOC_BAO_VE.md): số đo thật, cách phân biệt cấu hình ảnh và demo.
- [Giải thích source tổng hợp](GIAI_THICH_SOURCE_CODE.md), [đối chiếu giao thức/code](DOI_CHIEU_GIAO_THUC_VA_CODE.md).
- [15 câu trọng tâm](15_CAU_HOI_QUAN_TRONG_NHAT.md) rồi [45 câu phản biện](CAU_HOI_PHAN_BIEN.md).

Nếu chưa trả lời được một câu, quay lại đúng phương thức và dùng một giá trị cụ thể để lần theo. Không cần sửa code để “thấy dễ hơn”; dùng debugger hoặc log sẵn có trên dữ liệu riêng.
