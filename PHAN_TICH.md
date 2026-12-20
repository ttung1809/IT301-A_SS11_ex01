# Phân tích lỗi: gom chuyến theo quận

## 1. Chạy tay kịch bản (mã hiện tại)

Ký hiệu `L0` là list ban đầu do `dict.fromkeys(...)` sinh ra; `L1`, `L2` là các list mới được tạo khi gặp chuyến ngoài danh sách theo dõi.

| Chuyến | `groups` sau chuyến |
|---|---|
| Ban đầu | `Ba Đình`, `Cầu Giấy`, `Hai Bà Trưng` cùng trỏ tới `L0 = []` |
| `CX101` (Ba Đình) | Cả ba quận cùng trỏ tới `L0 = ['CX101']` |
| `CX102` (Cầu Giấy) | Cả ba quận cùng trỏ tới `L0 = ['CX101', 'CX102']` |
| `CX103` (Ba Đình) | Cả ba quận cùng trỏ tới `L0 = ['CX101', 'CX102', 'CX103']` |
| `CX104` (Long Biên) | Ba quận theo dõi vẫn là `L0`; thêm `"Khác": L1 = ['CX104']` |
| `CX105` (Cầu Giấy) | Ba quận theo dõi cùng thêm `CX105` vào `L0`; `"Khác"` vẫn là `L1 = ['CX104']` |
| `CX106` (Ba Đình) | `L0 = ['CX101', 'CX102', 'CX103', 'CX105', 'CX106']`; `"Khác"` vẫn là `L1 = ['CX104']` |
| `CX107` (Gia Lâm) | `"Khác"` bị gán list mới `L2 = ['CX107']`; `L1` không còn trong `groups` |

Kết quả cuối của mã cũ:

```text
Ba Đình      -> L0 = ['CX101', 'CX102', 'CX103', 'CX105', 'CX106']
Cầu Giấy     -> L0 = ['CX101', 'CX102', 'CX103', 'CX105', 'CX106']
Hai Bà Trưng -> L0 = ['CX101', 'CX102', 'CX103', 'CX105', 'CX106']
Khác         -> L2 = ['CX107']
```

**Số đối tượng list khác nhau trong `groups`:** `groups` có 4 giá trị list nhưng chỉ có **2 đối tượng list khác nhau** sau khi chạy xong (một list dùng chung cho ba quận theo dõi và một list của `"Khác"`). Trong cả quá trình còn có `L1` bị bỏ khi `CX107` ghi đè `"Khác"`, nên tổng cộng có 3 đối tượng list được tạo; ban đầu chỉ có 1 đối tượng.

Kiểm chứng bằng `id(...)` (thực hiện trên **bản mã cũ trước khi sửa**):

```python
id(groups["Ba Đình"]) == id(groups["Cầu Giấy"]) == id(groups["Hai Bà Trưng"])  # True
id(groups["Ba Đình"]) == id(groups["Khác"])                                     # False
len({id(v) for v in groups.values()})                                           # 2
init = group_by_district([], ["Ba Đình", "Cầu Giấy", "Hai Bà Trưng"])
len({id(v) for v in init.values()})                                             # 1
```

Một lần chạy mã cũ cho thấy ba quận theo dõi cùng `id = 2465304848064`, còn `"Khác"` có `id = 2465304838656` (giá trị cụ thể của `id` thay đổi giữa các lần chạy, nhưng quan hệ bằng/khác thì không đổi). Với bản đã sửa, ba list ban đầu phải có ba `id` khác nhau (`len({id(v) for v in init.values()}) == 3`).

## 2. Vì sao các quận dùng chung list

`dict.fromkeys(districts, [])` chỉ thực hiện biểu thức `[]` **một lần**, tạo một đối tượng list duy nhất, rồi gán cùng tham chiếu đó cho mọi khóa. Hàm không sao chép sâu giá trị; nó chỉ lặp qua các khóa và gán cùng một giá trị. Vì list là đối tượng thay đổi được (mutable), khi append qua bất kỳ khóa nào thì tất cả khóa còn lại đều nhìn thấy phần tử mới.

Cách khởi tạo đúng để mỗi quận có list riêng:

```python
groups = {district: [] for district in districts}
```

Hoặc:

```python
groups = {}
for district in districts:
    groups[district] = []
```

Mỗi lần lặp tạo ra một list `[]` mới. Có thể kiểm chứng lại: `len({id(v) for v in groups.values()})` phải bằng số khóa (trước khi thêm `"Khác"`).

## 3. Lỗi của khóa `"Khác"`

Dòng gây lỗi là:

```python
groups["Khác"] = [code]
```

Mỗi khi gặp một chuyến ngoài danh sách, dòng này tạo list mới và **ghi đè** giá trị cũ của khóa `"Khác"`. Vì vậy chỉ chuyến ngoài danh sách cuối cùng còn lại; các chuyến trước đó bị mất.

Sửa bằng `setdefault`:

```python
groups.setdefault("Khác", []).append(code)
```

Hoặc bằng `if`:

```python
if "Khác" not in groups:
    groups["Khác"] = []
groups["Khác"].append(code)
```

Hai cách có cùng độ phức tạp: mỗi chuyến chỉ thực hiện tra cứu khóa trong dict trung bình `O(1)` rồi append `O(1)`, nên tổng là `O(n + k)` trung bình. `setdefault` gọn hơn và gộp việc tạo list lẫn append trong một thao tác.

## 4. `max(groups, key=len)` so sánh gì

