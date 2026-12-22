"""Giao diện dòng lệnh Pharmacity Expiry CLI."""

from han_dung import make_lots, add_lot, sort_by_expiry, next_to_sell, expired


def show_menu():
    print("\n===== PHARMACITY - LÔ THUỐC THEO HẠN DÙNG =====")
    print("1. Xem lô theo hạn dùng")
    print("2. Nhập lô mới")
    print("3. Xuất lô hết hạn trước")
    print("4. Lô đã hết hạn tính đến ngày")
    print("5. Thoát")


def show_lots(lots):
    for code, drug, expiry in lots:
        print(f"{code} | {drug} | {expiry}")


def main():
    lots = make_lots()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            show_lots(sort_by_expiry(lots))
        elif choice == "2":
            code = input("Mã lô: ")
            drug = input("Tên thuốc: ")
            date_text = input("Hạn dùng (YYYY-MM-DD): ")
            try:
                new_code = add_lot(lots, code, drug, date_text)
                print(f"Đã nhập lô {new_code}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "3":
            try:
                lot = next_to_sell(lots)
                print(f"Đã xuất lô: {lot[0]} | {lot[1]} | {lot[2]}")
            except IndexError:
                print("Lỗi: Kho trống")
        elif choice == "4":
            date_text = input("Ngày kiểm tra (YYYY-MM-DD): ")
            try:
                old_lots = expired(lots, date_text)
                if old_lots:
                    show_lots(old_lots)
                else:
                    print("Không có lô hết hạn")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "5":
            print("Đã thoát chương trình")
            break
        else:
            print("Lỗi: Lựa chọn không hợp lệ")


if __name__ == "__main__":
    main()
