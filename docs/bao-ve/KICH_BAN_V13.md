# LAN Transfer · Kịch bản thuyết trình V13

Nhóm 6 · Toàn 1–9, Huy 10–14, Vũ 15–22, Tú 23–35. Mở phụ lục 36–38 khi có câu hỏi. [Ôn phản biện](PHAN_BIEN.md) · [Hướng dẫn thực hành](../HUONG_DAN_NETBEANS_F6.md)

## 1. LAN Transfer

**Trần Văn Toàn**

> Chỉ tên đề tài, nhấn vào cụm “phục hồi khi mất kết nối”.

Kính chào thầy cô và các bạn. Em là Trần Văn Toàn, trưởng Nhóm 6. Hôm nay nhóm em trình bày báo cáo giữa kỳ môn Lập trình mạng máy tính với đề tài “Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối”. Sản phẩm của nhóm có tên là LAN Transfer.

Em xin bắt đầu bằng một tình huống. Máy em đang tải một bộ học liệu thì máy gửi tắt. Máy bên cạnh cũng có bộ học liệu đó. Liệu em có thể lấy tiếp phần còn thiếu từ máy bên cạnh, kể cả khi em đã đóng và mở lại chương trình? Cuối bài, nhóm em sẽ dùng kết quả trên hai laptop để trả lời câu hỏi này.

## 2. Nội dung thuyết trình

**Trần Văn Toàn**

> Đi theo bốn mục từ trên xuống. Dừng ở mục thực nghiệm.

Đầu tiên, em sẽ giới thiệu nhu cầu sử dụng, mục tiêu và cách nhóm phân công công việc. Tiếp theo, nhóm sẽ đi theo đường đi của một yêu cầu, từ lúc máy nhận chưa biết nguồn ở đâu cho tới khi nhận được một khối dữ liệu.

Ở phần thực nghiệm, thầy cô sẽ thấy hai tình huống khác nhau. Một là máy gửi ngừng phục vụ nhưng máy nhận vẫn chạy. Hai là chính máy nhận cũng phải khởi động lại. Cuối cùng, nhóm đối chiếu cách bảo vệ đường truyền, trình diễn sản phẩm và nêu rõ những gì nhóm đã kiểm chứng.

## 3. Phân công của Nhóm 6

**Trần Văn Toàn**

> Chỉ từng thành viên theo vị trí trên slide. Phân biệt công việc dự án với phần nói hôm nay.

Nhóm em có bốn thành viên. Em phụ trách điều phối, thiết kế kiến trúc, giao diện Web, tích hợp các thành phần và chuẩn bị demo. Bạn Dương Gia Huy phụ trách tìm nguồn, kết nối, trao đổi thông tin mô tả tệp, phân tích gói tin và hỗ trợ phần Web.

Bạn Nguyễn Chí Tú phụ trách chia tệp thành khối, lập lịch tải song song từ nhiều nguồn, kiểm tra tính toàn vẹn và đánh giá hiệu năng. Bạn Nguyễn Dương Trường Vũ phụ trách thử lại, chuyển nguồn, phục hồi phiên, bảo mật và kiểm thử.

Mỗi người được giao 25% khối lượng dự kiến. Các phần này liên quan trực tiếp với nhau. Chẳng hạn, muốn tải bù sau sự cố thì phần phục hồi phải biết khối nào đã được kiểm tra và nguồn nào còn cung cấp được khối đó.

## 4. Kế hoạch sáu tuần

**Trần Văn Toàn**

> Lần theo các ô xanh từ T1 đến T6 và cột người phụ trách.

Để các phần có thể ghép lại với nhau, nhóm lập kế hoạch sáu tuần. Tuần đầu cả nhóm khảo sát nhu cầu, phân tích yêu cầu và chuẩn bị môi trường. Tuần hai, em và Huy thiết kế kiến trúc, giao diện Web, giao tiếp HTTP và cách tìm các máy trong mạng.

Sang tuần ba, Tú và Huy tập trung vào chia khối, lấy dữ liệu từ nhiều nguồn và kiểm tra mã băm. Tuần bốn, Vũ và Tú xử lý phục hồi phiên và bảo vệ kết nối bằng HTTPS và TLS.

Tuần năm dành cho tích hợp, kiểm thử và đối chiếu gói tin bằng Wireshark. Tuần sáu cả nhóm chuẩn bị báo cáo, demo và phản biện. Ô xanh đánh dấu tuần dự kiến thực hiện. Nhóm chưa có bảng đo tiến độ thực tế theo từng tuần.

## 5. LÝ DO CHỌN ĐỀ TÀI

**Trần Văn Toàn**

> So sánh hai nửa của sơ đồ, sau đó chỉ dãy khối 0–11.

Trong phòng thực hành, nhiều bạn có thể cùng giữ một bộ học liệu. Nếu máy nhận R chỉ biết tải từ máy A thì khi A ngừng gửi, R vẫn còn một phần tệp nhưng không thể hoàn tất từ nguồn đó. Trong khi ấy, máy B có thể đang giữ đúng dữ liệu R cần.

Dãy ô phía dưới minh họa cách nhóm xử lý. Thay vì xem cả tệp là một lần tải duy nhất, nhóm chia tệp thành các khối có chỉ số. R giữ những khối đã kiểm tra, xác định các vị trí còn thiếu rồi yêu cầu B cung cấp đúng những vị trí đó.

Điều kiện quan trọng là B phải có đúng dữ liệu. Hai tệp trùng tên vẫn có thể khác nội dung. Vì vậy, kiểm tra tính toàn vẹn là một phần của giải pháp phục hồi.

## 6. Mục tiêu và phạm vi

**Trần Văn Toàn**

> Chỉ bốn mục tiêu từ trái sang phải. Nhấn vào điều kiện để tải tiếp.

