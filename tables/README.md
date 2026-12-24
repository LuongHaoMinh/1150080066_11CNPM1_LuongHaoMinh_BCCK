# Bảng trong báo cáo

Nội dung lấy từ báo cáo Word, số bảng giữ đúng như trong báo cáo. Mỗi bảng có thêm một tệp CSV (UTF-8, dấu phẩy thập phân giữ nguyên như báo cáo).

## Bảng 1.1. Tổng hợp các công trình phát hiện phishing URL/tên miền 2020–2025

[bang_1_1_tong_hop_cac_cong_trinh_phat.csv](bang_1_1_tong_hop_cac_cong_trinh_phat.csv)

| Năm | Công trình | Mô hình | Đầu vào | Dữ liệu | Kết quả công bố |
| --- | --- | --- | --- | --- | --- |
| 2020 | Aljofey et al. [2] | Char-level CNN | URL | Tự thu thập + 3 bộ chuẩn | Acc 95,02% (98,58 / 95,46 / 95,22% trên bộ chuẩn) |
| 2020 | Tajaddodianfar et al., Texception [3] | CNN ký tự + từ | URL | Dữ liệu sản xuất | TPR tăng 126,7% tại FPR 0,01% |
| 2020 | Palaniappan et al. [4] | Logistic Regression | Tên miền + DNS + web | Active DNS | — |
| 2021 | Haynes et al. [5] | ANN, BERT, ELECTRA | URL | Tự thu thập | ANN chỉ URL: 86,2%; URL+HTML > 96% |
| 2021 | Maneriker et al., URLTran [6] | Transformer | URL | Dữ liệu sản xuất | TPR 86,80% @ FPR 0,01% (baseline 71,20%) |
| 2022 | Aslam et al. [7] | XGBoost + SHAP/LIME | Đặc trưng tên miền | 45.000 mẫu | Acc 98,56%, AUC 0,9991 |
| 2022 | Kara et al. [8] | Random Forest | URL + tên miền | 32.928 mẫu | Acc 98,90% |
| 2023 | Alshingiti et al. [9] | CNN, LSTM, LSTM-CNN | URL | Tự thu thập | Acc 99,2% (CNN) |
| 2023 | Zhou et al. [10] | LightGBM | Đặc trưng tên miền | — | Kết hợp 2 nhóm đặc trưng tốt hơn 1 nhóm |
| 2023 | Alnemari & Alshammari [11] | ANN, SVM, DT, RF | Đặc trưng URL/tên miền | UCI Phishing Websites | RF tốt nhất |
| 2023 | Bozkir et al., GramBeddings [12] | CNN + LSTM + Attention | URL (n-gram) | 800.000 URL | — |
| 2024 | Prasad & Chandra, PhiUSIIL [13] | Similarity index + incremental | URL + HTML | 235.795 URL | Acc 99,24% (99,79% có tiền huấn luyện) |
| 2024 | Opara et al., WebPhish [14] | CNN | URL + HTML | Tự thu thập | Acc 98% |
| 2024 | Sahingoz et al., DEPHIDES [15] | ANN, CNN, RNN, BRNN, Attention | URL | ~5 triệu URL | Acc 98,74% (CNN) |
| 2024 | Rashid et al. [16] | Domain adaptation | URL | 3 bộ dữ liệu | Mô hình không tổng quát chéo tập; UDA +0,06 F1 |
| 2024 | Chiang & Tsai [17] | Ensemble chống concept drift | Liên kết client–domain DNS | Thực + tổng hợp | Xử lý drift và mất cân bằng |
| 2025 | Chiba et al., DomainLynx [18] | LLM | Tên miền mới đăng ký | 1.649 tên miền squatting | Acc 94,7%; 34.359 nghi ngờ / 2,09 triệu đăng ký mới |
| 2026 | Agarwal & Vasek [1] | Đo lường (không có mô hình) | NRD phishing | 15.126 tên miền | Vòng đời trung bình 8,6 ngày |

## Bảng 1.2. Các cơ sở dữ liệu phishing/benign phổ biến

[bang_1_2_cac_co_so_du_lieu_phishing.csv](bang_1_2_cac_co_so_du_lieu_phishing.csv)

| Tên | Năm | Quy mô | Mức dữ liệu | Còn cập nhật | Truy cập |
| --- | --- | --- | --- | --- | --- |
| PhishTank [43] | 2006–nay | ~42 nghìn URL online (30/11/2026) | URL + thời điểm + IP/ASN | Liên tục | Miễn phí, giới hạn tần suất |
| Tranco [21] | 2019–nay | 1 triệu tên miền | eTLD+1 + hạng | Hằng ngày | Miễn phí |
| UCI Phishing Websites [42] | 2012 | 11.055 mẫu, 30 đặc trưng | Đặc trưng rời rạc, không có URL | Không | UCI |
| ISCX-URL2016 (CIC) | 2016 | 5 lớp (benign, spam, phishing, malware, defacement) | URL | Không | Miễn phí |
| Vrbančič et al. [22] | 2020 | 58.645 và 88.647 website | Đặc trưng | Không | Mendeley |
| Marques et al. [23], [41] | 2021 | 90.000 tên miền, 34 đặc trưng | Đặc trưng tính sẵn, tên miền ẩn danh | Không | CC BY 4.0 |
| GramBeddings [12] | 2023 | 800.000 URL | URL | Không | Công khai |
| PhiUSIIL [13], [40] | 2024 | 235.795 URL, 54 đặc trưng | URL + HTML | Không (05/2024) | CC BY 4.0 |
| DEPHIDES [15] | 2024 | ~5 triệu URL | URL | Không | Chia sẻ cùng bài báo |
| CDA feed (bài báo nền) [1] | 2023–24 | 15.126 NRD | FQDN hằng ngày | — | Không công khai |

