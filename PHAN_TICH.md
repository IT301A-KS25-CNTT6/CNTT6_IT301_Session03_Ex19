
# Phân tích và thiết kế: báo cáo chi tiêu theo cây danh mục

## 1. Input / Output

| Hàm                | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
| ------------------- | ---------------------------- | --------------------- | ------------------------ |
| `category_total`  | `category`: `tuple[str, list]` — cây danh mục gồm tên và danh sách các khoản tiền/danh mục con. | `int` hoặc `float`: tổng tiền của danh mục hiện tại và toàn bộ danh mục con. Ví dụ `("Cà phê", [45000, 30000, -30000])` → `45000`. | • Số âm (hoàn tiền) được cộng trực tiếp nên làm giảm tổng.<br>• Danh mục rỗng `[]` → `0`.<br>• Cây sâu 300 cấp vẫn trả đúng tổng (`300000`) và không tràn ngăn xếp. |
| `report_lines`    | `category`: `tuple`, `level`: `int` (mặc định `0`). | `list[str]`: mỗi danh mục một dòng `"<2*level dấu cách><tên>: <tổng>đ"`, cha đứng trước con. Ví dụ dòng đầu của `june` là `"Tháng 6: 985.000đ"`. | • Số âm hiển thị dấu `-` nhờ `money` (ví dụ `"-500đ"`).<br>• Danh mục rỗng vẫn có một dòng `"<thụt lề><tên>: 0đ"`.<br>• Cây sâu 300 cấp trả đủ 300 dòng; dòng cuối thụt `598` dấu cách. |
| `find_path`       | `category`: `tuple`, `name`: `str` — tên cần tìm. | `str`: đường dẫn `"Gốc > … > Danh mục"` ghép từ tên gốc trong cây; ví dụ `"Tháng 6 > Di chuyển > Xe ôm"`. | • Khoảng trắng thừa/sai hoa thường vẫn khớp nhờ `normalize()` và trả về tên gốc trong cây.<br>• Tên trùng ở nhiều nhánh: trả đường dẫn đầu tiên theo thứ tự báo cáo (Pre-order).<br>• Không tồn tại → `None`. |
| `category_report` | `category`: `tuple`. | `str`: báo cáo hoàn chỉnh, các dòng nối bằng `\n`, không có `\n` dư ở cuối. | • Cây chỉ có một nút → chuỗi đúng một dòng.<br>• Số âm/rỗng/cây sâu giữ nguyên định dạng do `report_lines` sinh ra. |

## 2. Ba câu hỏi kiểm tra; độ sâu call stack; hàm viết bằng vòng lặp

| Hàm | Cơ sở | Phần ghép | Tiến về cơ sở | Độ sâu lớn nhất |
| ---- | ------- | ----------- | ----------------- | -------------------- |
| `category_total` | Danh sách phần tử không còn danh mục con (chỉ gồm số hoặc rỗng). Số được cộng trực tiếp, danh sách rỗng cho `0`. | Với mỗi phần tử là danh mục con, cộng `category_total(phần_tử)` vào `tổng`. | Mỗi lời gọi đi xuống một tầng con; cây hữu hạn nên luôn chạm lá. | `H` (chiều cao cây): `H = 3` với `june`, `H = 300` với cây kiểm tra. |
| `report_lines` | Danh mục không có danh mục con: trả về danh sách chỉ gồm dòng của chính nó. | Ghép `[dòng_hiện_tại]` với các danh sách của con theo đúng thứ tự duyệt. | Mỗi lời gọi truyền danh mục con và tăng `level` thêm `1`, tiến dần tới lá. | `H` cho riêng `report_lines`; nếu tính cả `category_total` gọi bên trong thì đỉnh tạm thời là `H + 1` khung. |
| `find_path` | (1) Tên hiện tại khớp sau chuẩn hóa → trả ngay tên đó; (2) đã duyệt hết con mà không khớp → `None`. | Nếu `find_path(con, name)` trả về khác `None`, ghép `"tên_cha > kết_quả_con"` rồi trả ngay. | Mỗi lời gọi đi xuống cây con nhỏ hơn cho tới khi khớp hoặc chạm lá. | `H` (nút cần tìm ở sâu nhất hoặc không tồn tại). |

