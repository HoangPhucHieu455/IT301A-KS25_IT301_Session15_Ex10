# Phân tích và thiết kế: thứ tự lấy hàng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `priority_rank(label)` | `label` (`str`): nhãn mức ưu tiên | `int`: `0` (`"Hỏa tốc"`), `1` (`"Nhanh"`), `2` (`"Tiêu chuẩn"`) | - **Bẫy 1 (`" hỏa tốc "`, `"NHANH"`):** Bỏ khoảng trắng hai đầu, không phân biệt hoa thường → trả `0`, `1`.<br>- **Bẫy 2 (`"Siêu tốc"`, `""`, không phải `str`):** Trả `-1`. |
| `time_to_minutes(text)` | `text` (`str`): chuỗi giờ đặt dạng `"HH:MM"` | `int`: số phút từ `00:00` (`hour * 60 + minute`, từ `0` đến `1439`; ví dụ `"08:05"` → `485`) | - **Bẫy 2 (`"24:00"`, `"8:05"`, `"07:60"`, `"ab:cd"`, `""`):** Trả `-1`, không ném ngoại lệ. |
| `dispatch_order(orders)` | `orders` (`list[tuple[str, str, str]]`): danh sách bộ `(mã, mức_ưu_tiên, giờ)` | `list[str]`: các dòng đơn hợp lệ đã sắp xếp dạng `"MÃ \| Nhãn chuẩn \| HH:MM"`, nối tiếp bởi các dòng `"Bỏ qua ..."` theo thứ tự nhận | - **Bẫy 1:** Chuẩn hóa hiển thị nhãn đúng chính tả (`Hỏa tốc`, `Nhanh`, `Tiêu chuẩn`).<br>- **Bẫy 2:** Kiểm tra mức ưu tiên trước rồi mới kiểm tra giờ; đơn sai đưa vào cuối dạng `"Bỏ qua <MÃ>: ..."`.<br>- **Bẫy 3:** Trùng mức và trùng giờ thì mã nhỏ hơn đứng trước.<br>- **Bẫy 4:** Không sửa `orders` gốc; danh sách rỗng trả `["Không có đơn"]`.<br>- **Bẫy 5:** `5.003` đơn gần xếp xong chạy xong trong `< 1` giây (thực tế **`24,42 ms`**). |

## 2. Dữ liệu dùng để so sánh hai đơn

Mỗi đơn hàng hợp lệ `(order_code, raw_priority, raw_time)` được chuyển thành một cặp `(sort_key, display_line)`, trong đó khóa so sánh là một **`tuple` 3 phần tử**:

```python
sort_key = (rank, minutes, order_code)
```

- `rank` (`0`, `1`, `2`): đại diện cho thứ tự `Hỏa tốc < Nhanh < Tiêu chuẩn`.
- `minutes` (`0..1439`): số phút tính từ `00:00` để so sánh sớm/muộn bằng số nguyên.
- `order_code` (`str`): mã đơn để so sánh tăng dần theo thứ tự từ điển khi trùng cả mức và giờ.

Vì Python so sánh `tuple` **lần lượt từ trái sang phải (lexicographical order)**, ta chỉ cần **đúng một phép so sánh** `records[j][0] > current_key` là kiểm tra trọn vẹn cả ba quy tắc ưu tiên mà không cần viết các nhánh `if/elif` lồng nhau:

```text
key_a < key_b
  <=> (rank_a < rank_b)
      HOẶC (rank_a == rank_b VÀ minutes_a < minutes_b)
      HOẶC (rank_a == rank_b VÀ minutes_a == minutes_b VÀ order_code_a < order_code_b)
```

## 3. Chọn thuật toán

Xét dữ liệu **Bẫy 5** (`n = 5.003`: `5.000` đơn `Tiêu chuẩn` đã xếp tăng dần sẵn, cộng thêm `3` đơn `Hỏa tốc` đặt cuối tại chỉ số `5000, 5001, 5002`):