## Bảng 1.3. Hạn chế khi tái lập bài báo và cách xử lý

[bang_1_3_han_che_khi_tai_lap_bai.csv](bang_1_3_han_che_khi_tai_lap_bai.csv)

| Hạn chế hoặc điểm khác biệt | Cách xử lý trong đề tài |
| --- | --- |
| Dữ liệu đối tác (CDA) không công khai | Thay bằng PhishTank, ghi checksum để tái lập |
| Không có lớp benign, không có mô hình hay metric phân loại | Bổ sung benign từ Tranco và bộ phân loại LightGBM |
| "Mới đăng ký" được hiểu theo nhãn của feed | Định nghĩa qua RDAP: tạo không quá 30 ngày trước lần báo cáo đầu tiên; báo cáo thêm các mốc 7, 90 và 365 ngày |
| WHOIS là văn bản tự do, khó phân tích | Dùng RDAP JSON (RFC 9083) có parser và unit test |
| Bài báo đo gần thời điểm phát hiện, đề tài đo sau | Tách riêng và định lượng nhóm tín hiệu xuất hiện sau báo cáo (Mục 3.4, 4.6) |
| Vòng đời đo bằng passive DNS thương mại | Không tái lập được, thay bằng tuổi miền lúc bị báo cáo |
| TLS, VirusTotal, Google Safe Browsing cần API | Nằm ngoài phạm vi đề tài |

## Bảng 3.1. Nguồn dữ liệu của NRD-PT-2026

[bang_3_1_nguon_du_lieu_cua_nrd_pt.csv](bang_3_1_nguon_du_lieu_cua_nrd_pt.csv)

| Nguồn | Vai trò | Thời điểm lấy | Kích thước | SHA-256 (rút gọn) |
| --- | --- | --- | --- | --- |
| PhishTank online-valid.json [43] | Nhãn phishing đã xác minh, đang online | 30/11/2026 | 42.382 bản ghi | a720749d…0c87 |
| Tranco top-1M [21] | Lớp đối chứng (benign) | 30/11/2026 | 1.000.000 tên miền | dfad8686…6533 |
| IANA RDAP bootstrap [44] | Ánh xạ TLD sang máy chủ RDAP | Bản 20/11/2026 | 71 KB | 85c09e5c…d49d |
| RDAP của registry [24], [25] | Ngày tạo, ngày hết hạn, registrar, trạng thái | Truy vấn 30/11/2026 | Khoảng 17 nghìn truy vấn | rdap_cache.jsonl |
| DNS (resolver hệ thống) | A, AAAA, NS, MX, TXT, DMARC | Truy vấn 30/11/2026 | 17.352 tên miền | dns_cache.jsonl |

## Bảng 3.2. Quy mô các tập dữ liệu sau khi chuẩn bị

[bang_3_2_quy_mo_cac_tap_du_lieu.csv](bang_3_2_quy_mo_cac_tap_du_lieu.csv)

| Tập | Tổng | Phishing | Benign | Tỉ lệ dương |
| --- | --- | --- | --- | --- |
| Lexical (toàn bộ) | 17.028 | 4.257 | 12.771 | 25,0% |
| Làm giàu (RDAP thành công) | 14.007 | 3.329 | 10.678 | 23,8% |
| Làm giàu, miền còn sống | 10.659 | 1.558 | 9.101 | 14,6% |

## Bảng 3.3. Tỉ lệ các tín hiệu sau báo cáo theo lớp (lần đo đầu)

[bang_3_3_ti_le_cac_tin_hieu_sau.csv](bang_3_3_ti_le_cac_tin_hieu_sau.csv)

| Tín hiệu | Benign | Phishing | Giải thích |
| --- | --- | --- | --- |
| Trạng thái serverHold / clientHold | 0,4% | 42,3% | Registry hoặc registrar đình chỉ sau khi nhận báo cáo |
| DNS trả NXDOMAIN | 0,6% | 40,8% | Tên miền bị hold thì bị rút khỏi zone |
| NS = all-harmless.domains | 0 | 75 tên miền | Nameserver dành cho tên miền bị đình chỉ |

## Bảng 3.4. Các nguy cơ rò rỉ khác và biện pháp xử lý

[bang_3_4_cac_nguy_co_ro_ri_khac.csv](bang_3_4_cac_nguy_co_ro_ri_khac.csv)

