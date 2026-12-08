# Phản biện mã do AI viết: thống kê chi tiêu theo nhóm lồng nhau

## 1. Các bộ dữ liệu thử

| Bộ | Dữ liệu | Hàm | Kết quả đúng | Kết quả của mã AI | Đúng / Sai | Sau khi sửa |
|---|---|---|---|---|---|---|
| 1 | [100000, -40000] | total_spending | 60000 | 100000 | Sai | 60000 |
| 2 | [120000, [45000, -45000]] | total_spending | 120000 | 165000 | Sai | 120000 |
| 3 | [[]] | count_transactions | 0 | 1 | Sai | 0 |
| 4 | [10000, [20000]] | count_transactions | 2 | 3 | Sai | 2 |
| 5 | [[[10000]], [20000]] | deepest_level | 3 | 2 | Sai | 3 |
| 6 | Lồng 5000 cấp chứa số 1000 | total_spending / total_spending_loop | 1000 | RecursionError | Sai | 1000 (với total_spending_loop) |

## 2. Các lỗi tìm được

| Lỗi | Bộ dữ liệu làm lộ lỗi | Dòng lệnh gây lỗi | Nguyên nhân |
|---|---|---|---|
| 1 | [100000, -40000] | elif item > 0: (trong total_spending) | Mã AI chỉ cộng các số dương và bỏ qua số âm, trong khi số âm là khoản hoàn tiền phải được trừ vào tổng. |
| 2 | [[]] | count += 1 + count_transactions(item) (trong count_transactions) | Mã AI cộng thêm 1 cho chính nhóm con (list), trong khi nhóm chỉ để sắp xếp và không phải giao dịch. |
| 3 | [[[10000]], [20000]] | deepest = deepest_level(item) + 1 (trong deepest_level) | Mã AI ghi đè trực tiếp biến deepest bằng độ sâu của nhóm con đang xét thay vì giữ giá trị lớn nhất, nên nhóm nông ở sau sẽ đè mất nhóm sâu ở trước. |
| 4 | Dữ liệu lồng 5000 cấp | Lời gọi đệ quy trong cả 3 hàm | Python giới hạn độ sâu call stack (mặc định 1000), dữ liệu lồng quá sâu làm tràn ngăn xếp gọi hàm và sinh lỗi RecursionError. |

### Chạy tay lỗi 1

Dữ liệu: [100000, -40000] với hàm total_spending của AI:

| Bước | Biến item | Nhánh thực hiện | Biến total |
|---|---|---|---|
| Khởi tạo | - | total = 0 | 0 |
| Lặp 1 | 100000 | elif item > 0 đúng -> total += 100000 | 100000 |
| Lặp 2 | -40000 | type(item) == list sai, item > 0 sai -> bỏ qua | 100000 |
| Kết thúc | - | return total | 100000 (sai, đúng phải là 60000) |

### Chạy tay lỗi 2

Dữ liệu: [[]] với hàm count_transactions của AI:

| Bước | Hàm đang chạy | Biến item | Nhánh thực hiện | Biến count |
|---|---|---|---|---|
| 1 | count_transactions([[]]) | - | count = 0 | 0 |
| 2 | count_transactions([[]]) | [] | type(item) == list đúng -> gọi count_transactions([]) | chờ kết quả |
| 3 | count_transactions([]) | - | Vòng lặp không chạy, trả về 0 | 0 |
| 4 | count_transactions([[]]) | [] | count += 1 + 0 | 1 |
| 5 | Kết thúc | - | return count | 1 (sai, đúng phải là 0) |

### Chạy tay lỗi 3

Dữ liệu: [[[10000]], [20000]] với hàm deepest_level của AI:

| Bước | Phần tử đang xét ở tầng ngoài | Kết quả gọi đệ quy | Giá trị deepest sau bước |
|---|---|---|---|
| Khởi tạo | - | - | 1 |
| Lặp 1 | [[10000]] | deepest_level([[10000]]) trả về 2 | deepest = 2 + 1 = 3 |
| Lặp 2 | [20000] | deepest_level([20000]) trả về 1 | deepest = 1 + 1 = 2 (ghi đè mất số 3) |
| Kết thúc | - | - | Trả về 2 (sai, đúng phải là 3) |

### Ba câu hỏi kiểm tra cho hàm chứa lỗi

1. total_spending(items):
   - Cơ sở: items rỗng hoặc chỉ chứa số nguyên (không có list con) -> vòng lặp cộng trực tiếp từng số vào total và trả về total (nếu rỗng trả về 0).
   - Phần ghép: Khi gặp phần tử là list con, cộng kết quả total_spending(item) vào total; khi gặp số nguyên (cả dương, âm, 0), cộng thẳng vào total.
   - Tiến về cơ sở: Mỗi lần gọi đệ quy truyền vào nhóm con item có độ sâu lồng giảm đi 1 cấp so với items, nên sẽ tiến dần về danh sách không còn nhóm con (hoặc rỗng).

