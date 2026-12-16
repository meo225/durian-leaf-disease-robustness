# Kết quả task 6.1: đánh giá cuối trên tập test DurianLDD

Đánh giá một lần trên **888 ảnh test** của DurianLDD với cấu hình đã khóa ở Phase 4 và Phase 5. Đặc tả và kỳ vọng đăng ký trước ở [`docs/task-6.1-final-evaluation.md`](../../docs/task-6.1-final-evaluation.md). Cấu hình khóa ở [`configs/final_eval.yaml`](../../configs/final_eval.yaml).

- **Hai phạm vi điều kiện:**
  - `seen`: 14 họ × 3 mức (42 điều kiện) của benchmark 4.1.
  - `unseen_v2`: 9 họ × 3 mức (27 điều kiện) của bộ họ chưa thấy v2 (5.8), trong đó **4 họ vai trò `test`** (`inc_brightness`, `inc_impulse_noise`, `inc_motion_blur`, `inc_snow`) là thước đo chính cho họ lạ.
- **Ngữ cảnh chạy:** notebook `notebooks/18_final_test_eval.ipynb`, nhánh `main`, commit `508da1c`, xem `run_context.json` (`test_opened: true`).

## 1. Bảng tóm tắt các hệ chính

- Thước đo trung bình theo họ: trung bình cộng macro F1 các họ (mỗi họ là trung bình 3 mức). `clean_f1` là macro F1 trên 888 ảnh test sạch.
- `CE`, `rCE` và `mean_drop` lấy từ `seen__corruption_errors.csv` (mục `mean`, nền `reference:none`). `ECE` và `AURC` trên toàn bộ điều kiện gộp (`seen__metrics.csv`, `corrupted`; hoặc `role:test` ở `unseen_v2__metrics.csv`).

| Hệ | `clean_f1` | `seen` (42 ĐK) | `CE` (`seen`) | `ECE` (`seen`) | `unseen_v2` (4 họ `test`) | `ECE` (`role:test`) |
|---|---:|---:|---:|---:|---:|---:|
| `reference:none` | 0.9622 | 0.8690 | 1.0000 | 0.0489 | 0.8505 | 0.0730 |
| `reference:selector` | 0.9622 | 0.8858 | 0.9055 | 0.0418 | 0.8614 | 0.0673 |
| `reference:oracle_family` | 0.9622 | 0.8886 | 0.8730 | — | 0.8698 | — |
| `reference:oracle_condition` | 0.9622 | 0.8923 | 0.8400 | — | 0.8728 | — |
| `reference:oracle_image` | 0.9793 | 0.9249 | 0.5509 | — | 0.9161 | — |
| `retrained:baseline` (3 seed) | 0.9835 | 0.8981 | 0.7815 | 0.0687 | 0.8969 | 0.0696 |
| `retrained:degradation` (3 seed) | 0.9876 | 0.9678 | 0.2608 | 0.0137 | 0.9210 | 0.0497 |
| `retrained:trivialaugment` (3 seed) | 0.9844 | 0.9427 | 0.4307 | 0.0281 | 0.9268 | 0.0419 |
| `retrained:degradation_leave_group` (1 seed) | 0.9806 | 0.9491 | 0.3831 | 0.0233 | 0.9075 | 0.0541 |
| `retrained:trivialaugment_geometric` (1 seed) | 0.9861 | 0.8837 | 0.8791 | 0.0751 | 0.8660 | 0.0954 |
| `degradation + selector` (3 seed) | 0.9876 | 0.9659 | 0.2907 | 0.0150 | 0.9189 | 0.0508 |

## 2. Đọc kết quả theo kỳ vọng đăng ký trước (T1 – T8)