| Nguy cơ | Biện pháp |
| --- | --- |
| Cùng tên miền ở cả train và test | Gộp về eTLD+1, mỗi tên miền một dòng, có assert |
| Thông tin tương lai lọt vào quá khứ | Chia theo thời gian, ngưỡng chọn trên đoạn cuối của train |
| Subdomain chỉ có ở phishing | Đặc trưng lexical chỉ tính trên eTLD+1, vì Tranco không có subdomain |
| Bộ mã hoá biến phân loại học cả từ test | CategoryEncoder chỉ fit trên train, giá trị hiếm hoặc mới đưa về `__other__` |
| Trường gắn với cách thu thập nhãn | n_urls, target, tranco_rank, source không được dùng làm đặc trưng, có unit test |
| Thiếu RDAP ở ccTLD | Tập làm giàu chỉ giữ TLD có máy chủ RDAP |
| Benign từ Tranco hầu hết đã lâu năm | Ablation bỏ tuổi miền, đo FPR của benign theo nhóm tuổi |

## Bảng 3.5. Đặc trưng đầu vào

[bang_3_5_dac_trung_dau_vao.csv](bang_3_5_dac_trung_dau_vao.csv)

| Nhánh | Đặc trưng | Ý nghĩa |
| --- | --- | --- |
| Lexical, hình thái (15) | sld_len, suffix_len, n_suffix_labels, n_digits, digit_ratio, n_hyphens, vowel_ratio, max_consonant_run, max_digit_run, max_repeat_run, entropy, unique_char_ratio, n_tokens, max_token_len, letter_digit_transitions | Độ dài, độ ngẫu nhiên, cấu trúc ghép từ |
| Lexical, ngữ nghĩa (4) | kw_hits (55 từ khoá), is_punycode, is_cctld, tld | Combosquatting, IDN, TLD giá rẻ |
| Lexical, thương hiệu (6) | brand_contained, brand_contained_len, brand_min_lev, brand_min_lev_norm, brand_typo, brand_and_kw | Khoảng cách Levenshtein tới 898 thương hiệu |
| Đăng ký, RDAP (6) | age_days (tại obs_time), reg_term_days, registrar, redacted, client_transfer_prohibited, rdap_n_ns | Tuổi miền, thời hạn mua, registrar |
| DNS, chỉ tập còn sống (17) | A/AAAA/NS/MX/TXT, TTL, SPF, DMARC, Cloudflare, nhà cung cấp NS/MX | Mức "trưởng thành" của hạ tầng |

## Bảng 3.6. Mô hình của đề tài và các baseline

[bang_3_6_mo_hinh_cua_de_tai_va.csv](bang_3_6_mo_hinh_cua_de_tai_va.csv)

| Nhóm | Mô hình | Cấu hình chính |
| --- | --- | --- |
| Tuyến tính | LR, Linear SVM | Chuẩn hoá + one-hot TLD/registrar, class_weight=balanced |
| Xác suất | Gaussian Naive Bayes | — |
| Cây | Decision Tree, Random Forest [28] (300 cây), HistGradientBoosting (300 vòng, tương tự XGBoost [27]) | Mã hoá thứ tự biến phân loại |
| Mạng nơ-ron | MLP (64–32, early stopping) | — |
| Chuỗi ký tự | Char n-gram (2–5) TF-IDF + LR; char-CNN (theo [2], [9]; embedding 32, conv k = 3/4/5 × 64); char-BiLSTM [29] (BiLSTM 64) | Chỉ dùng chuỗi tên miền |
| Đề tài | LightGBM (600 cây, 31 lá, scale_pos_weight) | Lexical + RDAP |

## Bảng 3.7. Các cấu hình mô hình trong thí nghiệm chính

[bang_3_7_cac_cau_hinh_mo_hinh_trong.csv](bang_3_7_cac_cau_hinh_mo_hinh_trong.csv)

| Mã | Mô hình và đặc trưng | Mục đích |
| --- | --- | --- |
| B0 | Logistic Regression, lexical | Baseline chính |
| B1 | Char n-gram (2–5) TF-IDF + LR | Baseline mạnh, chỉ dùng chuỗi |
| M1 | LightGBM, lexical không có nhóm thương hiệu | Đo tác dụng của nhóm thương hiệu |
| M2 | LightGBM, lexical đầy đủ | Mốc so sánh cho M3, M4 |
| M3 | LightGBM, lexical + DNS | Giá trị của DNS trên tập miền còn sống |
| M4 | LightGBM, lexical + RDAP | Mô hình chính của đề tài |
| M5 | LightGBM, lexical + DNS + RDAP | Bản đầy đủ trên tập miền còn sống |
| A1, A3 | Như M4, M5 nhưng bỏ tuổi miền và thời hạn đăng ký | Ablation tuổi miền |
| A2 | LightGBM, chỉ RDAP | Ablation lexical |
| L0 | LightGBM, mọi đặc trưng kể cả nhóm sau báo cáo | Minh hoạ rò rỉ, không dùng để kết luận |

## Bảng 3.8. Ma trận thí nghiệm

[bang_3_8_ma_tran_thi_nghiem.csv](bang_3_8_ma_tran_thi_nghiem.csv)

