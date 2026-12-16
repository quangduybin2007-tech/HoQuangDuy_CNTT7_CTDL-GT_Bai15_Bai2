# IT301 – Session 13 – Bài 14: Ghép chuyến đi chung

Tài liệu tham khảo học tập theo đặc tả. Đề quy định AI-0 nên người học phải tự viết bài nộp. Không tải được starter-kit và bộ test chính thức từ GitHub; mã, hàm route_of và bộ test trong gói là bản triển khai độc lập theo SRS. Tám yêu cầu demo được dựng lại để in đúng các dòng đề cung cấp, không khẳng định đây là dữ liệu gốc.

## 1. Input/Output

| Hàm | Input | Output bình thường | Các bẫy |
|---|---|---|---|
| route_of(pickup, destination) | pickup và destination: str | tuple[str,str] (điểm đón, điểm đến) sau strip().upper() | Viết thường, khoảng trắng ngoài được chuẩn hóa; không đổi chiều của tuple |
| match_v1(requests) | list[tuple[str,str,str]], mỗi yêu cầu là (mã khách, điểm đón, điểm đến) | tuple (pairs, waiting); pairs: list[tuple[str,str]], waiting: list[str] theo thứ tự đặt | Chiều ngược không ghép; cùng tuyến khác kiểu vẫn ghép; khách gửi lại cùng tuyến bị bỏ qua; rỗng trả ([], []); dữ liệu rất lớn có thể chậm |
| match_v2(requests) | Giống match_v1 | Cùng kết quả với match_v1 | Đủ 5 bẫy, dùng dict để xử lý nhanh dữ liệu lớn |
| match_lines(requests) | Giống match_v1 | list[str], một dòng cho mỗi cặp đã ghép, cuối cùng dòng Còn chờ | Không còn khách chờ: "Còn chờ: không có", kể cả requests rỗng |

Giả định đầu vào đúng kiểu dữ liệu đã nêu. Chỉ điểm đón và điểm đến được chuẩn hóa; mã khách không đổi vì đề không yêu cầu chuẩn hóa mã khách. Không sửa list đầu vào. Một khách đang chờ ở hai tuyến khác nhau có thể xuất hiện hai lần trong waiting vì đề chỉ bỏ qua yêu cầu trùng trên chính tuyến đang chờ, không đặt thêm ràng buộc toàn cục.

## 2. Đề xuất hai giải pháp

### Giải pháp 1 – Duyệt list

Dùng list waiting chứa các tuple (route, customer) theo đúng thứ tự đặt của những khách còn chờ. Khi có yêu cầu, duyệt tuyến từ đầu đến cuối để tìm tuyến trùng; nếu trùng khách thì bỏ qua, nếu khác khách thì tạo cặp và xóa người đang chờ. Nếu không tìm được tuyến, thêm khách mới vào cuối list.

Ví dụ KH01 đặt Mỹ Đình -> Nội Bài, list chờ chứa (('MỸ ĐÌNH','NỘI BÀI'), 'KH01'). KH03 đặt mỹ đình -> nội bài, tuyến chuẩn hóa trùng nên ghép KH01 + KH03 và xóa phần tử chờ. KH04 đi Nội Bài -> Mỹ Đình là tuple đảo chiều, không trùng tuyến này.

Mã giả:

    pairs = []
    waiting = []
    FOR (customer, pickup, destination) IN requests:
        route = route_of(pickup, destination)
        FOR index, (waiting_route, waiting_customer) IN waiting:
            IF waiting_route == route:
                IF waiting_customer != customer:
                    thêm (waiting_customer, customer) vào pairs
                    xóa waiting[index]
                BREAK
        IF không tìm thấy tuyến:
            thêm (route, customer) vào cuối waiting
    RETURN pairs, danh sách mã khách trong waiting

### Giải pháp 2 – Dictionary (bảng băm)

Dùng dict waiting ánh xạ route -> customer. Mỗi tuyến chỉ có tối đa một khách đang chờ, nên tra cứu bằng get(route) trung bình O(1); nếu khách trùng thì không thay đổi, khác khách thì ghép và del waiting[route]. Dict Python bảo toàn thứ tự chèn, vì vậy list(waiting.values()) trả đúng thứ tự các khách đang chờ hiện tại, kể cả khi một tuyến đã ghép xong rồi được chèn lại.

