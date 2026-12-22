"""Quản lý lô thuốc theo hạn dùng ở nhà thuốc Pharmacity: hết hạn trước, xuất trước."""


def make_lots():
    """Có sẵn. Dữ liệu mẫu: list các lô [mã lô, tên thuốc, hạn dùng YYYY-MM-DD] theo thứ tự nhập kho."""
    return [["L01", "Paracetamol 500mg", "2027-03-15"], ["L02", "Vitamin C", "2026-11-30"],
            ["L03", "Oresol", "2027-01-10"], ["L04", "Siro ho", "2026-08-05"]]


def check_date(text):
    """Ngày dạng YYYY-MM-DD, năm 2020-2040, tháng 01-12, ngày 01-31; trả chuỗi đã bỏ khoảng trắng; sai thì ValueError."""
    value = str(text).strip()
    # Kiểm tra cả cấu trúc và giới hạn từng thành phần theo yêu cầu đề bài.
    if len(value) != 10 or value[4:5] != "-" or value[7:8] != "-":
        raise ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")
    year_text = value[:4]
    month_text = value[5:7]
    day_text = value[8:10]
    if not (year_text.isdigit() and month_text.isdigit() and day_text.isdigit()):
        raise ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")
    year, month, day = int(year_text), int(month_text), int(day_text)
    if not (2020 <= year <= 2040 and 1 <= month <= 12 and 1 <= day <= 31):
        raise ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")
    return value


def add_lot(lots, code, drug, date_text):
    """Nhập lô mới vào cuối; mã lô viết hoa, không trùng; trả mã lô."""
    normalized_code = str(code).strip().upper()
    normalized_drug = str(drug).strip()
    if not normalized_code:
        raise ValueError("Mã lô không được để trống")
    if any(lot[0] == normalized_code for lot in lots):
        raise ValueError(f"Mã lô đã có: {normalized_code}")
    if not normalized_drug:
        raise ValueError("Tên thuốc không được để trống")
    valid_date = check_date(date_text)
    lots.append([normalized_code, normalized_drug, valid_date])
    return normalized_code


def sort_by_expiry(lots):
    """List MỚI các lô xếp hạn dùng tăng dần, cùng hạn thì theo mã lô; Insertion sort, không sửa lots."""
    result = [lot[:] for lot in lots]
    # Khóa so sánh gồm hạn dùng và mã lô.
    for index in range(1, len(result)):
        current = result[index]
        current_key = (current[2], current[0])
        position = index - 1
        while position >= 0 and (result[position][2], result[position][0]) > current_key:
            result[position + 1] = result[position]
            position -= 1
        result[position + 1] = current
    return result


def next_to_sell(lots):
    """Lấy ra lô có hạn dùng sớm nhất (cùng hạn: mã nhỏ hơn) để bán trước; trả lô đó."""
    if not lots:
        raise IndexError("Kho trống")
    earliest_index = 0
    for index in range(1, len(lots)):
        if (lots[index][2], lots[index][0]) < (lots[earliest_index][2], lots[earliest_index][0]):
            earliest_index = index
    return lots.pop(earliest_index)


def expired(lots, today_text):
    """Các lô có hạn dùng TRƯỚC ngày today, xếp theo hạn dùng."""
    today = check_date(today_text)
    sorted_lots = sort_by_expiry(lots)
    result = []
    for lot in sorted_lots:
        if lot[2] < today:
            result.append(lot)
    return result