| Mã | Mục đích | Tập dữ liệu | Mô hình | Cách chia |
| --- | --- | --- | --- | --- |
| E1 | So sánh baseline và mô hình lexical | Lexical | B0, B1, M1, M2 | Theo thời gian, 5 seed |
| E2 | Giá trị của thông tin đăng ký | Làm giàu | B0, B1, M2, M4, A1, A2, L0 | Theo thời gian, 5 seed |
| E2b | Giá trị của DNS khi không có rò rỉ do gỡ miền | Miền còn sống | B0, M2, M3, M5, A3 | Theo thời gian, 5 seed |
| E3 | So sánh với chia ngẫu nhiên | Cả 3 tập | Các mô hình chính | 5-fold phân tầng |
| E4 | Drift theo thời gian | Lexical, làm giàu | B0, B1, M2, M4, A1 | Train đến 31/12/2025, test từng quý 2026, 3 seed |
| E5 | Phân tích lỗi, SHAP, chi phí | Làm giàu | M4 | Seed 2026 |

## Bảng 4.1. Tuổi miền lúc bị báo cáo lần đầu (3.270 tên miền phishing biết được tuổi)

[bang_4_1_tuoi_mien_luc_bi_bao_cao.csv](bang_4_1_tuoi_mien_luc_bi_bao_cao.csv)

| Chỉ số | Giá trị |
| --- | --- |
| Trung vị | 12,4 ngày |
| Phân vị 25% và 75% | 0,96 ngày và 984 ngày |
| Không quá 7 ngày | 46,1% |
| Không quá 30 ngày (NRD theo định nghĩa của đề tài) | 54,4% (1.778 tên miền) |
| Không quá 90 ngày | 58,4% |
| Không quá 365 ngày | 67,7% |
| Tạo sau lần báo cáo (đã xoá và đăng ký lại) | 1,6% |
| Thời hạn đăng ký không quá 1 năm, mọi tên miền / riêng NRD | 63,4% / 98,3% |

## Bảng 4.2. TLD và registrar của NRD phishing (n = 1.778)

[bang_4_2_tld_va_registrar_cua_nrd_phishing.csv](bang_4_2_tld_va_registrar_cua_nrd_phishing.csv)

| TLD | Tỉ lệ | Registrar | Tỉ lệ |
| --- | --- | --- | --- |
| .com | 23,7% | Hosting Concepts B.V. (Registrar.eu) | 15,7%, thêm 2,4% ghi là "registrar.eu" |
| .sbs | 16,3% | NameSilo, LLC | 14,2% |
| .cfd | 10,7% | Global Domain Group LLC (GDG) | 10,3% |
| .click | 6,4% | Dynadot Inc | 8,7% |
| .pro | 5,7% | Sav.com, LLC | 7,0% |
| .cyou | 3,7% | NiceNIC International Group | 4,9% |
| .lol | 3,0% | NicNames, Inc. | 2,9% |
| .shop | 2,3% | Aceville Pte. Ltd. | 2,5% |
| .pics | 2,1% | Gname.com Pte. Ltd. | 2,4% |

## Bảng 4.3. Đối chiếu với bài báo nền [1]

[bang_4_3_doi_chieu_voi_bai_bao_nen.csv](bang_4_3_doi_chieu_voi_bai_bao_nen.csv)

| Chỉ số | Bài báo (CDA, 2023–24) | Đề tài (PhishTank, 2023–26) | Mức tái lập |
| --- | --- | --- | --- |
| Vòng đời / tuổi ngắn | Trung bình 8,6 ngày | Trung vị tuổi lúc báo cáo 12,4 ngày; 46% ≤ 7 ngày | Định tính |
| Registrar bị lạm dụng | NameSilo, NiceNIC | Registrar.eu 18%, NameSilo 14,2%, GDG 10,3%, Dynadot 8,7%, Sav 7,0%, NiceNIC 4,9% | Tái lập |
| Hạ tầng "dùng một lần" | Khác site bị chiếm quyền | 6,5% có MX, 98% thời hạn 1 năm (so với 70,5% có MX ở tên miền > 1 năm) | Tái lập |
| Tỉ lệ .com / .top | 55,2% / 7,3% | 33,6% / 3,6% | Không (khác nguồn, giai đoạn) |
| Cloudflare | 26% số tên miền phân giải được | 44% (AS13335 lúc báo cáo) | Cùng hướng, khác độ lớn |
| Phân giải IP | 68,3% | 50,3% (đo sau khi đã gỡ) | Không so sánh được |
| Từng đăng ký trước | 25,7–27% | 1,6% (cận dưới) | Không tương đương |

## Bảng 4.4. Kết quả trên tập test theo thời gian (NRD-PT-2026 có RDAP, n_test = 4.206, tỉ lệ dương 0,219, 3 seed)

[bang_4_4_ket_qua_tren_tap_test_theo.csv](bang_4_4_ket_qua_tren_tap_test_theo.csv)

