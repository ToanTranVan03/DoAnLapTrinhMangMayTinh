# Prompt 31 · Xác minh phiên NetBeans F6 và hoàn thiện báo cáo

15/12/2026 · [Trạng thái](../../PROJECT_STATUS.md) · [Hồ sơ đánh giá](../../CHATGPT_REVIEW.md) · [Phần còn lại](../../DANH_SACH_VIEC_CAN_LAM_THU_CONG.md)

## Mục tiêu và nguồn chứng cứ

Kiểm tra khả năng phục hồi trên một laptop sau khi [sửa ID profile](PROMPT_30_NETBEANS_F6.md). Người dùng trực tiếp xác nhận chạy RunSourceA, RunSourceB và RunReceiverR bằng F6 trên NetBeans 22, Windows, JDK 22, thao tác Web, dừng A rồi B, dừng và chạy lại R, sau đó chỉ bật B và nhấn Tiếp tục. Đây là lượt GUI trên loopback. Kết quả Maven CLI của lần trước được ghi riêng.

Codex đọc sáu WebP ở evidence/netbeans-f6 và Bo_sung, hai tệp peers.txt, cấu hình R, manifest, thống kê, nhật ký cuối và [mã tải](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java). [Tài liệu thực nghiệm](../THUC_NGHIEM_NETBEANS_F6.md) kèm sáu ảnh trích PNG tại docs/images/netbeans-f6. Đối chiếu điểm ảnh với vùng nguồn. Chỉ giữ khung ứng dụng cần thiết, loại phần hiển thị địa chỉ card mạng và tệp phiên khác. Các WebP gốc giữ nguyên tại máy.

## Kết quả

- WAITING và PAUSED đều giữ 116/128 khối, A/B là 30/86. Chỉ B hoạt động trở lại, kết thúc 30/98. So với [lỗi cũ](../BAO_CAO_KHAC_PHUC_RESTART.md), cả hai thời điểm đều có tổng theo nguồn đúng bằng số khối hợp lệ.
- Cuối phiên có 714 yêu cầu lỗi (374 ở A, 340 ở B), 714 yêu cầu thử lại và 374 lượt thử nguồn kế. Log cuối có lỗi kết nối bị từ chối. Không suy số khối hỏng từ số yêu cầu. Từng tệp trong 128 khối còn lại đều khớp manifest. Chưa đủ căn cứ xác nhận discovery bằng UDP ở phiên này.
- [Get-FileHash](../SHA256_NETBEANS_F6.csv) khớp đủ 64 ký tự trên ba tệp đúng kho NetBeans, mỗi tệp 134 217 728 byte. Không sử dụng mẫu trong demo-data để tính kết quả này.
- Không chạy lại benchmark hoặc bộ kiểm thử Java trong đợt tài liệu. Mốc 352/352 thuộc lần kiểm tra trước. Không sửa Java, Web, cấu hình IDE, kho TLS, checkpoint hay tệp dữ liệu. Không điều khiển các JVM.

## Đối chiếu bản xuất JSON

Bản LANFILE-EVIDENCE/1 cục bộ có SHA-256 `5785b50c05b8d88d543d2f4844f897522cb5efac8ab44f371689b053e32df327`. Tệp 32 259 byte được người dùng bổ sung trong đợt này, giữ riêng vì chứa thông tin card mạng. Kết quả đối chiếu chi tiết ở mục 6 của tài liệu thực nghiệm.

Ảnh 02 ghi nhận 116 khối ở lần mở lại khi tải dở. Lúc 14:27:19 UTC+7, R hoàn tất và lưu recoveryCount=1. JSON ghi sự kiện mở lại lúc 14:44:21 với 128 khối và lần thu lúc 14:44:45 có recoveryCount=2. Cả 128 phần tử chunkBins đều verified=1 và restored=1. Hai nguồn cùng có processBytes=0 và UNKNOWN trong JVM mới. ID, số byte, số khối từng nguồn, lỗi, retry, failover và thời gian hoạt động tích lũy khớp checkpoint. Đã cập nhật trang 22 báo cáo, slide 30 và trang 15 kịch bản rồi xuất và kiểm tra lại.

## Tài liệu và kiểm tra chất lượng