| Thuật toán | Số phép so sánh ước lượng (Bẫy 5) | Nhận xét |
|---|---|---|
| Selection | **`12.512.503`** ($\frac{5003 \times 5002}{2}$) | Không thích nghi với dữ liệu gần xếp xong; luôn quét hết phần còn lại ở mọi lượt (`O(n²)`), quá chậm. |
| Bubble (có cờ) | **`12.512.502`** (chạy **`5.001` lượt**) | **Không nhanh!** Vì 3 đơn `Hỏa tốc` nằm ở cuối (*"rùa" – turtles*), mỗi lượt Bubble chỉ dịch chúng sang trái đúng **1 vị trí**, nên cần tới `5.000` lượt mới kéo được về đầu (`0, 1, 2`) rồi lượt `5.001` mới dừng sớm. |
| **Insertion** *(Đã chọn)* | **`20.001`** (`4999 + 5000 + 5001 + 5001`) | **Tối ưu nhất:** `5.000` đơn đầu đã xếp chỉ tốn `4.999` phép so sánh (`O(n)`); mỗi đơn `Hỏa tốc` ở cuối chỉ chèn đúng 1 lượt đi thẳng về đầu (`~5.000` phép so/đơn). Tổng thời gian thực tế chỉ **`24,42 ms`** (nhanh hơn Selection/Bubble khoảng **625 lần** về số phép so sánh!). |

- **Lý do chọn Insertion sort:** Dữ liệu thực tế ở kho Lazada phần lớn thời gian đã gần đúng thứ tự, chỉ phát sinh vài đơn Hỏa tốc mới nối vào cuối. Insertion sort tận dụng triệt để tính ổn định/thích nghi của dữ liệu (`O(n + k)`), đưa đơn Hỏa tốc lên đầu tức thì mà không gặp nhược điểm "rùa ở cuối" như Bubble sort.

## 4. Giải thuật từng bước và lưu đồ

**Các bước `dispatch_order(orders)`:**
- **B1:** Nếu `orders` rỗng, trả về ngay `["Không có đơn"]`.
- **B2:** Khởi tạo hai list mới `valid_records = []` và `skipped_lines = []` (không động tới `orders` gốc).
- **B3:** Duyệt từng bộ `(order_code, raw_priority, raw_time)` trong `orders`:
  - **B3.1:** Tính `rank = priority_rank(raw_priority)`. Nếu `rank == -1`, thêm `"Bỏ qua <mã>: mức ưu tiên '<nhãn gốc>' không hợp lệ"` vào `skipped_lines` và chuyển sang đơn kế tiếp.
  - **B3.2:** Tính `minutes = time_to_minutes(raw_time)`. Nếu `minutes == -1`, thêm `"Bỏ qua <mã>: giờ '<giờ gốc>' không hợp lệ"` vào `skipped_lines` và chuyển sang đơn kế tiếp.
  - **B3.3:** Tạo `sort_key = (rank, minutes, order_code)` và `display_line = "<mã> | <LABELS[rank]> | <giờ>"`, thêm `(sort_key, display_line)` vào `valid_records`.
- **B4:** Sắp xếp `valid_records` tại chỗ theo `sort_key` bằng **Insertion sort** (`insertion_sort_records`).
- **B5:** Trích xuất `[record[1] for record in valid_records]`, nối thêm `skipped_lines` vào cuối và trả về.

```mermaid
flowchart TD
    Start["Bắt đầu: orders"] --> Empty{"orders rỗng?"}
    Empty -- "Có" --> RetEmpty["Trả ['Không có đơn']"]
    Empty -- "Không" --> Loop["Duyệt từng (mã, ưu tiên, giờ)"]
    Loop --> ChkP{"priority_rank == -1?"}
    ChkP -- "Có" --> SkipP["Thêm dòng bỏ qua ưu tiên"] --> Next["Đơn tiếp theo"]
    ChkP -- "Không" --> ChkT{"time_to_minutes == -1?"}
    ChkT -- "Có" --> SkipT["Thêm dòng bỏ qua giờ"] --> Next
    ChkT -- "Không" --> AddV["Thêm ((rank, minutes, mã), dòng in) vào valid_records"] --> Next
    Next --> Done{"Hết đơn?"}
    Done -- "Chưa" --> Loop
    Done -- "Rồi" --> Sort["Chạy Insertion sort trên valid_records"]
    Sort --> Merge["Nối dòng hợp lệ + skipped_lines"] --> End["Trả về kết quả"]
```

## 5. Chạy tay kịch bản

Đầu vào kịch bản: 6 đơn hợp lệ sau khi lọc bỏ `LZ1005` (mức `'Siêu tốc'`) và `LZ1007` (giờ `'25:10'`):
- Ban đầu (`i = 0`): `[LZ1001(2,485)]`