| Mô hình | VAL ACC\* | TEST ACC@τ\* | AUROC | AUPRC | R@FPR 1% | τ\* | Tham số |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LightGBM (đề tài) | 0,936 | 0,941 | 0,968 | 0,939 | 0,787 | 0,794 | 18.600 |
| Random Forest | 0,935 | 0,946 | 0,966 | 0,934 | 0,795 | 0,620 | 563.385 |
| HistGB | 0,934 | 0,946 | 0,960 | 0,931 | 0,800 | 0,770 | 9.300 |
| MLP | 0,911 | 0,908 | 0,941 | 0,875 | 0,575 | 0,633 | 10.305 |
| Logistic Regression | 0,900 | 0,902 | 0,935 | 0,859 | 0,544 | 0,818 | 128 |
| Linear SVM | 0,898 | 0,899 | 0,929 | 0,849 | 0,520 | 0,636 | 128 |
| Decision Tree | 0,907 | 0,916 | 0,918 | 0,802 | 0,000 | 0,960 | 1.281 |
| Char n-gram LR | 0,886 | 0,896 | 0,889 | 0,820 | 0,537 | 0,782 | 33.698 |
| Char-CNN | 0,871 | 0,884 | 0,884 | 0,800 | 0,466 | 0,726 | 38.465 |
| Char-BiLSTM | 0,876 | 0,886 | 0,881 | 0,792 | 0,452 | 0,746 | 59.777 |
| Gaussian NB | 0,840 | 0,837 | 0,855 | 0,574 | 0,000 | 1,000 | 508 |

## Bảng 4.5. Kết quả trên các bộ dữ liệu còn lại (AUROC / AUPRC, trung bình 3 seed)

[bang_4_5_ket_qua_tren_cac_bo_du.csv](bang_4_5_ket_qua_tren_cac_bo_du.csv)

| Mô hình | NRD-PT-2026 chỉ lexical (n = 5.111) | PhiUSIIL, eTLD+1 (n = 4.476) | Marques 2021 (n = 6.453) | Marques bỏ DNSRecordType |
| --- | --- | --- | --- | --- |
| LightGBM (đề tài) | 0,868 / 0,801 | 0,782 / 0,822 | 0,9998 / 0,9995 | 0,9953 / 0,9829 |
| Random Forest | 0,830 / 0,718 | 0,747 / 0,788 | 0,9997 / 0,9991 | 0,9934 / 0,9765 |
| HistGB | 0,858 / 0,780 | 0,777 / 0,815 | 0,9997 / 0,9992 | 0,9941 / 0,9791 |
| MLP | 0,876 / 0,816 | 0,782 / 0,820 | 0,9997 / 0,9990 | 0,9932 / 0,9759 |
| Logistic Regression | 0,873 / 0,799 | 0,775 / 0,816 | 0,9982 / 0,9960 | 0,9673 / 0,8624 |
| Linear SVM | 0,874 / 0,796 | 0,774 / 0,815 | 0,9980 / 0,9958 | 0,9661 / 0,8611 |
| Decision Tree | 0,752 / 0,598 | 0,708 / 0,720 | 0,9922 / 0,9801 | 0,9757 / 0,9164 |
| Gaussian NB | 0,860 / 0,673 | 0,756 / 0,785 | 0,6477 / 0,3042 | 0,6151 / 0,2866 |
| Char n-gram LR | 0,890 / 0,831 | 0,815 / 0,846 | — | — |
| Char-CNN | 0,881 / 0,809 | 0,801 / 0,833 | — | — |
| Char-BiLSTM | 0,880 / 0,805 | 0,794 / 0,829 | — | — |

## Bảng 4.6. LightGBM so với từng baseline trên bộ dữ liệu chính (bootstrap ghép cặp 1.000 lần; McNemar ở τ\*; seed 2026)

[bang_4_6_lightgbm_so_voi_tung_baseline_tren.csv](bang_4_6_lightgbm_so_voi_tung_baseline_tren.csv)

| Baseline | ΔAUROC [CI 95%] | p | ΔAUPRC [CI 95%] | p | ΔACC [CI 95%] | McNemar b / c (p) |
| --- | --- | --- | --- | --- | --- | --- |
| Random Forest | +0,002 [−0,003; +0,006] | 0,43 | +0,007 [+0,001; +0,014] | 0,022 | −0,012 [−0,019; −0,006] | 77 / 129 (3,8·10⁻⁴) |
| HistGB | +0,009 [+0,005; +0,014] | < 0,001 | +0,011 [+0,005; +0,016] | < 0,001 | −0,009 [−0,015; −0,003] | 65 / 103 (0,004) |
| MLP | +0,029 [+0,022; +0,036] | < 0,001 | +0,074 [+0,061; +0,087] | < 0,001 | +0,034 [+0,026; +0,043] | 238 / 93 (< 10⁻¹⁴) |
| Logistic Regression | +0,036 [+0,029; +0,044] | < 0,001 | +0,089 [+0,074; +0,104] | < 0,001 | +0,032 [+0,023; +0,040] | 250 / 116 (< 10⁻¹¹) |
| Linear SVM | +0,043 [+0,035; +0,052] | < 0,001 | +0,100 [+0,085; +0,117] | < 0,001 | +0,035 [+0,026; +0,044] | 254 / 107 (< 10⁻¹³) |
| Decision Tree | +0,050 [+0,042; +0,060] | < 0,001 | +0,150 [+0,129; +0,170] | < 0,001 | +0,026 [+0,018; +0,035] | 243 / 133 (< 10⁻⁷) |
| Char n-gram LR | +0,080 [+0,066; +0,095] | < 0,001 | +0,122 [+0,104; +0,142] | < 0,001 | +0,037 [+0,028; +0,047] | 296 / 141 (< 10⁻¹²) |
| Char-CNN | +0,076 [+0,063; +0,090] | < 0,001 | +0,125 [+0,107; +0,144] | < 0,001 | +0,045 [+0,036; +0,054] | 331 / 144 (< 10⁻¹⁶) |
| Char-BiLSTM | +0,082 [+0,069; +0,096] | < 0,001 | +0,142 [+0,122; +0,163] | < 0,001 | +0,043 [+0,033; +0,052] | 320 / 142 (< 10⁻¹⁵) |
| Gaussian NB | +0,101 [+0,089; +0,114] | < 0,001 | +0,331 [+0,309; +0,355] | < 0,001 | +0,081 [+0,070; +0,093] | 470 / 130 (< 10⁻⁴²) |

