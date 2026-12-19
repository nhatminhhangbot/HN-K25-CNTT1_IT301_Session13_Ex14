"""Ghép chuyến đi chung (cùng điểm đón, cùng điểm đến) cho dịch vụ đi chung của Xanh SM."""


def route_of(pickup, dropoff):
    """Có sẵn. Tuyến chuẩn hóa: tuple (điểm đón, điểm đến), bỏ khoảng trắng hai đầu, chữ in hoa."""
    return (pickup.strip().upper(), dropoff.strip().upper())


def match_v1(requests):
    """Giải pháp 1: (list cặp đã ghép theo thứ tự ghép, list khách còn chờ theo thứ tự đặt)."""
    pairs = []
    waiting_entries = []  # Mỗi phần tử: [route, cust_id] theo đúng thứ tự đặt

    for cust_id, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        matched_index = None
        duplicate = False

        for idx, (w_route, w_cust) in enumerate(waiting_entries):
            if w_route == route:
                if w_cust == cust_id:
                    duplicate = True
                else:
                    matched_index = idx
                break

        if duplicate:
            continue

        if matched_index is not None:
            waiting_cust = waiting_entries.pop(matched_index)[1]
            pairs.append((waiting_cust, cust_id))
        else:
            waiting_entries.append([route, cust_id])

    waiting = [cust_id for _, cust_id in waiting_entries]
    return pairs, waiting


def match_v2(requests):
    """Giải pháp 2: cùng kết quả với giải pháp 1."""
    pairs = []
    waiting_by_route = {}
    entries = []  # (seq, route, cust_id)
    seq = 0

    for cust_id, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)

        if route in waiting_by_route:
            _, _, waiting_cust = waiting_by_route[route]
            if waiting_cust == cust_id:
                continue
            del waiting_by_route[route]
            pairs.append((waiting_cust, cust_id))
        else:
            entry = (seq, route, cust_id)
            waiting_by_route[route] = entry
            entries.append(entry)
            seq += 1

    waiting = [
        cust_id
        for seq, route, cust_id in entries
        if waiting_by_route.get(route) == (seq, route, cust_id)
    ]

    return pairs, waiting


def match_lines(requests):
    """Các dòng kết quả cho màn hình điều phối."""
    pairs, waiting = match_v2(requests)
    lines = [f"Ghép {first} + {second}" for first, second in pairs]
    if waiting:
        lines.append("Còn chờ: " + ", ".join(waiting))
    else:
        lines.append("Còn chờ: không có")
    return lines


if __name__ == "__main__":
    requests = [("KH01", "Mỹ Đình", "Nội Bài"), ("KH02", "Hoàn Kiếm", "Nội Bài"), ("KH03", "mỹ đình ", "nội bài"),
                ("KH04", "Nội Bài", "Mỹ Đình"), ("KH05", "Hoàn Kiếm",
                                                 "Nội Bài"), ("KH06", "Mỹ Đình", "Nội Bài"),
                ("KH06", "Mỹ Đình", "Nội Bài"), ("KH07", "Cầu Giấy", "Hà Đông")]
    for line in match_lines(requests):
        print(line)
    print(match_v1(requests) == match_v2(requests))
