# Sơ đồ hệ thống sau nghiệm thu

TCP/TLS là sơ đồ cơ chế, không phải packet capture. A/B/R là vai trò triển khai, chưa chứng minh máy LAN vật lý. Trạng thái biểu diễn các nhánh chính, lỗi I/O có thể xảy ra tại nhiều bước.

## Kiến trúc tổng thể

~~~mermaid
flowchart LR
 UI[Trình duyệt localhost] -->|API và token| N[LanNode]
 N --> J[DownloadJob]
 J --> W[Wire.Client]
 W -->|HTTP hoặc HTTPS| P[Các peer]
 N --> D[(Manifest và chunk)]
 P -->|GET peer| N
~~~

## Triển khai ba node

~~~mermaid
flowchart LR
 A[Máy A nguồn] -->|manifest và chunk| R[Máy R nhận]
 B[Máy B nguồn] -->|manifest và chunk| R
 R -->|khối hợp lệ| C[Node khác]
 R -. UDP discovery .-> A
 R -. UDP discovery .-> B
~~~

## Phân tầng OSI và TCP IP

~~~mermaid
flowchart TB
 APP[Ứng dụng HTTP OSI 7] --> TLS[TLS tùy chọn]
 TLS --> TCP[TCP Transport OSI 4]
 APP --> UDP[UDP discovery OSI 4]
 TCP --> IP[IPv4 Internet OSI 3]
 UDP --> IP
 IP --> LINK[Ethernet hoặc Wi-Fi OSI 1 và 2]
~~~

## TCP handshake do hệ điều hành thực hiện

~~~mermaid
sequenceDiagram
 participant C as TCP client OS
 participant S as TCP server OS
 C->>S: SYN seq x
 S->>C: SYN ACK seq y ack x+1
 C->>S: ACK ack y+1
 Note over C,S: Minh họa kết nối mới
~~~

## UDP discovery

~~~mermaid
sequenceDiagram
 participant R as PeerDiscovery.find
 participant A as PeerDiscovery.listen
 R->>A: LANFILE-DISCOVER/1 nonce
 A-->>R: LANFILE-NODE/1 nonce port instance scheme
 Note over R: Kiểm nonce và cổng, loại self
 R-->>R: URL hoặc danh sách rỗng
~~~

## Lấy manifest

~~~mermaid
sequenceDiagram
 participant R as Node nhận
 participant W as Wire.Client
 participant A as Peer nguồn
 R->>W: remoteManifest peer id
 W->>A: GET /peer/manifest?id=ID
 A-->>W: LANFILE/1 metadata
 W-->>R: byte UTF-8
 R->>R: decode và kiểm ID
~~~

## Tải song song đa nguồn

~~~mermaid
sequenceDiagram
 participant J as DownloadJob
 participant A as Nguồn A
 participant B as Nguồn B
 par Worker khối 0
 J->>A: GET chunk index=0
 A-->>J: byte khối 0
 and Worker khối 1
 J->>B: GET chunk index=1
 B-->>J: byte khối 1
 end
 J->>J: hash và atomicWrite
 Note over J: Tối đa 4 worker mỗi đợt
~~~

## TLS 1.3 khái quát

~~~mermaid
sequenceDiagram
 participant C as TLS client
 participant S as TLS server
 C->>S: ClientHello và key share
 S-->>C: ServerHello và key share
 S-->>C: EncryptedExtensions Certificate CertificateVerify Finished
 Note over C: Kiểm trust và hostname
 C->>S: Certificate nếu mTLS, Finished
 C->>S: HTTP trong TLS application data
 Note over C,S: Minh họa giản lược
~~~

## Tải và xác minh

~~~mermaid
flowchart TD
 A[Manifest hợp lệ] --> B[Kiểm khối trên đĩa]
 B --> C{Còn thiếu?}
 C -->|Có| D[Planner chọn khối và nguồn]
 D --> E[Nhận byte]
 E --> F{Size và hash đúng?}
 F -->|Có| G[Atomic write]
 G --> C
 F -->|Sai| H[Bỏ byte và thử nguồn khác]
 H --> D
 C -->|Không| I[Ghép và hash toàn tệp]
 I --> K{Khớp ID?}
 K -->|Có| L[COMPLETED]
 K -->|Không| M[ERROR]
~~~

## Mất kết nối và chuyển nguồn

~~~mermaid
flowchart TD
 R[Yêu cầu khối] --> E{Nguồn lỗi?}
 E -->|Không| S[Hash và lưu]
 E -->|Có| N{Còn ứng viên?}
 N -->|Có| R
 N -->|Không| B[Kết thúc đợt]
 B --> C{Không thêm khối?}
 C -->|Có| W[WAITING 2 giây]
 W --> P[Làm mới planner]
 P --> R
 C -->|Không| P
~~~

## Trạng thái phiên tải

~~~mermaid
stateDiagram-v2
 [*] --> PAUSED
 PAUSED --> DOWNLOADING: start hoặc resume
 DOWNLOADING --> WAITING: không tiến triển
 WAITING --> DOWNLOADING: có khối mới
 DOWNLOADING --> VERIFYING: đủ khối
 VERIFYING --> COMPLETED: hash khớp
 VERIFYING --> ERROR: lỗi
 DOWNLOADING --> ERROR: lỗi xử lý
 DOWNLOADING --> PAUSED: pause
 WAITING --> PAUSED: pause
 ERROR --> DOWNLOADING: resume
 DOWNLOADING --> CANCELLING: cancel
 WAITING --> CANCELLING: cancel
 CANCELLING --> CANCELLED: worker kết thúc
 PAUSED --> CANCELLED: cancel
 CANCELLED --> [*]: remove
 COMPLETED --> [*]: remove
 VERIFYING --> CANCELLING: cancel
 ERROR --> CANCELLED: cancel
 [*] --> COMPLETED: final file verified
 [*] --> CANCELLED: persisted cancellation
~~~

## Chia sẻ lại khối

~~~mermaid
flowchart LR
 A[Nguồn gốc] -->|khối 0 và 1| R[Node nhận một phần]
 R -->|readChunk hash| C[Node khác]
 R --> F[Tệp hoàn tất]
 F -->|sau cleanup vẫn phục vụ| C
~~~

## Quan hệ class

~~~mermaid
classDiagram
 LanNode --> DownloadJob : quản lý
 LanNode --> PeerDiscovery : tìm node
 LanNode --> SharingPreferences : chia sẻ
 LanNode --> TlsSettings : TLS
 DownloadJob --> Manifest : metadata
 DownloadJob --> ChunkPlanner : lập lịch
 DownloadJob --> TransferPolicy : chính sách
 DownloadJob --> Wire : nhận byte
 TransferPolicy --> BandwidthLimiter : giới hạn
 ChunkPlanner --> Availability : snapshot
 Benchmark --> LanNode : receiver thật
~~~