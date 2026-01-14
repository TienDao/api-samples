# Web Crawler - Thu thập thông tin doanh nghiệp Việt Nam

Script Python để thu thập thông tin doanh nghiệp từ trang web danh bạ doanh nghiệp Việt Nam (trangvangvietnam.com).

## Tính năng

- Thu thập thông tin doanh nghiệp bao gồm:
  - Tên doanh nghiệp
  - Website
  - Số điện thoại
  - Email
- Tự động xử lý phân trang để lấy tất cả các trang
- Xuất dữ liệu ra file Excel
- Tự động loại bỏ trùng lặp
- Delay giữa các request để tránh bị chặn
- Logging chi tiết quá trình crawl

## Cài đặt

### Yêu cầu

- Python 3.7 trở lên

### Cài đặt thư viện

```bash
pip install -r requirements.txt
```

Hoặc cài đặt từng thư viện:

```bash
pip install requests beautifulsoup4 pandas openpyxl lxml
```

## Sử dụng

### Cách sử dụng cơ bản

```bash
python crawl_business_data.py "https://trangvangvietnam.com/categories/484645/logistics-dich-vu-logistics.html"
```

### Chỉ định tên file output

```bash
python crawl_business_data.py "URL" -o danh_sach_doanh_nghiep.xlsx
```

### Giới hạn số trang crawl

```bash
python crawl_business_data.py "URL" -m 5
```

Lệnh trên sẽ chỉ crawl 5 trang đầu tiên.

### Thay đổi độ trễ giữa các request

```bash
python crawl_business_data.py "URL" -d 3.0
```

Lệnh trên sẽ đợi 3 giây giữa mỗi request (mặc định là 2 giây).

### Các tùy chọn đầy đủ

```bash
python crawl_business_data.py "URL" \
    -o output.xlsx \        # Tên file output
    -d 2.0 \                # Delay giữa requests (giây)
    -m 10                   # Số trang tối đa
```

## Ví dụ cụ thể

### Ví dụ 1: Crawl tất cả doanh nghiệp logistics

```bash
python crawl_business_data.py \
    "https://trangvangvietnam.com/categories/484645/logistics-dich-vu-logistics.html" \
    -o logistics_companies.xlsx
```

### Ví dụ 2: Crawl 10 trang đầu tiên với delay 3 giây

```bash
python crawl_business_data.py \
    "https://trangvangvietnam.com/categories/484645/logistics-dich-vu-logistics.html" \
    -o logistics_sample.xlsx \
    -m 10 \
    -d 3.0
```

## Kết quả

Script sẽ tạo file Excel với các cột:

| Tên doanh nghiệp | Website | Số điện thoại | Email |
|------------------|---------|---------------|-------|
| Công ty A        | https://... | 0123456789 | info@... |
| Công ty B        | https://... | 0987654321 | contact@... |

## Sử dụng trong Python code

Bạn cũng có thể sử dụng script như một module:

```python
from crawl_business_data import BusinessScraper

# Tạo scraper
scraper = BusinessScraper(delay=2.0)

# Crawl một trang
businesses = scraper.scrape_page("URL_cua_trang")

# Hoặc crawl toàn bộ category với phân trang
all_businesses = scraper.scrape_category(
    "URL_category",
    max_pages=10  # Hoặc None để crawl tất cả
)

# Xuất ra Excel
scraper.export_to_excel(all_businesses, "output.xlsx")
```

## Xử lý lỗi

### Lỗi 403 Forbidden

Nếu gặp lỗi 403, website có thể đang chặn request. Thử:

1. Tăng delay giữa các request:
   ```bash
   python crawl_business_data.py "URL" -d 5.0
   ```

2. Chạy script qua VPN hoặc proxy

3. Kiểm tra xem website có yêu cầu JavaScript hay không

### Không tìm thấy dữ liệu

Nếu script không tìm thấy dữ liệu:

1. Kiểm tra xem URL có đúng không
2. Website có thể đã thay đổi cấu trúc HTML
3. Kiểm tra log để xem chi tiết lỗi

### Dữ liệu không đầy đủ

Script sẽ cố gắng extract tất cả thông tin có thể. Một số doanh nghiệp có thể không có đầy đủ thông tin (website, email, v.v.). Các trường trống sẽ để rỗng trong Excel.

## Lưu ý quan trọng

1. **Tôn trọng robots.txt**: Kiểm tra file robots.txt của website trước khi crawl
2. **Rate limiting**: Sử dụng delay hợp lý để không gây quá tải cho server
3. **Tuân thủ pháp luật**: Đảm bảo việc crawl dữ liệu tuân thủ các quy định pháp luật
4. **Sử dụng hợp lý**: Chỉ crawl khi cần thiết và sử dụng dữ liệu hợp pháp

## Tùy chỉnh

### Thêm trường dữ liệu mới

Chỉnh sửa hàm `extract_business_info()` trong file `crawl_business_data.py` để thêm các trường dữ liệu khác như địa chỉ, mã số thuế, v.v.

### Thay đổi selector

Nếu website thay đổi cấu trúc, bạn có thể cập nhật các selector trong hàm `scrape_page()`.

## Khắc phục sự cố

### Script chạy chậm

- Giảm delay: `-d 1.0`
- Giới hạn số trang: `-m 20`

### Bị chặn IP

- Tăng delay: `-d 5.0`
- Sử dụng proxy
- Chạy vào thời gian thấp điểm

### Dữ liệu bị trùng

Script tự động loại bỏ trùng lặp dựa trên tên doanh nghiệp.

## Hỗ trợ

Nếu gặp vấn đề, hãy kiểm tra:

1. Log output của script (có thông tin chi tiết về lỗi)
2. Đảm bảo đã cài đặt đúng các thư viện
3. Kiểm tra kết nối internet
4. Thử với số trang nhỏ hơn trước: `-m 1`

## License

MIT License - Sử dụng tự do cho mục đích cá nhân và thương mại.