| Lượt `i` | Đơn đang chèn `current` | Trạng thái `valid_records` sau khi chèn |
|---|---|---|
| `1` | `LZ1002 (1, 500)` | `[LZ1002(Nhanh,08:20), LZ1001(TC,08:05)]` |
| `2` | `LZ1003 (0, 520)` | `[LZ1003(HT,08:40), LZ1002(Nhanh,08:20), LZ1001(TC,08:05)]` |
| `3` | `LZ1004 (1, 475)` | `[LZ1003(HT,08:40), LZ1004(Nhanh,07:55), LZ1002(Nhanh,08:20), LZ1001(TC,08:05)]` |
| `4` | `LZ1006 (0, 520)` | `[LZ1003(HT,08:40), LZ1006(HT,08:40), LZ1004(Nhanh,07:55), LZ1002(Nhanh,08:20), LZ1001(TC,08:05)]` |
| `5` | `LZ0999 (0, 520)` | `[LZ0999(HT,08:40), LZ1003(HT,08:40), LZ1006(HT,08:40), LZ1004(Nhanh,07:55), LZ1002(Nhanh,08:20), LZ1001(TC,08:05)]` |

Cuối cùng nối 2 dòng bị bỏ qua theo đúng thứ tự nhận:
- `Bỏ qua LZ1005: mức ưu tiên 'Siêu tốc' không hợp lệ`
- `Bỏ qua LZ1007: giờ '25:10' không hợp lệ`

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| **Bẫy 1 (nhãn viết hoa/thường, thừa cách):** `priority_rank` với `"Hỏa tốc"`, `" NHANH "`, `"tiêu chuẩn"` | `[0, 1, 2]` | `[0, 1, 2]` (Đạt) |
| **Bẫy 2 (dữ liệu sai giờ & ưu tiên):** `priority_rank` với `"Siêu tốc"`, `""`; `time_to_minutes` với `"24:00"`, `"8:05"`, `"07:60"`, `"ab:cd"` | `[-1, -1]` và `[-1, -1, -1, -1]` | `[-1, -1]` và `[-1, -1, -1, -1]` (Đạt) |
| **Bẫy 2 (lọc bỏ đơn sai):** `[("LZ5","Siêu tốc","08:00"), ("LZ6","Nhanh","25:10"), ("LZ7","Nhanh","08:00")]` | `["LZ7 \| Nhanh \| 08:00", "Bỏ qua LZ5: mức ưu tiên 'Siêu tốc' không hợp lệ", "Bỏ qua LZ6: giờ '25:10' không hợp lệ"]` | Khớp 100% (Đạt) |
| **Bẫy 3 (trùng mức và giờ):** `[("LZ1006","Hỏa tốc","08:40"), ("LZ0999","hỏa tốc","08:40"), ("LZ1003","Hỏa tốc","08:40")]` | `["LZ0999 \| Hỏa tốc \| 08:40", "LZ1003 \| Hỏa tốc \| 08:40", "LZ1006 \| Hỏa tốc \| 08:40"]` | Khớp 100% (Đạt) |
| **Bẫy 4 (rỗng và không sửa nguồn):** `dispatch_order([])` và kiểm tra `orders == snapshot` | `["Không có đơn"]`, `orders` giữ nguyên | Khớp 100% (Đạt) |
| **Bẫy 5 (`5.000` đơn gần xếp xong + `3` Hỏa tốc cuối):** Chạy trong `< 1.0` giây | `3` đơn `LZ90000..LZ90002` đứng đầu, `len == 5003`, `< 1.0s` | **`24,42 ms`**, khớp 100% (Đạt) |

## 7. Độ phức tạp

Gọi `n` là tổng số đơn trong `orders` (số đơn hợp lệ tối đa là `n`):
- **Thời gian (tốt nhất):** **`O(n)`** — khi mọi đơn đều hợp lệ và đã đúng thứ tự ưu tiên sẵn, Insertion sort chỉ thực hiện `n - 1` phép so sánh (hoặc khi toàn bộ đơn đều bị lọc lỗi thì chỉ tốn vòng duyệt `O(n)`).
- **Thời gian (trường hợp thực tế kho Lazada – gần xếp xong với `k` đơn mới ở cuối):** **`O(k · n)`** — với `k` rất nhỏ (`k = 3` ở Bẫy 5), chạy tuyến tính cực nhanh (`20.001` phép so sánh, ~`24 ms`).
- **Thời gian (xấu nhất):** **`O(n²)`** — khi mọi đơn hợp lệ nằm hoàn toàn ngược thứ tự ưu tiên, Insertion sort tốn $\frac{n(n - 1)}{2}$ phép so sánh và dịch chuyển.
- **Bộ nhớ phụ:** **`O(n)`** — để lưu hai danh sách mới `valid_records`, `skipped_lines` và `result_lines` nhằm **không làm thay đổi list `orders` đầu vào** (riêng Insertion sort sắp xếp tại chỗ chỉ tốn `O(1)` bộ nhớ phụ).
