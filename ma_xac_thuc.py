"""Sinh mã xác thực theo bộ đếm cho thiết bị thanh toán MoMo tại cửa hàng (mô hình đơn giản hóa)."""


def otp_value_v1(seed, counter, mod):
    """Giá trị seed mũ counter rồi lấy phần dư khi chia cho mod (counter >= 0, mod >= 1).

    Giải pháp 1 (lũy thừa nhị phân lặp): duyệt từng bit của counter; ở mỗi
    bước bình phương cơ số theo modulo mod và nhân dồn vào kết quả khi bit
    bằng 1. Không dùng hàm lũy thừa có sẵn hay toán tử lũy thừa.
    Độ phức tạp: Thời gian O(log(counter)), bộ nhớ phụ O(1).
    """
    if counter < 0:
        raise ValueError("Bộ đếm không hợp lệ.")
    if mod < 1 or mod > 1000000:
        raise ValueError("Cấu hình thiết bị không hợp lệ.")
    if mod == 1:
        return 0
    if counter == 0:
        return 1

    result = 1
    base = seed % mod
    exp = counter

    while exp > 0:
        if (exp & 1) == 1:
            result = (result * base) % mod
        exp >>= 1
        if exp > 0:
            base = (base * base) % mod

    return result


def otp_value_v2(seed, counter, mod):
    """Cùng kết quả với otp_value_v1, cài theo giải pháp thứ hai.

    Giải pháp 2 (lũy thừa nhị phân đệ quy chia đôi): chia số mũ thành n // 2,
    tính lũy thừa con rồi bình phương kết quả theo modulo mod; nếu số mũ lẻ
    thì nhân thêm cơ số theo modulo mod. Không dùng hàm lũy thừa có sẵn hay
    toán tử lũy thừa.
    Độ phức tạp: Thời gian O(log(counter)), call stack tối đa O(log(counter)).
    """
    if counter < 0:
        raise ValueError("Bộ đếm không hợp lệ.")
    if mod < 1 or mod > 1000000:
        raise ValueError("Cấu hình thiết bị không hợp lệ.")
    if mod == 1:
        return 0

    base = seed % mod

    def _pow_mod_rec(n):
        if n == 0:
            return 1
        half = _pow_mod_rec(n // 2)
        prod = (half * half) % mod
        if (n % 2) == 1:
            prod = (prod * base) % mod
        return prod

    return _pow_mod_rec(counter)


def otp_message(seed, counter, mod):
    """Mã hiển thị 6 chữ số trên thiết bị, dùng giải pháp đã chọn."""
    if mod < 1 or mod > 1000000:
        return "Cấu hình thiết bị không hợp lệ."
    if counter < 0:
        return "Bộ đếm không hợp lệ."

    value = otp_value_v1(seed, counter, mod)
    return f"Mã xác thực lần {counter}: {value:06d}"


if __name__ == "__main__":
    print(otp_message(7, 3, 1000000))
    print(otp_message(123457, 10, 999983))
    print(otp_message(123457, 0, 999983))
    print(otp_message(5, 4, 1))
    print(otp_message(123457, -1, 999983))
    print(otp_message(123457, 5000, 999983))
    print(otp_message(123457, 1000000000, 999983)) 