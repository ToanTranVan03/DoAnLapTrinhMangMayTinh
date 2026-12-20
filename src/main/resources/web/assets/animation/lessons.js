window.LanLessons = Object.freeze([
  {
    "id": "udp",
    "title": "Phát hiện thiết bị",
    "english": "UDP — User Datagram Protocol Discovery",
    "protocol": "UDP",
    "steps": [
      {
        "label": "DISCOVER",
        "detail": "R gửi truy vấn có nonce qua UDP tới các địa chỉ/cổng tìm kiếm. UDP không có three-way handshake.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Nhận truy vấn",
        "detail": "Nguồn A/B nhận datagram hợp lệ; nonce liên kết phản hồi với lượt tìm hiện tại.",
        "direction": "forward",
        "state": "ILLUSTRATION",
        "message": false
      },
      {
        "label": "NODE RESPONSE",
        "detail": "Nguồn trả định danh và endpoint, chưa cấp quyền truy cập tệp.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Cập nhật danh bạ",
        "detail": "R ghi nhận lastSeen. Hết TTL chỉ là quan sát cũ, không chứng minh máy đã tắt.",
        "direction": "forward",
        "state": "ILLUSTRATION",
        "message": false
      }
    ]
  },
  {
    "id": "tcp",
    "title": "Bắt tay TCP ba bước",
    "english": "TCP — Transmission Control Protocol · Three-way Handshake",
    "protocol": "TCP",
    "steps": [
      {
        "label": "SYN · seq=x",
        "detail": "R đề xuất initial sequence number x. SYN chiếm một số thứ tự.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "SYN-ACK · seq=y, ack=x+1",
        "detail": "Nguồn xác nhận SYN và đề xuất initial sequence number y.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "ACK · seq=x+1, ack=y+1",
        "detail": "R xác nhận phía nguồn. Sequence/acknowledgment theo luồng byte, không phải chỉ số chunk.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "ESTABLISHED",
        "message": false,
        "detail": "Kết nối hai chiều được thiết lập. Hoạt cảnh giáo dục, không phải capture TCP của phiên Live.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      }
    ]
  },
  {
    "id": "http",
    "title": "Yêu cầu và phản hồi HTTP",
    "english": "HTTP — Hypertext Transfer Protocol · Request / Response",
    "protocol": "HTTP",
    "steps": [
      {
        "label": "GET /peer/index",
        "detail": "R xin danh mục tệp từ Source. Ví dụ HTTP/1.1 có Host: source-a:8081. Với HTTPS, request nằm trong TLS.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "HTTP 200 OK · danh mục",
        "detail": "Source phản hồi GET /peer/index. Ví dụ Content-Type: application/json, body chứa danh mục tệp.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "GET /peer/manifest?id=…",
        "detail": "R xin manifest có kích thước và hash chuẩn.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "HTTP 200 OK · manifest",
        "detail": "Source trả metadata; chưa truyền toàn bộ tệp.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "GET /peer/availability?id=…",
        "detail": "R hỏi Source hiện có các khối nào.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "HTTP 200 OK · bitmap",
        "detail": "Bitmap là quan sát khả dụng, không bảo đảm yêu cầu tương lai thành công.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "GET /peer/chunk?id=…&index=…",
        "detail": "R xin một chunk ứng dụng; chunk có thể trải qua nhiều segment TCP.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "HTTP 200 OK · header + body",
        "detail": "Nhận body chưa phải hash hợp lệ; phải kiểm tra độ dài và SHA-256.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      }
    ]
  },
  {
    "id": "tls",
    "title": "Kênh truyền mã hóa",
    "english": "HTTPS — HTTP Secure / TLS — Transport Layer Security 1.3",
    "protocol": "TLS 1.3",
    "steps": [
      {
        "label": "TCP đã ESTABLISHED",
        "detail": "TLS thường chạy trên TCP đã được thiết lập; không phải HTTP gửi mật khẩu để bật mã hóa.",
        "direction": "forward",
        "state": "ILLUSTRATION",
        "message": false
      },
      {
        "label": "ClientHello",
        "detail": "Client gửi supported_versions/key_share và các tham số đề xuất. Không gửi private key.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "ServerHello",
        "detail": "Server chọn tham số và key share; hai phía dẫn xuất handshake traffic keys.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "EncryptedExtensions · Certificate · CertificateVerify · Finished",
        "detail": "Sau ServerHello, EncryptedExtensions, Certificate, CertificateVerify và Finished của luồng này được bảo vệ. Không vẽ chứng thư TLS 1.3 dưới dạng bản rõ trên dây.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Finished phía client",
        "detail": "Client kiểm tra server/certificate và xác nhận transcript; luồng cơ bản không có 0-RTT.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Application Data",
        "detail": "HTTP body đi trong TLS records được mã hóa. Wireshark không mặc nhiên thấy nội dung HTTP.",
        "direction": "forward",
        "state": "ILLUSTRATION",
        "duplex": true
      }
    ]
  },
  {
    "id": "mtls",
    "title": "Xác thực hai chiều",
    "english": "mTLS — Mutual Transport Layer Security",
    "protocol": "mTLS",
    "steps": [
      {
        "label": "ClientHello",
        "detail": "Client đề xuất tham số TLS 1.3 và key share; private key không truyền qua mạng.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "ServerHello",
        "detail": "Server chọn tham số/key share; sau đây các handshake message của luồng này được bảo vệ.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "EncryptedExtensions + CertificateRequest",
        "detail": "Server gửi phần mở rộng và yêu cầu chứng thư client trong handshake được mã hóa.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Server Certificate / CertificateVerify / Finished",
        "detail": "Server cung cấp chuỗi chứng thư, chứng minh sở hữu khóa và xác nhận transcript; không gửi private key.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Client xác minh server",
        "detail": "Kiểm chứng chuỗi chứng thư, hostname/pin và transcript. Đây là xử lý cục bộ, không phải gói thứ năm.",
        "direction": "reverse",
        "message": false,
        "state": "ILLUSTRATION"
      },
      {
        "label": "Client Certificate / CertificateVerify / Finished",
        "detail": "Client phản hồi yêu cầu chứng thư và chứng minh sở hữu khóa; handshake này được bảo vệ.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Server kiểm tra danh tính và quyền",
        "detail": "Ứng dụng kiểm trusted device và thu hồi quyền sau xác thực mật mã. Đây là xử lý cục bộ.",
        "direction": "forward",
        "message": false,
        "state": "ILLUSTRATION"
      },
      {
        "label": "Application Data được cấp quyền",
        "detail": "Hai phía trao đổi HTTP trong TLS sau khi các kiểm tra thành công; không tự hạ cấp HTTP.",
        "direction": "forward",
        "duplex": true,
        "state": "ILLUSTRATION"
      }
    ]
  },
  {
    "id": "jpake",
    "title": "Ghép nối ban đầu",
    "english": "J-PAKE — Password Authenticated Key Exchange by Juggling / Bouncy Castle",
    "protocol": "J-PAKE",
    "steps": [
      {
        "label": "Đối chiếu ngoài băng",
        "detail": "Hai người đối chiếu mã sáu số trên giao diện quản trị. Không trình bày giá trị mã trên màn hình này.",
        "direction": "forward",
        "state": "ILLUSTRATION",
        "message": false
      },
      {
        "label": "Round 1 + proofs",
        "detail": "Hai participant trao public values và chứng minh qua Bouncy Castle; participantId gắn phiên/attempt/device/instance/fingerprint.",
        "direction": "reverse",
        "state": "ILLUSTRATION",
        "duplex": true
      },
      {
        "label": "Round 2 + validation",
        "detail": "Hai bên kiểm tra payload và tạo keying material từ cùng mật khẩu. Không truyền mã sáu số dạng rõ như một gói dữ liệu.",
        "direction": "forward",
        "state": "ILLUSTRATION",
        "duplex": true
      },
      {
        "label": "MAC Key Confirmation · Bouncy Castle Round 3",
        "detail": "J-PAKE trao đổi khóa hai vòng; API Bouncy Castle gọi bước MAC xác nhận khóa là Round 3. Ứng dụng ràng buộc phiên và chứng thư, không gửi mã sáu số dạng rõ.",
        "direction": "reverse",
        "state": "ILLUSTRATION",
        "duplex": true
      },
      {
        "label": "Thiết lập tin cậy",
        "detail": "Lưu trust riêng cho thiết bị sau xác nhận. Truyền tệp tiếp theo vẫn dùng HTTPS/mTLS, không thay bằng J-PAKE.",
        "direction": "forward",
        "state": "ILLUSTRATION",
        "message": false
      }
    ]
  },
  {
    "id": "manifest",
    "title": "Khối và bitmap khả dụng",
    "english": "Manifest & Availability Bitmap",
    "protocol": "HTTP metadata",
    "steps": [
      {
        "label": "Chia tệp mẫu",
        "detail": "Ví dụ giáo dục: 8 khối, chỉ số 0–7; không phải số liệu phiên Live.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Manifest",
        "detail": "Manifest xác định độ dài từng khối và hash chuẩn; khối cuối có thể ngắn hơn chunkSize.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Bitmap nguồn A",
        "detail": "Ví dụ A có 0,1,2,3,4; bitmap là thông tin ứng dụng, không bảo đảm request tương lai không lỗi.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Bitmap nguồn B",
        "detail": "Ví dụ B có 2,3,4,5,6,7. R kết hợp các holder đã xác nhận.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Tìm khối thiếu",
        "detail": "R chỉ xin khối còn thiếu từ nguồn phù hợp; kiểm tra hash khi nhận.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      }
    ]
  },
  {
    "id": "rr",
    "title": "Luân phiên nguồn",
    "english": "Round-robin",
    "protocol": "Scheduling",
    "steps": [
      {
        "label": "Danh sách ứng viên",
        "detail": "Lịch cũ xoay thứ tự ứng viên hợp lệ; vẫn qua quyền, availability/backoff và capacity.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Khối 0 → nguồn A",
        "detail": "Minh họa lượt chọn đầu; đây là fixture giáo dục.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Khối 1 → nguồn B",
        "detail": "Luân phiên ứng viên không cam kết chia chính xác 50/50 byte.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Khối 2 → nguồn A",
        "detail": "Nếu A bị loại do lỗi/quyền, chọn ứng viên còn hợp lệ; không cố gửi cho đủ vòng.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      }
    ]
  },
  {
    "id": "rarest",
    "title": "Ưu tiên khối hiếm",
    "english": "Rarest-first",
    "protocol": "Chunk selection",
    "steps": [
      {
        "label": "Đếm bản sao",
        "detail": "Ví dụ holder count: khối 0 có 2, khối 1 có 1, khối 2 có 3 bản sao.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Chọn khối 1",
        "detail": "Ưu tiên khối có ít holder; đây là CHỌN KHỐI, không mặc định nguồn nhanh nhất.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Chọn nguồn hợp lệ",
        "detail": "Sau chọn khối, chọn trong holder thật có khối đó; vẫn kiểm tra quyền/capacity.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Xác minh và cập nhật",
        "detail": "Hash hợp lệ mới đánh dấu nhận. Thông tin bitmap có thể thay đổi giữa hai request.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      }
    ]
  },
  {
    "id": "adaptive",
    "title": "Lập lịch thích ứng",
    "english": "Adaptive Scheduling",
    "protocol": "CK05 heuristic",
    "steps": [
      {
        "label": "Quan sát dữ liệu mẫu",
        "detail": "Ví dụ giáo dục về EWMA/phản hồi/thành công/tải; không đưa số ví dụ vào counter Live.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Chuẩn hóa và chấm điểm",
        "detail": "CK05: tốc độ 35%, phản hồi 15%, thành công 20%, tải 15%, ổn định 5%, lỗi gần đây 10%. Không phải AI.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Chọn holder hợp lệ",
        "detail": "Dùng SourcePool gates: quyền/backoff/missing/capacity; score cao không vượt qua kiểm soát quyền.",
        "direction": "reverse",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Thăm dò nguồn",
        "detail": "Có thăm dò định kỳ và tie rotation; không khẳng định Adaptive luôn nhanh nhất.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Cập nhật EWMA",
        "detail": "Mẫu mới làm thay đổi quan sát; response time ứng dụng không phải TCP RTT. EWMA mới = 0,75 × giá trị cũ + 0,25 × mẫu mới (sau khởi tạo).",
        "direction": "forward",
        "state": "ILLUSTRATION"
      }
    ]
  },
  {
    "id": "sha",
    "title": "Kiểm tra toàn vẹn",
    "english": "SHA-256 — Secure Hash Algorithm, 256-bit",
    "protocol": "SHA-256",
    "steps": [
      {
        "label": "Hash chuẩn tại nguồn",
        "detail": "Manifest chứa hash khối và hash toàn tệp. Hash không tự xác thực danh tính người gửi.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Truyền khối",
        "detail": "Khối ứng dụng đi qua HTTP hoặc HTTPS; không phải một TCP packet.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Tính hash tại R",
        "detail": "Đọc body xong chưa đánh dấu hợp lệ; tính lại hash/kiểm tra độ dài.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Khớp hash",
        "detail": "Khối hợp lệ được commit/checkpoint trước khi tính vào tiến độ.",
        "direction": "forward",
        "state": "VERIFIED"
      },
      {
        "label": "Khối bị thay đổi",
        "detail": "Fixture giáo dục thứ hai: hash khác thì loại bỏ, không cộng vào khối hợp lệ. Loại khối sai và yêu cầu lại trước khi ghép.",
        "direction": "forward",
        "state": "REJECTED"
      },
      {
        "label": "Hash toàn tệp",
        "detail": "Ghép đủ khối vẫn phải xác minh đầu ra; lỗi lưu đầu ra không được coi COMPLETED.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      }
    ]
  },
  {
    "id": "recovery",
    "title": "Mất nguồn và khôi phục",
    "english": "Failover & Recovery",
    "protocol": "Checkpoint",
    "steps": [
      {
        "label": "Hai nguồn truyền",
        "detail": "Hai nguồn gửi song song 12 khối đầu tiên. Mỗi khối trong ví dụ có dung lượng 1 MiB.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Yêu cầu A thất bại",
        "detail": "Đánh dấu request lỗi, không từ một timeout suy ra máy đã tắt.",
        "direction": "forward",
        "state": "ERROR"
      },
      {
        "label": "Chuyển sang B",
        "detail": "Retry/failover dùng holder hợp lệ còn lại; không gán khối cho nguồn chưa cung cấp.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "B không phản hồi",
        "detail": "WAITING · Giữ 20/32 khối đã xác minh (62,5%). Không nhận thêm byte mạng.",
        "direction": "forward",
        "state": "WAITING"
      },
      {
        "label": "Restart Receiver",
        "detail": "Tiến trình mới đọc checkpoint và kiểm tra byte thật trên đĩa.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Phục hồi ổ đĩa",
        "detail": "Kiểm tra lại 20 khối từ đĩa. Chỉ tải tiếp 12 khối thiếu khi B phản hồi.",
        "direction": "disk",
        "state": "RECOVERY"
      },
      {
        "label": "B phản hồi trở lại",
        "detail": "Chỉ tải các khối còn thiếu; request thành công mới chứng minh nguồn đã phản hồi.",
        "direction": "forward",
        "state": "ILLUSTRATION"
      },
      {
        "label": "Ghép và hash hợp lệ",
        "detail": "COMPLETED chỉ sau khi đầu ra được xác minh và lưu thành công.",
        "direction": "forward",
        "state": "COMPLETED"
      }
    ]
  }
]);