Ví dụ waiting[('MỸ ĐÌNH','NỘI BÀI')] = 'KH01'. KH03 gọi get với tuple tuyến chuẩn hóa, lấy được KH01 ngay và ghép; khóa ('NỘI BÀI','MỸ ĐÌNH') của KH04 khác khóa ban đầu, nên không bị ghép nhầm chiều.

Mã giả:

    pairs = []
    waiting = {}
    FOR (customer, pickup, destination) IN requests:
        route = route_of(pickup, destination)
        waiting_customer = waiting.get(route)
        IF waiting_customer is None:
            waiting[route] = customer
        ELSE IF waiting_customer != customer:
            thêm (waiting_customer, customer) vào pairs
            xóa khóa route khỏi waiting
    RETURN pairs, list(waiting.values())

Giải thích tuple là khóa hashable khi chứa hai chuỗi; list có thể thay đổi nên không hashable. Không sắp xếp hai điểm của tuple vì vị trí thứ nhất là điểm đón, vị trí thứ hai là điểm đến.

### Tính đúng và thứ tự

Sau mỗi lượt cả hai cấu trúc lưu cùng một khách cho mỗi tuyến đang chờ và cùng thứ tự chèn còn hiệu lực. Nếu chưa có tuyến thì cả hai thêm ở cuối; khách trùng không làm thay đổi thứ tự; khi ghép thì cả hai xóa tuyến và thêm cặp vào cuối pairs. Do đó, theo quy nạp qua n lượt yêu cầu, pairs và waiting giống nhau. Đặc biệt, tuyến đã xóa khi ghép nếu xuất hiện lại sẽ đứng cuối thứ tự chờ.

## 3. Chạy tay tám yêu cầu

Quy ước A = Mỹ Đình -> Nội Bài; B = Cầu Giấy -> Hoàn Kiếm; C = Nội Bài -> Mỹ Đình; D = Giáp Bát -> Hà Đông; E = Long Biên -> Đông Anh. Tất cả tên điểm lấy sau chuẩn hóa. P1 = (KH01, KH03), P2 = (KH02, KH05). Kịch bản tham khảo khớp đầu ra của đề.

| Lượt | Yêu cầu (mã, tuyến) | Kết quả xử lý |
|---:|---|---|
| 1 | KH01, A | Thêm KH01 |
| 2 | KH02, B | Thêm KH02 |
| 3 | KH03, A (mỹ đình, nội bài) | Ghép KH01 + KH03 |
| 4 | KH04, C | Chiều ngược: thêm KH04 |
| 5 | KH05, B (cầu giấy, hoàn kiếm) | Ghép KH02 + KH05 |
| 6 | KH06, D | Thêm KH06 |
| 7 | KH06, D (viết thường, thừa khoảng trắng) | Khách trùng: bỏ qua |
| 8 | KH07, E | Thêm KH07 |

### V1: list – so sánh tuyến bằng ==

| Lượt | waiting sau xử lý | pairs sau xử lý | Số so sánh tuyến ở lượt này |
|---:|---|---|---:|
| 0 | [] | [] | 0 |
| 1 | [(A,KH01)] | [] | 0 |
| 2 | [(A,KH01),(B,KH02)] | [] | 1 |
| 3 | [(B,KH02)] | [P1] | 1 |
| 4 | [(B,KH02),(C,KH04)] | [P1] | 1 |
| 5 | [(C,KH04)] | [P1,P2] | 1 |
| 6 | [(C,KH04),(D,KH06)] | [P1,P2] | 1 |
| 7 | [(C,KH04),(D,KH06)] | [P1,P2] | 2 |
| 8 | [(C,KH04),(D,KH06),(E,KH07)] | [P1,P2] | 2 |
| Tổng | | | 9 |

Lượt 7, tuyến C không trùng D rồi mới so sánh D với D. Mã khách cũng trùng nên không ghép, không xóa và không thêm KH06 mới.

### V2: dict – tra cứu khóa route

