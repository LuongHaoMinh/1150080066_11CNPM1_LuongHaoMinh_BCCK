# Threat model, rò rỉ dữ liệu và tiêu chí thành công

## 1. Bối cảnh triển khai giả định
Bộ phát hiện chạy tại registrar / registry / SOC trên luồng tên miền mới xuất hiện (zone file mới, CT log,
feed NRD). Với mỗi tên miền, hệ thống tính điểm rủi ro và đưa top-K lên hàng đợi phân tích viên hoặc chặn tạm.
Vì số tên miền benign áp đảo, FPR thấp (0,1%–1%) quan trọng hơn Accuracy.

## 2. Đối thủ (adversary)
| Thuộc tính | Mô tả |
|---|---|
| Mục tiêu | Đăng ký tên miền rẻ, dùng ngắn ngày để lừa người dùng nhập thông tin (ngân hàng, giao hàng, ví crypto) |
| Khả năng | Chọn tên (combosquatting `brand-login`, typosquatting, chuỗi ngẫu nhiên), chọn TLD rẻ (.sbs, .cfd, .top), chọn registrar dễ dãi, dùng Cloudflare để ẩn IP |
| Hạn chế | Không kiểm soát được tuổi miền lúc bị báo cáo nếu dùng miền mới; chi phí tăng nếu phải "ủ" miền lâu |
| Né tránh | (a) Dùng nền tảng hosting chung (web.app, weebly), khi đó không phải NRD; (b) mua miền đã hết hạn có tuổi cao; (c) tên miền trông "tự nhiên" |

## 3. Ranh giới tin cậy (trust boundary)
* PhishTank: nhãn do cộng đồng gửi và bỏ phiếu; tin cậy trung bình (có nhãn nhầm, thiên lệch về thương hiệu/khu vực có nhiều tình nguyện viên).
* Tranco: danh sách phổ biến, không đảm bảo sạch (có thể chứa miền độc hại phổ biến) và không phải miền mới.
* RDAP / DNS: do registry và resolver trả về; có thể bị redact, thiếu (ccTLD), hoặc thay đổi theo thời gian.
* Mô hình không bao giờ truy cập nội dung web phishing (chỉ truy vấn thụ động).

## 4. Rò rỉ dữ liệu (leakage) và cách xử lý
| Nguy cơ | Biện pháp |
|---|---|
| Cùng tên miền xuất hiện ở cả train và test | Gộp về eTLD+1, mỗi tên miền một dòng; `assert` không trùng giữa 2 phía |
| Tương lai rò sang quá khứ | Time-based split (test = 30% thời gian muộn nhất); ngưỡng chọn trên validation là đoạn cuối của train |
| Subdomain chỉ có ở phishing (Tranco chỉ chứa eTLD+1) | Đặc trưng lexical chỉ tính trên eTLD+1 |
| Tuổi miền dùng thông tin sau thời điểm báo cáo | `age_days` tính tại thời điểm quan sát; miền tạo sau thời điểm báo cáo ⇒ `NaN` + cờ đăng ký lại; không dùng trường `last changed` |
| Mã hoá biến phân loại (TLD, registrar) học cả từ test | `CategoryEncoder` chỉ fit trên train; giá trị hiếm/chưa thấy → `__other__` |
| Đặc trưng gắn với cách thu thập nhãn (`n_urls`, `target`, `tranco_rank`, `source`) | Loại khỏi mọi nhóm đặc trưng (có unit test) |
| Thiếu RDAP ở ccTLD → "không có RDAP" thành proxy cho benign | Tập làm giàu chỉ giữ TLD có máy chủ RDAP |
| Tuổi miền của Tranco luôn lớn → mô hình "học tuổi" | Ablation A1 (bỏ nhóm tuổi miền) và phân tích recall theo nhóm tuổi |

## 5. Mất cân bằng lớp
Tỉ lệ benign:phishing = 3:1 trong tập lexical (thực tế còn lệch hơn nhiều). Dùng `class_weight=balanced` /
`scale_pos_weight`; báo cáo PR-AUC (nhạy với mất cân bằng) và recall tại FPR cố định thay vì Accuracy.

## 6. Quyền riêng tư
Không thu thập dữ liệu cá nhân: RDAP của gTLD hầu hết đã redact thông tin chủ thể; đề tài chỉ lưu ngày, registrar,
trạng thái, số nameserver. URL PhishTank có thể chứa email nạn nhân trong query string → chỉ giữ hostname
cho mô hình; cột URL thô đã được bỏ khỏi `data/processed/phishtank_urls.parquet`.

## 7. Tiêu chí thành công
1. Mô hình chính (M4) vượt baseline B0 về PR-AUC trên time split, với khoảng tin cậy bootstrap 95% không chồng lấn.
2. Recall ≥ 50% tại FPR = 1% trên test theo thời gian.
3. Báo cáo được mức suy giảm theo quý (temporal drift) và đặc trưng bị trôi (PSI > 0,25).
4. Mọi kết quả tái lập được bằng một lệnh từ dữ liệu cache, sai khác giữa các seed được báo cáo (mean ± std).
