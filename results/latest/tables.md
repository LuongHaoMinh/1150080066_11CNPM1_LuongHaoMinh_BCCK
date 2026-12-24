## Kích thước tập test (time split, seed đầu)

| Tập | n test | dương | tỉ lệ dương |
|---|---|---|---|
| enriched | 4206 | 922 | 0.219 |
| enriched_live | 3203 | 396 | 0.124 |
| lexical | 5111 | 1264 | 0.247 |

## Kết quả time split – tập lexical (mean ± std, 5 seed)

| Mô hình | PR-AUC | CI95 PR-AUC (seed đầu) | Recall@FPR 0,1% | Recall@FPR 1% | CI95 R@1% | Precision@thr | Recall@thr | FPR thực tế@thr | ROC-AUC |
|---|---|---|---|---|---|---|---|---|---|
| B1_LR_char_ngram | 0.831 ± 0.002 | [0.819, 0.850] | 0.319 ± 0.039 | 0.536 ± 0.014 | [0.502, 0.574] | 0.945 | 0.523 | 0.0103 | 0.891 |
| B0_LR_lexical | 0.806 ± 0.003 | [0.784, 0.819] | 0.213 ± 0.032 | 0.505 ± 0.010 | [0.481, 0.558] | 0.951 | 0.484 | 0.0082 | 0.877 |
| M2_LGBM_lexical | 0.801 ± 0.004 | [0.775, 0.811] | 0.311 ± 0.052 | 0.525 ± 0.013 | [0.462, 0.544] | 0.949 | 0.515 | 0.0092 | 0.868 |
| M1_LGBM_lexical_nobrand | 0.800 ± 0.004 | [0.774, 0.810] | 0.323 ± 0.048 | 0.517 ± 0.009 | [0.453, 0.535] | 0.955 | 0.496 | 0.0079 | 0.870 |

## Kết quả time split – tập enriched (mean ± std, 5 seed)

| Mô hình | PR-AUC | CI95 PR-AUC (seed đầu) | Recall@FPR 0,1% | Recall@FPR 1% | CI95 R@1% | Precision@thr | Recall@thr | FPR thực tế@thr | ROC-AUC |
|---|---|---|---|---|---|---|---|---|---|
| L0_LGBM_LEAKY_all | 0.962 ± 0.002 | [0.951, 0.967] | 0.759 ± 0.010 | 0.834 ± 0.010 | [0.796, 0.854] | 0.957 | 0.837 | 0.0108 | 0.982 |
| A2_LGBM_rdap_only | 0.941 ± 0.002 | [0.926, 0.949] | 0.616 ± 0.032 | 0.780 ± 0.017 | [0.753, 0.819] | 0.960 | 0.767 | 0.0093 | 0.972 |
| M4_LGBM_lex_rdap | 0.940 ± 0.001 | [0.928, 0.950] | 0.719 ± 0.016 | 0.790 ± 0.007 | [0.770, 0.826] | 0.959 | 0.791 | 0.0098 | 0.969 |
| A1_LGBM_lex_rdap_noage | 0.833 ± 0.005 | [0.808, 0.845] | 0.344 ± 0.039 | 0.542 ± 0.028 | [0.473, 0.564] | 0.936 | 0.551 | 0.0110 | 0.908 |
| B1_LR_char_ngram | 0.822 ± 0.006 | [0.796, 0.837] | 0.353 ± 0.034 | 0.541 ± 0.022 | [0.499, 0.592] | 0.937 | 0.542 | 0.0105 | 0.890 |
| B0_LR_lexical | 0.796 ± 0.006 | [0.778, 0.820] | 0.259 ± 0.027 | 0.494 ± 0.015 | [0.441, 0.534] | 0.936 | 0.487 | 0.0097 | 0.887 |
| M2_LGBM_lexical | 0.779 ± 0.003 | [0.757, 0.800] | 0.282 ± 0.027 | 0.510 ± 0.016 | [0.471, 0.562] | 0.942 | 0.490 | 0.0092 | 0.863 |