Đối tượng nhóm hướng tới là sinh viên và giảng viên chia sẻ tệp trong mạng nội bộ, hay LAN. Nhóm đặt ra bốn mục tiêu có thể kiểm tra trực tiếp. Thứ nhất, máy nhận tìm được các máy có cùng tệp. Thứ hai, máy nhận có thể yêu cầu nhiều khối cùng lúc từ các nguồn khác nhau.

Thứ ba, mỗi khối được kiểm tra khi nhận và cả tệp được kiểm tra lại sau khi ghép. Thứ tư, nếu phiên bị gián đoạn, hệ thống phải tận dụng được phần còn hợp lệ. Nếu không còn nguồn nào có phần thiếu thì máy nhận phải chờ.

Ứng dụng xử lý dữ liệu theo byte nên cách truyền không phụ thuộc vào việc đó là video hay tài liệu. Việc mở được tệp bằng phần mềm chuyên dụng là một phép kiểm tra khác.

## 7. Từ phác thảo AI đến giao diện Web

**Trần Văn Toàn**

> Chỉ thanh chọn phiên của mẫu bên trái, rồi chuyển sang sơ đồ và lưới khối của ảnh thật.

Khi phác thảo giao diện, nhóm muốn người xem nhìn vào một màn hình là biết máy nào đang gửi, đã nhận được bao nhiêu và phần nào có thể giữ lại. Bên trái là mẫu HTML có AI hỗ trợ ở bước bố trí bảng tổng quan, sơ đồ nguồn và bản đồ khối. Thanh chọn phiên và các con số ở đây dùng để minh họa ý tưởng.

Bên phải là ảnh ứng dụng đang tải trong phiên kiểm thử C. Nhóm lập trình phần xử lý bằng Java, sau đó dùng JavaScript gọi API để cập nhật trạng thái nguồn, tiến độ và từng nhóm khối. Vì thế, khi giải thích kết quả thử nghiệm, nhóm dùng ảnh bên phải. Hai ảnh không phải hai thời điểm của cùng một lần tải.

## 8. Công nghệ sử dụng

**Trần Văn Toàn**

> Chỉ lần lượt ứng dụng, Web, giao thức và công cụ phân tích.

Phần ứng dụng viết bằng Java, biên dịch theo mức Java 21. Nhóm dùng Maven để quản lý quá trình dựng chương trình và NetBeans 22 để chạy các cấu hình. Mỗi tiến trình có thể hoạt động như một nút riêng.

Trên trình duyệt, HTML tạo cấu trúc, CSS định dạng và JavaScript lấy dữ liệu từ ứng dụng. Phần mạng có ba nhiệm vụ riêng là tìm máy, trao đổi tệp và bảo vệ đường truyền. Các bạn trong nhóm sẽ giải thích từng giao thức bằng minh chứng cụ thể.

Để kiểm tra, nhóm dùng cả Wireshark và nhật ký ứng dụng. Wireshark cho thấy yêu cầu đã đi qua cổng nào. Nhật ký cho biết sau khi nhận dữ liệu, chương trình có chấp nhận khối đó hay phải thử lại.

## 9. Ba nút trong hệ thống

**Trần Văn Toàn**

> Chỉ R ở dưới, theo mũi tên GET đi lên và mũi tên trả khối đi xuống.

Trong sơ đồ này, A và B là hai nguồn, còn R là máy nhận. Một nút là một tiến trình tham gia hệ thống, có cổng và kho dữ liệu riêng. Hai nút có thể chạy trên cùng một laptop. R tìm các nút ngang hàng, lấy địa chỉ rồi chủ động gửi yêu cầu đọc dữ liệu đến từng nguồn.

Ở đây có ba con số cần phân biệt. Có hai nguồn cung cấp dữ liệu. Mỗi đợt, chương trình cho phép tối đa bốn tác vụ lấy khối song song. Còn số kết nối TCP thực tế phụ thuộc vào cách mở và dùng lại kết nối, nên không thể nhìn hai mũi tên mà kết luận chỉ có hai kết nối.

Để thấy rõ mỗi mũi tên tương ứng với thông điệp nào trên mạng, em xin mời Huy trình bày tiếp.

## 10. Từ tìm nguồn đến ghép tệp

**Dương Gia Huy**

> Bấm bước 1 và 2 ở hàng trên. Mỗi bước hiện sau một lần bấm.

Em xin trình bày theo đúng sáu bước trên sơ đồ. Ở bước một, R dùng UDP để hỏi trong mạng xem có những nguồn nào. Sau khi biết địa chỉ, bước hai là tìm mã tệp và lấy bản mô tả, gọi là manifest. Nhờ đó R biết mình cần nhận bao nhiêu khối và kiểm tra chúng bằng cách nào.

> Bấm bước 3 và 4. Chỉ điều kiện hỏi bitmap.

Ở bước ba, nếu chọn lịch ưu tiên khối hiếm, R hỏi thêm bản đồ bit để biết từng nguồn có những khối nào. Với lịch luân phiên, chương trình bỏ qua truy vấn này. Sang bước bốn, R yêu cầu các khối còn thiếu theo lịch đã chọn.

> Bấm bước 5 và 6. Chỉ chiều từ phải sang trái.

Ở bước năm, R tính mã băm của từng khối rồi so với bản mô tả. Khối sai chưa được công nhận và cần lấy lại. Cuối cùng, R ghép các khối theo đúng chỉ số rồi băm toàn tệp. Vì vậy, khối về trước chưa chắc là khối được ghi đầu tiên trong tệp hoàn chỉnh.

## 11. UDP tìm các nút trong LAN

**Dương Gia Huy**

> Chỉ hai dòng yêu cầu phía trên, bốn dòng phản hồi phía dưới và chiều đổi cổng.

UDP là giao thức gửi từng thông điệp mà không cần thiết lập kết nối trước. Khi chưa biết hết địa chỉ nguồn, máy nhận có thể phát lời hỏi trong mạng nội bộ. Đó là lý do nhóm dùng UDP cho bước tìm máy.