## Bảng 4.7. Kết quả trên tập test đầy đủ và tập test sạch cụm

[bang_4_7_ket_qua_tren_tap_test_day.csv](bang_4_7_ket_qua_tren_tap_test_day.csv)

| Mô hình | AUROC đầy đủ → sạch | AUPRC đầy đủ → sạch | Recall@FPR1% đầy đủ → sạch |
| --- | --- | --- | --- |
| LightGBM (lexical + RDAP) | 0,968 → 0,961 | 0,939 → 0,916 | 0,787 → 0,744 |
| Random Forest (lexical + RDAP) | 0,966 → 0,959 | 0,934 → 0,910 | 0,795 → 0,752 |
| Char n-gram LR (chỉ lexical) | 0,890 → 0,867 | 0,831 → 0,769 | 0,534 → 0,448 |
| LightGBM (chỉ lexical) | 0,868 → 0,839 | 0,801 → 0,728 | 0,523 → 0,431 |

## Bảng 4.8. Kết quả trên tập làm giàu (n_test = 4.206, tỉ lệ dương 0,219)

[bang_4_8_ket_qua_tren_tap_lam_giau.csv](bang_4_8_ket_qua_tren_tap_lam_giau.csv)

| Mã | Đặc trưng | PR-AUC | CI 95% | R@FPR 0,1% | R@FPR 1% |
| --- | --- | --- | --- | --- | --- |
| B0 | Lexical (LR) | 0,796 ± 0,006 | [0,778; 0,820] | 0,259 ± 0,027 | 0,494 ± 0,015 |
| B1 | Chuỗi ký tự (LR) | 0,822 ± 0,006 | [0,796; 0,837] | 0,353 ± 0,034 | 0,541 ± 0,022 |
| M2 | Lexical | 0,779 ± 0,003 | [0,757; 0,800] | 0,282 ± 0,027 | 0,510 ± 0,016 |
| M4 | Lexical + RDAP | 0,940 ± 0,001 | [0,928; 0,950] | 0,719 ± 0,016 | 0,790 ± 0,007 |
| A1 | M4 bỏ tuổi, thời hạn | 0,833 ± 0,005 | [0,808; 0,845] | 0,344 ± 0,039 | 0,542 ± 0,028 |
| A2 | Chỉ RDAP | 0,941 ± 0,002 | [0,926; 0,949] | 0,616 ± 0,032 | 0,780 ± 0,017 |
| L0 | Mọi đặc trưng, có rò rỉ | 0,962 ± 0,002 | [0,951; 0,967] | 0,759 ± 0,010 | 0,834 ± 0,010 |

## Bảng 4.9. Kết quả trên tập miền còn sống (n_test = 3.203, tỉ lệ dương 0,124)

[bang_4_9_ket_qua_tren_tap_mien_con.csv](bang_4_9_ket_qua_tren_tap_mien_con.csv)

| Mã | Đặc trưng | PR-AUC | CI 95% | R@FPR 0,1% | R@FPR 1% |
| --- | --- | --- | --- | --- | --- |
| M2 | Lexical | 0,225 ± 0,006 | [0,192; 0,259] | 0,012 ± 0,004 | 0,058 ± 0,010 |
| M3 | Lexical + DNS | 0,351 ± 0,012 | [0,309; 0,395] | 0,014 ± 0,013 | 0,081 ± 0,018 |
| B0 | Lexical (LR) | 0,370 ± 0,012 | [0,323; 0,410] | 0,028 ± 0,015 | 0,133 ± 0,008 |
| A3 | M5 bỏ tuổi, thời hạn | 0,456 ± 0,020 | [0,403; 0,499] | 0,032 ± 0,022 | 0,169 ± 0,015 |
| M5 | Lexical + DNS + RDAP | 0,722 ± 0,004 | [0,686; 0,759] | 0,204 ± 0,063 | 0,418 ± 0,023 |

## Bảng 4.10. Tổng hợp ablation (PR-AUC, chia theo thời gian, 5 seed)

