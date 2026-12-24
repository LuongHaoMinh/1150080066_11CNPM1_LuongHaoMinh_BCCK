# Hình trong báo cáo

Tên tệp theo đúng số hình trong báo cáo Word. Đây là bản sao của các hình trong `results/`.

| Hình | Nội dung | Tệp | Bản gốc | Lệnh tạo |
| --- | --- | --- | --- | --- |
| 1.1 | Accuracy công bố của các mô hình 2020–2025 | [hinh_1_1_khao_sat_accuracy.png](hinh_1_1_khao_sat_accuracy.png) | [survey_accuracy.png](../results/figures_report/survey_accuracy.png) | `make_figures.py` |
| 3.1 | Phân bố dữ liệu NRD-PT-2026 | [hinh_3_1_phan_bo_du_lieu.png](hinh_3_1_phan_bo_du_lieu.png) | [data_distribution.png](../results/figures_report/data_distribution.png) | `make_figures.py` |
| 3.2 | Kiểm tra cách chia train, validation, test | [hinh_3_2_kiem_tra_chia_du_lieu.png](hinh_3_2_kiem_tra_chia_du_lieu.png) | [split_check.png](../results/figures_report/split_check.png) | `make_figures.py` |
| 3.3 | Kiến trúc mô hình | [hinh_3_3_kien_truc.png](hinh_3_3_kien_truc.png) | [architecture.png](../results/figures_report/architecture.png) | `make_figures.py` |
| 4.1 | Tuổi miền lúc bị báo cáo lần đầu | [hinh_4_1_tuoi_mien.png](hinh_4_1_tuoi_mien.png) | [age_at_report.png](../results/measurement/age_at_report.png) | `cli measure` |
| 4.2 | ROC và PR của 11 mô hình | [hinh_4_2_roc_pr.png](hinh_4_2_roc_pr.png) | [roc_pr_ours_enriched.png](../results/benchmark/latest/figures/roc_pr_ours_enriched.png) | `cli benchmark` |
| 4.3 | Forest plot LightGBM so với baseline | [hinh_4_3_forest_plot.png](hinh_4_3_forest_plot.png) | [forest_ours_enriched.png](../results/benchmark/latest/figures/forest_ours_enriched.png) | `cli benchmark` |
| 4.4 | Reliability diagram và Decision Curve | [hinh_4_4_hieu_chuan_dca.png](hinh_4_4_hieu_chuan_dca.png) | [calib_dca_ours_enriched.png](../results/benchmark/latest/figures/calib_dca_ours_enriched.png) | `cli benchmark` |
| 4.5 | Phân tán điểm số qua 3 seed | [hinh_4_5_on_dinh_seed.png](hinh_4_5_on_dinh_seed.png) | [seed_stability_ours_enriched.png](../results/benchmark/latest/figures/seed_stability_ours_enriched.png) | `cli benchmark` |
| 4.6 | AUROC theo độ dài SLD | [hinh_4_6_auroc_do_dai_sld.png](hinh_4_6_auroc_do_dai_sld.png) | [auroc_by_length_ours_enriched.png](../results/benchmark/latest/figures/auroc_by_length_ours_enriched.png) | `cli benchmark` |
| 4.7 | Đường Precision–Recall của các cấu hình ablation | [hinh_4_7_pr_ablation.png](hinh_4_7_pr_ablation.png) | [pr_enriched.png](../results/latest/figures/pr_enriched.png) | `cli train` |
| 4.8 | PR-AUC và Recall@FPR 1% theo quý năm 2026 | [hinh_4_8_drift_theo_quy.png](hinh_4_8_drift_theo_quy.png) | [drift.png](../results/latest/figures/drift.png) | `cli train` |
| 4.9 | Đóng góp trung bình SHAP | [hinh_4_9_shap.png](hinh_4_9_shap.png) | [shap_importance.png](../results/latest/figures/shap_importance.png) | `cli train` |

Lệnh `cli ...` viết tắt cho `python -m nrdphish.cli ...`, xem [README](../README.md) ở thư mục gốc.
