"""Báo cáo chi tiêu theo cây danh mục cho màn hình "Quản lý chi tiêu" của ví MoMo."""


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn, ví dụ 1234567 thành "1.234.567"."""
    if amount < 0:
        return "-" + money(-amount)
    if amount < 1000:
        return str(amount)
    return money(amount // 1000) + "." + str(amount % 1000).zfill(3)


def normalize(name):
    """Có sẵn. Chuẩn hóa tên danh mục để so sánh: bỏ khoảng trắng thừa, đổi sang chữ thường."""
    return " ".join(name.split()).lower()


def category_total(category):
    """Tổng tiền của danh mục (tên, list phần tử); mỗi phần tử là số tiền hoặc danh mục con; số âm là hoàn tiền."""
    _ten_danh_muc, danh_sach_phan_tu = category
    tong = 0

    for phan_tu in danh_sach_phan_tu:
        if isinstance(phan_tu, (int, float)):
            tong += phan_tu          # cộng cả số dương lẫn số âm (hoàn tiền)
        else:
            tong += category_total(phan_tu)

    return tong


def report_lines(category, level=0):
    """List dòng báo cáo: mỗi danh mục một dòng "<thụt lề><tên>: <tổng>đ", thụt 2 dấu cách mỗi cấp, danh mục cha đứng trước danh mục con."""
    ten_danh_muc, danh_sach_phan_tu = category
    tong_tien = category_total(category)

    thut_le = "  " * level
    dong_hien_tai = thut_le + ten_danh_muc + ": " + money(tong_tien) + "đ"

    ket_qua = [dong_hien_tai]

    for phan_tu in danh_sach_phan_tu:
        if not isinstance(phan_tu, (int, float)):
            cac_dong_con = report_lines(phan_tu, level + 1)
            ket_qua.extend(cac_dong_con)

    return ket_qua


def find_path(category, name):
    """Đường dẫn "Gốc > ... > Danh mục" tới danh mục đầu tiên (theo thứ tự báo cáo) có tên trùng name sau khi chuẩn hóa; không có thì None."""
    ten_danh_muc, danh_sach_phan_tu = category

    # 1. Kiểm tra danh mục hiện tại trước.
    if normalize(ten_danh_muc) == normalize(name):
        return ten_danh_muc

    # 2. Duyệt lần lượt các nhánh con từ trái sang phải.
    for phan_tu in danh_sach_phan_tu:
        if not isinstance(phan_tu, (int, float)):
            duong_dan_con = find_path(phan_tu, name)
            if duong_dan_con is not None:
                return ten_danh_muc + " > " + duong_dan_con

    # 3. Đã duyệt hết các nhánh mà không tìm thấy.
    return None


def category_report(category):
    """Toàn bộ báo cáo dưới dạng một chuỗi nhiều dòng."""
    danh_sach_dong = report_lines(category)
    return "\n".join(danh_sach_dong)


if __name__ == "__main__":
    june = ("Tháng 6", [
        ("Ăn uống", [120000, ("Cà phê", [45000, 30000, -30000]), 85000]),
        ("Di chuyển", [("Xe ôm", [25000, 40000]), ("Xăng", [100000])]),
        ("Hóa đơn", [350000, 220000]),
        ("Giải trí", []),
    ])
    print(category_report(june))
    print(find_path(june, " xe  ÔM "))
    print(find_path(june, "Cà phê"))
    print(find_path(june, "Du lịch"))
