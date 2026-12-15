# Phân tích và thiết kế: sắp xếp lại danh sách phát

## 1. Input / Output

Mọi mã bài (`code`, `after_code`) trước khi xử lý đều được chuẩn hóa bằng `strip().upper()`; tên bài (`title`) được chuẩn hóa bằng `strip()`.

| Chức năng                               | Đầu vào (kiểu dữ liệu)                                 | Trả về khi hợp lệ (`str` hoặc `list[str]`)            | Trả về trong các bẫy                                                                                                                                                                                   |
| --------------------------------------- | ------------------------------------------------------ | ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `add_song(code, title)`                 | `code: str`, `title: str`                              | `str`: `"Đã thêm: <CODE> - <TITLE>"`                  | - Mã bài đã tồn tại: `"Bài <CODE> đã có trong danh sách phát."`                                                                                                                                        |
| `insert_after(after_code, code, title)` | `after_code: str`, `code: str`, `title: str`           | `str`: `"Đã chèn: <CODE> - <TITLE> (sau <AFTER>)"`    | - Bẫy 1 (trùng mã, kiểm tra trước): `"Bài <CODE> đã có trong danh sách phát."`<br>- Bẫy 2 (không có bài mốc / danh sách trống): `"Không tìm thấy bài <AFTER> để chèn sau."`<br>- Bẫy 3 (chèn sau bài cuối): vẫn trả về hợp lệ và cập nhật `tail = new_node` |
| `move_to_top(code)`                     | `code: str`                                            | `str`: `"Đã đưa lên đầu: <CODE> - <TITLE>"`           | - Bẫy 4 (đưa bài cuối lên đầu): vẫn trả về hợp lệ và lùi `tail = prev` (`tail.next = None`)<br>- Bẫy 5a (bài đã ở đầu, gồm cả danh sách 1 bài): `"Bài <CODE> đã ở đầu danh sách phát."`<br>- Bẫy 5b (không tìm thấy / danh sách trống): `"Không tìm thấy bài <CODE> trong danh sách phát."` |
| `to_lines()`                            | Không có tham số                                       | `list[str]`: `["1. <CODE> - <TITLE>", ...]`           | - Danh sách trống: `["Danh sách phát đang trống."]`                                                                                                                                                    |

## 2. Giải pháp

### insert_after: thứ tự gán hai liên kết, hình vẽ khi gán ngược thứ tự

Giả sử cần chèn `new_node` (`ZM004`) ngay sau bài mốc `current` (`ZM001`) trong danh sách `ZM001 -> ZM002 -> ZM003 -> None`.

**Thứ tự gán đúng:**
1. Gán `new_node.next = current.next` (nối `ZM004` tới `ZM002` trước).
2. Gán `current.next = new_node` (nối `ZM001` tới `ZM004`).
3. Nếu `current is self.tail` (chèn sau bài cuối), cập nhật `self.tail = new_node`.

```text
Đúng thứ tự:
  Bước 1: new_node.next = current.next
    ZM001 ------> ZM002 -> ZM003 -> None
                    ^
    ZM004 ----------+

  Bước 2: current.next = new_node
    ZM001 -> ZM004 -> ZM002 -> ZM003 -> None
```

**Chuyện gì xảy ra nếu gán ngược thứ tự?**
Nếu gán `current.next = new_node` trước rồi mới gán `new_node.next = current.next`:
- Ngay sau lệnh đầu tiên, liên kết từ `ZM001` tới `ZM002` bị ghi đè mất → toàn bộ phần sau (`ZM002 -> ZM003`) bị đứt rời và mất dấu hoàn toàn.
- Ở lệnh thứ hai, vì `current.next` lúc này chính là `new_node`, lệnh `new_node.next = current.next` trở thành `new_node.next = new_node` → `ZM004` tự trỏ vào chính nó, tạo vòng lặp vô hạn khi duyệt danh sách!

```text
Ngược thứ tự (SAI):
  Bước 1: current.next = new_node
    ZM001 -> ZM004        (mất liên kết!)  ZM002 -> ZM003 -> None

  Bước 2: new_node.next = current.next  (== new_node)
             +----+
             v    |
    ZM001 -> ZM004+       (vòng lặp vô hạn!)
```

### move_to_top: node cần giữ khi duyệt, hình vẽ hai trường hợp (bài ở giữa, bài ở cuối)

Vì là **danh sách liên kết đơn** (chỉ có con trỏ `next`, không có `prev`), để gỡ một node `current` khỏi vị trí hiện tại, ta phải sửa liên kết `next` của **node đứng ngay trước nó**. Do đó khi duyệt phải giữ thêm con trỏ **`prev`** luôn đi sau `current` một bước (`prev.next == current`).

**Trường hợp 1: Bài cần đưa lên nằm ở giữa** (ví dụ đưa `ZM002` lên đầu trong `ZM001 -> ZM002 -> ZM003 -> None`)

