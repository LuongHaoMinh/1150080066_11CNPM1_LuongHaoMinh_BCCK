# Dữ liệu

| Thư mục | Nội dung |
| --- | --- |
| `raw/` | [MANIFEST.json](raw/MANIFEST.json) ghi nguồn, thời điểm tải, sha256 của mọi tệp gốc; [iana_rdap_dns.json](raw/iana_rdap_dns.json) là tệp bootstrap RDAP. Các tệp gốc khác tải lại bằng `python -m nrdphish.cli download` |
| `interim/` | Cache truy vấn DNS và RDAP ngày 30/11/2026 |
| `processed/` | Dữ liệu đã làm sạch và đặc trưng dùng để huấn luyện |
| `survey/` | Bảng khảo sát công trình, bộ dữ liệu và siêu dữ liệu Crossref của tài liệu tham khảo |

Hai chỗ đã che thông tin trước khi chia sẻ:

* `processed/phishtank_urls.parquet` không có cột `url`, vì một số URL phishing chứa email của nạn nhân. Các bước `measure`, `train`, `benchmark` không dùng cột này.
* Trong `interim/dns_cache.jsonl`, phần tên của địa chỉ email trong bản ghi TXT/DMARC được thay bằng `an-danh`, và ba chuỗi giống token do chủ tên miền công bố trong TXT được thay bằng `da-an`. Đặc trưng DNS không phụ thuộc vào các chuỗi này.

Chạy lại `prepare` sẽ tạo lại tệp có cột `url`; không đưa tệp đó lên kho công khai.