Đã cập nhật README ở gốc và trong docs, [hướng dẫn F6](../HUONG_DAN_NETBEANS_F6.md), [hướng dẫn chi tiết](../HUONG_DAN_NETBEANS_CHI_TIET.md), [một laptop](../HUONG_DAN_DEMO_1_LAPTOP.md), [kịch bản demo](../KICH_BAN_DEMO_V9.md), [ôn tập](../ON_TAP_V4.md) và [80 câu phản biện](../PHAN_BIEN_V4.md). Phần 61–80 phân tích tình huống theo số đo của phiên. Các bản Office, PDF và ảnh tổng quan giữ cục bộ.

1. Microsoft Word mở được hai DOCX, cập nhật mục lục báo cáo và xuất PDF. Báo cáo 34 trang có mục thực nghiệm ở trang 17–21, hình 11–16, bảng 8–10 và kết luận ở trang 22. Đối chiếu tiêu đề mục lục với trang đích. Bảo toàn 31 đối tượng media từ Word V6, đủ chú thích B01–B17 và ảnh UDP bổ sung. Kịch bản 17 trang đã sửa chân trang và ô ghi nhớ sau lượt rà đầu tiên.
2. PowerPoint mở được V9 và xuất PDF 32 trang. Giữ đủ 38 media của V8. Tách demo thành slide 26–30 để có chỗ cho tiến độ và số liệu từng nguồn. Kiểm tra cả 32 ghi chú, đối chiếu lời thoại với Word. Toàn 1–9 và 32, Huy 10–15, Tú 16–21, Vũ 22–31. Mỗi người dự kiến 180 giây. Toàn điều khiển demo. Đã kiểm tra 32 chuyển cảnh trong cấu trúc tệp.
3. Kiểm tra mục tiêu hoạt ảnh 2405–2410 so với V8. Bản mở ẩn không giữ được đối tượng trình chiếu. Khi mở cửa sổ PowerPoint chỉ đọc và điều khiển qua COM, sáu lệnh Next tăng chỉ số bấm từ 1 đến 6 ở slide 10, lệnh thứ bảy sang slide 11.
4. Render và rà toàn bộ trang, slide bằng ảnh tổng quan. Xem chi tiết phần demo. Rút gọn dòng dưới hình slide 26 và chỉnh khoảng cách hình. Kiểm tra đường dẫn tệp Markdown, lỗi mã hóa, thông tin nhạy cảm, không đưa dữ liệu chạy vào Git. Không kiểm chứng độ đọc từ cuối phòng bằng hình thu nhỏ.
5. Mốc đầu phiên là 5 120 280 011 byte gồm .git. Chênh lệch với mốc dọn cũ đã có trước khi viết tài liệu. Bộ tài liệu mới và các thay đổi ngoài .git tăng khoảng 13,4 MB sau khi loại thư mục tạm. Không tính tăng dung lượng của lịch sử Git trong số này.

## Tệp tại máy

| Tệp | Byte | SHA-256 |
|---|---:|---|
| `docs/BAO_CAO_GIUA_KY_V7.docx` | 3537892 | `6eb2aebf2e560435fe23b7b19f08a0703dbe3494df78108c132348831715fbfd` |
| `docs/BAO_CAO_GIUA_KY_V7.pdf` | 1673870 | `f8aeb918d3a3e3926176d74c0a0f527e92bdb3cee6b2690de5ab78d9b2bee877` |
| `docs/slides/BAO_CAO_GIUA_KY_V9_HUTECH.pptx` | 4245336 | `5ffbea0bbe4435a30960fc679cc32c99f0fb9a7168c49740a647110f35ba88bd` |
| `docs/slides/BAO_CAO_GIUA_KY_V9_HUTECH.pdf` | 1282384 | `edeb6e40a8a655584ec28991197f92aea98f8309526ebfc465860291b3a75371` |
| `docs/slides/TONG_QUAN_SLIDE_V9.png` | 1604179 | `8ea1d13909470d3b665616677d046f910c8d77ccbc382af49f5041442b6e1d55` |
| `docs/KICH_BAN_THUYET_TRINH_V9.docx` | 49308 | `60f71e600e4dc2a30bd3e5988b8d825cfd366ee4f7cd87b0e2339b9c67ea8f5c` |
| `docs/KICH_BAN_THUYET_TRINH_V9.pdf` | 261597 | `56dd661d1db50ac68bf182da26da9cadfb611a58e0b1ab3f5c74fe30702ea0b8` |

## Bước tiếp

Thử máy chiếu, bấm giờ thuyết trình và kiểm tra LAN vật lý. Lượt mới có thể dừng ở mốc khác. Dùng bộ mẫu có ID khác khi cần thực hành lại và bảo toàn phiên đã hoàn thành.
