"""Tự kiểm tra bài làm TH06."""
import os as _os
import subprocess as _sp
import sys as _sys
import threading as _threading


def run_limited(task, seconds, message):
    box, errors = [], []
    def target():
        try:
            box.append(task())
        except BaseException as error:
            errors.append(error)
    worker = _threading.Thread(target=target, daemon=True)
    worker.start()
    worker.join(seconds)
    if errors:
        raise errors[0]
    assert box, message
    return box[0]


def run_cli(seconds=10):
    keys = "\n".join(KEYS) + "\n"
    env = dict(_os.environ, PYTHONIOENCODING="utf-8")
    try:
        result = _sp.run([_sys.executable, "main.py"], input=keys, capture_output=True,
                         text=True, encoding="utf-8", timeout=seconds, env=env)
    except _sp.TimeoutExpired:
        raise AssertionError("main.py không dừng")
    if "NotImplementedError" in result.stderr:
        raise NotImplementedError
    assert "Traceback" not in result.stderr, result.stderr
    return result.stdout


def appear_in_order(output, lines):
    position = 0
    for line in lines:
        found = output.find(line, position)
        assert found >= 0, f'không thấy "{line}" hoặc sai thứ tự'
        position = found + len(line)


from so_quy import make_book, balance, running_balances, next_code, add_tx, totals, top_expenses, benchmark


def raises(message, task):
    try:
        task()
    except ValueError as error:
        assert str(error) == message
        return
    raise AssertionError(f'phải báo lỗi "{message}"')


def check_balance():
    book = make_book()
    assert balance(book) == 3150000 and balance([]) == 2000000
    assert running_balances(book) == [2450000, 2330000, 3310000, 3010000, 3225000, 3150000]
    assert running_balances([]) == []


def check_running_fast():
    book = [[f"GD{k}", "THU", 1000] for k in range(40000)]
    got = run_limited(lambda: running_balances(book), 1, "40.000 giao dịch quá 1 giây")
    assert got[-1] == 2000000 + 40000 * 1000


def check_add():
    book = make_book()
    assert next_code(book) == "GD007" and next_code([]) == "GD001"
    assert add_tx(book, " chi ", "500000") == ["GD007", "CHI", 500000]
    assert balance(book) == 2650000
    cases = [
        (("rut", "1000"), "Loại giao dịch phải là THU hoặc CHI"),
        (("THU", "0"), "Số tiền phải là số nguyên dương"),
        (("THU", "-5"), "Số tiền phải là số nguyên dương"),
        (("THU", "1.5"), "Số tiền phải là số nguyên dương"),
        (("CHI", "2650001"), "Không đủ tiền trong quỹ: số dư 2.650.000đ"),
    ]
    for args, message in cases:
        before = [tx[:] for tx in book]
        raises(message, lambda: add_tx(book, *args))
        assert book == before
    assert add_tx(book, "CHI", "2650000")[2] == 2650000 and balance(book) == 0


def check_report():
    book = make_book()
    assert totals(book) == (1645000, 495000, 3150000)
    assert [tx[0] for tx in top_expenses(book, 3)] == ["GD004", "GD002", "GD006"]
    assert book == make_book()
    tie = [["A", "CHI", 5], ["B", "THU", 9], ["C", "CHI", 5]]
    assert [tx[0] for tx in top_expenses(tie, 3)] == ["A", "C"]
    assert top_expenses([], 3) == []


def check_benchmark():
    rows = run_limited(lambda: benchmark((1000, 2000), number=3), 10, "đo hiệu năng quá 10 giây")
    assert [row[0] for row in rows] == [1000, 2000] and all(row[1] > 0 for row in rows)
    assert rows[1][2] > rows[0][2] > 1000 * 8


def check_cli():
    output = run_cli()
    appear_in_order(output, [
        "GD001 | THU | 450.000đ | số dư 2.450.000đ",
        "GD006 | CHI | 75.000đ | số dư 3.150.000đ",
        "Đã ghi GD007. Số dư: 2.650.000đ", "GD007 | CHI | 500.000đ",
        "GD006 | CHI | 75.000đ", "Lỗi: Không đủ tiền trong quỹ: số dư 2.650.000đ",
        "Lỗi: Loại giao dịch phải là THU hoặc CHI",
        "Lỗi: Số tiền phải là số nguyên dương",
        "Tổng thu: 1.645.000đ | Tổng chi: 995.000đ | Số dư: 2.650.000đ",
        "1. GD007 | CHI | 500.000đ", "Lỗi: Số giao dịch phải là số nguyên dương",
        "Lựa chọn không hợp lệ.", "n | tính số dư (ms) | getsizeof list sổ (byte)",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        "Chốt ca với số dư 2.650.000đ. Tạm biệt!",
    ])


CHECKS = [
    ("số dư cuối và số dư sau từng giao dịch", check_balance),
    ("số dư từng dòng của 40.000 giao dịch trong 1 giây", check_running_fast),
    ("ghi giao dịch và dữ liệu sai", check_add),
    ("tổng thu chi, top khoản chi", check_report),
    ("hàm benchmark", check_benchmark),
    ("chạy thử main.py với các thao tác mẫu", check_cli),
]

KEYS = [
    '1', '1', '2', 'chi', '500000', '1', '2', '2', '2', 'CHI', '99999999',
    '2', 'rut', '100000', '2', 'THU', '0', '3', '1', '3', '2', '1', '2', 'abc',
    '3', '9', '4', '0', '5',
]


if __name__ == "__main__":
    passed = 0
    for name, check in CHECKS:
        try:
            check()
            print("ĐẠT      |", name)
            passed += 1
        except NotImplementedError:
            print("CHƯA LÀM |", name)
        except AssertionError as error:
            print("CHƯA ĐẠT |", name, "-", error)
        except Exception as error:
            print("LỖI      |", name, "-", type(error).__name__, error)
    print(f"Kết quả: {passed}/{len(CHECKS)} mục đạt")