`max(groups, key=len)` duyệt các **khóa** của `groups` (là các chuỗi tên quận) và gọi `len` trên từng khóa. Nó đang so sánh **độ dài tên quận**, không phải số phần tử trong list chuyến của quận.

Với kịch bản, các khóa là `"Ba Đình"`, `"Cầu Giấy"`, `"Hai Bà Trưng"`, `"Khác"`; `"Hai Bà Trưng"` có tên dài nhất nên `max` trả về `"Hai Bà Trưng"`, dù list của quận này rỗng. Vì vậy xe dự phòng bị điều sai.

Viết lại `busiest` bằng một vòng lặp:

```python
def busiest(groups):
    if not groups:
        return None
    ten_quan_dong_nhat = None
    so_chuyen_lon_nhat = -1
    for district, ds_chuyen in groups.items():
        so_chuyen = len(ds_chuyen)
        if so_chuyen > so_chuyen_lon_nhat:
            ten_quan_dong_nhat = district
            so_chuyen_lon_nhat = so_chuyen
    return ten_quan_dong_nhat
```

## 5. Quy tắc khi bằng nhau

Nếu đổi `>` thành `>=`, khi hai quận có cùng số chuyến lớn nhất thì quận **sau** trong thứ tự duyệt sẽ được chọn, vì phép so sánh vẫn đúng và biến kết quả bị gán lại. Ví dụ `{"Ba Đình": ["A"], "Cầu Giấy": ["B"]}`: dùng `>` trả `"Ba Đình"`, dùng `>=` trả `"Cầu Giấy"`.

Đặc tả cần quy tắc rõ ràng cho trường hợp bằng nhau vì kết quả phải xác định và công bằng: trưởng ca cần biết chính xác xe dự phòng vào quận nào, không phụ thuộc thứ tự duyệt hay cách cài đặt. Quy tắc “bằng nhau thì lấy quận đứng trước” cũng giúp kết quả ổn định khi giữ nguyên thứ tự bảng điều phối.

## 6. Độ phức tạp

Sau khi sửa, với `n` chuyến và `k` quận theo dõi:

- Khởi tạo `groups`: `O(k)`.
- Vòng lặp qua `n` chuyến: mỗi chuyến kiểm tra `district in groups` trung bình `O(1)` (tra cứu bảng băm), rồi append `O(1)`. Tổng thời gian trung bình `O(n + k)`.
- Bộ nhớ: `O(n + k)` vì lưu `n` mã chuyến và `k` khóa (kể cả các list rỗng), cộng thêm tối đa một khóa `"Khác"`.
- `busiest`: duyệt `k` khóa, mỗi lần `len(list)` là `O(1)`, nên `O(k)` thời gian và `O(1)` bộ nhớ phụ.

Không kiểm tra `district in districts` vì `districts` là list: phép `in` trên list là tìm tuần tự `O(k)`, làm cả vòng lặp thành `O(nk)`. Kiểm tra `district in groups` trên dict cho trung bình `O(1)` vì dict tra cứu theo bảng băm.

## 7. Thứ tự khóa

Sau khi sửa, các khóa là:

```text
các quận trong districts (đúng thứ tự districts) -> "Khác" (nếu có)
```

dict của Python 3.7+ giữ thứ tự chèn. Ta chèn lần lượt các quận theo `districts` trước, sau đó mới dùng `setdefault("Khác", [])` khi gặp chuyến ngoài danh sách đầu tiên. Vì vậy `"Khác"` luôn được thêm sau tất cả các quận theo dõi và không bị di chuyển khi append; không cần sắp xếp. Nếu không có chuyến ngoài danh sách, khóa `"Khác"` không được tạo.

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Không có chuyến: `trips=[]`, `districts=["Ba Đình", "Cầu Giấy"]` | `{"Ba Đình": [], "Cầu Giấy": []}`; `busiest` trả `"Ba Đình"` (bằng 0 chuyến, lấy quận đầu) | Khớp |
| Mọi chuyến ngoài danh sách: `trips=[("CX1", "Long Biên"), ("CX2", "Gia Lâm")]`, `districts=["Ba Đình", "Cầu Giấy"]` | `{"Ba Đình": [], "Cầu Giấy": [], "Khác": ["CX1", "CX2"]}`; `busiest` trả `"Khác"` | Khớp |
| Danh sách quận rỗng: `trips=[("CX1", "Ba Đình"), ("CX2", "Long Biên")]`, `districts=[]` | `{"Khác": ["CX1", "CX2"]}`; `busiest` trả `"Khác"` | Khớp |
| Hai quận bằng số chuyến: `trips=[("A", "Ba Đình"), ("B", "Cầu Giấy")]`, `districts=["Ba Đình", "Cầu Giấy"]` | `{"Ba Đình": ["A"], "Cầu Giấy": ["B"]}`; hai quận đều 1 chuyến, `busiest` trả `"Ba Đình"` | Khớp |
| Quận tên dài nhất nhưng ít chuyến nhất: `trips=[("CX1", "Ba Đình"), ("CX2", "Cầu Giấy")]`, `districts=["Hai Bà Trưng", "Ba Đình", "Cầu Giấy"]` | `Hai Bà Trưng` có list rỗng; `busiest` trả `"Ba Đình"` (Ba Đình và Cầu Giấy cùng 1 chuyến, Ba Đình đứng trước) | Khớp |

Sau khi sửa, `python gom_chuyen.py` in đúng kết quả yêu cầu và `python -m pytest -q` cho kết quả **5 passed**.
