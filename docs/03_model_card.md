# Model card: M4_LGBM_lex_rdap (DT033)

## Thông tin chung
| Mục | Nội dung |
|---|---|
| Tên | M4_LGBM_lex_rdap, điểm rủi ro phishing cho tên miền đăng ký (eTLD+1) |
| Phiên bản | 1.0.0 (30/11/2026), mã nguồn `src/nrdphish`, cấu hình `configs/config.yaml` |
| Loại mô hình | LightGBM (600 cây, 31 lá, learning rate 0,05, subsample/colsample 0,8, `scale_pos_weight`) |
| Đầu vào | Tên miền (eTLD+1) + bản ghi RDAP tại thời điểm chấm điểm |
| Đầu ra | Xác suất (đã cân bằng lớp, chưa hiệu chỉnh) và nhãn theo ngưỡng chọn ở FPR 1% trên validation |
| Tác giả | Lương Hào Minh, bài tập lớn An toàn Bảo mật Hệ thống Thông tin 2026–2027 |
| Giấy phép dữ liệu | PhishTank (ghi nguồn), Tranco (trích dẫn), RDAP công khai |

## Mục đích sử dụng
* Phù hợp: xếp hạng ưu tiên tên miền mới cho người phân tích tại registrar, registry hoặc SOC; nghiên cứu học thuật về
  phát hiện tên miền phishing.
* Không phù hợp: tự động đình chỉ hoặc chặn tên miền mà không có người xem xét; đánh giá website đã có tuổi (tên miền
  bị chiếm quyền); ccTLD không có RDAP; ra quyết định pháp lý về cá nhân hay doanh nghiệp.

## Dữ liệu huấn luyện và đánh giá
* Dương: 3.329 tên miền phishing tự đăng ký (PhishTank `online-valid` 2023–11/2026, không thuộc Tranco top-1M, có RDAP).
* Âm: 10.678 tên miền Tranco hạng > 1000 (TLD có RDAP), tỉ lệ khoảng 3,2 : 1.
* Chia theo thời gian: 30% mẫu muộn nhất làm test (từ 13/11/2026); validation là 15% cuối của train.

## Đặc trưng
Lexical (25 đặc trưng: hình thái, từ khoá, TLD, tương tự thương hiệu) và RDAP (tuổi miền tại thời điểm quan sát, thời
hạn đăng ký, registrar, redact, khoá chuyển nhượng, số NS khai báo). Không dùng trạng thái hold/NXDOMAIN hay các tín
hiệu sau báo cáo khác.

## Hiệu năng (test theo thời gian, 5 seed)
| Metric | Giá trị |
|---|---|
| PR-AUC | 0,940 ± 0,001 (CI 95%: 0,928–0,950) |
| Recall @ FPR 0,1% | 0,719 ± 0,016 |
| Recall @ FPR 1% | 0,790 ± 0,007 (CI 95%: 0,770–0,826) |
| Tại ngưỡng vận hành | precision 0,959, recall 0,791, FPR 0,98% |
| Drift (train ≤ 2025 → các quý 2026) | PR-AUC chỉ còn 0,46–0,52 |

### Hiệu năng theo nhóm (seed 2026)
| Nhóm | Kết quả |
|---|---|
| Phishing tuổi ≤ 7 ngày / 8–30 ngày / > 1 năm | recall 98,6% / 74,4% / 3,9% |
| Benign tuổi ≤ 30 ngày / > 3 năm | FPR 7,9% (n = 38) / 0,2% |
| Phishing `.sbs`, `.cfd` / `.com` / `.net` | recall ≥ 97% / 48% / 4% |

## Giới hạn và rủi ro đã biết
1. Benign trong đánh giá không phải là tên miền mới, nên hiệu năng là cận trên. Trên tên miền mới lành tính, FPR có
   thể cao hơn nhiều (benign ≤ 30 ngày: 7,9%).
2. Né tránh dễ: mua tên miền đã có tuổi, hoặc chuyển sang registrar/TLD ít bị lạm dụng.
3. Thiên lệch theo TLD và registrar: người dùng hợp pháp của `.sbs`, `.cfd`, `.click` hay một số registrar giá rẻ chịu
   rủi ro bị gắn cờ cao hơn.
4. Drift mạnh: cần huấn luyện lại ít nhất hằng tháng và giám sát PSI của TLD, registrar và tuổi miền.
5. Nhãn PhishTank có thể sai; thiên lệch sống sót của `online-valid`.
6. Xác suất chưa được hiệu chỉnh, nên không diễn giải là "xác suất là phishing".

## Khuyến nghị sử dụng
* Luôn có người xem xét trước khi hành động. Ghi log điểm và lý do (SHAP top-3) cho mỗi quyết định.
* Theo dõi FPR theo TLD, registrar và nhóm tuổi hằng tuần. Đặt ngưỡng riêng cho mỗi bối cảnh vận hành.
* Kết hợp với tín hiệu khác: CT log, nội dung trang (crawl trong sandbox), báo cáo người dùng.

## Đạo đức
Chỉ dùng dữ liệu công khai và truy vấn thụ động. Không lưu thông tin cá nhân của người đăng ký. Không truy cập nội dung
phishing.
