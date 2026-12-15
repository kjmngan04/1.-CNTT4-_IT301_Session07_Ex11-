"""Chỉnh sửa thứ tự danh sách phát: danh sách liên kết đơn, mỗi node giữ chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class EditablePlaylist:
    def __init__(self):
        self.head = None    # bài đầu danh sách phát
        self.tail = None    # bài cuối danh sách phát
        self.size = 0       # số bài
        self._codes = set() # tập mã bài hiện có để kiểm tra trùng trong O(1)

    @staticmethod
    def _normalize_code(code):
        return code.strip().upper()

    @staticmethod
    def _normalize_title(title):
        return title.strip()

    @staticmethod
    def _format_song(code, title):
        return f"{code} - {title}"

    @staticmethod
    def _code_of(node):
        return node.value.split(" - ", 1)[0]

    def add_song(self, code, title):
        """Thêm một bài vào cuối danh sách phát. Trả về thông báo (xem đề, mục 2.1)."""
        clean_code = self._normalize_code(code)
        clean_title = self._normalize_title(title)

        if clean_code in self._codes:
            return f"Bài {clean_code} đã có trong danh sách phát."

        new_node = Node(self._format_song(clean_code, clean_title))
        if self.head is None:
            # Danh sách đang trống: node mới vừa là head vừa là tail
            self.head = new_node
            self.tail = new_node
        else:
            # Nối node mới vào sau tail hiện tại rồi dời tail sang node mới
            self.tail.next = new_node
            self.tail = new_node

        self.size += 1
        self._codes.add(clean_code)
        return f"Đã thêm: {new_node.value}"

    def insert_after(self, after_code, code, title):
        """Chèn một bài mới ngay sau bài có mã after_code. Trả về thông báo (xem đề, mục 2.2)."""
        clean_after = self._normalize_code(after_code)
        clean_code = self._normalize_code(code)
        clean_title = self._normalize_title(title)

        # Bẫy 1: kiểm tra trùng mã trước khi tìm bài mốc
        if clean_code in self._codes:
            return f"Bài {clean_code} đã có trong danh sách phát."

        # Tìm node mốc có mã clean_after
        current = self.head
        while current is not None and self._code_of(current) != clean_after:
            current = current.next

        # Bẫy 2: không tìm thấy bài mốc (bao gồm cả danh sách trống)
        if current is None:
            return f"Không tìm thấy bài {clean_after} để chèn sau."

        new_node = Node(self._format_song(clean_code, clean_title))
        # Bước 1: nối node mới tới phần phía sau bài mốc trước để không làm rơi mất đuôi danh sách
        new_node.next = current.next
        # Bước 2: nối bài mốc tới node mới
        current.next = new_node

        # Bẫy 3: nếu chèn sau bài cuối thì phải dời tail sang node mới
        if current is self.tail:
            self.tail = new_node

        self.size += 1
        self._codes.add(clean_code)
        return f"Đã chèn: {new_node.value} (sau {clean_after})"

    def move_to_top(self, code):
        """Đưa bài có mã code lên đầu danh sách phát. Trả về thông báo (xem đề, mục 2.3)."""
        clean_code = self._normalize_code(code)

        # Bẫy 5: danh sách trống
        if self.head is None:
            return f"Không tìm thấy bài {clean_code} trong danh sách phát."

        # Bẫy 5: bài đã ở đầu danh sách (kể cả khi danh sách chỉ có 1 bài)
        if self._code_of(self.head) == clean_code:
            return f"Bài {clean_code} đã ở đầu danh sách phát."

        # Duyệt giữ con trỏ prev đứng ngay trước current để có thể gỡ current
        prev = self.head
        current = self.head.next
        while current is not None and self._code_of(current) != clean_code:
            prev = current
            current = current.next

        # Bẫy 5: không tìm thấy bài trong danh sách
        if current is None:
            return f"Không tìm thấy bài {clean_code} trong danh sách phát."

        # Gỡ current khỏi vị trí hiện tại bằng cách nối prev bỏ qua current
        prev.next = current.next
        # Bẫy 4: nếu current là bài cuối, lùi tail về prev (prev.next lúc này đã là None)
        if current is self.tail:
            self.tail = prev

        # Nối chính node current lên trước head hiện tại và cập nhật head
        current.next = self.head
        self.head = current

        return f"Đã đưa lên đầu: {current.value}"

    def to_lines(self):
        """Trả về list các dòng hiển thị danh sách phát (xem đề, mục 2.4)."""
        if self.head is None:
            return ["Danh sách phát đang trống."]

        lines = []
        index = 1
        current = self.head
        while current is not None:
            lines.append(f"{index}. {current.value}")
            index += 1
            current = current.next
        return lines


if __name__ == "__main__":
    playlist = EditablePlaylist()
    print(playlist.add_song("ZM001", "Bình minh trên phố"))
    print(playlist.add_song("  zm002 ", " Mưa đêm "))
    print(playlist.add_song("ZM003", "Đường về nhà"))
    print(playlist.insert_after("zm001", "ZM004", "Phố cũ"))
    print(playlist.insert_after("ZM999", "ZM005", "Gió qua thềm"))
    print(playlist.insert_after("ZM002", "zm004", "Phố cũ"))
    print(playlist.insert_after("ZM003", "ZM005", "Gió qua thềm"))
    print(playlist.add_song("ZM006", "Ngày nắng"))
    for line in playlist.to_lines():
        print(line)
    print(playlist.move_to_top("ZM001"))
    print(playlist.move_to_top("ZM999"))
    print(playlist.move_to_top("zm006"))
    print(playlist.add_song("ZM007", "Đêm thành phố"))
    for line in playlist.to_lines():
        print(line)
    print("Số bài:", playlist.size, "| bài cuối:", playlist.tail.value)