Trong bản bắt gói này, cổng gửi của R là 60180. Hai yêu cầu LANFILE-DISCOVER/1 đi tới cổng 19381 và 19382. Khi nguồn gửi LANFILE-NODE/1 về, cổng 60180 trở thành cổng nhận. Các cổng này thuộc riêng lượt bắt gói.

Điểm đáng chú ý là ảnh có bốn phản hồi nhưng chỉ có hai nút. R dùng một mã ngẫu nhiên gọi là nonce để ghép câu trả lời với đúng lượt hỏi, rồi dùng ID của tiến trình để gộp phản hồi trùng. UDP có thể mất gói, nên nếu lượt tìm không thấy nguồn, người dùng vẫn có thể nhập địa chỉ thủ công.

## 12. TCP thiết lập kết nối

**Dương Gia Huy**

> Lần theo ba mũi tên SYN, SYN–ACK, ACK giữa cổng 58744 và 19481.

Sau khi đã tìm được nguồn, R cần một luồng dữ liệu tin cậy và đúng thứ tự. Trong phiên này, HTTP sử dụng TCP để thực hiện việc đó. Trước khi trao đổi nội dung, hai đầu thực hiện bắt tay ba bước.

Đầu tiên, R từ cổng 58744 gửi SYN đến A ở cổng 19481 để bắt đầu kết nối và báo số thứ tự ban đầu. A trả SYN–ACK để xác nhận phía R và công bố số thứ tự của mình. R gửi ACK xác nhận lại. Đến khung số 4 mới xuất hiện yêu cầu GET.

Số thứ tự giúp theo dõi vị trí byte trong luồng. Số xác nhận báo vị trí tiếp theo phía nhận đang chờ. TCP có thể truyền lại dữ liệu bị mất trong kết nối, nhưng khi tiến trình khởi động lại, ứng dụng vẫn phải tự xác định phần tệp còn thiếu.

## 13. HTTP yêu cầu và trả dữ liệu

**Dương Gia Huy**

> Chỉ khung 4 và 8, sau đó chỉ phương thức, đường dẫn và mã phản hồi.

HTTP tổ chức việc trao đổi theo cặp yêu cầu và phản hồi. Trong khung 4, R gửi GET tới đường dẫn /peer/index để đọc danh sách mã tệp. Khung 8 trả 200 OK cùng dữ liệu. Mã 200 ở đây cho biết yêu cầu đọc danh sách đã thành công. Lúc này R vẫn chưa tải xong tệp.

Với mã tệp đã chọn, R gọi /peer/manifest để lấy mô tả. Khi cần hỏi khối có sẵn, R dùng /peer/availability. Để lấy dữ liệu thật, R gửi GET tới /peer/chunk kèm mã tệp và chỉ số khối.

Cũng cần phân biệt đường giao tiếp này với giao diện quản trị. Chẳng hạn, khi người dùng bấm Công bố tệp, trình duyệt gửi POST tới /api/share trên máy cục bộ. Đó là thao tác điều khiển ứng dụng, khác với yêu cầu lấy khối giữa hai máy.

## 14. Manifest và bản đồ khối

**Dương Gia Huy**

> Chỉ hai đường dẫn rồi đối chiếu chuỗi /w8= với 12 vị trí khối.

Ở đây có hai câu hỏi khác nhau. Câu thứ nhất là tệp đúng phải gồm những gì. Manifest trả lời bằng kích thước tệp, cách chia khối và mã băm dự kiến của từng khối. Câu thứ hai là ngay lúc này nguồn nào có thể cung cấp khối nào. Đó là thông tin availability.

Để gửi thông tin này gọn hơn, mỗi vị trí khối được biểu diễn bằng một bit. Trong ảnh, chuỗi /w8= là dữ liệu được biểu diễn bằng Base64. Giải mã ra hai byte FF và 0F. Theo thứ tự bit mà chương trình dùng, tám bit đầu và bốn bit kế tiếp đều bật, tức nguồn báo có đủ 12 khối.

Nguồn có thể dừng ngay sau lúc trả lời. Vì vậy, bản đồ bit chỉ giúp chọn nơi hỏi. R vẫn phải kiểm tra nội dung nhận về. Em xin mời Vũ giải thích bước kiểm tra đó và cách lập lịch tải.

## 15. SHA-256 kiểm tra tệp 12 MiB

**Nguyễn Dương Trường Vũ**

> Chỉ khối số 0, khung 204 và trường Content-Length trong ảnh.

Em xin bắt đầu từ một khối cụ thể. Tệp trong lượt này có dung lượng 12 MiB, chia thành 12 khối đánh số từ 0 đến 11. Ở khối số 0, trường Content-Length cho biết phần dữ liệu dài 1.048.576 byte, tức một MiB. Wireshark ghi nhận 26 đoạn TCP cho khối này. Như vậy, một khối do ứng dụng quy định có thể đi qua nhiều đoạn TCP.

Khi nhận đủ dữ liệu, R tính SHA-256 và so với mã dự kiến trong manifest. Kết quả băm dài 256 bit, tương đương 32 byte và được viết thành 64 ký tự hệ mười sáu. Nếu không khớp, R không công nhận khối đó. Sau khi ghép, R kiểm tra thêm toàn tệp.

Phép băm giúp phát hiện dữ liệu thay đổi khi có mã đối chiếu đáng tin cậy. Nó không che giấu nội dung và tự nó không xác nhận ai đã gửi tệp.

## 16. Hai cách lập lịch tải

**Nguyễn Dương Trường Vũ**

> Chỉ hai cột thuật toán. Dùng khối 0 và 1 làm ví dụ trước khi nói về đa luồng.

