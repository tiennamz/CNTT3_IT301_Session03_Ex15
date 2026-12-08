"""Thống kê chi tiêu theo nhóm lồng nhau trên màn hình "Quản lý chi tiêu" của ví MoMo."""


def total_spending(items):
    # Tổng tiền của mọi giao dịch trong items, kể cả giao dịch nằm trong các nhóm con.
    # Mỗi phần tử là một số tiền (số nguyên, có thể âm nếu hoàn tiền) hoặc một nhóm con (list).
    total = 0
    for item in items:
        if type(item) == list:
            total += total_spending(item)
        else:
            total += item
    return total


def count_transactions(items):
    # Số giao dịch (số tiền) trong items, kể cả trong các nhóm con (nhóm không phải giao dịch).
    count = 0
    for item in items:
        if type(item) == list:
            count += count_transactions(item)
        else:
            count += 1
    return count


def deepest_level(items):
    # Số cấp sâu nhất: list không có nhóm con là 1 cấp.
    deepest = 1
    for item in items:
        if type(item) == list:
            level = deepest_level(item) + 1
            if level > deepest:
                deepest = level
    return deepest


def total_spending_loop(items):
    # Tổng tiền của mọi giao dịch bằng vòng lặp và ngăn xếp tường minh (không đệ quy, không sửa list đầu vào).
    total = 0
    stack = [items]
    while stack:
        current = stack.pop()
        for item in current:
            if type(item) == list:
                stack.append(item)
            else:
                total += item
    return total


if __name__ == "__main__":
    spending = [120000, [45000, 30000], 15000]
    print("Tổng chi tiêu:", total_spending(spending))
    print("Số giao dịch:", count_transactions([120000, 45000, 15000]))
    print("Số cấp sâu nhất:", deepest_level([120000, [45000, [30000]]]))
    print("Tháng chưa có giao dịch:", total_spending([]))

    print("--- Kiểm chứng các bộ dữ liệu thử ---")
    print("Bộ 1 (hoàn tiền ngoài cùng):", total_spending([100000, -40000]))
    print("Bộ 2 (hoàn tiền trong nhóm):", total_spending([120000, [45000, -45000]]))
    print("Bộ 3 (nhóm rỗng):", count_transactions([[]]))
    print("Bộ 4 (đếm có nhóm con):", count_transactions([10000, [20000]]))
    print("Bộ 5 (nhóm sâu nhất ở đầu):", deepest_level([[[10000]], [20000]]))

    deep_5000 = 1000
    for _ in range(4999):
        deep_5000 = [deep_5000]
    print("Bộ 6 (lồng 5000 cấp - loop):", total_spending_loop(deep_5000))
