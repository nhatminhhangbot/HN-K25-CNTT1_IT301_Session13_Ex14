# Phân tích và thiết kế: ghép chuyến đi chung

## 1. Input / Output

| Hàm           | Đầu vào (kiểu dữ liệu)                                                                  | Trả về khi hợp lệ                                                                                                  | Trả về trong các bẫy                                                                                                                                                                                                                                                            |
| ------------- | --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `match_v1`    | `requests`: iterable/list các tuple `(cust_id, pickup, dropoff)` dạng `(str, str, str)` | Tuple `(pairs, waiting)`: `pairs` là `list[(str, str)]` theo thứ tự ghép, `waiting` là `list[str]` theo thứ tự đặt | - Chiều ngược lại: không ghép, cả hai nằm trong `waiting`<br>- Viết khác kiểu: chuẩn hóa qua `route_of` nên ghép bình thường<br>- Tự ghép: bỏ qua yêu cầu lặp, giữ 1 lần trong `waiting`<br>- Danh sách rỗng: `([], [])`<br>- 100.000 yêu cầu: đúng kết quả nhưng chậm (O(n^2)) |
| `match_v2`    | `requests`: iterable/list các tuple `(cust_id, pickup, dropoff)` dạng `(str, str, str)` | Tuple `(pairs, waiting)` giống hệt `match_v1`                                                                      | Giống `match_v1` về kết quả; với 100.000 yêu cầu chạy nhanh O(n)                                                                                                                                                                                                                |
| `match_lines` | `requests`: iterable/list các tuple `(cust_id, pickup, dropoff)` dạng `(str, str, str)` | `list[str]`: mỗi cặp thành `"Ghép A + B"`, dòng cuối `"Còn chờ: KH04, KH06, KH07"`                                 | - Danh sách rỗng hoặc không còn ai chờ: dòng cuối `"Còn chờ: không có"`<br>- 100.000 yêu cầu: hoàn thành dưới 1 giây                                                                                                                                                            |

## 2. Giải pháp 1

**Ý tưởng:** Lưu các khách đang chờ trong một danh sách tuyến tính gồm các cặp `[route, cust_id]`. Khi nhận yêu cầu mới, duyệt từ đầu danh sách để tìm tuyến trùng; nếu gặp đúng mã khách đang chờ trên tuyến đó thì bỏ qua, nếu gặp khách khác thì ghép và xóa khỏi danh sách.

**Minh họa trên ví dụ ở mục 1:** `KH01` vào danh sách chờ tuyến `(MỸ ĐÌNH, NỘI BÀI)`; `KH02` vào tuyến `(HOÀN KIẾM, NỘI BÀI)`. Khi `KH03` đặt `mỹ đình ` -> `nội bài`, hàm quét danh sách chờ, thấy `KH01` ở đầu nên ghép `(KH01, KH03)` và xóa `KH01`. `KH04` (chiều ngược lại) không khớp ai nên nằm lại chờ.

**Mã giả:**

```text
Khởi tạo pairs = [], waiting_entries = []
Với mỗi (cust_id, pickup, dropoff) trong requests:
    route = route_of(pickup, dropoff)
    matched_idx = None, duplicate = False
    Với i, (w_route, w_cust) trong waiting_entries:
        Nếu w_route == route:
            Nếu w_cust == cust_id: duplicate = True
            Ngược lại: matched_idx = i
            Dừng vòng lặp
    Nếu duplicate: tiếp tục
    Nếu matched_idx khác None:
        w_cust = pop(waiting_entries, matched_idx).cust_id
        Thêm (w_cust, cust_id) vào pairs
    Ngược lại:
        Thêm [route, cust_id] vào waiting_entries
waiting = [cust_id cho _, cust_id trong waiting_entries]
Trả về (pairs, waiting)
```

## 3. Giải pháp 2

**Ý tưởng:** Dùng bảng băm (`dict`) ánh xạ `route -> cust_id` để kiểm tra và lấy khách đang chờ trên cùng tuyến trong thời gian trung bình O(1). Kết hợp `waiting_order` và `removed_customers` để trả về `waiting` đúng thứ tự đặt mà không làm thay đổi list đầu vào.

**Minh họa trên ví dụ ở mục 1:** `waiting_by_route` lưu `(MỸ ĐÌNH, NỘI BÀI): KH01` và `(HOÀN KIẾM, NỘI BÀI): KH02`. Khi `KH03` đặt `mỹ đình ` -> `nội bài`, hệ thống tra `dict` thấy ngay `KH01`, xóa khóa tuyến, ghi nhận `KH01` đã rời hàng chờ và thêm `(KH01, KH03)` vào `pairs`. `KH04` đi chiều ngược lại nên được lưu riêng ở khóa `(NỘI BÀI, MỸ ĐÌNH)`.

**Mã giả:**

