# Bảng số cho báo cáo

File này do `python -m src.evaluation.report_summary` sinh ra từ các CSV trong `reports/`. Không sửa tay. Cách dùng số và tên gọi xem [README](README.md).

## 1. So sánh mô hình trên ảnh sạch (Phase 3)

Seed 42. Validation 444 ảnh, test 888 ảnh. Precision, Recall, F1 là trung bình macro. Mô hình được chọn trên validation, cột test chỉ để báo cáo.

| Mô hình | F1 validation | Accuracy | Precision | Recall | F1 test | Khoảng 95% của F1 test | PR-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| HOG + SVM | 0,400 | 0,425 | 0,417 | 0,413 | 0,407 | 0,374 đến 0,436 | 0,435 |
| MobileNetV3-Small | 0,929 | 0,938 | 0,937 | 0,938 | 0,937 | 0,921 đến 0,953 | 0,985 |
| ResNet-50 | 0,972 | 0,965 | 0,965 | 0,964 | 0,964 | 0,952 đến 0,976 | 0,995 |
| ConvNeXt-Tiny | 0,977 | 0,964 | 0,966 | 0,964 | 0,964 | 0,952 đến 0,976 | 0,995 |
| Swin-Tiny (reference) | 0,966 | 0,963 | 0,964 | 0,961 | 0,962 | 0,950 đến 0,973 | 0,991 |

Nguồn: `reports/baselines/test/baseline_test_metrics.csv`.

## 2. Các hệ chính trên test DurianLDD (888 ảnh)

Macro F1. Cột 42 điều kiện và 4 họ chưa thấy là trung bình điểm từng điều kiện. Hệ 3 seed ghi trung bình ± độ lệch chuẩn giữa các seed.

| Hệ | Seed | Ảnh sạch | 42 điều kiện | 4 họ chưa thấy |
| --- | ---: | ---: | ---: | ---: |
| Mô hình tham chiếu, không xử lý | 1 | 0,962 | 0,869 | 0,850 |
| Tham chiếu + bộ chọn | 1 | 0,962 | 0,886 | 0,861 |
| Tham chiếu + oracle theo họ | 1 | 0,962 | 0,889 | 0,870 |
| Tham chiếu + oracle theo điều kiện | 1 | 0,962 | 0,892 | 0,873 |
| Baseline huấn luyện lại | 3 | 0,983 | 0,898 ± 0,008 | 0,897 ± 0,010 |
| Huấn luyện lại, TrivialAugment | 3 | 0,984 | 0,943 ± 0,001 | 0,927 ± 0,007 |
| Huấn luyện lại, suy giảm | 3 | 0,988 | 0,968 ± 0,005 | 0,921 ± 0,010 |

Nguồn: `reports/final_eval/seen__condition_scores.csv`, `reports/final_eval/unseen_v2__role_summary.csv`.

## 3. Các chỉ số khác của hệ triển khai được (test)

Tính trên mọi ảnh gộp lại, nên F1 suy ra từ đây khác một chút so với bảng 2. Dùng bảng này cho Accuracy, Precision, Recall, PR-AUC, ECE.

| Hệ | Ảnh | Accuracy | Precision | Recall | PR-AUC | ECE |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Mô hình tham chiếu, không xử lý | sạch | 0,963 | 0,964 | 0,961 | 0,991 | 0,012 |
| Mô hình tham chiếu, không xử lý | 42 điều kiện | 0,875 | 0,882 | 0,871 | 0,948 | 0,049 |
| Tham chiếu + bộ chọn | sạch | 0,963 | 0,964 | 0,961 | 0,991 | 0,015 |
| Tham chiếu + bộ chọn | 42 điều kiện | 0,890 | 0,895 | 0,886 | 0,957 | 0,042 |
| Baseline huấn luyện lại | sạch | 0,984 | 0,984 | 0,983 | 0,996 | 0,011 |
| Baseline huấn luyện lại | 42 điều kiện | 0,904 | 0,904 | 0,903 | 0,957 | 0,069 |
| Huấn luyện lại, TrivialAugment | sạch | 0,985 | 0,985 | 0,984 | 0,998 | 0,012 |
| Huấn luyện lại, TrivialAugment | 42 điều kiện | 0,945 | 0,944 | 0,944 | 0,986 | 0,028 |
| Huấn luyện lại, suy giảm | sạch | 0,988 | 0,988 | 0,988 | 0,997 | 0,010 |
| Huấn luyện lại, suy giảm | 42 điều kiện | 0,969 | 0,968 | 0,968 | 0,993 | 0,014 |

Nguồn: `reports/final_eval/seen__metrics.csv`.

## 4. Các phép so sánh chính

So sánh có nhiều seed kết luận khi hiệu lớn hơn 2,5 lần độ lệch chuẩn gộp. So sánh trên cùng một mô hình kết luận khi khoảng bootstrap 95% không chứa 0.

