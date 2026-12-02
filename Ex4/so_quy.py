"""Nghiệp vụ sổ quỹ tiền mặt trong ca của Circle K Lê Lợi."""

import sys
import timeit

OPENING = 2000000
SAMPLE_BOOK = [
    ["GD001", "THU", 450000], ["GD002", "CHI", 120000], ["GD003", "THU", 980000],
    ["GD004", "CHI", 300000], ["GD005", "THU", 215000], ["GD006", "CHI", 75000],
]


def make_book():
    """Có sẵn. Trả về bản sao sổ quỹ mẫu."""
    return [tx[:] for tx in SAMPLE_BOOK]


def make_big_book(n):
    """Có sẵn. Sổ quỹ giả lập n giao dịch dùng để đo hiệu năng."""
    return [[f"GD{k + 1:03d}", "THU" if k % 3 else "CHI", 1000 + k % 7 * 500] for k in range(n)]


def money(amount):
    """Có sẵn. 3150000 -> "3.150.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def balance(book):
    """Tính số dư cuối từ tiền đầu ca và các giao dịch."""
    current_balance = OPENING
    for transaction in book:
        if transaction[1] == "THU":
            current_balance += transaction[2]
        else:
            current_balance -= transaction[2]
    return current_balance


def running_balances(book):
    """Trả về số dư sau từng giao dịch trong một lượt duyệt."""
    current_balance = OPENING
    balances = []
    for transaction in book:
        if transaction[1] == "THU":
            current_balance += transaction[2]
        else:
            current_balance -= transaction[2]
        balances.append(current_balance)
    return balances


def next_code(book):
    """Mã giao dịch tiếp theo, ít nhất ba chữ số."""
    return f"GD{len(book) + 1:03d}"


def add_tx(book, kind_text, amount_text):
    """Ghi giao dịch vào cuối sổ sau khi kiểm tra loại, tiền và số dư."""
    kind = kind_text.strip().upper()
    if kind not in ("THU", "CHI"):
        raise ValueError("Loại giao dịch phải là THU hoặc CHI")
    value = amount_text.strip()
    if not value.isdigit() or int(value) == 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    amount = int(value)
    if kind == "CHI":
        current_balance = balance(book)
        if amount > current_balance:
            raise ValueError(f"Không đủ tiền trong quỹ: số dư {money(current_balance)}")
    transaction = [next_code(book), kind, amount]
    book.append(transaction)
    return transaction


def totals(book):
    """Trả về tổng THU, tổng CHI và số dư cuối."""
    total_income = 0
    total_expense = 0
    for transaction in book:
        if transaction[1] == "THU":
            total_income += transaction[2]
        else:
            total_expense += transaction[2]
    return total_income, total_expense, OPENING + total_income - total_expense


def top_expenses(book, k):
    """Trả về k khoản CHI lớn nhất, giữ thứ tự sổ khi bằng nhau."""
    expenses = [transaction for transaction in book if transaction[1] == "CHI"]
    return sorted(expenses, key=lambda transaction: transaction[2], reverse=True)[:k]


def benchmark(sizes, number=10):
    """Đo thời gian một lần balance và kích thước list sổ."""
    results = []
    for size in sizes:
        book = make_big_book(size)
        elapsed = timeit.timeit(lambda: balance(book), number=number)
        results.append((size, elapsed * 1000 / number, sys.getsizeof(book)))
    return results