[bang_4_10_tong_hop_ablation_pr_auc_chia.csv](bang_4_10_tong_hop_ablation_pr_auc_chia.csv)

| So sánh | Δ PR-AUC | Δ Recall@FPR1% | Kết luận |
| --- | --- | --- | --- |
| Thêm RDAP vào lexical (0,779 → 0,940) | +0,161 | +0,280 | Cải thiện lớn nhất |
| Bỏ tuổi miền và thời hạn khỏi M4 (0,940 → 0,833) | −0,107 | −0,247 | Tuổi miền là nguồn chính |
| Bỏ lexical, chỉ RDAP (0,940 → 0,941) | +0,001 | −0,010 (FPR 0,1%: −0,103) | Lexical chỉ có ích ở FPR rất thấp |
| Bỏ nhóm đặc trưng thương hiệu (lexical) | −0,001 | −0,008 | Không có tác dụng đo được |
| Thêm DNS (tập miền còn sống, 0,225 → 0,351) | +0,126 | +0,023 | DNS có giá trị khi không bị nhiễu bởi gỡ miền |
| Thêm tín hiệu sau báo cáo (L0, 0,940 → 0,962) | +0,022 | +0,044 | Mức thổi phồng do rò rỉ |

## Bảng 4.11. PR-AUC theo quý năm 2026 của mô hình train đến hết 2025

[bang_4_11_pr_auc_theo_quy_nam_2026.csv](bang_4_11_pr_auc_theo_quy_nam_2026.csv)

| Mô hình | Q1/2026 | Q2/2026 | Q3/2026 | Q4/2026 | Mục 4.12 |
| --- | --- | --- | --- | --- | --- |
| Số phishing (lexical / làm giàu) | 198 / 144 | 654 / 452 | 619 / 485 | 1.815 / 1.556 |  |
| LR lexical | 0,398 ± 0,010 | 0,258 ± 0,012 | 0,288 ± 0,026 | 0,257 ± 0,016 | ~0,80 |
| Char n-gram LR | 0,355 ± 0,015 | 0,263 ± 0,001 | 0,274 ± 0,010 | 0,268 ± 0,017 | ~0,83 |
| LightGBM lexical | 0,294 ± 0,034 | 0,232 ± 0,003 | 0,245 ± 0,005 | 0,224 ± 0,001 | ~0,80 |
| LightGBM lexical + RDAP, bỏ tuổi (A1) | 0,346 ± 0,028 | 0,268 ± 0,005 | 0,267 ± 0,012 | 0,239 ± 0,014 | ~0,83 |
| LightGBM lexical + RDAP (M4) | 0,523 ± 0,050 | 0,458 ± 0,047 | 0,518 ± 0,079 | 0,506 ± 0,070 | ~0,94 |

## Bảng 4.12. PSI của đặc trưng ở lớp phishing, năm 2026 so với dữ liệu đến hết 2025

[bang_4_12_psi_cua_dac_trung_o_lop.csv](bang_4_12_psi_cua_dac_trung_o_lop.csv)

| Đặc trưng | Q1/2026 | Q2/2026 | Q3/2026 | Q4/2026 |
| --- | --- | --- | --- | --- |
| Registrar | 2,064 | 3,059 | 4,227 | 4,590 |
| Thời hạn đăng ký (reg_term_days) | 0,809 | 2,369 | 3,437 | 4,440 |
| TLD | 1,047 | 2,219 | 2,674 | 4,394 |
| Thương hiệu mục tiêu | 1,114 | 1,338 | 3,231 | 3,667 |
| Tuổi miền (age_days) | 0,287 | 1,798 | 2,563 | 3,402 |
| brand_min_lev_norm | 0,140 | 0,359 | 0,874 | 0,703 |
| n_hyphens | 0,108 | 0,188 | 0,446 | 0,508 |
| rdap_n_ns | 0,060 | 0,340 | 0,545 | 0,300 |
| entropy | 0,067 | 0,104 | 0,144 | 0,259 |
| sld_len | 0,069 | 0,088 | 0,200 | 0,177 |

## Bảng 4.13. AUROC khi train trên một bộ và test trên bộ khác

[bang_4_13_auroc_khi_train_tren_mot_bo.csv](bang_4_13_auroc_khi_train_tren_mot_bo.csv)

| Train → Test | LR | Random Forest | LightGBM | Char n-gram LR | Char-CNN |
| --- | --- | --- | --- | --- | --- |
| NRD-PT-2026 → PhiUSIIL (AUROC) | 0,636 | 0,577 | 0,609 | 0,628 | 0,629 |
| PhiUSIIL → NRD-PT-2026 (AUROC) | 0,831 | 0,791 | 0,828 | 0,847 | 0,851 |

## Bảng 4.14. Recall của phishing theo tuổi miền lúc bị báo cáo

[bang_4_14_recall_cua_phishing_theo_tuoi_mien.csv](bang_4_14_recall_cua_phishing_theo_tuoi_mien.csv)

| Phishing: tuổi lúc báo cáo | ≤ 7 ngày | 8–30 ngày | 31–90 ngày | 91–365 ngày | > 1 năm |
| --- | --- | --- | --- | --- | --- |
| Recall | 98,6% (n = 631) | 74,4% (82) | 27,3% (44) | 21,3% (89) | 3,9% (76) |

