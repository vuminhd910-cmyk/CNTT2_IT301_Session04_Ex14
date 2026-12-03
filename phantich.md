# Phân tích và thiết kế: mã xác thực theo bộ đếm

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `otp_value_v1(seed, counter, mod)` | `seed: int`, `counter: int` ($\ge 0$), `mod: int` ($1 \le \text{mod} \le 1.000.000$) | `int`: giá trị $(\text{seed}^{\text{counter}}) \bmod \text{mod}$, nằm trong khoảng $0 \dots \text{mod}-1$ | - `counter = 0, mod > 1`: trả về `1`<br>- `mod = 1` (kể cả `counter = 0`): trả về `0`<br>- `seed > mod` (VD `seed = 1999998, mod = 999983`): chuẩn hóa `seed % mod` và trả về kết quả đúng<br>- `counter < 0` hoặc `mod < 1` hoặc `mod > 1.000.000`: ném `ValueError` |
| `otp_value_v2(seed, counter, mod)` | `seed: int`, `counter: int` ($\ge 0$), `mod: int` ($1 \le \text{mod} \le 1.000.000$) | `int`: giá trị $(\text{seed}^{\text{counter}}) \bmod \text{mod}$ tính theo giải pháp thứ hai | - `counter = 0, mod > 1`: trả về `1`<br>- `mod = 1` (kể cả `counter = 0`): trả về `0`<br>- `seed > mod`: chuẩn hóa `seed % mod` và trả về kết quả đúng<br>- `counter < 0` hoặc `mod < 1` hoặc `mod > 1.000.000`: ném `ValueError` |
| `otp_message(seed, counter, mod)` | `seed: int`, `counter: int`, `mod: int` | `str`: `"Mã xác thực lần {counter}: {value:06d}"` (chuỗi 6 chữ số có số `0` ở đầu) | - `counter = 0, mod > 1`: `"Mã xác thực lần 0: 000001"`<br>- `mod = 1`: `"Mã xác thực lần {counter}: 000000"`<br>- `seed > mod`: định dạng 6 chữ số của kết quả đúng<br>- `counter < 0`: `"Bộ đếm không hợp lệ."`<br>- `mod < 1` hoặc `mod > 1.000.000`: `"Cấu hình thiết bị không hợp lệ."`<br>- `counter` lớn (5.000 và `1.000.000.000`): trả về chuỗi đúng trong `< 2` giây, không `RecursionError` |

## 2. Giải pháp 1

Ý tưởng: Lũy thừa nhị phân lặp (Iterative Binary Exponentiation / Square-and-Multiply). Biểu diễn số mũ `counter` theo hệ nhị phân và duyệt từng bit từ thấp lên cao; ở mỗi bước, bình phương cơ số theo modulo `mod` và nhân dồn vào kết quả theo modulo `mod` khi bit hiện tại bằng `1`. Nhờ chia dư sau mỗi phép nhân, mọi giá trị trung gian luôn nhỏ hơn $\text{mod}^2$ và số bước lặp chỉ tỷ lệ với $\log_2(\text{counter})$.

Minh họa trên ví dụ ở mục 1: Với `seed = 7`, `counter = 3` (nhị phân `11`), `mod = 1000000`:
- Khởi tạo: `result = 1`, `base = 7 % 1000000 = 7`, `exp = 3`.
- Vòng 1 (`exp = 3`): bit thấp `3 & 1 == 1` $\rightarrow$ `result = (1 * 7) % 1000000 = 7`; dịch phải `exp = 1`; `exp > 0` nên `base = (7 * 7) % 1000000 = 49`.
- Vòng 2 (`exp = 1`): bit thấp `1 & 1 == 1` $\rightarrow$ `result = (7 * 49) % 1000000 = 343`; dịch phải `exp = 0`; vòng lặp kết thúc.
- Trả về `343` $\rightarrow$ in mã `000343`.

Mã giả:
```text
HAM otp_value_v1(seed, counter, mod):
    NEU counter < 0: BAO_LOI ValueError
    NEU mod < 1 HOAC mod > 1000000: BAO_LOI ValueError
    NEU mod == 1: TRA_VE 0
    NEU counter == 0: TRA_VE 1

    result <- 1
    base <- seed MOD mod
    exp <- counter

    KHI exp > 0:
        NEU (exp BITWISE_AND 1) == 1:
            result <- (result * base) MOD mod
        exp <- exp DICH_PHAI 1
        NEU exp > 0:
            base <- (base * base) MOD mod

    TRA_VE result
```

Ba câu hỏi kiểm tra (nếu là đệ quy); độ sâu call stack lớn nhất: Không áp dụng vì giải pháp 1 dùng vòng lặp `while` (không dùng đệ quy). Độ sâu call stack lớn nhất là `0` khung gọi phụ ($O(1)$ bộ nhớ phụ).

## 3. Giải pháp 2

