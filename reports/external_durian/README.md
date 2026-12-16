# Kết quả task 6.2: đánh giá ngoài miền trên bộ lá sầu riêng Việt Nam (Mendeley v4)

Đánh giá các hệ đã khóa của DurianLDD trên bộ ảnh độc lập *A Durian Leaf Image Dataset of Common Diseases in Vietnam for Agricultural Diagnosis* (Mendeley Data v4, DOI `10.17632/pxzvksbwnj.4`, 2.595 ảnh, 6 lớp). Đặc tả và kỳ vọng đăng ký trước ở [`docs/task-6.2-external-durian.md`](../../docs/task-6.2-external-durian.md). Cấu hình khóa ở [`configs/external_durian.yaml`](../../configs/external_durian.yaml).

- **Phạm vi dữ liệu:** giữ 4 lớp map được sang DurianLDD (`Leaf_Algal` → `ALGAL_LEAF_SPOT` 462, `Leaf_Blight` → `LEAF_BLIGHT` 440, `Leaf_Healthy` → `HEALTHY_LEAF` 484, `Leaf_Phomopsis` → `PHOMOPSIS_LEAF_SPOT` 411; tổng 1.797 ảnh), loại 2 lớp không có trong DurianLDD (`Leaf_Colletotrichum` 400, `Leaf_Rhizoctonia` 398). Loại 121 ảnh trùng gần với DurianLDD (`dHash` Hamming $\le 5$, xem `near_duplicates.csv`), còn **1.676 ảnh** đánh giá chính. Phân tích độ nhạy (bỏ `Leaf_Blight`, còn 3 lớp / 1.357 ảnh).
- **Mốc trong miền:** 352 ảnh validation sạch của DurianLDD thuộc 4 lớp có mặt. **Không mở tập test DurianLDD** (`test_opened: false`, `fine_tuned: false`).
- **Ngữ cảnh chạy:** notebook `notebooks/17_external_durian.ipynb`, nhánh `external-durian`, commit `a45ca9a`, xem `run_context.json`. Ảnh chụp thực (`field_photos`): 0 ảnh.

## 1. Bảng điểm các hệ (phép đo chính và độ nhạy)

Các hệ nền `reference_v1` và `side_check` đo 1 seed (42); các nhánh `retrained` đo 3 seed (`baseline`, `degradation`, `trivialaugment`: seed 42, 43, 44) hoặc 1 seed (`trivialaugment_geometric`, `degradation_leave_group`: seed 42). Không so điểm tuyệt đối giữa nền `reference_v1` và nền `retrained`; chỉ so mức thay đổi so với nền của chính nó.

| Nhóm / Mô hình | Hệ | Trong miền (val, 4 lớp) | Ngoài miền (macro F1) | Khoảng cách miền | `absent_share` | Độ nhạy (bỏ `Leaf_Blight`) |
|---|---|---:|---:|---:|---:|---:|
| `reference_v1` | `none` | 0.9687 | 0.7559 | 0.2128 | 0.0656 | 0.8036 |
| `reference_v1` | `selector` | 0.9687 | 0.7485 | 0.2203 | 0.0662 | 0.7976 |
| `reference_v1` | `action:unsharp_strong` | 0.9174 | 0.6613 | 0.2561 | 0.2261 | 0.6888 |
| `reference_v1` | `action:unsharp_mild` | 0.9409 | 0.6995 | 0.2414 | 0.1611 | 0.7498 |
| `reference_v1` | `action:bilateral_wide` | 0.9612 | 0.7570 | 0.2042 | 0.0388 | 0.8074 |
| `reference_v1` | `action:bilateral_narrow` | 0.9609 | 0.7601 | 0.2008 | 0.0388 | 0.8118 |
| `reference_v1` | `oracle_action` | 0.9687 | 0.7601 | 0.2086 | 0.0388 | 0.8118 |
| `retrained` (3 seed) | `baseline` | 0.9719 | 0.7485 | 0.2234 | 0.0710 | 0.7889 |
| `retrained` (3 seed) | `degradation` | 0.9794 | 0.7642 | 0.2151 | 0.0471 | 0.7990 |
| `retrained` (3 seed) | `trivialaugment` | 0.9799 | 0.7697 | 0.2102 | 0.0559 | 0.8090 |
| `retrained` (1 seed) | `trivialaugment_geometric` | 0.9818 | 0.7562 | 0.2256 | 0.0668 | 0.8085 |
| `retrained` (1 seed) | `degradation_leave_group` | 0.9763 | 0.7642 | 0.2122 | 0.0418 | 0.8041 |
| `side_check` (seed 42) | `none` | 0.9779 | 0.7568 | 0.2211 | 0.0418 | 0.7876 |
| `side_check` (seed 42) | `selector` | 0.9779 | 0.7584 | 0.2196 | 0.0430 | 0.7889 |
| `side_check` (seed 42) | `oracle_action` | 0.9827 | 0.7695 | 0.2133 | 0.0298 | 0.8128 |

## 2. Đọc kết quả theo kỳ vọng đăng ký trước (X1 – X7)