## Bảng 4.15. FPR của benign theo tuổi miền lúc quan sát

[bang_4_15_fpr_cua_benign_theo_tuoi_mien.csv](bang_4_15_fpr_cua_benign_theo_tuoi_mien.csv)

| Benign: tuổi lúc quan sát | ≤ 30 ngày | 31–365 ngày | 1–3 năm | > 3 năm |
| --- | --- | --- | --- | --- |
| FPR | 7,9% (n = 38) | 1,1% (547) | 0,3% (303) | 0,2% (1.914) |

## Bảng 4.16. Recall theo TLD của tên miền phishing trong tập test

[bang_4_16_recall_theo_tld_cua_ten_mien.csv](bang_4_16_recall_theo_tld_cua_ten_mien.csv)

| TLD | Số phishing | Recall | TLD | Số phishing | Recall |
| --- | --- | --- | --- | --- | --- |
| .com | 234 | 48,3% | .pics | 29 | 100% |
| .sbs | 166 | 97,6% | .net | 26 | 3,8% |
| .cfd | 106 | 99,1% | .digital | 26 | 100% |
| .click | 45 | 100% | .pro | 24 | 87,5% |
| .shop | 38 | 94,7% | .online | 19 | 78,9% |
| .cyou | 30 | 90,0% | .top | 15 | 66,7% |

## Bảng 4.17. Chi phí tính toán (CPU 4 lõi)

[bang_4_17_chi_phi_tinh_toan_cpu_4.csv](bang_4_17_chi_phi_tinh_toan_cpu_4.csv)

| Thành phần | Chi phí |
| --- | --- |
| Trích xuất đặc trưng lexical, gồm so khớp 898 thương hiệu | 2,4 ms / tên miền |
| Truy vấn DNS / RDAP | ~8–10 / giây; ~5–6 / giây (bị giới hạn tần suất theo registry) |
| Huấn luyện LightGBM / RF / char-CNN / char-BiLSTM | 1,5–5,6 s / 2,5–6,7 s / 13–93 s / 41–184 s (tuỳ cỡ tập) |
| Suy luận LightGBM | 0,05 ms / tên miền |
| Kích thước mô hình lưu ra tệp | LightGBM khoảng 2,1 MB; char n-gram LR khoảng 0,9–1,0 MB; LR 10–17 KB |
| Toàn bộ benchmark (147 lần huấn luyện + 44 kiểm định bootstrap) | ~41 phút |

## Bảng 4.18. PR-AUC theo cách chia dữ liệu

[bang_4_18_pr_auc_theo_cach_chia_du.csv](bang_4_18_pr_auc_theo_cach_chia_du.csv)

| Tập | Mô hình | Chia theo thời gian | 5-fold ngẫu nhiên |
| --- | --- | --- | --- |
| Lexical | B0 | 0,806 ± 0,003 | 0,685 ± 0,025 |
| Lexical | B1 | 0,831 ± 0,002 | 0,715 ± 0,017 |
| Lexical | M2 | 0,801 ± 0,004 | 0,699 ± 0,020 |
| Làm giàu | B0 | 0,796 ± 0,006 | 0,696 ± 0,011 |
| Làm giàu | M2 | 0,779 ± 0,003 | 0,694 ± 0,012 |
| Làm giàu | M4 | 0,940 ± 0,001 | 0,867 ± 0,010 |
| Miền còn sống | M2 | 0,225 ± 0,006 | 0,332 ± 0,018 |
| Miền còn sống | M5 | 0,722 ± 0,004 | 0,723 ± 0,017 |

## Bảng B.1. Tóm tắt model card của mô hình lexical + RDAP

[bang_b_1_tom_tat_model_card_cua_mo.csv](bang_b_1_tom_tat_model_card_cua_mo.csv)

| Mục | Nội dung |
| --- | --- |
| Mô hình | LightGBM trên 25 đặc trưng lexical và 6 đặc trưng đăng ký (RDAP) tại thời điểm quan sát |
| Mục đích | Xếp hạng ưu tiên tên miền mới để chuyển cho người phân tích (registrar, registry, SOC). Không dùng để tự động đình chỉ |
| Dữ liệu | NRD-PT-2026: 3.329 phishing tự đăng ký (PhishTank 2023–11/2026) và 10.678 benign (Tranco), chia theo thời gian |
| Hiệu năng | PR-AUC 0,940 ± 0,001; Recall@FPR 1% 0,790 ± 0,007; khi train đến hết 2025, PR-AUC trên các quý 2026 còn 0,46–0,52 |
| Rủi ro | Benign trong dữ liệu không phải tên miền mới, nên hiệu năng đo được là cận trên. Có thể bị né bằng tên miền đã có tuổi. Có thiên lệch theo TLD và registrar. Drift mạnh |
| Khuyến nghị | Luôn có người xem xét. Huấn luyện lại hằng tháng. Giám sát PSI và FPR theo nhóm. Lưu 3 lý do SHAP cho mỗi quyết định |