## Kết quả time split – tập enriched_live (mean ± std, 5 seed)

| Mô hình | PR-AUC | CI95 PR-AUC (seed đầu) | Recall@FPR 0,1% | Recall@FPR 1% | CI95 R@1% | Precision@thr | Recall@thr | FPR thực tế@thr | ROC-AUC |
|---|---|---|---|---|---|---|---|---|---|
| M5_LGBM_lex_dns_rdap | 0.722 ± 0.004 | [0.686, 0.759] | 0.204 ± 0.063 | 0.418 ± 0.023 | [0.374, 0.508] | 0.862 | 0.400 | 0.0093 | 0.912 |
| A3_LGBM_lex_dns_rdap_noage | 0.456 ± 0.020 | [0.403, 0.499] | 0.032 ± 0.022 | 0.169 ± 0.015 | [0.111, 0.207] | 0.686 | 0.169 | 0.0113 | 0.822 |
| B0_LR_lexical | 0.370 ± 0.012 | [0.323, 0.410] | 0.028 ± 0.015 | 0.133 ± 0.008 | [0.098, 0.179] | 0.647 | 0.126 | 0.0101 | 0.746 |
| M3_LGBM_lex_dns | 0.351 ± 0.012 | [0.309, 0.395] | 0.014 ± 0.013 | 0.081 ± 0.018 | [0.053, 0.129] | 0.514 | 0.081 | 0.0109 | 0.778 |
| M2_LGBM_lexical | 0.225 ± 0.006 | [0.192, 0.259] | 0.012 ± 0.004 | 0.058 ± 0.010 | [0.038, 0.088] | 0.450 | 0.062 | 0.0111 | 0.625 |

## Time split vs random 5-fold CV (PR-AUC, Recall@FPR 1%)

| Tập | Mô hình | PR-AUC time | PR-AUC random CV | R@1% time | R@1% random CV |
|---|---|---|---|---|---|
| enriched | B0_LR_lexical | 0.796 ± 0.006 | 0.696 ± 0.011 | 0.494 | 0.371 |
| enriched | M2_LGBM_lexical | 0.779 ± 0.003 | 0.694 ± 0.012 | 0.510 | 0.398 |
| enriched | M4_LGBM_lex_rdap | 0.940 ± 0.001 | 0.867 ± 0.010 | 0.790 | 0.626 |
| enriched_live | M2_LGBM_lexical | 0.225 ± 0.006 | 0.332 ± 0.018 | 0.058 | 0.112 |
| enriched_live | M5_LGBM_lex_dns_rdap | 0.722 ± 0.004 | 0.723 ± 0.017 | 0.418 | 0.401 |
| lexical | B0_LR_lexical | 0.806 ± 0.003 | 0.685 ± 0.025 | 0.505 | 0.346 |
| lexical | B1_LR_char_ngram | 0.831 ± 0.002 | 0.715 ± 0.017 | 0.536 | 0.404 |
| lexical | M2_LGBM_lexical | 0.801 ± 0.004 | 0.699 ± 0.020 | 0.525 | 0.380 |

## Chi phí (mean qua seed)

| Tập | Mô hình | Train (s) | Suy luận (ms/tên miền) |
|---|---|---|---|
| enriched | A1_LGBM_lex_rdap_noage | 1.49 | 0.0402 |
| enriched | A2_LGBM_rdap_only | 1.26 | 0.0391 |
| enriched | B0_LR_lexical | 0.25 | 0.0077 |
| enriched | B1_LR_char_ngram | 0.82 | 0.0502 |
| enriched | L0_LGBM_LEAKY_all | 2.09 | 0.0528 |
| enriched | M2_LGBM_lexical | 1.32 | 0.0381 |
| enriched | M4_LGBM_lex_rdap | 1.83 | 0.0448 |
| enriched_live | A3_LGBM_lex_dns_rdap_noage | 1.66 | 0.0541 |
| enriched_live | B0_LR_lexical | 0.21 | 0.0055 |
| enriched_live | M2_LGBM_lexical | 1.24 | 0.0405 |
| enriched_live | M3_LGBM_lex_dns | 1.76 | 0.0501 |
| enriched_live | M5_LGBM_lex_dns_rdap | 1.98 | 0.0567 |
| lexical | B0_LR_lexical | 0.34 | 0.0044 |
| lexical | B1_LR_char_ngram | 1.13 | 0.0572 |
| lexical | M1_LGBM_lexical_nobrand | 1.34 | 0.0353 |
| lexical | M2_LGBM_lexical | 1.43 | 0.0366 |