| # | Kỳ vọng | Trạng thái | Bằng chứng từ bảng kết quả |
|---|---|---|---|
| X1 | Reference không xử lý giảm rõ khi sang bộ ngoài: khoảng cách miền $\ge 0.10$ macro F1 | **xảy ra** | `reference_v1` (`none`): trong miền `0.9687`, ngoài miền `0.7559`, khoảng cách `0.2128` ($\ge 0.10$). |
| X2 | Bộ chọn kích hoạt $\sim 10\%$ ảnh ngoài và chưa phân biệt được với không xử lý | **không** | Bộ chọn kích hoạt **13.1%** (`bilateral_wide` 12.0%, `unsharp_strong` 1.1%; so với 1.4% trên DurianLDD val) và **kém hơn** không xử lý ($\Delta = -0.0074$, CI 95% `[-0.0137, -0.0016]`). Theo `feature_shift.csv`, ảnh tách nền làm lệch mạnh phân bố đặc trưng: `mscn_var` có 23.7% ảnh ngoài nằm ngoài `[q1, q99]` của DurianLDD (trung vị 0.232 vs 0.261), `noise_sigma` có 12.9% ngoài `[q1, q99]` (q90 = 0.0111 vượt ngưỡng 0.0106 của luật nhiễu). |
| X3 | Không hành động cố định nào tốt hơn không xử lý | **xảy ra** | Trên `reference_v1`: `unsharp_strong` ($\Delta = -0.0946$, `[-0.1139, -0.0758]`) và `unsharp_mild` ($\Delta = -0.0564$, `[-0.0716, -0.0403]`) kém hơn; `bilateral_wide` ($\Delta = +0.0011$, `[-0.0111, 0.0136]`) và `bilateral_narrow` ($\Delta = +0.0042$, `[-0.0063, 0.0148]`) chưa phân biệt được. |
| X4 | TrivialAugment hơn baseline vượt ngưỡng 2,5 SD trên bộ ngoài | **không** | Cùng dấu dương ($\Delta = +0.0211$, `0.7697` vs `0.7485`) nhưng `pooled_sd = 0.0277`, `ratio = 0.76 < 2.5` (**chưa kết luận**), do seed 44 của TrivialAugment tụt xuống `0.7263` (seed 42: `0.7907`, seed 43: `0.7920`). Lợi thế của TrivialAugment trên suy giảm chưa vượt ngưỡng ổn định giữa các seed khi sang miền thật. (Tham khảo CI bootstrap theo ảnh: `[0.0116, 0.0302]`). |
| X5 | Suy giảm so với baseline chưa kết luận (dưới 2,5 SD) | **xảy ra** | `degradation` (`0.7642`) − `baseline` (`0.7485`): $\Delta = +0.0157$, `pooled_sd = 0.0098`, `ratio = 1.60 < 2.5` (**chưa kết luận**). |
| X6 | Trong bốn lớp, recall `LEAF_BLIGHT` của reference không xử lý thấp nhất | **không** | Recall `reference_v1` (`none`): `ALGAL_LEAF_SPOT` thấp nhất (`0.647`, Wilson `[0.603, 0.689]`), tiếp theo là `PHOMOPSIS_LEAF_SPOT` (`0.672`, `[0.625, 0.715]`), `LEAF_BLIGHT` (`0.696`, `[0.643, 0.744]`), `HEALTHY_LEAF` (`0.919`, `[0.892, 0.940]`). |
| X7 | Bỏ `Leaf_Blight` không đổi kết luận của X2 đến X5 | **xảy ra** | Trên phép đo độ nhạy (3 lớp, 1.357 ảnh): X2 vẫn **kém hơn** ($\Delta = -0.0059$, `[-0.0109, -0.0015]`); X3 vẫn không có hành động cố định nào tốt hơn (`unsharp_strong` `-0.1147`, `unsharp_mild` `-0.0538`, `bilateral_wide` `+0.0038`, `bilateral_narrow` `+0.0083`); X4 vẫn chưa kết luận ($\Delta = +0.0201$, `ratio = 0.67`); X5 vẫn chưa kết luận ($\Delta = +0.0101$, `ratio = 0.69`). |

## 3. File trong thư mục

- `scores.csv`: điểm mọi hệ và mọi seed (chính, trong miền, khoảng cách miền, độ nhạy, `absent_share`, entropy).
- `systems_vs_none.csv`: bộ chọn, bốn hành động cố định và oracle so với không xử lý (reference và `side_check`), phép đo chính và độ nhạy.
- `retrained_comparison.csv`, `retrained_vs_baseline_ci.csv`: so sánh các nhánh huấn luyện lại theo quy tắc 2,5 SD và khoảng bootstrap theo ảnh.
- `per_class_recall.csv`, `confusion.csv`, `confusion.png`: recall kèm khoảng Wilson 95% và ma trận nhầm lẫn.
- `action_rates.csv`, `feature_shift.csv`, `near_duplicates.csv`, `examples.png`: tỉ lệ kích hoạt bộ chọn, dịch chuyển đặc trưng chất lượng, ảnh trùng gần với DurianLDD, lưới ảnh mẫu.
- `predictions.npz`, `run_context.json`: dự đoán từng ảnh và ngữ cảnh chạy kèm SHA256.
