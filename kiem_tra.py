"""Kiểm thử chức năng Pharmacity Expiry CLI."""

import subprocess
import sys
import unittest

from han_dung import make_lots, check_date, add_lot, sort_by_expiry, next_to_sell, expired


class TestExpiryModule(unittest.TestCase):
    def test_check_date(self):
        self.assertEqual(check_date(" 2027-01-10 "), "2027-01-10")
        for value in ["2027-1-10", "10/01/2027", "2027-13-01",
                      "2027-01-32", "2019-12-31", "abc", ""]:
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "Ngày phải có dạng YYYY-MM-DD hợp lệ"):
                    check_date(value)

    def test_add_lot_and_duplicate(self):
        lots = make_lots()
        self.assertEqual(add_lot(lots, " l05 ", " Men tiêu hóa ", "2026-09-01"), "L05")
        self.assertEqual(lots[-1], ["L05", "Men tiêu hóa", "2026-09-01"])
        before = [lot[:] for lot in lots]
        with self.assertRaisesRegex(ValueError, "Mã lô đã có: L02"):
            add_lot(lots, "l02", "Vitamin C", "2027-05-01")
        self.assertEqual(lots, before)

    def test_add_lot_empty_fields(self):
        lots = make_lots()
        with self.assertRaisesRegex(ValueError, "Mã lô không được để trống"):
            add_lot(lots, "  ", "Thuốc", "2027-01-01")
        with self.assertRaisesRegex(ValueError, "Tên thuốc không được để trống"):
            add_lot(lots, "L99", "  ", "2027-01-01")

    def test_sort_stable_data_and_non_mutating(self):
        lots = [["L09", "A", "2027-01-01"], ["L03", "B", "2027-01-01"],
                ["L01", "C", "2026-12-01"]]
        original = [lot[:] for lot in lots]
        self.assertEqual([lot[0] for lot in sort_by_expiry(lots)], ["L01", "L03", "L09"])
        self.assertEqual(lots, original)

    def test_next_to_sell_and_empty(self):
        lots = make_lots()
        self.assertEqual(next_to_sell(lots), ["L04", "Siro ho", "2026-08-05"])
        same_day = [["L09", "A", "2027-01-01"], ["L03", "B", "2027-01-01"]]
        self.assertEqual(next_to_sell(same_day)[0], "L03")
        with self.assertRaisesRegex(IndexError, "Kho trống"):
            next_to_sell([])

    def test_expired_boundary(self):
        lots = [["L01", "A", "2026-12-22"], ["L02", "B", "2026-12-23"]]
        self.assertEqual([lot[0] for lot in expired(lots, "2026-12-23")], ["L01"])
        self.assertEqual(expired(lots, "2026-12-22"), [])

    def test_insertion_sort_large_nearly_sorted(self):
        lots = [[f"L{i:04d}", "Thuốc", f"2030-{(i // 28) + 1:02d}-{(i % 28) + 1:02d}"]
                for i in range(1, 3001)]
        lots.append(["L0000", "Lệch", "2020-01-01"])
        result = sort_by_expiry(lots)
        self.assertEqual(result[0][0], "L0000")
        self.assertEqual(len(result), 3001)
        self.assertEqual(lots[-1][0], "L0000")  # Hàm không sửa kho gốc.

    def test_cli_output(self):
        # Bao gồm xem, nhập hợp lệ, mã trùng, ngày sai, xuất, tra hạn, lựa chọn sai và thoát.
        inputs = "\n".join([
            "1",
            "2", "l05", "Men tieu hoa", "2026-09-01",
            "2", "L02", "Vitamin C", "2027-05-01",
            "2", "L06", "Bang ca nhan", "2027-13-01",
            "4", "2026-08-05",
            "3",
            "9",
            "5",
        ]) + "\n"
        completed = subprocess.run(
            [sys.executable, "main.py"], input=inputs, text=True,
            cwd=__import__("pathlib").Path(__file__).resolve().parent,
            capture_output=True, timeout=10, check=True
        )
        output = completed.stdout
        self.assertIn("Đã nhập lô L05", output)
        self.assertIn("Lỗi: Mã lô đã có: L02", output)
        self.assertIn("Lỗi: Ngày phải có dạng YYYY-MM-DD hợp lệ", output)
        self.assertIn("Lỗi: Lựa chọn không hợp lệ", output)
        self.assertIn("Không có lô hết hạn", output)
        self.assertIn("Đã thoát chương trình", output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