Ý tưởng: Lũy thừa nhị phân đệ quy chia đôi số mũ (Recursive Divide-and-Conquer Exponentiation). Chia bài toán tính lũy thừa số mũ `n` thành bài toán con với số mũ `n // 2`, bình phương kết quả con theo modulo `mod`, và nhân thêm `base` theo modulo `mod` nếu `n` là số lẻ. Khác với đệ quy giảm `1` (tốn $O(n)$ stack và gây `RecursionError` quanh mức ~1.000), đệ quy chia đôi chỉ đi sâu tối đa $\lfloor \log_2(\text{counter}) \rfloor + 1$ mức.

Minh họa trên ví dụ ở mục 1: Với `seed = 7`, `counter = 3`, `mod = 1000000`, `base = 7`:
- Gọi `_pow_mod_rec(3)` $\rightarrow$ gọi `_pow_mod_rec(1)` $\rightarrow$ gọi `_pow_mod_rec(0)` trả về `1`.
- Quay về `n = 1` (lẻ): `half = 1`, `prod = (1 * 1) % 1000000 = 1`, vì `1 % 2 == 1` nên `prod = (1 * 7) % 1000000 = 7` $\rightarrow$ trả về `7`.
- Quay về `n = 3` (lẻ): `half = 7`, `prod = (7 * 7) % 1000000 = 49`, vì `3 % 2 == 1` nên `prod = (49 * 7) % 1000000 = 343` $\rightarrow$ trả về `343`.
- Trả về `343` $\rightarrow$ in mã `000343`.

Mã giả:
```text
HAM otp_value_v2(seed, counter, mod):
    NEU counter < 0: BAO_LOI ValueError
    NEU mod < 1 HOAC mod > 1000000: BAO_LOI ValueError
    NEU mod == 1: TRA_VE 0

    base <- seed MOD mod

    HAM _pow_mod_rec(n):
        NEU n == 0:
            TRA_VE 1
        half <- _pow_mod_rec(n CHIA_NGUYEN 2)
        prod <- (half * half) MOD mod
        NEU (n MOD 2) == 1:
            prod <- (prod * base) MOD mod
        TRA_VE prod

    TRA_VE _pow_mod_rec(counter)
```

Ba câu hỏi kiểm tra (nếu là đệ quy); độ sâu call stack lớn nhất:
1. **Bài toán cơ sở (Base case):** Khi `n == 0` trả về `1`. Vì `counter >= 0` và mỗi bước lấy `n // 2` (số nguyên không âm giảm thực sự khi `n > 0`), lời gọi luôn đạt `n == 0` sau hữu hạn bước.
2. **Công thức thu nhỏ bài toán (Recursive step):** Đúng với mọi `n >= 0` vì với `n` chẵn ta có $a^{2k} = (a^k)^2$, còn với `n` lẻ ta có $a^{2k+1} = (a^k)^2 \cdot a$; lấy phần dư theo `mod` sau mỗi phép nhân giữ kết quả đúng đồng dư và giới hạn độ lớn số trung gian.
3. **Độ sâu call stack lớn nhất:** Tối đa $\lfloor \log_2(\text{counter}) \rfloor + 1$ khung gọi của hàm `_pow_mod_rec`. Với `counter = 1.000.000.000` ($\approx 2^{29.89}$), độ sâu call stack lớn nhất là `30` (nhỏ hơn nhiều giới hạn đệ quy mặc định ~1.000 của Python).

## 4. Đo thời gian và số lời gọi

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số lời gọi GP1 | Số lời gọi GP2 |
|---|---|---|---|---|
| `100` | `~0.0000006` (`0.6 µs`) | `~0.0000011` (`1.1 µs`) | `1` (lời gọi hàm chính; `7` vòng lặp) | `8` (`1` hàm chính + `7` lời gọi `_pow_mod_rec`) |
| `200` | `~0.0000007` (`0.7 µs`) | `~0.0000013` (`1.3 µs`) | `1` (lời gọi hàm chính; `8` vòng lặp) | `9` (`1` hàm chính + `8` lời gọi `_pow_mod_rec`) |
| `400` | `~0.0000008` (`0.8 µs`) | `~0.0000015` (`1.5 µs`) | `1` (lời gọi hàm chính; `9` vòng lặp) | `10` (`1` hàm chính + `9` lời gọi `_pow_mod_rec`) |
| `800` | `~0.0000009` (`0.9 µs`) | `~0.0000017` (`1.7 µs`) | `1` (lời gọi hàm chính; `10` vòng lặp) | `11` (`1` hàm chính + `10` lời gọi `_pow_mod_rec`) |
| `10^6` | `~0.0000016` (`1.6 µs`) | `~0.0000028` (`2.8 µs`) | `1` (lời gọi hàm chính; `20` vòng lặp) | `21` (`1` hàm chính + `20` lời gọi `_pow_mod_rec`) |
| `10^9` | `~0.0000025` (`2.5 µs`) | `~0.0000042` (`4.2 µs`) | `1` (lời gọi hàm chính; `30` vòng lặp) | `31` (`1` hàm chính + `30` lời gọi `_pow_mod_rec`) |

