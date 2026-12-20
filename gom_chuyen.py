"""Gom chuyến đi Xanh SM theo quận cho bảng điều phối khung giờ cao điểm."""


def group_by_district(trips, districts):
    # trips: list các cặp (mã chuyến, quận đón khách); districts: list quận cần hiển thị.
    # Trả dict: mỗi quận trong districts (đúng thứ tự, kể cả quận chưa có chuyến) -> list mã chuyến
    # theo thứ tự trong trips; chuyến ở quận ngoài districts gom vào khóa "Khác" (chỉ có khi có ít nhất một chuyến).
    groups = {district: [] for district in districts}  # mỗi quận một list riêng
    for code, district in trips:
        if district in groups:       # tra cứu dict trung bình O(1)
            groups[district].append(code)
        else:
            # "Khác" được tạo ở lần đầu và luôn được thêm sau các quận theo dõi.
            groups.setdefault("Khác", []).append(code)
    return groups


def busiest(groups):
    # Quận có nhiều chuyến nhất; bằng nhau thì lấy quận đứng trước. groups rỗng thì trả None.
    if not groups:
        return None
    ten_quan_dong_nhat = None
    so_chuyen_lon_nhat = -1
    for district, ds_chuyen in groups.items():
        so_chuyen = len(ds_chuyen)
        if so_chuyen > so_chuyen_lon_nhat:   # dùng > để giữ quận đứng trước khi bằng nhau
            ten_quan_dong_nhat = district
            so_chuyen_lon_nhat = so_chuyen
    return ten_quan_dong_nhat


if __name__ == "__main__":
    trips = [("CX101", "Ba Đình"), ("CX102", "Cầu Giấy"), ("CX103", "Ba Đình"), ("CX104", "Long Biên"),
             ("CX105", "Cầu Giấy"), ("CX106", "Ba Đình"), ("CX107", "Gia Lâm")]
    groups = group_by_district(trips, ["Ba Đình", "Cầu Giấy", "Hai Bà Trưng"])
    for district in groups:
        print(district, "->", groups[district])
    print("Đông nhất:", busiest(groups))