2. count_transactions(items):
   - Cơ sở: items rỗng (trả về 0) hoặc không chứa list con (mỗi số nguyên cộng 1 vào count).
   - Phần ghép: Khi gặp list con, cộng count_transactions(item) vào count (không cộng thêm 1 cho bản thân list); khi gặp số nguyên, cộng 1 vào count.
   - Tiến về cơ sở: Mỗi lần gọi đệ quy đi vào một nhóm con có độ sâu lồng nhỏ hơn 1 cấp, dần tới nhóm chỉ có số hoặc nhóm rỗng.

3. deepest_level(items):
   - Cơ sở: items rỗng hoặc không chứa list con -> vòng lặp không gặp list nào nên giữ nguyên deepest = 1 và trả về 1.
   - Phần ghép: Với mỗi nhóm con item, tính level = deepest_level(item) + 1 và cập nhật deepest = max(deepest, level).
   - Tiến về cơ sở: Mỗi lần gọi đệ quy đi vào nhóm con có độ sâu lồng giảm đi 1 cấp, tiến dần về danh sách phẳng (độ sâu 1).

## 3. Độ sâu call stack

Dữ liệu lồng d cấp cần d tầng gọi hàm (cộng thêm các frame gọi bên ngoài). Báo RecursionError từ khoảng 1001 cấp (Python 3.15.2 với sys.getrecursionlimit() = 1000, đã thử thực tế với d = 1001 và d = 5000).

## 4. Nhật ký giữ – sửa – loại bỏ

| Phần trong mã của AI | Quyết định (giữ / sửa / loại bỏ) | Lý do |
|---|---|---|
| Cách nhận biết nhóm con type(item) == list | Giữ | Dữ liệu đầu vào chỉ gồm số nguyên và list, kiểm tra đúng kiểu list để phân biệt nhóm con với giao dịch. |
| elif item > 0 trong total_spending | Sửa | Đổi thành nhánh else: total += item để cộng cả số âm (hoàn tiền) và số 0 thay vì bỏ qua. |
| count += 1 + count_transactions(item) | Sửa | Bỏ số 1 cộng thêm, sửa thành count += count_transactions(item) vì nhóm chỉ để sắp xếp, không phải giao dịch. |
| deepest = deepest_level(item) + 1 | Sửa | Sửa thành so sánh lấy giá trị lớn nhất (if level > deepest: deepest = level) để nhóm nông phía sau không ghi đè nhóm sâu phía trước. |
| Lời giải thích "xử lý được mọi độ sâu" | Loại bỏ | Không đúng thực tế vì Python giới hạn độ sâu call stack (mặc định 1000); dữ liệu lồng 5000 cấp sẽ gây RecursionError. |

## 5. Giải pháp thứ hai

Ý tưởng: Dùng vòng lặp while kết hợp một ngăn xếp (stack) tự quản lý bằng list để duyệt toàn bộ các nhóm lồng nhau. Ban đầu đưa danh sách gốc items vào stack; ở mỗi bước lấy một danh sách từ đỉnh stack ra duyệt các phần tử: nếu là số nguyên thì cộng vào total, nếu là list thì đẩy vào stack để xử lý tiếp. Cách này không tạo thêm frame trên call stack và không làm thay đổi list đầu vào.

Mã giả:

    hàm total_spending_loop(items):
        total <- 0
        stack <- [items]
        khi stack còn phần tử:
            current <- lấy phần tử trên cùng của stack
            với mỗi item trong current:
                nếu item là list:
                    đẩy item vào stack
                ngược lại:
                    total <- total + item
        trả về total

| Tiêu chí | total_spending (đệ quy, đã sửa) | total_spending_loop |
|---|---|---|
| Thời gian (Big-O) | O(N), với N là tổng số phần tử (cả số và list) ở mọi cấp | O(N), với N là tổng số phần tử ở mọi cấp |
| Bộ nhớ phụ (Big-O) | O(D) trên call stack, với D là độ sâu lồng nhau tối đa | O(D + W) trên heap (tối đa O(N) nếu nhiều nhánh lồng rộng) |
| Độ sâu dữ liệu chịu được | Giới hạn bởi recursionlimit của Python (~1000 cấp) | Không bị giới hạn call stack, chạy tốt với 5000+ cấp |
| Dễ đọc | Rất ngắn gọn, bám sát định nghĩa lồng nhau | Dễ hiểu nhưng dài hơn một chút do phải quản lý stack |
| Phù hợp với dữ liệu thường / dữ liệu lỗi | Tốt cho dữ liệu thường (2-3 cấp); thất bại với dữ liệu lỗi 5000 cấp | Chạy ổn định cho cả dữ liệu thường (2-3 cấp) lẫn dữ liệu lỗi (5000 cấp) |

Giải pháp chọn cho màn hình và lý do: Chọn total_spending_loop (giải pháp dùng vòng lặp và ngăn xếp tường minh) cho màn hình ứng dụng thực tế, vì tốc độ vẫn là O(N) nhưng an toàn tuyệt đối trước dữ liệu lỗi nhập từ ứng dụng cũ (5000 cấp) mà không làm sập chương trình vì RecursionError.