```text
Khởi tạo pairs = [], waiting_by_route = {}, waiting_order = [], removed = set()
Với mỗi (cust_id, pickup, dropoff) trong requests:
    route = route_of(pickup, dropoff)
    Nếu route có trong waiting_by_route:
        w_cust = waiting_by_route[route]
        Nếu w_cust == cust_id: tiếp tục
        Xóa waiting_by_route[route]
        Thêm w_cust vào removed
        Thêm (w_cust, cust_id) vào pairs
    Ngược lại:
        waiting_by_route[route] = cust_id
        Thêm cust_id vào waiting_order
waiting = [c cho c trong waiting_order nếu c không có trong removed]
Trả về (pairs, waiting)
```

## 4. Đo thời gian và số thao tác

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
| ---------- | ------------------ | ------------------ | --------------- | --------------- |
| n = 2.000  | 0.243219           | 0.003259           | 2.001.000       | 2.000           |
| n = 4.000  | 1.056711           | 0.005295           | 8.002.000       | 4.000           |
| n = 8.000  | 3.819866           | 0.010624           | 32.004.000      | 8.000           |

Phiên bản Python và máy đo: Python 3.14, Windows 10

## 5. So sánh

| Tiêu chí             | Giải pháp 1                             | Giải pháp 2                                                               |
| -------------------- | --------------------------------------- | ------------------------------------------------------------------------- |
| Thời gian (Big-O)    | O(n^2) trường hợp xấu nhất              | O(n) trung bình                                                           |
| Bộ nhớ phụ (Big-O)   | O(n)                                    | O(n)                                                                      |
| Kết quả đo           | Tăng theo bậc hai khi số tuyến chờ lớn  | Tăng gần tuyến tính, đáp ứng < 1 giây cho 100.000 yêu cầu                 |
| Dễ đọc, dễ bảo trì   | Rất đơn giản, ít cấu trúc phụ           | Dễ đọc, cần giữ đồng bộ `waiting_order` và `removed_customers`            |
| Phù hợp với bối cảnh | Chỉ phù hợp dữ liệu nhỏ, test đối chiếu | Rất phù hợp giờ cao điểm sân bay (100.000 yêu cầu, hàng chục nghìn tuyến) |

Giải pháp được chọn và lý do: Chọn **Giải pháp 2 (`match_v2`)** cho hàm hiển thị `match_lines`. Vì bối cảnh bài toán có tới 100.000 yêu cầu trên hàng chục nghìn tuyến (yêu cầu hoàn thành trong 1 giây), việc dùng bảng băm giúp tra cứu tuyến gần như tức thì với thời gian O(n), vượt trội hoàn toàn so với duyệt tuyến tính O(n^2) của Giải pháp 1.

## 6. Chạy tay

| Yêu cầu                        | Giải pháp 1 (hàng chờ) | Giải pháp 2 (hàng chờ)                                                            | Cặp đã ghép    |
| ------------------------------ | ---------------------- | --------------------------------------------------------------------------------- | -------------- |
| 1. KH01 (Mỹ Đình -> Nội Bài)   | `[KH01]`               | `{(MỸ ĐÌNH, NỘI BÀI): KH01}`                                                      | -              |
| 2. KH02 (Hoàn Kiếm -> Nội Bài) | `[KH01, KH02]`         | `{(MỸ ĐÌNH, NỘI BÀI): KH01, (HOÀN KIẾM, NỘI BÀI): KH02}`                          | -              |
| 3. KH03 (mỹ đình -> nội bài)   | `[KH02]`               | `{(HOÀN KIẾM, NỘI BÀI): KH02}`                                                    | `(KH01, KH03)` |
| 4. KH04 (Nội Bài -> Mỹ Đình)   | `[KH02, KH04]`         | `{(HOÀN KIẾM, NỘI BÀI): KH02, (NỘI BÀI, MỸ ĐÌNH): KH04}`                          | -              |
| 5. KH05 (Hoàn Kiếm -> Nội Bài) | `[KH04]`               | `{(NỘI BÀI, MỸ ĐÌNH): KH04}`                                                      | `(KH02, KH05)` |
| 6. KH06 (Mỹ Đình -> Nội Bài)   | `[KH04, KH06]`         | `{(NỘI BÀI, MỸ ĐÌNH): KH04, (MỸ ĐÌNH, NỘI BÀI): KH06}`                            | -              |
| 7. KH06 (Mỹ Đình -> Nội Bài)   | `[KH04, KH06]`         | `{(NỘI BÀI, MỸ ĐÌNH): KH04, (MỸ ĐÌNH, NỘI BÀI): KH06}`                            | -              |
| 8. KH07 (Cầu Giấy -> Hà Đông)  | `[KH04, KH06, KH07]`   | `{(NỘI BÀI, MỸ ĐÌNH): KH04, (MỸ ĐÌNH, NỘI BÀI): KH06, (CẦU GIẤY, HÀ ĐÔNG): KH07}` | -              |

Số phép so sánh: giải pháp 1: 15 phép so sánh tuyến (1 + 2 + 1 + 3 + 2 + 3 + 2 + 1), giải pháp 2: 8 phép tra cứu khóa tuyến (mỗi yêu cầu 1 lần kiểm tra).