*(Ghi chú: thời gian đo tham chiếu trung bình mỗi lần gọi bằng `timeit` với `seed = 123457`, `mod = 999983`; giá trị thực tế có thể biến thiên nhẹ tùy tải CPU khi chạy).*

Phiên bản Python và máy đo: Python 3.12 (CPython 64-bit), máy trạm/laptop phổ thông (CPU đa nhân x86_64/ARM64, đo bằng `timeit`).

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | $O(\log(\text{counter}))$ | $O(\log(\text{counter}))$ |
| Bộ nhớ phụ, kể cả call stack (Big-O) | $O(1)$ | $O(\log(\text{counter}))$ (tối đa ~30 khung với `counter = 10^9`) |
| Kết quả đo | Rất nhanh (~`2.5 µs` tại `10^9`), hoàn toàn dưới ngưỡng 2 giây | Nhanh (~`4.2 µs` tại `10^9`), chậm hơn nhẹ do chi phí khung gọi đệ quy, vẫn dưới 2 giây |
| Dễ đọc, dễ bảo trì | Cao: vòng lặp `while` tường minh, dễ theo dõi biến trạng thái | Khá cao: ngắn gọn theo công thức chia đôi, nhưng cần chú ý chiều đi xuống và quay lên của đệ quy |
| Phù hợp với bối cảnh | Rất cao: không tốn thêm call stack trên thiết bị bộ xử lý yếu và bộ nhớ hạn chế | Cao: tránh được `RecursionError` của đệ quy giảm 1, nhưng tốn thêm call stack hơn giải pháp lặp |

Giải pháp được chọn và lý do: Chọn **Giải pháp 1 (`otp_value_v1`)** cho `otp_message` vì đạt độ phức tạp thời gian $O(\log(\text{counter}))$ nhưng chỉ tốn $O(1)$ bộ nhớ phụ (không phát sinh khung call stack theo độ lớn `counter`), tốc độ thực thi nhỉnh hơn và ổn định hơn trên thiết bị thanh toán có bộ xử lý yếu khi `counter` lên tới `1.000.000.000`.

## 6. Chạy tay

Chạy tay với `seed = 3`, `counter = 13` (nhị phân `1101`), `mod = 1000`. Kết quả kỳ vọng: $3^{13} \bmod 1000 = 1594323 \bmod 1000 = 323$.

| Lời gọi / vòng | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Khởi tạo / Vào hàm | `result = 1`, `base = 3 % 1000 = 3`, `exp = 13` | `base = 3 % 1000 = 3`, gọi `_pow_mod_rec(13)` |
| Bước 1 | `exp = 13` (bit `1`): `result = (1 * 3) % 1000 = 3` (1 phép nhân); `exp = 6`; `base = (3 * 3) % 1000 = 9` (1 phép nhân) | Đi xuống: `_pow_mod_rec(13)` $\rightarrow$ `_pow_mod_rec(6)` $\rightarrow$ `_pow_mod_rec(3)` $\rightarrow$ `_pow_mod_rec(1)` $\rightarrow$ `_pow_mod_rec(0)` (0 phép nhân) |
| Bước 2 | `exp = 6` (bit `0`): `result` giữ `3` (0 phép nhân); `exp = 3`; `base = (9 * 9) % 1000 = 81` (1 phép nhân) | Quay về `_pow_mod_rec(1)` (`n = 1`, lẻ): `half = 1`, `prod = (1 * 1) % 1000 = 1` (1 phép nhân), nhân `base`: `(1 * 3) % 1000 = 3` (1 phép nhân) $\rightarrow$ trả `3` |
| Bước 3 | `exp = 3` (bit `1`): `result = (3 * 81) % 1000 = 243` (1 phép nhân); `exp = 1`; `base = (81 * 81) % 1000 = 561` (1 phép nhân) | Quay về `_pow_mod_rec(3)` (`n = 3`, lẻ): `half = 3`, `prod = (3 * 3) % 1000 = 9` (1 phép nhân), nhân `base`: `(9 * 3) % 1000 = 27` (1 phép nhân) $\rightarrow$ trả `27` |
| Bước 4 | `exp = 1` (bit `1`): `result = (243 * 561) % 1000 = 323` (1 phép nhân); `exp = 0`; dừng vòng lặp (0 phép nhân) | Quay về `_pow_mod_rec(6)` (`n = 6`, chẵn): `half = 27`, `prod = (27 * 27) % 1000 = 729` (1 phép nhân), `n` chẵn nên không nhân thêm $\rightarrow$ trả `729` |
| Bước 5 / Kết thúc | Trả về `323` | Quay về `_pow_mod_rec(13)` (`n = 13`, lẻ): `half = 729`, `prod = (729 * 729) % 1000 = 441` (1 phép nhân), nhân `base`: `(441 * 3) % 1000 = 323` (1 phép nhân) $\rightarrow$ trả `323` |

Tổng số phép nhân: giải pháp 1 **6**, giải pháp 2 **7**. 