Khi có nhiều khối cần tải, R phải quyết định lấy khối nào trước và hỏi nguồn nào trước. Với round-robin, chương trình xoay thứ tự nguồn dựa trên chỉ số khối và vòng thử. Ví dụ với hai nguồn A, B ở vòng đầu, khối 0 ưu tiên A, khối 1 ưu tiên B. Nếu một yêu cầu lỗi, R vẫn có thể thử nguồn kế tiếp.

Với rarest-first, R hỏi bản đồ khối của các nguồn rồi ưu tiên khối có ít bản sao đã biết nhất. Nếu hai khối có cùng số bản sao, khối có chỉ số nhỏ hơn được ưu tiên. Cách này cần thêm lượt hỏi và thông tin có thể đã thay đổi khi bắt đầu tải.

Sau khi có thứ tự, chương trình chia công việc thành từng đợt tối đa bốn tác vụ song song. Ta sẽ thấy khi nguồn chỉ có một phần tệp thì việc chọn khối trước có ý nghĩa gì.

## 17. Vì sao ưu tiên khối hiếm?

**Nguyễn Dương Trường Vũ**

> Đọc chú giải xanh và cam, rồi chỉ ba nhóm cột từ trái sang phải.

Giả sử A có đủ tám khối, còn nguồn P mới có các khối từ 0 đến 3. Bốn khối từ 4 đến 7 chỉ có ở A. Nếu A dừng, R vẫn có thể lấy phần đầu từ P nhưng không lấy được phần sau. Đó là lý do nên tranh thủ lấy các khối hiếm trước.

Biểu đồ cộng số lần thử lại của ba lượt cho mỗi lịch. Khi cả hai nguồn đều đủ khối, hai cách cùng bằng 0. Khi P chỉ có một phần, lịch luân phiên vẫn hỏi P về khối 5 và 7, tổng cộng phải thử lại 6 lần. Lịch ưu tiên khối hiếm đã biết nên hỏi A và không cần thử lại ở ca này.

Ở nhóm cột cuối, khi A dừng, cả hai cách đều có 6 lần thử lại. Biết nguồn có khối ở thời điểm hỏi không bảo đảm nguồn còn hoạt động. Phép thử 8 MiB này đo số lần thử lại, chưa chứng minh lịch nào luôn nhanh hơn.

## 18. Hai nguồn cùng cấp dữ liệu

**Nguyễn Dương Trường Vũ**

> Chỉ cổng A, B trong bảng gói tin và hai nửa biểu đồ tròn của lượt M.

Để kiểm tra hai nguồn có thật sự cùng cấp dữ liệu hay chỉ xuất hiện trong danh sách, nhóm đối chiếu thời điểm yêu cầu với số khối hợp lệ cuối phiên. Trong lượt M, A dùng cổng 19481, B dùng cổng 19482.

Khoảng trao đổi với A từ khung 50 đến 204, còn với B từ 61 đến 154. Hai khoảng này giao nhau. Ảnh đang lọc các yêu cầu GET nên chỉ đếm các dòng trên ảnh thì chưa biết mỗi nguồn đã cấp thành công bao nhiêu dữ liệu.

Biểu đồ bên dưới cho biết A và B mỗi bên cấp sáu khối hợp lệ, tương đương 6 MiB và chiếm một nửa tệp. Đây là phân bố quan sát được trong lượt M. Khi một nguồn ngừng phục vụ, tỷ lệ đóng góp có thể thay đổi.

## 19. B tiếp tục cấp khối khi A dừng

**Nguyễn Dương Trường Vũ**

> Chuyển sang lượt F. Chỉ lỗi ở cổng 19481 rồi chỉ yêu cầu 287 và phản hồi 357.

Đến đây nhóm chuyển sang lượt F, một lần thử khác có chủ động gây gián đoạn. Lúc 11 giờ 13 phút 05 giây, nhóm dừng tiến trình nguồn A. R vẫn còn phần dữ liệu chưa nhận đủ, trong đó có khối số 5.

Sau khi yêu cầu tới A thất bại, R thử hỏi B cho cùng khối đó. Ở khung 287, R gửi GET tới cổng 19482 của B. Khung 357 là phản hồi. Đối chiếu nhật ký ở R, nhóm xác nhận B đã cung cấp khối số 5.

Thao tác thử nguồn tiếp theo sau lỗi được gọi là failover. Bộ đếm tăng lúc chương trình thử nguồn kế, kể cả khi nguồn kế cũng không trả lời. Để biết khối thực sự đã về, nhóm phải xem thêm kết quả kiểm tra ở máy nhận.

## 20. WAITING và cơ chế thử lại

**Nguyễn Dương Trường Vũ**

> Chỉ các đợt SYN và RST, sau đó lần lượt chỉ 6/12, 9 → 17 và khoảng 2 giây.

Khi cả A và B đều ngừng phục vụ, đổi nguồn không còn đủ để giải quyết vấn đề. Máy nhận chuyển sang WAITING. Sáu khối đã xác minh vẫn được giữ lại, nên tiến độ đứng ở sáu trên mười hai thay vì trở về không.

Trong lúc đó, R vẫn thử kết nối lại theo từng vòng, ở đây cách nhau khoảng hai giây. Trên Wireshark có thể thấy các đợt yêu cầu kết nối và phản hồi đặt lại kết nối. Vì nhóm biết lúc nào mình dừng tiến trình nên mới liên hệ được hai sự kiện này. Chỉ một gói RST không cho biết toàn bộ nguyên nhân.

Bộ đếm Retry tăng từ 9 lên 17, tức thêm tám lượt yêu cầu lại những chỉ số đã từng thử. Điều này giải thích vì sao số lần thử tăng trong khi số khối hợp lệ chưa tăng.

## 21. R tự tải tiếp khi B trở lại

**Nguyễn Dương Trường Vũ**

> Chỉ mốc B hoạt động lại, trường index=8 và mũi tên từ 6/12 sang 7/12.