Hàm không cần đệ quy: `category_report`. Hàm chỉ gọi `report_lines(category)` một lần rồi nối kết quả bằng `"\n".join(...)`, không tự gọi lại chính nó.

## 3. Cây danh mục tháng 6 và thứ tự lời gọi report_lines

Số trong ngoặc vuông là thứ tự duyệt tiền thứ tự (Pre-order): thăm cha trước, rồi lần lượt các con từ trái sang phải. Các khoản tiền trực tiếp không tạo dòng nên không được đánh số.

```text
[1] Tháng 6 (985.000đ) — level 0
 ├── [2] Ăn uống (250.000đ) — level 1
 │    ├── (120.000 — khoản trực tiếp, bỏ qua)
 │    ├── [3] Cà phê (45.000đ) — level 2   [45.000, 30.000, -30.000]
 │    └── (85.000 — khoản trực tiếp, bỏ qua)
 ├── [4] Di chuyển (165.000đ) — level 1
 │    ├── [5] Xe ôm (65.000đ) — level 2    [25.000, 40.000]
 │    └── [6] Xăng (100.000đ) — level 2    [100.000]
 ├── [7] Hóa đơn (570.000đ) — level 1      [350.000, 220.000]
 └── [8] Giải trí (0đ) — level 1           []
```

Thứ tự `[1] → [8]` có được vì hàm luôn tính tổng và tạo dòng cho nút hiện tại trước, sau đó mới lặp qua danh sách phần tử: gặp số thì bỏ qua, gặp danh mục con thì gọi đệ quy ngay trước khi xét phần tử kế tiếp cùng cấp.

## 4. Giá trị trả về của find_path được truyền lên thế nào

Cơ chế là lan truyền ngược từ dưới lên (bottom-up bubbling) kết hợp dừng sớm (short-circuit):

1. **Đi xuống:** từ gốc, kiểm tra tên nút hiện tại; nếu chưa khớp thì lần lượt gọi đệ quy vào từng danh mục con từ trái sang phải.
2. **Chạm đích:** nút đầu tiên khớp tên trả về tên gốc của chính nó (ví dụ `"Xe ôm"`) và không duyệt tiếp con của nút đó.
3. **Ghép ngược lên:** cha trực tiếp (`"Di chuyển"`) nhận `"Xe ôm"`, ghép thành `"Di chuyển > Xe ôm"` rồi `return` ngay — nhánh `"Xăng"` phía sau không được duyệt, nhờ vậy kết quả đúng khi có tên trùng và tiết kiệm thời gian. Gốc nhận `"Di chuyển > Xe ôm"`, ghép thành `"Tháng 6 > Di chuyển > Xe ôm"` và trả về kết quả cuối.
4. **Không thấy:** mọi lá trả `None`; nếu tất cả nhánh con đều `None` thì nút cha cũng trả `None` lên tới gốc.

## 5. Độ phức tạp

Gọi `N` là tổng số nút trên cây (cả nút danh mục và nút số tiền), `D` là chiều cao cây, `L` là độ dài chuỗi báo cáo đầu ra.

| Hàm | Thời gian | Bộ nhớ (kể cả call stack) |
| ---- | ---------- | ----------------------------- |
| `category_total` | `O(N)` — mỗi nút/số tiền được thăm đúng một lần. | `O(D)` — không tạo cấu trúc phụ đáng kể, tối đa `D` khung đệ quy. |
| `report_lines` (cách cơ bản) | `O(N × D)` trường hợp xấu nhất; cây lệch sâu `D` cấp thì thành `O(D²)`. | `O(N + D)` — danh sách kết quả tối đa `N` dòng cộng `D` khung đệ quy. |
| `find_path` | `O(N)` cho việc duyệt (xấu nhất cả cây khi nút ở cuối hoặc không tồn tại); ghép chuỗi đường dẫn sâu `D` tốn thêm tối đa `O(D²)` ký tự. | `O(D)` — tối đa `D` khung đệ quy; tại một thời điểm chỉ giữ chuỗi đường dẫn dài tối đa `D` tên. |
| `category_report` | `O(N × D)` do gọi `report_lines`, cộng `O(L)` để nối chuỗi. | `O(N + D + L)` — danh sách dòng của `report_lines` và chuỗi kết quả cuối. |