| Tập | Mô hình | Kích thước (KB, pickle) |
|---|---|---|
| lexical | B0_LR_lexical | 17 |
| lexical | B1_LR_char_ngram | 1013 |
| lexical | M1_LGBM_lexical_nobrand | 2069 |
| lexical | M2_LGBM_lexical | 2072 |
| enriched | B0_LR_lexical | 11 |
| enriched | B1_LR_char_ngram | 856 |
| enriched | M2_LGBM_lexical | 2040 |
| enriched | M4_LGBM_lex_rdap | 2093 |
| enriched | A1_LGBM_lex_rdap_noage | 2101 |
| enriched | A2_LGBM_rdap_only | 2085 |
| enriched | L0_LGBM_LEAKY_all | 2125 |
| enriched_live | B0_LR_lexical | 10 |
| enriched_live | M2_LGBM_lexical | 2030 |
| enriched_live | M3_LGBM_lex_dns | 2067 |
| enriched_live | M5_LGBM_lex_dns_rdap | 2101 |
| enriched_live | A3_LGBM_lex_dns_rdap_noage | 2103 |

## Temporal drift (train ≤ 2025, mean ± std 3 seed)

| Tập | Mô hình | Quý | n dương | PR-AUC | Recall@FPR1% | Recall@thr | FPR@thr |
|---|---|---|---|---|---|---|---|
| enriched | A1_LGBM_lex_rdap_noage | 2026-01-01 | 144 | 0.346 ± 0.028 | 0.014 ± 0.007 | 0.030 | 0.0131 |
| enriched | A1_LGBM_lex_rdap_noage | 2026-04-01 | 452 | 0.268 ± 0.005 | 0.015 ± 0.006 | 0.024 | 0.0165 |
| enriched | A1_LGBM_lex_rdap_noage | 2026-07-01 | 485 | 0.267 ± 0.012 | 0.019 ± 0.004 | 0.020 | 0.0155 |
| enriched | A1_LGBM_lex_rdap_noage | 2026-10-01 | 1556 | 0.239 ± 0.014 | 0.012 ± 0.002 | 0.015 | 0.0138 |
| enriched | M2_LGBM_lexical | 2026-01-01 | 144 | 0.309 ± 0.030 | 0.032 ± 0.014 | 0.032 | 0.0145 |
| enriched | M2_LGBM_lexical | 2026-04-01 | 452 | 0.253 ± 0.005 | 0.024 ± 0.001 | 0.022 | 0.0098 |
| enriched | M2_LGBM_lexical | 2026-07-01 | 485 | 0.262 ± 0.011 | 0.023 ± 0.004 | 0.026 | 0.0114 |
| enriched | M2_LGBM_lexical | 2026-10-01 | 1556 | 0.238 ± 0.023 | 0.021 ± 0.006 | 0.022 | 0.0094 |
| enriched | M4_LGBM_lex_rdap | 2026-01-01 | 144 | 0.523 ± 0.050 | 0.069 ± 0.030 | 0.035 | 0.0060 |
| enriched | M4_LGBM_lex_rdap | 2026-04-01 | 452 | 0.458 ± 0.047 | 0.044 ± 0.013 | 0.035 | 0.0108 |
| enriched | M4_LGBM_lex_rdap | 2026-07-01 | 485 | 0.518 ± 0.079 | 0.078 ± 0.035 | 0.045 | 0.0075 |
| enriched | M4_LGBM_lex_rdap | 2026-10-01 | 1556 | 0.506 ± 0.070 | 0.074 ± 0.041 | 0.043 | 0.0075 |
| lexical | B0_LR_lexical | 2026-01-01 | 198 | 0.398 ± 0.010 | 0.059 ± 0.015 | 0.056 | 0.0092 |
| lexical | B0_LR_lexical | 2026-04-01 | 654 | 0.258 ± 0.012 | 0.017 ± 0.006 | 0.022 | 0.0125 |
| lexical | B0_LR_lexical | 2026-07-01 | 619 | 0.288 ± 0.026 | 0.031 ± 0.010 | 0.037 | 0.0121 |
| lexical | B0_LR_lexical | 2026-10-01 | 1815 | 0.257 ± 0.016 | 0.024 ± 0.001 | 0.025 | 0.0109 |
| lexical | B1_LR_char_ngram | 2026-01-01 | 198 | 0.355 ± 0.015 | 0.039 ± 0.023 | 0.037 | 0.0095 |
| lexical | B1_LR_char_ngram | 2026-04-01 | 654 | 0.263 ± 0.001 | 0.016 ± 0.004 | 0.015 | 0.0089 |
| lexical | B1_LR_char_ngram | 2026-07-01 | 619 | 0.274 ± 0.010 | 0.013 ± 0.002 | 0.015 | 0.0105 |
| lexical | B1_LR_char_ngram | 2026-10-01 | 1815 | 0.268 ± 0.017 | 0.012 ± 0.001 | 0.012 | 0.0087 |
| lexical | M2_LGBM_lexical | 2026-01-01 | 198 | 0.294 ± 0.034 | 0.030 ± 0.031 | 0.032 | 0.0119 |
| lexical | M2_LGBM_lexical | 2026-04-01 | 654 | 0.232 ± 0.003 | 0.015 ± 0.002 | 0.016 | 0.0112 |
| lexical | M2_LGBM_lexical | 2026-07-01 | 619 | 0.245 ± 0.005 | 0.014 ± 0.007 | 0.015 | 0.0098 |
| lexical | M2_LGBM_lexical | 2026-10-01 | 1815 | 0.224 ± 0.001 | 0.010 ± 0.001 | 0.013 | 0.0113 |

