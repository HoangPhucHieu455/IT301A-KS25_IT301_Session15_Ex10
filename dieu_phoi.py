"""Thứ tự lấy hàng cho kho Lazada theo mức ưu tiên và giờ đặt."""

LABELS = ["Hỏa tốc", "Nhanh", "Tiêu chuẩn"]


def priority_rank(label):
    """Hạng của mức ưu tiên (0 = Hỏa tốc, 1 = Nhanh, 2 = Tiêu chuẩn), không phân biệt hoa thường và khoảng trắng; sai thì -1."""
    if not isinstance(label, str):
        return -1
    normalized = label.strip().lower()
    for rank, standard_label in enumerate(LABELS):
        if normalized == standard_label.lower():
            return rank
    return -1


def time_to_minutes(text):
    """Đổi "HH:MM" (00:00 đến 23:59) ra số phút từ 0 giờ; sai dạng thì -1."""
    if not isinstance(text, str) or len(text) != 5 or text[2] != ":":
        return -1
    hour_text = text[:2]
    minute_text = text[3:]
    if not (hour_text.isascii() and hour_text.isdigit() and minute_text.isascii() and minute_text.isdigit()):
        return -1
    hour = int(hour_text)
    minute = int(minute_text)
    if 0 <= hour <= 23 and 0 <= minute <= 59:
        return hour * 60 + minute
    return -1


def insertion_sort_records(records):
    """Sắp xếp tại chỗ danh sách (khóa_so_sánh, dòng_in) bằng Insertion sort.
    Dữ liệu kho gần xếp xong (chỉ vài đơn Hỏa tốc mới thêm vào cuối) nên đạt O(n + k) rất nhanh."""
    for i in range(1, len(records)):
        current = records[i]
        current_key = current[0]
        j = i - 1
        while j >= 0 and records[j][0] > current_key:
            records[j + 1] = records[j]
            j -= 1
        records[j + 1] = current


def dispatch_order(orders):
    """Các dòng thứ tự lấy hàng: đơn hợp lệ đã xếp, rồi các dòng "Bỏ qua ..." theo thứ tự nhận."""
    if not orders:
        return ["Không có đơn"]

    valid_records = []
    skipped_lines = []

    for order_code, raw_priority, raw_time in orders:
        # Kiểm tra mức ưu tiên trước, rồi mới kiểm tra giờ
        rank = priority_rank(raw_priority)
        if rank == -1:
            skipped_lines.append(f"Bỏ qua {order_code}: mức ưu tiên '{raw_priority}' không hợp lệ")
            continue

        minutes = time_to_minutes(raw_time)
        if minutes == -1:
            skipped_lines.append(f"Bỏ qua {order_code}: giờ '{raw_time}' không hợp lệ")
            continue

        # Bộ (rank, minutes, order_code) giúp so sánh đủ 3 quy tắc trong một phép so sánh tuple
        sort_key = (rank, minutes, order_code)
        display_line = f"{order_code} | {LABELS[rank]} | {raw_time}"
        valid_records.append((sort_key, display_line))

    insertion_sort_records(valid_records)

    result_lines = [record[1] for record in valid_records]
    result_lines.extend(skipped_lines)
    return result_lines


if __name__ == "__main__":
    orders = [("LZ1001", "Tiêu chuẩn", "08:05"), ("LZ1002", "Nhanh", "08:20"),
              ("LZ1003", " hỏa tốc ", "08:40"), ("LZ1004", "Nhanh", "07:55"),
              ("LZ1005", "Siêu tốc", "08:00"), ("LZ1006", "Hỏa tốc", "08:40"),
              ("LZ1007", "Nhanh", "25:10"), ("LZ0999", "Hỏa tốc", "08:40")]
    for line in dispatch_order(orders):
        print(line)
    print(dispatch_order([]))
