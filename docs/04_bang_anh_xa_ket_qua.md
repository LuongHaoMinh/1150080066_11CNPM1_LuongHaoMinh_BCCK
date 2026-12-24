# Đối chiếu kết quả với bài báo (Agarwal & Vasek, 2026)

| # | Nội dung của bài báo | Kết quả bài báo | Kết quả đề tài | File kết quả | Mức tái lập |
|---|---|---|---|---|---|
| 1 | Quy mô tập NRD | 15.126 tên miền, 11 tháng (CDA) | 4.257 tên miền phishing tự đăng ký (2023–2026); 1.778 NRD ≤ 30 ngày | `results/data_stats.json`, `results/measurement/measurement.json` | Khác nguồn |
| 2 | Vòng đời / tuổi ngắn | Vòng đời trung bình 8,6 ngày, trung vị ~1 ngày | Tuổi lúc báo cáo: trung vị 12,4 ngày; 46,1% ≤ 7 ngày; 54,4% ≤ 30 ngày | `measurement.json` → `age_at_first_report` | Định tính (khác đại lượng) |
| 3 | TLD | `.com` 55,2%, `.top` 7,3% | `.com` 33,6% (mọi tên miền tự đăng ký) / 23,7% (NRD); `.top` 3,6% / 0,8% (thiếu do RDAP 429); `.sbs` + `.cfd` + `.cyou` khoảng 31% NRD | `results/measurement/comparison_with_paper.csv` | Không tái lập |
| 4 | Registrar bị lạm dụng | NameSilo, NiceNIC | Registrar.eu 18%, NameSilo 14,2%, GDG 10,3%, Dynadot 8,7%, Sav 7,0%, NiceNIC 4,9% | `measurement.json` → `profile_nrd_phish.registrar_top10` | Tái lập định tính |
| 5 | Phân giải IP | 68,3% | 24,7% (NRD) / 50,3% (mọi tên miền), đo sau khi đã gỡ | `results/measurement/comparison_with_paper.csv` | Không so sánh được (khác thời điểm đo) |
| 6 | Cloudflare | 26% số NRD phân giải được (33% với phishing nói chung, theo nghiên cứu khác) | AS13335 lúc báo cáo: 66,9% NRD / 44,4%; đo lại (IP/NS): 48,2% / 30,7% | `results/measurement/comparison_with_paper.csv` | Cùng hướng (Cloudflare phổ biến), khác độ lớn |
| 7 | AS mới host nhiều NRD | AS200593 (Prospero) | Không có trong top-10; AS132203, AS205397 sau Cloudflare | `profile_nrd_phish.asn_top10` | Không tái lập |
| 8 | Đăng ký lại / từng đăng ký | 25,7–27% | 1,6% (cận dưới, chỉ thấy đăng ký lại sau báo cáo) | `age_at_first_report` | Không tương đương phương pháp |
| 9 | Hạ tầng khác site bị chiếm quyền | Có | NRD: 6,5% có MX, 98,3% thời hạn 1 năm; tên miền > 1 năm: 70,5% có MX, 89% còn phân giải | `profile_*` | Tái lập định tính |
| 10 | TLS 79,3% | Có | Không đo | — | Ngoài phạm vi |
| 11 | VirusTotal / GSB | 80,7% / 19,9% | Không đo | — | Ngoài phạm vi |
| 12 | Mô hình phân loại | Không có | M4: PR-AUC 0,940, R@FPR 1% 0,790 (time split); drift còn khoảng 0,5 | `results/latest/` | Đóng góp riêng |