## PSI đặc trưng của phishing (2026 so với train ≤ 2025)

| Đặc trưng | 2026-01-01 | 2026-04-01 | 2026-07-01 | 2026-10-01 |
|---|---|---|---|---|
| age_days | **0.287** | **1.798** | **2.563** | **3.402** |
| brand_contained | 0.002 | 0.000 | 0.006 | 0.008 |
| brand_min_lev_norm | 0.140 | **0.359** | **0.874** | **0.703** |
| digit_ratio | 0.000 | 0.000 | 0.000 | 0.000 |
| entropy | 0.067 | 0.104 | 0.144 | **0.259** |
| kw_hits | 0.024 | 0.027 | 0.012 | 0.014 |
| n_hyphens | 0.108 | 0.188 | **0.446** | **0.508** |
| rdap_n_ns | 0.060 | **0.340** | **0.545** | **0.300** |
| redacted | 0.004 | 0.045 | 0.043 | 0.017 |
| reg_term_days | **0.809** | **2.369** | **3.437** | **4.440** |
| registrar (categorical) | **2.064** | **3.059** | **4.227** | **4.590** |
| sld_len | 0.069 | 0.088 | 0.200 | 0.177 |
| target brand (categorical) | **1.114** | **1.338** | **3.231** | **3.667** |
| tld (categorical) | **1.047** | **2.219** | **2.674** | **4.394** |

## Phân tích lỗi M4 (seed đầu, ngưỡng 0.9176): FN=205, FP=13

| Nhóm tuổi (phishing) | n | recall |
|---|---|---|
| <=7d | 631 | 0.986 |
| 8-30d | 82 | 0.744 |
| 31-90d | 44 | 0.273 |
| 91-365d | 89 | 0.213 |
| >1y | 76 | 0.039 |
| unknown/reregistered | 0 | — |