Lúc 11 giờ 13 phút 19 giây, nhóm bật lại B và giữ nguyên tiến trình R. Vì R vẫn đang ở vòng thử lại, ngay khi B phục vụ được dữ liệu, yêu cầu có thể thành công mà người dùng không phải bấm nút.

Cụ thể, khung 424 là yêu cầu lấy khối số 8. Phản hồi tương ứng xuất hiện ở khung 551. Sau khi kiểm tra khối, R nâng tiến độ từ sáu lên bảy khối hợp lệ.

Có một chi tiết dễ nhầm là tại sao mới có bảy khối mà lại lấy khối số 8. Số 8 là vị trí của khối trong tệp, còn số 7 là tổng số vị trí đã hợp lệ. Do tải song song, thứ tự hoàn thành không nhất thiết trùng thứ tự ghép tệp.

## 22. Mở lại phiên từ checkpoint

**Nguyễn Dương Trường Vũ**

> Đếm bảy ô đã giữ, năm ô thiếu và chỉ khung 758 yêu cầu khối 11.

Bây giờ giả sử chính R cũng dừng. Khi đó vòng thử lại cũ đã kết thúc. Chương trình cần checkpoint, tức phần trạng thái được lưu để có thể mở lại phiên. Lúc chạy lại, R kiểm tra các khối trên đĩa theo kích thước và mã băm dự kiến.

Trong ảnh, bảy khối vẫn hợp lệ. R chỉ cần tải bù các vị trí 6, 7, 9, 10 và 11. Khung 758 minh họa yêu cầu lấy khối 11. Phiên mở lại ở trạng thái PAUSED, nên người dùng nhấn Tiếp tục để lấy phần còn thiếu.

Đây là điểm khác biệt với slide trước. R còn chạy thì có thể tự thử lại. Khi R đã khởi động lại, hệ thống phục hồi công việc ở tầng ứng dụng, chứ không nối lại kết nối TCP cũ. Em xin mời Tú trình bày cách bảo vệ đường truyền và các thử nghiệm trên tệp lớn hơn.

## 23. HTTPS bảo vệ nội dung HTTP

**Nguyễn Chí Tú**

> So sánh hai cột HTTP 19581 và HTTPS 19582. Chỉ GET và Application Data.

Em xin bắt đầu bằng câu hỏi sau. Nếu một người quan sát đường truyền, họ đọc được những gì khi R yêu cầu một khối? Ở bên trái, nhóm dùng HTTP qua cổng 19581. Wireshark đọc được phương thức GET và đường dẫn, nên có thể nhận ra đâu là yêu cầu danh mục, đâu là yêu cầu lấy dữ liệu.

Bên phải là HTTPS qua cổng 19582. HTTPS sử dụng TLS để bảo vệ trao đổi HTTP giữa hai đầu kết nối. Khi không có khóa phiên để giải mã, Wireshark vẫn nhìn thấy các bản ghi dữ liệu ứng dụng nhưng không đọc được đường dẫn bên trong.

Cụ thể, nhóm đọc được tám GET ở bản thu HTTP và không đọc được GET nào ở bản thu HTTPS. Số không này nói về khả năng quan sát nội dung, không có nghĩa máy nhận không gửi yêu cầu.

## 24. TLS 1.3 được chọn như thế nào?

**Nguyễn Chí Tú**

> Chỉ ClientHello, ServerHello, rồi chuyển xuống Supported Versions và Cipher Suite.

Để thiết lập kênh bảo mật, phía khách gửi ClientHello, đề xuất các phiên bản TLS và bộ mật mã mà mình hỗ trợ. Máy chủ trả ServerHello để thông báo lựa chọn. Hai bên còn phải hoàn tất các bước xác thực và thiết lập khóa trước khi trao đổi dữ liệu ứng dụng một cách an toàn.

Trên ảnh có hai giá trị dễ gây nhầm. Trường cũ legacy_version mang giá trị 0x0303 để giữ tương thích. Muốn xác định phiên bản đã chọn, ta đọc Supported Versions của ServerHello. Giá trị 0x0304 cho biết phiên này dùng TLS 1.3.

Bộ mật mã được chọn là TLS_AES_256_GCM_SHA384. AES-GCM bảo vệ nội dung và giúp phát hiện bản ghi bị sửa. SHA-384 trong tên bộ mật mã phục vụ TLS. Ứng dụng vẫn dùng SHA-256 để kiểm tra khối và tệp sau khi nhận.

## 25. mTLS xác thực cả hai phía

**Nguyễn Chí Tú**

> Đi lần lượt qua ca thiếu chứng thư, ca hợp lệ và kết quả truyền năm khối.

Ở cấu hình HTTPS thông thường của nhóm, phía khách kiểm tra chứng thư máy chủ để biết mình đang kết nối tới máy chủ được tin cậy. Với mTLS, tức TLS xác thực hai chiều, máy chủ còn yêu cầu phía khách xuất trình chứng thư hợp lệ và chứng minh mình có khóa riêng tương ứng.

Nhóm kiểm tra bằng hai tình huống đối chứng. Khi khách không cung cấp chứng thư bắt buộc, chương trình khách không nhận được phản hồi HTTP. Khi dùng chứng thư hợp lệ, khách nhận HTTP 200. Trong phiên truyền bằng Java, R nhận đủ năm khối và mã băm toàn tệp khớp.

Nếu chỉ nhìn ServerHello, ta mới biết máy chủ đã chọn thông số bắt tay. Để kết luận về xác thực hai chiều, nhóm cần cả kết quả khi thiếu chứng thư và kết quả khi cung cấp đúng chứng thư.

## 26. NetBeans F6 trên một laptop

**Nguyễn Chí Tú**

> Chỉ A 8081, B 8082, R 8083 và giới hạn tốc độ trong cấu hình F6.

