# Phiếu tái lập bài báo

| Mục | Nội dung |
|---|---|
| Bài báo | S. Agarwal, M. Vasek. *Examining newly registered phishing domains at scale.* Journal of Cybersecurity, 12(1), tyag020, 2026. DOI: 10.1093/cybsec/tyag020 (Open Access, CC BY) |
| Đơn vị | University College London (UCL) |
| Loại nghiên cứu | Nghiên cứu đo lường (measurement study), không đề xuất mô hình phân loại |
| Bài toán | Đặc trưng hoá các tên miền được tội phạm tự đăng ký để làm phishing (khác với website hợp pháp bị chiếm quyền) và chỉ ra điểm can thiệp (takedown) |
| Giả định | Feed của đối tác là danh sách FQDN độc hại đã xác minh; tên miền "mới đăng ký" là tên miền được đăng ký để phục vụ phishing |
| Dữ liệu | Feed FQDN độc hại hằng ngày của Cyber Defence Alliance (05/07/2023 – 23/05/2024, ~11 tháng): 15.975 FQDN / 15.126 tên miền; so sánh với APWG eCX (toàn bộ URL phishing) |
| Pipeline làm giàu | WHOIS (registrar), `dig` (IP), ipinfo.io + Team Cymru (ASN), crt.sh (chứng chỉ TLS), Spamhaus passive DNS (lịch sử, vòng đời), VirusTotal, Google Safe Browsing (API và Transparency Report) |
| Metric | Tỉ lệ (%) theo TLD, registrar, ASN, CA, thương hiệu; tỉ lệ có TLS; tỉ lệ dùng Cloudflare; vòng đời (trung vị/trung bình); tỉ lệ từng được đăng ký trước đó; tỉ lệ bị VirusTotal/GSB phát hiện |
| Kết quả mục tiêu | .com 55,2%, .top 7,3%; 68,3% phân giải được IP; 26% số tên miền phân giải được dùng Cloudflare; 79,3% có TLS; vòng đời trung bình 8,6 ngày (trung vị ~1 ngày); 25,7–27% từng được đăng ký trước; NameSilo và NiceNIC là registrar bị lạm dụng nhiều nhất; AS200593 (Prospero OOO) host nhiều nhất; RBC là thương hiệu bị giả mạo nhiều nhất |
| Khuyến nghị của tác giả | Registrar nên giám sát đăng ký mới theo mẫu lạm dụng và hạn chế bán tên miền mạo danh thương hiệu |

> Số liệu của bài báo được đối chiếu với toàn văn trên trang Oxford Academic ngày 20/12/2026. Riêng tỉ lệ từng
> đăng ký trước, phần giới thiệu ghi 25,7% còn phần kết quả ghi 27% (4.083/15.126).

## Hạn chế của bài báo và điểm khác khi tái lập

1. Dữ liệu không công khai. Feed của Cyber Defence Alliance là dữ liệu đối tác nên không thể tái lập chính xác. Đề tài thay bằng PhishTank và chấp nhận khác biệt về độ phủ, thiên lệch nguồn.
2. Không có lớp benign và không có mô hình. Bài báo chỉ mô tả nên không có PR-AUC hay FPR. Bộ phân loại và phần đánh giá ở FPR thấp là đóng góp riêng của đề tài.
3. Định nghĩa "mới đăng ký" phụ thuộc feed. Bài báo dựa vào việc đối tác gắn nhãn. Đề tài định nghĩa: NRD = tạo ≤ 30 ngày trước lần báo cáo đầu tiên (RDAP), có phân tích độ nhạy với 7/90/365 ngày.
4. WHOIS và RDAP. WHOIS dạng văn bản tự do, khó phân tích; đề tài dùng RDAP (RFC 9083, JSON). Nhiều ccTLD không có RDAP công khai nên độ phủ khác bài báo.
5. Thời điểm đo. Bài báo đo gần thời điểm phát hiện; đề tài đo DNS/RDAP sau đó (11/2026) nên với miền cũ, một số đã bị gỡ hoặc đăng ký lại (thiên lệch thời điểm đo). Đề tài xử lý bằng tuổi miền point-in-time và cờ `reregistered_after_obs`.
6. Thiên lệch sống sót. PhishTank `online-valid` chỉ chứa URL còn online, nên miền có vòng đời ngắn (đặc trưng chính của bài báo: 8,6 ngày) bị đại diện thiếu ở dữ liệu cũ. Không đo được vòng đời như bài báo.
7. TLS/pDNS/VirusTotal cần API trả phí hoặc có khoá, nên đề tài không tái lập các phép đo này.

## Phạm vi tái lập có chọn lọc

| Phép đo của bài báo | Tái lập? | Cách làm trong đề tài |
|---|---|---|
| Phân bố TLD | Có | eTLD+1 bằng PSL đóng gói (tldextract) |
| Registrar bị lạm dụng | Có | RDAP entity role=registrar |
| Tỉ lệ phân giải IP, Cloudflare | Có (đo hiện tại) | dnspython A/NS + dải IP Cloudflare công bố |
| ASN hosting | Có (một phần) | trường `announcing_network` của PhishTank |
| Thương hiệu bị giả mạo | Có (một phần) | trường `target` của PhishTank |
| "Đã từng đăng ký trước" | Gần đúng | ngày tạo RDAP > ngày bị báo cáo ⇒ đã đăng ký lại |
| Vòng đời domain | Không | không có pDNS; thay bằng *tuổi miền lúc bị báo cáo* |
| TLS, VirusTotal, GSB | Không | ngoài phạm vi / cần API key |