Các liên kết cần sửa:
1. `prev.next = current.next` (`ZM001.next = ZM003`, gỡ `ZM002` khỏi giữa).
2. `current.next = self.head` (`ZM002.next = ZM001`, nối `ZM002` trước đầu cũ).
3. `self.head = current` (`head` chuyển sang `ZM002`).
(`tail` vẫn giữ nguyên là `ZM003`).

```text
Trước:
  head                       tail
   |                          |
  ZM001 -> ZM002 -> ZM003 -> None
   prev    current

Bước 1 (prev.next = current.next):
  ZM001 ----------> ZM003 -> None
           ZM002

Bước 2 & 3 (current.next = head; head = current):
  head                       tail
   |                          |
  ZM002 -> ZM001 -> ZM003 -> None
```

**Trường hợp 2: Bài cần đưa lên nằm ở cuối** (ví dụ đưa `ZM003` lên đầu trong `ZM001 -> ZM002 -> ZM003 -> None`)

Các liên kết và con trỏ cần sửa:
1. `prev.next = current.next` (`ZM002.next = None`, gỡ `ZM003` khỏi cuối).
2. Vì `current is self.tail`, cập nhật `self.tail = prev` (`tail` lùi về `ZM002`, lúc này `tail.next` đã là `None`).
3. `current.next = self.head` (`ZM003.next = ZM001`).
4. `self.head = current` (`head` chuyển sang `ZM003`).

```text
Trước:
  head                       tail
   |                          |
  ZM001 -> ZM002 -> ZM003 -> None
            prev    current

Bước 1 & 2 (prev.next = current.next; tail = prev):
  head      tail
   |         |
  ZM001 -> ZM002 -> None      ZM003

Bước 3 & 4 (current.next = head; head = current):
  head                       tail
   |                          |
  ZM003 -> ZM001 -> ZM002 -> None
```

## 3. Mã giả

### insert_after

```text
HÀM insert_after(after_code, code, title):
    clean_after = after_code.strip().upper()
    clean_code  = code.strip().upper()
    clean_title = title.strip()

    NẾU clean_code đã có trong tập mã _codes:
        TRẢ VỀ "Bài " + clean_code + " đã có trong danh sách phát."

    current = head
    TRONG KHI current != None VÀ mã_của(current) != clean_after:
        current = current.next

    NẾU current == None:
        TRẢ VỀ "Không tìm thấy bài " + clean_after + " để chèn sau."

    new_node = Node(clean_code + " - " + clean_title)
    new_node.next = current.next
    current.next  = new_node

    NẾU current == tail:
        tail = new_node

    size = size + 1
    thêm clean_code vào _codes
    TRẢ VỀ "Đã chèn: " + new_node.value + " (sau " + clean_after + ")"
```

### move_to_top

```text
HÀM move_to_top(code):
    clean_code = code.strip().upper()

    NẾU head == None:
        TRẢ VỀ "Không tìm thấy bài " + clean_code + " trong danh sách phát."

    NẾU mã_của(head) == clean_code:
        TRẢ VỀ "Bài " + clean_code + " đã ở đầu danh sách phát."

    prev = head
    current = head.next
    TRONG KHI current != None VÀ mã_của(current) != clean_code:
        prev = current
        current = current.next

    NẾU current == None:
        TRẢ VỀ "Không tìm thấy bài " + clean_code + " trong danh sách phát."

    prev.next = current.next
    NẾU current == tail:
        tail = prev

    current.next = head
    head = current

    TRẢ VỀ "Đã đưa lên đầu: " + current.value
```

## 4. Big-O thời gian (n là số bài)

| Chức năng      | Big-O  | Lý do                                                                                                                                    |
| -------------- | ------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `add_song`     | $O(1)$ | Kiểm tra trùng mã qua tập `_codes` (`set`) tốn $O(1)$ trung bình, và nối node mới vào cuối qua con trỏ `tail` tốn $O(1)$.                |
| `insert_after` | $O(n)$ | Kiểm tra trùng mã tốn $O(1)$, nhưng phải duyệt tuyến tính từ `head` để tìm bài mốc `after_code` (tốn $O(n)$); thao tác chèn node tốn $O(1)$. |
| `move_to_top`  | $O(n)$ | Phải duyệt tuyến tính từ `head` để tìm node có mã `code` (và giữ `prev`), tốn $O(n)$; thao tác gỡ và nối lên đầu tốn $O(1)$.             |
| `to_lines`     | $O(n)$ | Phải duyệt qua toàn bộ $n$ node từ `head` đến `None` để định dạng từng dòng hiển thị.                                                    |

Trong `move_to_top`: phần tìm tốn **$O(n)$**, phần gỡ và nối tốn **$O(1)$**.

So với list Python: phần tìm vị trí của bài theo mã đều tốn $O(n)$, nhưng khác nhau ở **phần gỡ và chèn lên đầu**: với danh sách liên kết đơn, chỉ cần đổi vài con trỏ trong **$O(1)$** (không di chuyển dữ liệu nào khác); còn với list Python, xóa phần tử ở giữa/cuối rồi chèn vào vị trí `0` (`pop` + `insert(0, ...)`) phải **dời (shift) hàng loạt phần tử** trong bộ nhớ, tốn thêm **$O(n)$**.