Từ phần giao thức, em chuyển sang cách nhóm kiểm tra toàn bộ hệ thống. Trước tiên nhóm dùng NetBeans, chọn từng cấu hình rồi nhấn F6 để chạy ba tiến trình trên một laptop. A dùng cổng 8081, B dùng 8082 và R dùng 8083. Các tiến trình có kho riêng nhưng cùng dùng tài nguyên máy.

Nhóm công bố hai bản cùng nội dung trên A và B. Trên R, nhóm tìm nút, lưu địa chỉ, tìm tệp rồi kiểm tra có hai nguồn cho cùng mã tệp. Phiên này dùng cách chọn nguồn luân phiên và giới hạn tổng tốc độ tải ở R là 512 KiB mỗi giây.

Đây là thử nghiệm loopback, nghĩa là lưu lượng quay về chính máy đang chạy. Cách bố trí này giúp dừng từng tiến trình riêng lẻ, nhưng chưa kiểm tra được đường truyền giữa hai laptop.

## 27. Mất cả hai nguồn trong phiên C

**Nguyễn Chí Tú**

> Nói rõ đây là phiên C trước khi chỉ cổng 18083, cảnh báo cam và số 28/128.

Để minh họa đúng lúc chương trình chuyển sang chờ, nhóm dùng ảnh của một lượt kiểm thử tự động riêng, gọi là phiên C. Có thể phân biệt qua bộ cổng 18081 đến 18083. Đây không phải ảnh đang tải dở của lượt F6 vừa giới thiệu.

Trên màn hình, R đã xác minh và giữ được 28 trong tổng số 128 khối. Như vậy còn thiếu 100 khối. Khi cả hai nguồn ngừng phục vụ, trạng thái chuyển sang WAITING. Phần dữ liệu hợp lệ vẫn còn và R tiếp tục thử lại.

Con số 28 chỉ thuộc về phiên C. Sau đây em quay lại phiên B chạy bằng F6. Phiên B có mốc phục hồi riêng là 52 khối.

## 28. R xác minh lại 52 khối

**Nguyễn Chí Tú**

> Chỉ tên LuyenTap-128MiB.bin, trạng thái PAUSED, vùng màu ngọc và nút Tiếp tục.

Đây là ảnh sau khi máy nhận R của phiên F6 được khởi động lại. Nhóm chọn đúng tệp LuyenTap-128MiB.bin để xem phần công việc đã lưu. Các ô màu ngọc biểu thị khối mà R vừa kiểm tra lại trên ổ đĩa.

R xác nhận được 52 khối hợp lệ, gồm 14 khối do A cấp và 38 khối do B cấp trước khi R dừng. Như vậy, ngay khi mở lại, khoảng 40% dữ liệu đã có sẵn mà chưa cần tải lại từ mạng. Số khối còn thiếu là 128 trừ 52, bằng 76.

Ở đây bằng chứng phục hồi nằm ở số khối đọc lại từ đĩa. Chỉ thấy chữ PAUSED thì chưa đủ. Để kiểm tra khả năng hoàn thành với một nguồn, nhóm giữ A ở trạng thái dừng, bật B và nhấn Tiếp tục trên R.

## 29. B cấp thêm 76 khối

**Nguyễn Chí Tú**

> Chỉ riêng số khối từ mạng và từ đĩa, sau đó chỉ tổng đóng góp A, B.

Sau khi tiếp tục, B cung cấp toàn bộ 76 khối còn thiếu. R ghép các khối theo thứ tự và xác minh SHA-256 toàn tệp trước khi báo COMPLETED. Kết quả cuối cùng là 128 trên 128 khối, tương ứng 128 MiB.

Trên màn hình có hai cách đếm cùng một tệp. Nếu tính theo thời điểm phục hồi, ta có 52 khối trên đĩa và 76 khối nhận thêm từ mạng. Nếu tính theo nguồn, A vẫn là 14, còn B từ 38 tăng thêm 76 thành 114. Cả hai phép cộng đều cho 128.

Vì thế không cộng thêm 52 vào tổng của A và B. Hai con số 218 và 134 ở đây lại mô tả các lần yêu cầu trong quá trình tải. Em xin giải thích riêng ở slide tiếp theo.

## 30. Phiên F6 có ba mã băm trùng nhau

**Nguyễn Chí Tú**

> Chỉ dấu tích, mã băm bắt đầu bằng eddd6e95, rồi đọc ba ô thống kê từ trái sang phải.

Để kiểm tra độc lập phiên F6, nhóm tính mã băm trên hai bản nguồn và tệp đã ghép ở R. Cả ba đều dài 134.217.728 byte và có cùng mã SHA-256. Cùng dung lượng thôi chưa đủ, vì chỉ cần thay một byte thì kích thước có thể vẫn giữ nguyên.

Ở hàng dưới, failedRequests bằng 218 là số yêu cầu thất bại. retryRequests cũng bằng 218, nhưng đếm những lần hỏi lại một chỉ số khối đã từng thử. Ví dụ, lần hỏi đầu bị lỗi được tính là một lỗi. Lần hỏi lại dù thành công vẫn là một lần thử lại.

Failover bằng 134 là số lượt thử nguồn kế tiếp sau lỗi cho cùng khối. Một lần đổi nguồn có thể đồng thời là lần thử lại. Vì vậy không cộng ba bộ đếm và cũng không xem 134 là số lần chuyển thành công.

## 31. Hai máy Windows, ba tiến trình

**Nguyễn Chí Tú**

> Chỉ đường phân cách giữa hai máy và đọc địa chỉ LAN của từng phía.

Ngày 16 tháng 12, nhóm chuyển từ một laptop sang hai máy Windows chạy Portable V1. Lần này nhóm dùng tệp LAN-Test-128MiB.bin, khác tệp luyện tập ở phiên F6. Dữ liệu truyền qua HTTP trong mạng nội bộ.