| Lượt | waiting sau xử lý (thứ tự chèn) | pairs sau xử lý | Lượt get | So sánh bằng nhau của khóa (đo) |
|---:|---|---|---:|---:|
| 0 | {} | [] | 0 | 0 |
| 1 | {A:KH01} | [] | 1 | 0 |
| 2 | {A:KH01,B:KH02} | [] | 1 | 0 |
| 3 | {B:KH02} | [P1] | 1 | 2 |
| 4 | {B:KH02,C:KH04} | [P1] | 1 | 0 |
| 5 | {C:KH04} | [P1,P2] | 1 | 2 |
| 6 | {C:KH04,D:KH06} | [P1,P2] | 1 | 0 |
| 7 | {C:KH04,D:KH06} | [P1,P2] | 1 | 1 |
| 8 | {C:KH04,D:KH06,E:KH07} | [P1,P2] | 1 | 0 |
| Tổng | | | 8 | 5 |

Các lượt 3 và 5 so sánh bằng nhau của khóa khi get và khi del; lượt 7 chỉ get. Các giá trị đếm được kiểm chứng bằng phiên bản dùng lớp CountedRoute kế thừa tuple, ghi nhận mỗi lần __eq__ của khóa được gọi. Không bao gồm phép băm, thăm dò ô nhớ hay phép so sánh mã khách. Nếu va chạm hash khác thì số lần kiểm tra bằng nhau có thể thay đổi giữa môi trường; số lần get vẫn là 8.

Kết quả chung:

    pairs = [('KH01', 'KH03'), ('KH02', 'KH05')]
    waiting = ['KH04', 'KH06', 'KH07']

## 4. Độ phức tạp

Gọi n là số yêu cầu, w là số tuyến đang chờ tối đa trong quá trình chạy. Giả sử tên điểm/mã khách ngắn, chi phí chuẩn hóa và băm khóa cố định.

- V1: mỗi lượt có thể so sánh với w tuyến, O(w); xóa trong list cũng có thể dịch w-1 tham chiếu. Khi tất cả n tuyến khác nhau, w tăng từ 0 đến n và tổng số so sánh là n(n-1)/2, do đó O(n²) xấu nhất. Bộ nhớ phụ O(w) ngoài list cặp đầu ra; tính cả pairs và waiting trả về: O(n).
- V2: get, gán và del trên dict trung bình O(1); một lần duyệt n yêu cầu, chuyển values thành list O(w). Tổng trung bình O(n), bộ nhớ phụ O(w), tính cả kết quả O(n). Va chạm hash bệnh lý có thể dẫn đến O(n²) xấu nhất; không tuyên bố O(1) trong mọi trường hợp.
- route_of: O(1) nếu mã ngắn cố định, hoặc O(L) với tổng độ dài hai tên điểm L; bộ nhớ O(L) cho hai chuỗi đã chuẩn hóa.
- match_lines: gọi V2 O(n) trung bình và định dạng các cặp, nối các mã khách còn chờ; O(n) nếu mã khách ngắn, hoặc cộng độ dài văn bản kết quả. Bộ nhớ O(n) tính cả đầu ra.

Nếu tên điểm có độ dài không cố định, việc chuẩn hóa/băm cần tính thêm tổng độ dài chuỗi, còn phép so sánh tuyến V1 có thể phụ thuộc độ dài tên điểm.

## 5. Đo hiệu năng với timeit

Dữ liệu đo: n yêu cầu trên n tuyến khác nhau, không ai được ghép. Dựng list đầu vào trước khi đo. Dùng timeit.repeat(number=1, repeat=3), lấy trung vị 3 lần và nhân 1000 để đổi giây sang ms. Đo trực tiếp hàm gốc không thêm bộ đếm vào đoạn đo. Sau đó chạy phiên bản có biến đếm để thống kê riêng: V1 tăng count trước mỗi so sánh tuyến; V2 dùng CountedRoute.__eq__ và bộ đếm số lượt get. Tệp hỗ trợ benchmark.py cho phép chạy lại.

Môi trường đo: CPython 3.12.16; Linux 6.18.64 x86_64, CPU Intel Xeon Platinum 8573C (môi trường chạy tham khảo, không phải máy cá nhân).

| n | V1 (ms) | V2 (ms) | So sánh tuyến V1 | So sánh khóa == V2 | Lượt get V2 |
|---:|---:|---:|---:|---:|---:|
| 2000 | 91.335908 | 0.533789 | 1999000 | 0 | 2000 |
| 4000 | 372.267683 | 1.211949 | 7998000 | 0 | 4000 |
| 8000 | 1627.844568 | 2.569744 | 31996000 | 0 | 8000 |

Tỉ lệ khi n gấp đôi:

| Thay đổi n | V1 | V2 |
|---|---:|---:|
| 2000 -> 4000 | 4.08 lần | 2.27 lần |
| 4000 -> 8000 | 4.37 lần | 2.12 lần |

Tại n=8000, V1 chậm hơn V2 khoảng 633.5 lần trong phép đo. V1 tăng gần bậc hai, V2 gần tuyến tính. V2 có 0 lần gọi __eq__ trong phép đo n tuyến khác nhau do không có khóa bằng nhau hoặc va chạm hash được kiểm tra bằng nhau; điều này không có nghĩa là dict không tốn thao tác. V2 vẫn có n lượt get và n lượt gán, cộng chi phí băm và thăm dò.

Bài đo 100.000 yêu cầu (50.000 tuyến, toàn bộ 50.000 khách đầu đến trước rồi mới đến 50.000 khách còn lại): trung vị V2 = 0,047865 giây. Dưới 1 giây trên môi trường đo. Kết quả phụ thuộc máy và tải hệ thống.

## 6. So sánh theo 5 tiêu chí

| Tiêu chí | V1: List | V2: Dict |
|---|---|---|
| Thời gian | O(n²) trường hợp xấu | O(n) trung bình |
| Bộ nhớ phụ ngoài kết quả | O(w) | O(w), bảng băm có chi phí thêm |
| Số đo tại n=8000 | 1627.845 ms | 2.570 ms |
| Dễ đọc và dễ bảo trì | Dễ hiểu vòng lặp, nhưng xử lý break/else và xóa theo chỉ số | Tra tuyến trực tiếp, biểu diễn rõ quy tắc một khách/tuyến |
| Phù hợp bối cảnh | Dữ liệu nhỏ, dùng làm chuẩn đối chiếu | Dữ liệu lớn, phù hợp giờ cao điểm |

Chọn match_v2 cho match_lines vì cùng kết quả, thời gian trung bình tuyến tính và thực nghiệm xử lý 100.000 yêu cầu dưới 1 giây, trong khi V1 đã vượt 1 giây với 8.000 tuyến khác nhau. Giữ V1 để đối chiếu tính chính xác và học khác biệt giữa tìm kiếm tuần tự và bảng băm.

## 7. Kiểm thử

| Trường hợp | Kết quả mong đợi | Kết quả thực tế |
|---|---|---|
| Tám yêu cầu như demo | Hai cặp KH01+KH03, KH02+KH05; chờ KH04,KH06,KH07 | Đạt |
| X -> Y và Y -> X | Hai tuyến độc lập | Đạt |
| " Mỹ Đình " và "mỹ đình" | Trùng điểm sau chuẩn hóa | Đạt |
| A gửi cùng tuyến hai lần | Chỉ A chờ; không ghép với chính A | Đạt |
| B đặt trước D, tuyến A đã ghép rồi được mở lại với D | Waiting giữ B trước D | Đạt |
| [] | ([],[]), ["Còn chờ: không có"] | Đạt |
| Hai khách khác nhau cùng tuyến | Một cặp, không còn khách chờ | Đạt |
| 200 nhật ký ngẫu nhiên | V1 và V2 trả cùng kết quả, không sửa đầu vào | Đạt |
| 100.000 yêu cầu, 50.000 tuyến | 50.000 cặp, waiting=[], V2 dưới 1 giây | Đạt |

Sáu hàm kiểm thử tham khảo chạy trực tiếp bằng Python thành công. Không có pytest trong môi trường tạo bài; các hàm test tương thích pytest nhưng chưa được chạy bằng pytest ở đây. Không tuyên bố đã vượt qua bộ test gốc.

## 8. Hướng dẫn chạy

    python ghep_chuyen.py
    python test_ghep_chuyen.py
    python benchmark.py

Nếu cần chạy pytest:

    python -m pip install pytest
    python -m pytest -q

Tệp benchmark.py là tệp phụ để tái tạo phép đo; ba tệp yêu cầu chính vẫn là ghep_chuyen.py, test_ghep_chuyen.py và PHAN_TICH.md. Mã không có comment theo sở thích đã nêu ở các bài trước; giải thích thuật toán nằm trong tài liệu này. Khi tự làm bài nộp, bổ sung chú thích ở đầu hàm theo yêu cầu đề bài và giữ nguyên starter-kit/test gốc.