| Nhóm tuổi (benign) | n | FPR |
|---|---|---|
| <=30d | 38 | 0.079 |
| 31-365d | 547 | 0.011 |
| 1-3y | 303 | 0.003 |
| >3y | 1914 | 0.002 |

| TLD (phishing) | n | recall |
|---|---|---|
| com | 234 | 0.483 |
| sbs | 166 | 0.976 |
| cfd | 106 | 0.991 |
| click | 45 | 1.000 |
| shop | 38 | 0.947 |
| cyou | 30 | 0.900 |
| pics | 29 | 1.000 |
| net | 26 | 0.038 |
| digital | 26 | 1.000 |
| pro | 24 | 0.875 |
| online | 19 | 0.789 |
| top | 15 | 0.667 |

| Đặc trưng | mean abs SHAP |
|---|---|
| age_days | 2.063 |
| registrar | 0.717 |
| tld | 0.413 |
| reg_term_days | 0.305 |
| rdap_n_ns | 0.173 |
| entropy | 0.158 |
| brand_min_lev_norm | 0.149 |
| letter_digit_transitions | 0.141 |
| vowel_ratio | 0.129 |
| unique_char_ratio | 0.107 |
| max_token_len | 0.090 |
| max_consonant_run | 0.081 |
| brand_min_lev | 0.081 |
| suffix_len | 0.080 |
| digit_ratio | 0.070 |

## Đo lường (tái lập bài báo)
```json
{
 "url_level": {
  "n_urls": 41238,
  "share_on_popular_domains(Tranco)": 0.8707260293903681,
  "share_on_self_registered_candidates": 0.1292739706096319
 },
 "coverage": {
  "phish_domains": 4257,
  "rdap_ok": 3329,
  "rdap_status_counts": {
   "ok": 3329,
   "no_rdap_server": 497,
   "http_429": 229,
   "not_found": 105,
   "missing": 62,
   "http_403": 31,
   "error:ReadTimeout": 2,
   "error:SSLError": 1,
   "http_502": 1
  },
  "dns_ok": 4257
 },
 "age_at_first_report": {
  "n_known": 3270,
  "median_days": 12.424557430555556,
  "mean_days": 1041.8366795468016,
  "p25_days": 0.9608854166666667,
  "p75_days": 983.6040596064815,
  "share_le_7d": 0.4614678899082569,
  "share_le_30d": 0.5437308868501529,
  "share_le_90d": 0.5844036697247706,
  "share_le_365d": 0.6770642201834862,
  "share_created_after_report(re-registered)": 0.015620306398317813,
  "share_reg_term_le_1y": 0.6338239711625112
 },
 "n_nrd": 1778,
 "comparison_with_paper": [
  {
   "metric": "Tỉ lệ .com",
   "paper": 0.552,
   "ours_nrd30": 0.23678290213723285,
   "ours_all_selfregistered": 0.3363871270848015
  },
  {
   "metric": "Tỉ lệ .top",
   "paper": 0.073,
   "ours_nrd30": 0.00843644544431946,
   "ours_all_selfregistered": 0.03617571059431524
  },
  {
   "metric": "Phân giải được IP (đo 30/11/2026)",
   "paper": 0.683,
   "ours_nrd30": 0.24746906636670415,
   "ours_all_selfregistered": 0.502701432933991
  },
  {
   "metric": "Cloudflare / đã phân giải (IP hoặc NS, đo lại)",
   "paper": 0.26,
   "ours_nrd30": 0.4818181818181818,
   "ours_all_selfregistered": 0.3074766355140187
  },
  {
   "metric": "Cloudflare AS13335 lúc báo cáo (PhishTank)",
   "paper": 0.26,
   "ours_nrd30": 0.6692913385826772,
   "ours_all_selfregistered": 0.4439746300211416
  },
  {
   "metric": "Đã từng đăng ký trước (paper) ~ tạo sau báo cáo (ours, cận dưới)",
   "paper": 0.257,
   "ours_nrd30": NaN,
   "ours_all_selfregistered": 0.015620306398317813
  }
 ]
}
```