Số lần cộng của report_lines với cây sâu D cấp; cách giảm:

Với cách viết cơ bản, tại mỗi tầng `k` (`k = 1…D`) hàm gọi `category_total` và phải duyệt lại `D − k + 1` tầng bên dưới, nên tổng số bước duyệt/cộng là:

```text
D + (D − 1) + … + 1 = D(D + 1)/2 = O(D²)
```

Cách giảm: viết hàm phụ `_build(category, level)` trả về đồng thời cặp `(tổng_tiền, danh_sách_dòng)`. Hàm đệ quy xuống các con trước (hậu thứ tự) để lấy tổng và các dòng con, cộng dồn tổng cho cha, rồi đặt dòng của cha lên trước các dòng con để giữ thứ tự Pre-order. Khi đó mỗi nút chỉ được cộng đúng một lần: số phép cộng là `O(N)` (với cây lệch là `O(D)` thay vì `O(D²)`). Nếu muốn cả khâu ghép danh sách cũng tuyến tính, có thể dùng một list kết quả dùng chung: lượt 1 tính tổng theo hậu thứ tự, lượt 2 duyệt Pre-order và `append` dòng vào list đó.

## Nghiên cứu mở rộng

JSON và module json:

JSON (JavaScript Object Notation) là định dạng trao đổi dữ liệu dạng văn bản, độc lập ngôn ngữ, tổ chức theo cặp `key: value` (object) và danh sách có thứ tự (array). Module `json` của Python cung cấp `json.loads(str)` / `json.load(file)` để đọc JSON thành đối tượng Python (`dict`, `list`, `str`, `int`, `float`, `bool`, `None`) và `json.dumps(obj)` / `json.dump(obj, file)` để ghi ngược lại. JSON không có kiểu `tuple` vì nó dựa trên cú pháp đối tượng của JavaScript, nơi chỉ có một kiểu danh sách tuần tự là Array `[...]`, không phân biệt bất biến/khả biến như Python. Vì vậy `json.dumps` một `tuple` sẽ cho ra JSON Array, còn `json.loads` luôn trả về `list`; muốn dùng lại với các hàm của bài thì cần chuyển `[tên, danh_sách]` về `tuple` (hay viết hàm kiểm tra kiểu linh hoạt hơn).

Chuỗi JSON đã dùng và báo cáo in ra:

Đã chạy `json.dumps(june, ensure_ascii=False)` với dữ liệu `june` trong `danh_muc.py`, thu được chuỗi dài 192 ký tự:

```json
["Tháng 6", [["Ăn uống", [120000, ["Cà phê", [45000, 30000, -30000]], 85000]], ["Di chuyển", [["Xe ôm", [25000, 40000]], ["Xăng", [100000]]]], ["Hóa đơn", [350000, 220000]], ["Giải trí", []]]]
```

Sau `json.loads`, kiểu nhận được là `list` (kể cả phần tử con), xác nhận JSON không giữ `tuple`. Dùng hàm chuyển đổi đệ quy `as_category(obj)` để biến mỗi cặp `[tên, danh_sách]` trở lại `tuple`, rồi gọi `category_report` cho kết quả:

```text
Tháng 6: 985.000đ
  Ăn uống: 250.000đ
    Cà phê: 45.000đ
  Di chuyển: 165.000đ
    Xe ôm: 65.000đ
    Xăng: 100.000đ
  Hóa đơn: 570.000đ
  Giải trí: 0đ
```

Nguồn đã đọc:

- Tài liệu chính thức module `json`: https://docs.python.org/3/library/json.html
- Đặc tả JSON: https://www.json.org/json-en.html
