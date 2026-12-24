# DT033: Phát hiện tên miền mới đăng ký có nguy cơ phishing

Bài tập lớn môn An toàn Bảo mật Hệ thống Thông tin, năm học 2026–2027.

| | |
| --- | --- |
| Sinh viên | Lương Hào Minh |
| MSSV | 1150080066 |
| Lớp | 11_ĐH_CNPM1 |
| Giảng viên hướng dẫn | ThS. Phạm Trọng Huynh |
| Trường | Đại học Tài nguyên và Môi trường TP.HCM, Khoa Công nghệ Thông tin |

## 1. Giới thiệu

Đề tài tái lập có chọn lọc các phép đo của Agarwal và Vasek, [Examining newly registered phishing domains at scale](https://doi.org/10.1093/cybsec/tyag020), Journal of Cybersecurity, 2026, trên dữ liệu công khai (PhishTank, RDAP, DNS). Bài báo này là nghiên cứu đo lường và không có mô hình học máy.

Phần mở rộng là bộ phát hiện tên miền phishing dùng LightGBM với đặc trưng của chuỗi tên miền và đặc trưng đăng ký lấy từ RDAP. Bộ phát hiện được so với 10 baseline trên 4 bộ dữ liệu, dữ liệu chính chia theo thời gian.

## 2. Cấu trúc thư mục

| Thư mục | Nội dung |
| --- | --- |
| [reports/](reports) | Báo cáo Word và slide |
| [figures/](figures) | 13 hình trong báo cáo, đặt tên theo số hình |
| [tables/](tables) | 30 bảng trong báo cáo, mỗi bảng một tệp CSV |
| [src/nrdphish/](src/nrdphish) | Mã nguồn chính |
| [scripts/](scripts) | Xuất bảng, vẽ hình, kiểm chứng DOI |
| [tests/](tests) | 62 kiểm thử, không cần mạng |
| [configs/](configs) | Tham số thí nghiệm |
| [data/](data) | Dữ liệu đã xử lý, cache DNS/RDAP, manifest |
| [results/](results) | Số liệu và hình của các thí nghiệm |
| [docs/](docs) | Phiếu tái lập, threat model, model card, bảng đối chiếu với bài báo |

Các tệp chính trong `src/nrdphish`:

| Tệp | Việc làm |
| --- | --- |
| `data.py` | Tải dữ liệu, ghi manifest, làm sạch, khử trùng lặp, gán nhãn |
| `enrich.py` | Truy vấn DNS và RDAP, có cache và giới hạn tần suất |
| `features.py` | Đặc trưng chuỗi tên miền, thương hiệu, DNS, RDAP |
| `models.py`, `dl_models.py` | LightGBM, các baseline, char-CNN, char-BiLSTM |
| `metrics.py` | PR-AUC, recall tại FPR cố định, bootstrap, PSI |
| `measure.py` | Tái lập các phép đo của bài báo |
| `experiments.py` | Ablation, drift, SHAP |
| `benchmark.py` | So sánh 11 mô hình và kiểm định ghép cặp |
| `cli.py` | Chạy từng bước bằng `python -m nrdphish.cli <bước>` |

## 3. Cài đặt

Cần Python 3.11 trở lên (đã chạy trên 3.13.7, Windows, CPU 4 lõi). Không cần GPU.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.lock.txt
$env:PYTHONPATH = "src"
```

## 4. Chạy kiểm tra nhanh

Các lệnh này dùng dữ liệu có sẵn trong thư mục, không cần mạng.

```powershell
# 62 kiểm thử
.venv\Scripts\python -m pytest -q

# Tính lại các phép đo của bài báo, ghi vào results/measurement/
.venv\Scripts\python -m nrdphish.cli measure

# In lại bảng từ kết quả đã lưu
.venv\Scripts\python scripts\make_tables.py
.venv\Scripts\python scripts\make_bench_tables.py
```

Huấn luyện lại từ dữ liệu đã xử lý:

```powershell
.venv\Scripts\python -m nrdphish.cli train        # ablation, drift, SHAP, 5 seed, khoảng 15-25 phút
.venv\Scripts\python -m nrdphish.cli benchmark    # 11 mô hình, 5 cấu hình dữ liệu, 3 seed, khoảng 41 phút
```

Hai lệnh này ghi đè `results/latest/` và `results/benchmark/latest/`. Thêm `--quick` để chạy thử với ít seed hơn; kết quả của bản chạy thử không dùng để so với báo cáo.

## 5. Chạy lại từ đầu

```powershell
.venv\Scripts\python -m nrdphish.cli download     # PhishTank, Tranco, IANA, PhiUSIIL, Marques
.venv\Scripts\python -m nrdphish.cli prepare
.venv\Scripts\python -m nrdphish.cli enrich       # DNS khoảng 25 phút, RDAP khoảng 30 phút
.venv\Scripts\python -m nrdphish.cli measure
.venv\Scripts\python -m nrdphish.cli train
.venv\Scripts\python -m nrdphish.cli benchmark
.venv\Scripts\python scripts\make_figures.py
```

`python -m nrdphish.cli all` chạy liền sáu bước đầu. PhishTank và Tranco thay đổi hằng ngày nên dữ liệu tải mới sẽ khác báo cáo. Số liệu trong báo cáo ứng với các tệp gốc có sha256 ghi trong [data/raw/MANIFEST.json](data/raw/MANIFEST.json). Các tệp gốc này không nằm trong thư mục, xem [data/README.md](data/README.md).

## 6. Kết quả chính

Tập test chia theo thời gian, trung bình ± độ lệch chuẩn qua 5 seed:

| Cấu hình | PR-AUC | Recall@FPR 1% |
| --- | --- | --- |
| Logistic Regression, chuỗi tên miền | 0,796 ± 0,006 | 0,494 |
| Char n-gram LR, chuỗi tên miền | 0,822 ± 0,006 | 0,541 |
| LightGBM, chuỗi tên miền + RDAP (mô hình chính) | 0,940 ± 0,001 | 0,790 |
| Mô hình chính, bỏ tuổi miền và thời hạn đăng ký | 0,833 ± 0,005 | 0,542 |
| Mô hình chính, train đến hết 2025, test từng quý 2026 (3 seed) | 0,46–0,52 | dưới 0,08 |

* Trong benchmark 11 mô hình, LightGBM đạt AUROC 0,968 và AUPRC 0,939, hơn 9/10 baseline về AUROC và ngang Random Forest (p = 0,43).
* Khi chỉ dùng chuỗi tên miền, char n-gram LR tốt hơn LightGBM.
* 54,4% tên miền phishing biết được tuổi bị báo cáo trong vòng 30 ngày từ khi đăng ký, trung vị 12,4 ngày.

Bảng đầy đủ: [ablation, drift, SHAP](results/latest/tables.md), [benchmark](results/benchmark/latest/tables.md), [đối chiếu với bài báo](docs/04_bang_anh_xa_ket_qua.md).

## 7. Giới hạn

* Benign lấy từ Tranco hầu hết là tên miền lâu năm, nên các con số trên là cận trên. Với benign không quá 30 ngày tuổi, FPR là 7,9% (n = 38).
* Phần lớn cải thiện đến từ tuổi miền. Phishing trên 1 năm tuổi gần như bị bỏ sót (recall 3,9%).
* Mô hình không chuyển được sang bộ dữ liệu khác (AUROC khoảng 0,6 trên PhiUSIIL).
* DNS và RDAP chỉ đo một lần, ngày 30/11/2026.

## 8. Nguồn dữ liệu và giấy phép

| Nguồn | Phiên bản | Điều khoản |
| --- | --- | --- |
| PhishTank `online-valid.json` | 30/11/2026, 42.382 bản ghi, lấy qua mirror `ProKn1fe/phishtank-database` vì trang chính thức trả HTTP 429 | Ghi nguồn PhishTank / Cisco Talos |
| Tranco top-1M | 30/11/2026 | Trích dẫn Le Pochat et al., NDSS 2019 |
| IANA RDAP bootstrap | 20/11/2026 | Công khai |
| PhiUSIIL | DOI 10.17632/shwpxscxy2.2 | CC BY 4.0 |
| Marques et al. 2021 | DOI 10.17632/623sshkdrz.5 | CC BY 4.0 |

Chương trình chỉ truy vấn DNS và RDAP, không truy cập trang phishing. Mã nguồn không chứa mật khẩu, API key hay token.
