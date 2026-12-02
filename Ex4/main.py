"""Chương trình menu dòng lệnh sổ quỹ Circle K."""

from so_quy import make_book, money, balance, running_balances, add_tx, totals, top_expenses, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    print()
    print("===== CIRCLE K LÊ LỢI - SỔ QUỸ TRONG CA =====")
    print("1. Xem sổ quỹ")
    print("2. Ghi giao dịch")
    print("3. Báo cáo")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def format_tx(tx):
    """Một dòng giao dịch: mã, loại và số tiền."""
    return f"{tx[0]} | {tx[1]} | {money(tx[2])}"


def _parse_positive_count(text):
    value = text.strip()
    if not value.isdigit() or int(value) == 0:
        raise ValueError("Số giao dịch phải là số nguyên dương")
    return int(value)


def view_menu(book):
    print("1. Toàn bộ kèm số dư  2. k giao dịch gần nhất")
    choice = input("Chọn cách xem: ").strip()
    if choice == "1":
        balances = running_balances(book)
        for transaction, current_balance in zip(book, balances):
            print(f"{format_tx(transaction)} | số dư {money(current_balance)}")
    elif choice == "2":
        try:
            count = _parse_positive_count(input("Số giao dịch: "))
        except ValueError as error:
            print(f"Lỗi: {error}")
            return
        selected = book[-count:] if count < len(book) else book[:]
        for transaction in reversed(selected):
            print(format_tx(transaction))
    else:
        print("Lựa chọn không hợp lệ.")


def add_menu(book):
    kind = input("Loại (THU/CHI): ")
    amount = input("Số tiền (đồng): ")
    try:
        transaction = add_tx(book, kind, amount)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Đã ghi {transaction[0]}. Số dư: {money(balance(book))}")


def report_menu(book):
    print("1. Tổng thu, tổng chi, số dư  2. Top 3 khoản chi lớn nhất")
    choice = input("Chọn báo cáo: ").strip()
    if choice == "1":
        total_income, total_expense, current_balance = totals(book)
        print(f"Tổng thu: {money(total_income)} | Tổng chi: {money(total_expense)} | "
              f"Số dư: {money(current_balance)}")
    elif choice == "2":
        expenses = top_expenses(book, 3)
        if not expenses:
            print("Chưa có khoản chi nào.")
            return
        for index, transaction in enumerate(expenses, 1):
            print(f"{index}. {format_tx(transaction)}")
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    print("n | tính số dư (ms) | getsizeof list sổ (byte)")
    rows = benchmark(SIZES)
    previous = None
    for size, elapsed, byte_size in rows:
        if previous is None:
            print(f"{size} | {elapsed:.2f} | {byte_size}")
        else:
            ratio = elapsed / previous[1] if previous[1] else 0
            print(f"{size} | {elapsed:.2f} (x{ratio:.1f}) | {byte_size}")
        previous = (size, elapsed, byte_size)


def main():
    book = make_book()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            view_menu(book)
        elif choice == "2":
            add_menu(book)
        elif choice == "3":
            report_menu(book)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print(f"Chốt ca với số dư {money(balance(book))}. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