Máy thứ nhất có địa chỉ [IP máy gửi], chạy A ở cổng 8081 và B ở cổng 8082. Máy thứ hai có địa chỉ [IP máy nhận], chạy R ở cổng 8083. Nếu thấy 127.0.0.1 trên trình duyệt của R thì đó là địa chỉ quản trị cục bộ. Yêu cầu lấy khối vẫn đi tới địa chỉ LAN của máy gửi.

Như vậy có ba tiến trình trên hai máy. A và B là hai nguồn phục vụ riêng, nhưng dùng chung card mạng và nguồn điện. Nếu cả máy gửi tắt thì hai nguồn đều không thể trả dữ liệu.

## 32. Phục hồi trên LAN vật lý

**Nguyễn Chí Tú**

> So sánh ảnh WAITING bên trái với RECOVERY bên phải. Chỉ phép cộng ở dưới.

Hai ảnh này thuộc cùng lượt thử qua LAN. Bên trái, khi cả hai tiến trình nguồn dừng, máy nhận đang chờ với 52 khối đã lưu. Bên phải, sau khi mở lại R, hệ thống đọc từ đĩa và xác minh được đúng 52 khối. So hai mốc này cho thấy phần hợp lệ vẫn dùng được sau khi khởi động lại.

Nhóm bật lại B để tải tiếp. Ở một mốc trung gian, R có 86 khối, gồm 52 khối từ đĩa và 34 khối mới. Khi hoàn tất, B đã cấp thêm 76 khối. Tính cả phiên, A cấp 14 và B cấp 114.

Ứng dụng báo SHA-256 hợp lệ và ảnh thư mục nhận cho thấy tệp đã được lưu. Với phiên LAN này, nhóm chưa có bộ ba mã băm độc lập như ở F6, nên em chỉ kết luận theo bằng chứng của chính phiên LAN.

## 33. So sánh các môi trường kiểm thử

**Nguyễn Chí Tú**

> Đọc hai cột đầu theo hàng. Tách riêng cột 10 JVM và giải thích dấu gạch ngang.

Nhìn hai cột đầu, F6 chạy trên một máy còn Portable V1 chạy trên hai máy. Mỗi lượt đều có hai tiến trình nguồn và một tiến trình nhận. Dù dùng tệp khác nhau, cả hai cùng giữ 52 khối, nhận thêm 76 và kết thúc với A cấp 14, B cấp 114.

Thời gian hoạt động của F6 là 310,1 giây, với 218 lượt thử lại và 134 lượt thử nguồn kế. LAN là 382,7 giây, tương ứng 186 và 118 lượt. Hai lần dừng và bật nguồn có thời điểm, thời lượng khác nhau. Vì vậy, nhóm không dùng chênh lệch thời gian này để xếp hạng tốc độ mạng.

Cột cuối là bài thử đồng thời trên một laptop. Mười máy ảo Java gồm năm tiến trình nguồn và năm tiến trình nhận. Dấu gạch ngang nghĩa là chỉ số không áp dụng cho phép so sánh này, chứ không phải kết quả bằng không.

## 34. Portable V2 chọn tệp trực tiếp

**Nguyễn Chí Tú**

> Chỉ ba bước Chọn tệp, Kiểm tra, Công bố. Chọn một lời chuyển ở cuối trang.

Qua quá trình sử dụng, nhóm thấy nhập đường dẫn thủ công dễ nhầm khi tên tệp dài hoặc có dấu. Ở Portable V2, người dùng có thể mở hộp thoại Windows để chọn tệp, xem lại tên và dung lượng, chọn lại hoặc hủy. Cách nhập đường dẫn cũ vẫn được giữ.

Khi vừa chọn xong, tệp chưa được công bố. Chỉ khi người dùng xác nhận, nguồn mới chia sẻ từ vị trí gốc. Nhóm đã thử thao tác với MP4, PNG, PDF và ZIP. Kết quả 411 trên 411 là số điều kiện kiểm tra tự động đạt, không phải 411 lần truyền qua mạng vật lý.

Phần LAN hai máy mà em vừa trình bày thuộc V1. V2 hiện mới được kiểm tra trên một laptop. Tiếp theo, nhóm em xin minh họa cách người dùng quan sát quá trình chờ và phục hồi.

> Nếu chiếu video

Em xin mời thầy cô xem lại phiên LAN V1 qua các ảnh thực nghiệm của nhóm. Xin chú ý số khối trước và sau khi mở lại máy nhận.

> Nếu thao tác trực tiếp

Em mời anh Toàn mở giao diện máy nhận. Nhóm em sẽ lần lượt cho thấy hai nguồn, trạng thái chờ và cách tải tiếp sau khi mở lại phiên.

> Nếu chuyển thẳng sang kết luận

Từ các ảnh thực nghiệm vừa trình bày, em xin trở lại câu hỏi nhóm đã đặt ra ở đầu bài.

## 35. Kết luận

**Nguyễn Chí Tú**

> Quay lại câu hỏi mở đầu. Tú nói luôn phần kết, không giao lời lại cho Toàn.

Trở lại câu hỏi đầu bài, khi mất kết nối, máy nhận có phải tải lại tệp từ đầu hay không? Kết quả của nhóm là không, với điều kiện các khối đã lưu còn hợp lệ và có nguồn cung cấp được phần còn thiếu.

Trong phiên Portable V1 trên hai laptop, R giữ được 52 khối sau khi mở lại, chỉ tải thêm 76 khối và ứng dụng xác nhận SHA-256 hợp lệ. Kết quả đó cho thấy máy nhận có thể tận dụng phần đã tải ngay cả khi nguồn ban đầu chưa trở lại.

Giới hạn hiện nay là hai nguồn vẫn nằm trên cùng một máy. Bước tiếp theo của nhóm là tách A, B và R lên ba máy độc lập, thử V2 qua LAN và kiểm tra tình huống mất điện. Nhóm em xin cảm ơn thầy cô và các bạn đã lắng nghe. Chúng em xin nhận câu hỏi.