| So sánh | Bộ dữ liệu | Seed | Hiệu macro F1 | Căn cứ | Kết luận |
| --- | --- | ---: | ---: | ---: | --- |
| Bộ chọn − không xử lý, 42 điều kiện | DurianLDD | 1 | +0,0168 | [0,0140; 0,0196] | tốt hơn |
| Bộ chọn − không xử lý, 42 điều kiện | Mendeley | 1 | +0,0196 | [0,0148; 0,0248] | tốt hơn |
| Suy giảm + bộ chọn − suy giảm, 42 điều kiện | DurianLDD | 3 | −0,0019 | [−0,0029; −0,0009] | kém hơn |
| TrivialAugment − baseline, 42 điều kiện | DurianLDD | 3 | +0,0445 | 7,64 lần SD | vượt |
| Suy giảm − baseline, 42 điều kiện | DurianLDD | 3 | +0,0697 | 10,06 lần SD | vượt |
| Suy giảm − TrivialAugment, 42 điều kiện | DurianLDD | 3 | +0,0252 | 6,27 lần SD | vượt |
| TrivialAugment − baseline, 4 họ chưa thấy | DurianLDD | 3 | +0,0299 | 3,40 lần SD | vượt |
| Suy giảm − baseline, 4 họ chưa thấy | DurianLDD | 3 | +0,0241 | 2,33 lần SD | chưa kết luận |
| Suy giảm − TrivialAugment, 4 họ chưa thấy | DurianLDD | 3 | −0,0058 | 0,67 lần SD | chưa kết luận |

Nguồn: `comparisons.csv` ghi file gốc của từng dòng.

## 5. Chi phí khi chạy

| Bước | Trung vị (ms) | p90 (ms) |
| --- | ---: | ---: |
| model (GPU) | 11,08 | 11,65 |
| đặc trưng bộ chọn (CPU) | 1,85 | 2,01 |
| hành động unsharp_strong (CPU) | 1,42 | 1,55 |
| hành động unsharp_mild (CPU) | 1,50 | 1,60 |
| hành động bilateral_wide (CPU) | 4,72 | 5,22 |
| hành động bilateral_narrow (CPU) | 1,60 | 1,70 |

Mô hình có 27,5 triệu tham số, checkpoint 105,1 MB. Bộ chọn có 2 luật, 4 ngưỡng. Đo trên Kaggle (GPU T4 cho mô hình, CPU cho xử lý ảnh), một ảnh mỗi lần.

Nguồn: `reports/final_eval/latency.csv`, `reports/final_eval/size.csv`.

## 6. Độ khó của họ bổ sung so với 14 họ gốc

Macro F1 khi chưa áp dụng cách cải thiện nào. Hiệu dương nghĩa là họ bổ sung dễ hơn. Bộ v2 chỉ tính 4 họ vai trò test. Khoảng 95% là bootstrap theo ảnh, không gồm dao động giữa các seed. Bộ cũ không có dự đoán từng ảnh trong repo nên không có khoảng.

| Bộ họ bổ sung | Nền | Tập | Mức | 14 họ gốc | Họ bổ sung | Hiệu | Khoảng 95% |
| --- | --- | --- | --- | ---: | ---: | ---: | --- |
| cũ | tham chiếu | validation | mọi mức | 0,861 | 0,875 | +0,014 | không có |
| cũ | tham chiếu | validation | 1 | 0,930 | 0,932 | +0,002 | không có |
| cũ | tham chiếu | validation | 2 | 0,878 | 0,884 | +0,006 | không có |
| cũ | tham chiếu | validation | 3 | 0,774 | 0,809 | +0,035 | không có |
| v2 | tham chiếu | test | mọi mức | 0,869 | 0,850 | −0,019 | [−0,024; −0,012] |
| v2 | tham chiếu | test | 1 | 0,936 | 0,935 | −0,001 | [−0,007; 0,005] |
| v2 | tham chiếu | test | 2 | 0,889 | 0,878 | −0,011 | [−0,019; −0,003] |
| v2 | tham chiếu | test | 3 | 0,782 | 0,739 | −0,044 | [−0,056; −0,032] |
| v2 | baseline huấn luyện lại | test | mọi mức | 0,898 | 0,897 | −0,001 | [−0,007; 0,004] |
| v2 | baseline huấn luyện lại | test | 1 | 0,963 | 0,965 | +0,002 | [−0,002; 0,006] |
| v2 | baseline huấn luyện lại | test | 2 | 0,920 | 0,918 | −0,003 | [−0,010; 0,004] |
| v2 | baseline huấn luyện lại | test | 3 | 0,811 | 0,808 | −0,003 | [−0,013; 0,006] |

Nguồn: `difficulty.csv`, tính từ `reports/unseen/validation_calibration.json`, `reports/generic_augmentation/seen_summary_val.csv` và `reports/final_eval/*.npz`.
