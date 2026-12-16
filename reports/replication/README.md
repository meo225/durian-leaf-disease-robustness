# Kết quả task 6.2b: kiểm chứng lại trên bộ dữ liệu độc lập

Chạy lại các thực nghiệm chính của DurianLDD trên bộ ảnh độc lập Mendeley v4 (`10.17632/pxzvksbwnj.4`, dùng đủ **6 lớp gốc**, không map lớp) với mọi cấu hình đã khóa từ DurianLDD (42 điều kiện suy giảm, 4 hành động xử lý, ngưỡng bộ chọn, giao thức huấn luyện 5.9, 1 seed = 42). Đặc tả và kỳ vọng đăng ký trước ở [`docs/task-6.2b-replication.md`](../../docs/task-6.2b-replication.md). Cấu hình khóa ở [`configs/replication.yaml`](../../configs/replication.yaml).

- **Bước 0 (`notebooks/19_replication_data.ipynb`):** loại 121 ảnh trùng chéo với DurianLDD (`4.66% <= 5%`), lớp nhỏ nhất còn 319 ảnh (`>= 100`), chia split theo nhóm gần trùng vào [`manifests/replication/`](../../manifests/replication/) (`train` 1.733, `val` 249, `test` 492; tổng 2.474 ảnh). Xem chi tiết ở `data/`.
- **Bước 2 & 3 (`notebooks/20_replication_run.ipynb`):** nhánh `main`, commit `508da1c`, đo trên **492 ảnh test của bộ thứ hai** (`replication_test_opened: true`, **không mở tập test DurianLDD** `durianldd_test_opened: false`). Do chạy 1 seed (`42`), các so sánh nhánh huấn luyện lại dùng khoảng bootstrap theo ảnh (bằng chứng yếu hơn quy tắc 2,5 SD nhiều seed).

## 1. Bảng điểm tóm tắt (trên 492 ảnh test của bộ thứ hai)

| Hệ | `clean_f1` | Trung bình 42 ĐK (macro F1) | Hiệu so với nền (`none` / `baseline`) | Kết luận |
|---|---:|---:|---:|---|
| `baseline` (`none`, seed 42) | 0.9514 | 0.8626 | — | — |
| `selector` | 0.9522 | 0.8822 | `+0.0196` `[0.0148, 0.0248]` | tốt hơn |
| `oracle_family` | 0.9514 | 0.8891 | `+0.0265` `[0.0216, 0.0317]` | tốt hơn |
| `oracle_condition` | 0.9514 | 0.8919 | `+0.0292` `[0.0247, 0.0340]` | tốt hơn |
| `oracle_image` | 0.9729 | 0.9244 | `+0.0618` `[0.0549, 0.0698]` | tốt hơn |
| `action:unsharp_mild` | 0.9326 | 0.8630 | `+0.0004` `[-0.0065, 0.0072]` | chưa phân biệt được |
| `action:bilateral_narrow` | 0.9426 | 0.8320 | `-0.0306` `[-0.0376, -0.0233]` | kém hơn |
| `action:bilateral_wide` | 0.9326 | 0.8181 | `-0.0445` `[-0.0534, -0.0360]` | kém hơn |
| `action:unsharp_strong` | 0.9016 | 0.7942 | `-0.0684` `[-0.0799, -0.0568]` | kém hơn |
| `trivialaugment` (seed 42) | — | 0.8933 | `+0.0307` `[0.0191, 0.0421]` | tốt hơn `baseline` |
| `degradation` (seed 42) | — | 0.9467 | `+0.0841` `[0.0706, 0.0979]` | tốt hơn `baseline` (`+0.0534` so với TA) |
| `trivialaugment_geometric` (seed 42) | — | 0.8655 | `+0.0029` `[-0.0083, 0.0143]` | chưa phân biệt được |

## 2. Đọc kết quả theo kỳ vọng đăng ký trước (`replication.csv`)

| # | Kết luận trên DurianLDD | Bộ thứ hai | Kết quả |
|---|---|---|---|
| K1 | Thứ tự độ nhạy theo họ giống DurianLDD (4.2) | Spearman $\rho = 0.802$, CI 95% `[0.344, 0.987]` trên 14 họ | **lặp lại** |
| K2 | Không hành động cố định nào hơn không xử lý; lợi chỉ ở cặp có bằng chứng (4.5) | Hơn trung bình: không có hành động nào; nhưng có 6 cặp có lợi nằm ngoài danh sách bằng chứng (`bilateral_narrow/lowlight`, `bilateral_narrow/noise`, `bilateral_wide/sensor_noise`, `unsharp_mild/blur`, `unsharp_mild/lowres`, `unsharp_strong/motion_blur`) | **một phần** |
| K3 | Bộ chọn tăng F1 trung bình và giữ F1 ảnh sạch (5.3) | $\Delta = +0.0196$ `[0.0148, 0.0248]`, F1 ảnh sạch tăng nhẹ (`+0.0008`, `0.9522` vs `0.9514`) | **lặp lại** |
| K4 | `degradation > trivialaugment > baseline` (5.9) | `trivialaugment − baseline`: `+0.0307`; `degradation − baseline`: `+0.0841`; `degradation − trivialaugment`: `+0.0534` (tất cả khoảng bootstrap > 0, lưu ý 1 seed) | **lặp lại** |
| K5 | `trivialaugment_geometric` không hơn `baseline` (5.10) | $\Delta = +0.0029$ `[-0.0083, 0.0143]` (chưa phân biệt được) | **lặp lại** |

## 3. File trong thư mục

- `data/`: kết quả bước 0 (`cross_duplicates.csv`, `within_pairs.csv`, `eligibility.json`, `examples.png`, `run_context.json`).
- `replication.csv`: bảng tổng hợp K1–K5.
- `clean_scores.csv`, `condition_scores.csv`, `family_degradation.csv`: điểm ảnh sạch, điểm 42 điều kiện và độ sụt theo họ.
- `systems_vs_none.csv`, `retrained_comparison.csv`, `action_rates.csv`: so sánh bộ chọn/oracle/hành động cố định, các nhánh huấn luyện lại và tỉ lệ kích hoạt bộ chọn.
- `predictions_test.npz`, `run_context.json`: dự đoán từng ảnh test bộ thứ hai và ngữ cảnh chạy kèm SHA256.
