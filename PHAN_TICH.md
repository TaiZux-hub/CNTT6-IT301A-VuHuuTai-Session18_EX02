# PHÂN TÍCH — Pharmacity Expiry CLI

## 1. Dữ liệu và quy tắc

Mỗi lô là một list gồm ba phần tử: `[mã_lô, tên_thuốc, hạn_dùng]`.
- Mã lô được bỏ khoảng trắng ở hai đầu và chuyển thành chữ hoa.
- Tên thuốc được bỏ khoảng trắng ở hai đầu.
- Hạn dùng có dạng cố định `YYYY-MM-DD`, năm 2020–2040, tháng 01–12, ngày 01–31.
- Thứ tự ưu tiên là `(hạn dùng, mã lô)`: hạn sớm hơn đứng trước; nếu cùng hạn, mã lô theo thứ tự chữ tăng dần.
- “Đã hết hạn tính đến ngày D” nghĩa là hạn dùng **nhỏ hơn** D. Lô có hạn đúng ngày D chưa được tính là hết hạn.

## 2. Input/Output từng chức năng và trường hợp biên

| Chức năng | Input | Output / tác động |
|---|---|---|
| 1. Xem lô | Không có thêm input | In bản sao đã sắp theo hạn tăng dần, cùng hạn theo mã; kho gốc không đổi. |
| 2. Nhập lô | Mã, tên thuốc, hạn dùng | Hợp lệ: thêm lô vào cuối và báo `Đã nhập lô <mã>`. Không hợp lệ: in `Lỗi: ...`, kho không đổi. |
| 3. Xuất lô | Không có thêm input | Lấy và xóa lô có khóa `(hạn, mã)` nhỏ nhất; kho trống: `Lỗi: Kho trống`. |
| 4. Lô hết hạn | Ngày kiểm tra | In các lô có hạn `< ngày kiểm tra`, theo hạn tăng dần; không có: `Không có lô hết hạn`. |
| 5. Thoát | Không có thêm input | In thông báo thoát và kết thúc vòng lặp. |

### Các bẫy cần kiểm thử

- **Ngày sai dạng:** `2027-1-10`, `10/01/2027`, `2027-13-01`, `2027-01-32`, `2019-12-31`, chữ hoặc chuỗi rỗng đều gây `ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")`.
- **Mã trùng, khác chữ hoa/thường:** nhập `l02` được chuẩn hóa thành `L02`; nếu đã tồn tại thì báo `Lỗi: Mã lô đã có: L02` và không thêm lô.
- **Cùng hạn:** ví dụ `L09` và `L03` cùng ngày thì `L03` đứng trước và được xuất trước.
- **Kho trống:** xuất lô gây `IndexError("Kho trống")`; ngày kiểm tra đúng bằng hạn dùng không đưa lô vào danh sách hết hạn.
- **Gần như đã xếp:** với 3.000 lô đã có thứ tự và một lô lệch ở cuối, Insertion sort chỉ cần dịch phần tử từ vị trí chèn; không sắp xếp lại toàn bộ bằng thuật toán bậc hai trong trường hợp này.

## 3. Vì sao định dạng YYYY-MM-DD so sánh chuỗi được?

Các thành phần được xếp theo thứ tự từ lớn đến nhỏ: năm, tháng, ngày; mỗi thành phần có độ rộng cố định và có số 0 ở đầu. Vì vậy, thứ tự từ điển của chuỗi cũng là thứ tự thời gian.

Ví dụ: `2026-12-01` nhỏ hơn `2027-01-10`, đúng như ngày 01/12/2026 đến trước 10/01/2027.

Với `DD/MM/YYYY`, thành phần ngày đứng trước năm nên so sánh chuỗi không phản ánh thời gian. Ví dụ `01/12/2026` nhỏ hơn `15/03/2026` theo chuỗi vì ký tự đầu `0 < 1`, nhưng thực tế ngày 01/12/2026 đến **sau** ngày 15/03/2026.

## 4. Insertion sort

Ý tưởng: coi phần tử đầu tiên đã có thứ tự. Với mỗi phần tử tiếp theo, lưu nó vào `current`, dịch các phần tử đứng trước có khóa lớn hơn sang phải, rồi chèn `current` vào ô trống.

Mã giả:

```text
result = bản sao của danh sách
for i từ 1 đến n - 1:
    current = result[i]
    j = i - 1
    while j >= 0 và key(result[j]) > key(current):
        result[j + 1] = result[j]
        j = j - 1
    result[j + 1] = current
trả result
```

Lưu đồ:

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[Chép danh sách]
    B --> C[i = 1]
    C --> D{i < n?}
    D -- Không --> Z([Trả danh sách đã xếp])
    D -- Có --> E[Lưu current, j = i - 1]
    E --> F{j >= 0 và key phần tử j > key current?}
    F -- Có --> G[Dịch phần tử j sang j+1; giảm j]
    G --> F
    F -- Không --> H[Chèn current tại j+1]
    H --> I[Tăng i]
    I --> D
```

## 5. Phân tích số phép so sánh

Đếm phép so sánh khóa giữa phần tử đang xét và phần tử đứng trước; không tính kiểm tra biên `j >= 0`.

- **Danh sách đã xếp:** mỗi phần tử từ vị trí 1 đến n−1 chỉ cần một lần so sánh rồi dừng. Tổng là `n−1`.
- **Bẫy 5 — 3.001 lô:** 3.000 lô đầu đã xếp, lô cuối lệch. Nếu lô cuối cần lùi qua k lô thì có k phép so sánh thành công và thêm một phép so sánh thất bại khi gặp phần tử nhỏ hơn hoặc bằng; nếu phải lùi qua toàn bộ 3.000 lô thì có 3.000 phép so sánh và không có lần thất bại do hết đầu danh sách. Trường hợp thường chỉ cần rất ít phép so sánh, gần tuyến tính.
- **Danh sách xếp ngược:** phần tử thứ i phải so sánh với toàn bộ i phần tử trước đó. Tổng là `1 + 2 + ... + (n−1) = n(n−1)/2`, tức `O(n²)`.

Với 3.001 lô, trường hợp đã xếp cần 3.000 phép so sánh; trường hợp xếp ngược cần 4.501.500 phép so sánh khóa. Trường hợp một lô cuối lệch có số phép so sánh phụ thuộc vị trí cần chèn.

## 6. Luồng chương trình

1. Tạo kho ban đầu bằng `make_lots()`.
2. Hiển thị menu và nhận lựa chọn.
3. Với lựa chọn 1: gọi `sort_by_expiry`, in bản sao đã xếp.
4. Với lựa chọn 2: nhận mã, tên, ngày; gọi `add_lot`; bắt `ValueError` và in đúng thông báo lỗi.
5. Với lựa chọn 3: gọi `next_to_sell`; bắt `IndexError` nếu kho rỗng.
6. Với lựa chọn 4: nhận ngày; gọi `expired`; in danh sách hoặc `Không có lô hết hạn`; bắt `ValueError`.
7. Với lựa chọn 5: thoát; lựa chọn khác: báo lỗi và quay lại menu.