| # | Kỳ vọng | Trạng thái | Bằng chứng từ bảng kết quả |
|---|---|---|---|
| T1 | Trên 42 điều kiện, bộ chọn tốt hơn không xử lý (CI > 0) và `clean_f1` giảm $\le 0.005$ | **xảy ra** | `selector` − `none` trên `seen`: $\Delta = +0.0168$, CI 95% `[0.0140, 0.0196]` (**tốt hơn**). `clean_f1`: `0.9622` vs `0.9622` (không giảm). |
| T2 | Không hành động cố định nào tốt hơn không xử lý trên trung bình 42 điều kiện | **xảy ra** | Cả 4 hành động cố định đều **kém hơn** `none`: `bilateral_narrow` ($\Delta = -0.0222$, `[-0.0264, -0.0179]`), `unsharp_mild` ($\Delta = -0.0271$, `[-0.0347, -0.0197]`), `bilateral_wide` ($\Delta = -0.0336$, `[-0.0392, -0.0278]`), `unsharp_strong` ($\Delta = -0.1202$, `[-0.1311, -0.1095]`). |
| T3 | Trên 42 điều kiện: `degradation` > `trivialaugment` > `baseline`, cả ba cặp vượt 2,5 SD | **xảy ra** | `degradation − baseline`: $+0.0697$ (ratio `10.06`, **vượt**); `trivialaugment − baseline`: $+0.0445$ (ratio `7.64`, **vượt**); `degradation − trivialaugment`: $+0.0252$ (ratio `6.27`, **vượt**). |
| T4 | Trên 4 họ vai trò `test`, `trivialaugment` và `degradation` đều hơn `baseline` > 2,5 SD; hiệu giữa hai nhánh chưa kết luận | **không (đạt một phần)** | Gộp 4 họ `test`: `trivialaugment − baseline` $+0.0299$ (ratio `3.40`, **vượt**), `degradation − trivialaugment` $-0.0058$ (ratio `0.67`, chưa kết luận), nhưng **`degradation − baseline` chỉ đạt $+0.0241$ (ratio `2.33 < 2.5`, chưa vượt ngưỡng)** do `inc_snow` tụt xuống `0.7830` so với `baseline` `0.8216`. Xét riêng từng họ: `inc_brightness` (`TA − base` `9.94`, `deg − base` `8.24`) và `inc_motion_blur` (`TA − base` `5.95`, `deg − base` `7.48`, `deg − TA` `5.07`) đều vượt; `inc_impulse_noise` và `inc_snow` chưa kết luận ở mọi cặp. |
| T5 | Trên 4 họ vai trò `test`, bộ chọn không kém không xử lý; có lợi rõ ở `inc_motion_blur` | **không (đạt một phần)** | Có lợi rõ ở `inc_motion_blur` ($\Delta = +0.0464$, CI `[0.0368, 0.0556]`). `inc_brightness` (`+0.0001`, `[-0.0008, 0.0011]`) và `inc_snow` (`+0.0071`, `[-0.0002, 0.0144]`) chưa phân biệt được. Tuy nhiên trên `inc_impulse_noise`, bộ chọn **kém hơn** không xử lý ($\Delta = -0.0099$, CI `[-0.0184, -0.0012]`). (Trung bình 9 họ v2 vẫn tăng $+0.0146$, CI `[0.0118, 0.0177]`). |
| T6 | `degradation + selector` chưa phân biệt được với `degradation` trên 42 điều kiện | **không** | **Kém hơn** nhẹ trên cả `seen` ($\Delta = -0.0019$, CI `[-0.0029, -0.0009]`) và `unseen_v2` ($\Delta = -0.0048$, CI `[-0.0061, -0.0036]`): bộ chọn hiệu chỉnh trên `reference` không nên đặt trước model đã huấn luyện lại. |
| T7 | `ECE` trên điều kiện gộp của `degradation` thấp hơn `reference:none` | **xảy ra** | `ECE` trên `seen` giảm từ `0.0489` (`reference:none`) xuống `0.0137` (`retrained:degradation`). Trên `unseen_v2` `role:test` cũng giảm từ `0.0730` xuống `0.0497`. |
| T8 | Mọi kết luận T1 đến T4 cùng dấu với validation | **xảy ra** | T1 (`+0.0168` test vs `+0.0195` val), T2 (mọi hành động cố định đều âm), T3 (thứ tự `degradation > trivialaugment > baseline` giữ nguyên với hiệu gần trùng khớp 5.9), và T4 đều cùng dấu dương với validation (dù `degradation − baseline` trên 4 họ `test` chỉ đạt `2.33` SD). |

## 3. File trong thư mục

- `seen__*.csv`, `unseen_v2__*.csv`: điểm từng điều kiện, so sánh ghép cặp (`systems_vs_none`, `fixed_actions_vs_none`, `retrained_selector_vs_retrained`), so sánh nhánh huấn luyện lại (`retrained_comparison`, `retrained_vs_baseline_ci`, `seed_spread`), `recovered_fraction`, `corruption_errors`, `metrics`, `diagnostics`, `risk_coverage`, `unseen_v2__role_summary`.
- `action_rates_seen.csv`, `action_rates_unseen_v2.csv`: tỉ lệ kích hoạt từng hành động của bộ chọn.
- `confusion.csv`, `risk_coverage.png`: ma trận nhầm lẫn và đường risk-coverage.
- `latency.csv`, `size.csv`: độ trễ từng bước (model trên GPU `11.08 ms`, đặc trưng CPU `1.85 ms`, hành động chậm nhất `bilateral_wide` `4.72 ms`) và kích thước (`27.5M` tham số, `105.1 MB`, bộ chọn 2 luật / 4 ngưỡng).
- `final_eval_seen.npz`, `final_eval_unseen_v2.npz`, `run_context.json`: dự đoán/xác suất từng ảnh test và ngữ cảnh chạy kèm SHA256.
