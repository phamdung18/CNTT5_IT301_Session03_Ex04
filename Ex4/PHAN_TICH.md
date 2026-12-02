# Phân tích và thiết kế Circle K Cash Book CLI

## 1. Input, output và luồng chương trình

Mỗi giao dịch có dạng `[mã giao dịch, loại, số tiền]`, loại là `THU` hoặc `CHI`; quỹ đầu ca là 2.000.000đ và sổ giữ thứ tự thời gian.

| Chức năng | Input | Output bình thường | Bẫy và xử lý |
|---|---|---|---|
| Xem sổ | Cách xem; thêm `k` nếu xem gần nhất | Toàn bộ có số dư sau từng dòng hoặc k giao dịch mới nhất trước | `k` sai: `Lỗi: Số giao dịch phải là số nguyên dương`; menu phụ sai báo lựa chọn không hợp lệ |
| Ghi giao dịch | Loại, số tiền | Tự sinh mã tiếp theo, thêm cuối sổ, in số dư | Loại/số tiền sai báo đúng lỗi; CHI vượt số dư báo số dư hiện tại và sổ không đổi; CHI bằng số dư được phép |
| Báo cáo | Cách báo cáo | Tổng THU, CHI, số dư hoặc top 3 CHI | Không có khoản chi in `Chưa có khoản chi nào.`; menu phụ sai báo lỗi |
| Đo hiệu năng | Không có | Bảng thời gian `balance` và `sys.getsizeof` | Dùng `timeit`, quay lại menu sau khi đo |
| Thoát | Không có | Chốt ca với số dư hiện tại | Kết thúc vòng lặp |

Luồng chính: tạo bản sao sổ mẫu, in menu, đọc lựa chọn, gọi menu con; mỗi menu con bắt `ValueError`, in `Lỗi: ...` và không dừng chương trình. Hàm nghiệp vụ chỉ nhận tham số, không gọi `input()` hoặc `print()`.

## 2. Tính số dư từng dòng

Có hai cách:

1. Cách chậm: với dòng thứ `i`, cộng lại từ `OPENING` qua các giao dịch `0..i`. Số phép cộng là `1 + 2 + ... + n = n(n+1)/2`, thời gian `O(n²)`, bộ nhớ kết quả `O(n)`.
2. Cách dùng trong chương trình: giữ một biến `current_balance`, duyệt sổ đúng một lần, cập nhật rồi append số dư sau mỗi giao dịch. Có đúng `n` bước cập nhật, thời gian `O(n)`, bộ nhớ kết quả `O(n)` để trả list số dư.

Với 40.000 giao dịch, cách cộng lại có khoảng `800.020.000` lần cập nhật, nên dễ vượt 1 giây hoặc lâu hơn nhiều. Cách một lượt chỉ có 40.000 cập nhật và đáp ứng kiểm thử dưới 1 giây.

## 3. Top khoản chi và benchmark

`top_expenses` lọc các khoản CHI rồi dùng sắp xếp ổn định giảm dần theo số tiền; khi bằng nhau, thứ tự ban đầu được giữ. Nó tạo list mới và không đổi sổ gốc.

`benchmark` tạo sổ giả lập, dùng `timeit` đo trung bình một lần `balance(book)` theo mili-giây và lấy `sys.getsizeof(book)`. Kết quả đo trên máy hiện tại, Python 3.14.6:

```text
n | tính số dư (ms) | getsizeof list sổ (byte)
20000 | 0.77 | 173016
40000 | 1.67 (x2.2) | 351064
80000 | 3.07 (x1.8) | 711960
```

Thời gian của cách một lượt tăng xấp xỉ 2 lần khi `n` gấp đôi, phù hợp với `O(n)`, nhưng số đo cụ thể dao động theo máy, tải nền và bộ nhớ đệm. `getsizeof` của list chỉ tính phần bộ nhớ chứa các tham chiếu đến phần tử, không tính đệ quy các list con và dữ liệu bên trong chúng; vì vậy đây không phải tổng dung lượng sâu của cả sổ.