## 36. Phụ lục A • 10 JVM trên một laptop

**Nguyễn Dương Trường Vũ**

> Nếu được hỏi về tải đồng thời, đọc cột R1 từ trên xuống rồi đối chiếu tổng năm cột.

Trong bài T08, nhóm chạy mười tiến trình Java trên cùng một laptop. Năm tiến trình nguồn gửi cho năm tiến trình nhận qua địa chỉ vòng về 127.0.0.1. Mỗi cột đại diện cho một máy nhận. Cộng các khối từ A đến E trong một cột sẽ được tám khối, mỗi khối một MiB.

Như vậy tổng dữ liệu của năm máy nhận là 40 MiB. Trong khoảng 1,663 giây, thông lượng cộng gộp được ghi nhận là 24,057 MiB mỗi giây. Tại đỉnh lấy mẫu có 25 kết nối TCP. Đây là số quan sát ở thời điểm lấy mẫu.

Giới hạn đặt cho mỗi R là 8 MiB mỗi giây, còn giá trị thực đo từng R từ 4,811 đến 5,133 MiB mỗi giây. Không thể lấy tốc độ gộp gán cho một máy nhận, hay suy ra mười máy vật lý cũng sẽ đạt kết quả như vậy.

## 37. Phụ lục B • 25 kịch bản kiểm thử

**Nguyễn Dương Trường Vũ**

> Nếu được hỏi về tệp hỏng, chỉ hai phép can thiệp trên bản thử và kết quả tải bù.

Nhóm chia 25 kịch bản thành tám ca truyền đồng thời, mười một ca dừng và phục hồi, sáu ca kiểm tra toàn vẹn và nhiều tệp. Một kịch bản có thể tạo nhiều đầu ra, nên số tệp kiểm tra lớn hơn số kịch bản.

Để xem chương trình có tin nhầm dữ liệu cũ không, nhóm thay một byte trong một khối trên bản thử. Số khối hợp lệ giảm từ ba xuống hai. Ở một bản khác, nhóm xóa một khối, số hợp lệ giảm từ hai xuống một. Cả hai bản sau đó đều tải bù đến đủ tám khối và khớp mã băm.

Con số 44 gồm 43 đầu ra của ma trận và một tệp thử qua HTTPS. Cả 44 đều khớp SHA-256. Mốc 352 là các điều kiện hồi quy ở đợt trước. V2 bổ sung 59 điều kiện thành 411. Đây là các cách đếm riêng.

## 38. Phụ lục C • Hai lượt truyền 12 MiB

**Nguyễn Dương Trường Vũ**

> Nếu được hỏi thuật toán nào nhanh hơn, chỉ hai mức giới hạn trước khi đọc thời gian.

Hai lượt này cùng truyền tệp 12 MiB nhưng được thiết kế để trả lời hai câu hỏi khác nhau. Lượt M kiểm tra việc hai nguồn cùng cung cấp dữ liệu khi ổn định. Nhóm dùng lịch ưu tiên khối hiếm, giới hạn 1.536 KiB mỗi giây. A và B mỗi bên cấp sáu khối, thời gian hoạt động là 8,969 giây.

Lượt F chủ động gây lỗi để kiểm tra khả năng tiếp tục tải. Lượt này dùng lịch luân phiên và giới hạn 384 KiB mỗi giây. A cấp hai khối, B cấp mười khối, thời gian hoạt động là 47,671 giây. Cả hai lượt đều hoàn tất và khớp mã băm gốc.

Vì giới hạn tốc độ khác nhau bốn lần và chỉ lượt F có gây lỗi, chênh lệch thời gian không thể quy riêng cho thuật toán. Muốn so sánh công bằng, nhóm cần giữ cùng điều kiện, thay mỗi cách lập lịch và lặp lại nhiều lần.

## Demo trực tiếp   /   Lời dẫn theo thao tác

Dùng khi được phép chạy thử sau slide 34. Đọc số trên màn hình hiện tại. Nếu hiện tượng chưa xảy ra, chưa kết luận.

> Toàn   /   Mở đúng tệp và hai nguồn

Trên máy nhận, em chọn tệp mà hai nguồn cùng công bố. Thầy cô có thể thấy hai địa chỉ cùng gắn với một mã tệp. Em bắt đầu tải. Nhóm sẽ theo dõi số khối hợp lệ và phần đóng góp của từng nguồn.

> Huy   /   Dừng A, sau đó dừng B

Khi A dừng, chúng ta quan sát xem số khối B cung cấp có tiếp tục tăng không. Bây giờ nhóm dừng cả B. Khi màn hình chuyển sang WAITING, xin thầy cô lưu ý số khối đã xác minh. Nhóm sẽ dùng chính con số này để đối chiếu sau khi mở lại R.

> Vũ   /   Mở lại R và kiểm tra ổ đĩa

Em mở lại đúng phiên vừa rồi. Phần màu ngọc cho biết các khối đã được đọc và xác minh lại trên đĩa. Ta so số này với mốc trước khi dừng. Tiếp theo, nhóm chỉ bật lại B và nhấn Tiếp tục để lấy phần còn thiếu.

> Tú   /   Đối chiếu rồi trở về slide 35

Khi phiên hoàn tất, em kiểm tra ba điểm. Tổng khối hợp lệ đã đủ chưa, hai nguồn đã cấp bao nhiêu và ứng dụng báo kết quả kiểm tra mã băm như thế nào? Từ đây, em xin trình bày kết luận của nhóm.

> Nếu không kịp chờ hoàn tất

Phiên đang chạy chưa hoàn thành. Để minh họa bước kiểm tra cuối, em xin chuyển sang kết quả đã ghi của lần thử trên hai laptop. Các số sau đây thuộc lần thử trước.
