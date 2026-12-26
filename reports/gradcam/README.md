# Kết quả task 6.3: phân tích lỗi và Grad-CAM

Giải thích định tính các ca chọn từ dự đoán đã lưu của 6.1 (`reports/final_eval/final_eval_*.npz`). Đặc tả và cách đọc ở [`docs/task-6.3-gradcam.md`](../../docs/task-6.3-gradcam.md). Cấu hình khóa ở [`configs/gradcam.yaml`](../../configs/gradcam.yaml).

- **Ca:** 48 ca = 2 phạm vi (`seen`, `unseen_v2`) × 4 loại × 6 ca, mức 3, seed 42, mỗi loại trải trên 6 họ khác nhau.
- **Model:** reference Swin-Tiny 4.4 (`swin_tiny_seed42.pt`) trên ảnh sạch, ảnh suy giảm và ảnh sau hành động bộ chọn chọn; nhánh `degradation` 5.9 seed 42 trên ảnh suy giảm.
- **CAM:** Grad-CAM theo nhãn thật ở `layers[-1]` (lưới 7 × 7, phóng lên 224). Grad-CAM++ chạy thêm trên ảnh suy giảm để kiểm tra.
- **Chỉ số:** IoU giữa 20% điểm nổi bật nhất của bản đồ so với bản đồ reference trên ảnh sạch; phần năng lượng ở giữa ảnh (bỏ 15% mỗi cạnh).
- **Ngữ cảnh chạy:** notebook `notebooks/21_gradcam_error_analysis.ipynb`, nhánh `main`, commit `f92f7cb`, dùng dự đoán 6.1 ở commit `508da1c`, xem `run_context.json` (`test_opened: true`). Lần mở test đã ghi ở `manifests/SPLIT_PROTOCOL.md`.

Không có mặt nạ vết bệnh: các chỉ số chỉ đo chú ý có đổi so với ảnh sạch và có lệch ra mép hay không, không đo "nhìn đúng vết bệnh". Không chọn hay chỉnh gì theo kết quả ở đây.

## 1. Bốn loại ca

| Loại (`kind`) | Điều kiện chọn |
|---|---|
| `selector_fixes` | không xử lý đoán sai, bộ chọn đoán đúng |
| `selector_breaks` | không xử lý đoán đúng, bộ chọn đoán sai |
| `small_class_miss` | ảnh lớp `ALLOCARIDARA_ATTACK` bị đoán sai khi không xử lý |
| `retrained_fixes` | nhánh `degradation` đoán đúng, bộ chọn đoán sai |

## 2. Bảng tóm tắt (`summary.csv`, trung bình 6 ca mỗi ô)

IoU so với bản đồ reference trên ảnh sạch (cao = chú ý giống ảnh sạch):

| Phạm vi | Loại | Ref, suy giảm | Ref, sau bộ chọn | `degradation`, suy giảm | Ref, suy giảm (Grad-CAM++) |
|---|---|---:|---:|---:|---:|
| `seen` | `selector_fixes` | 0.444 | **0.608** | 0.523 | 0.190 |
| `seen` | `selector_breaks` | 0.440 | 0.412 | 0.483 | 0.400 |
| `seen` | `small_class_miss` | 0.364 | 0.394 | 0.533 | 0.238 |
| `seen` | `retrained_fixes` | 0.459 | 0.485 | **0.623** | 0.390 |
| `unseen_v2` | `selector_fixes` | 0.359 | **0.532** | 0.536 | 0.147 |
| `unseen_v2` | `selector_breaks` | 0.489 | 0.437 | 0.429 | 0.130 |
| `unseen_v2` | `small_class_miss` | 0.396 | 0.524 | 0.574 | 0.235 |
| `unseen_v2` | `retrained_fixes` | 0.294 | 0.382 | **0.462** | 0.221 |

Phần năng lượng ở giữa ảnh:

| Phạm vi | Loại | Ref, sạch | Ref, suy giảm | Ref, sau bộ chọn | `degradation`, suy giảm |
|---|---|---:|---:|---:|---:|
| `seen` | `selector_fixes` | 0.836 | 0.732 | 0.814 | 0.830 |
| `seen` | `selector_breaks` | 0.834 | 0.814 | 0.733 | 0.828 |
| `seen` | `small_class_miss` | 0.697 | **0.635** | 0.639 | 0.781 |
| `seen` | `retrained_fixes` | 0.787 | 0.792 | 0.791 | 0.838 |
| `unseen_v2` | `selector_fixes` | 0.832 | 0.789 | 0.808 | 0.826 |
| `unseen_v2` | `selector_breaks` | 0.810 | 0.871 | 0.836 | 0.856 |
| `unseen_v2` | `small_class_miss` | 0.762 | 0.822 | 0.817 | 0.851 |
| `unseen_v2` | `retrained_fixes` | 0.729 | 0.537 | 0.637 | 0.812 |

## 3. Đọc kết quả theo bốn câu hỏi

| # | Câu hỏi | Đọc từ bảng |
|---|---|---|
| Q1 | Ở mức 3, model còn nhìn cùng vùng như ảnh sạch không? | **Phần lớn là không.** IoU reference giữa ảnh suy giảm và ảnh sạch chỉ `0.29`–`0.49` ở mọi loại. Ca được chọn theo lỗi nên con số này thấp hơn mức chung của tập test. |
| Q2 | Bộ chọn sửa đúng thì chú ý có quay về vùng ảnh sạch không? Làm hỏng thì chú ý đi đâu? | **Có, khi sửa đúng:** IoU tăng `0.444 → 0.608` (`seen`) và `0.359 → 0.532` (`unseen_v2`). **Khi làm hỏng:** IoU giảm nhẹ (`0.440 → 0.412`, `0.489 → 0.437`); ở `seen`, phần năng lượng ở giữa giảm `0.814 → 0.733`, tức `unsharp_strong` (cả 6 ca) kéo chú ý ra mép. |
| Q3 | Nhánh `degradation` có giữ chú ý ảnh sạch tốt hơn reference không? | **Có, ở 7/8 loại** (IoU cao hơn reference trên cùng ảnh suy giảm); ngoại lệ là `unseen_v2` `selector_breaks` (`0.429` vs `0.489`). Phần năng lượng ở giữa của nhánh này luôn cao (`0.78`–`0.86`). |
| Q4 | Lỗi ở `ALLOCARIDARA_ATTACK` có đi kèm chú ý lệch ra mép không? | **Chưa xác nhận.** Ở `seen`, phần ở giữa thấp nhất (`0.635`) nhưng đã thấp ngay trên ảnh sạch (`0.697`), nên lệch ra mép có thể là đặc điểm của ảnh lớp này hơn là do suy giảm. Ở `unseen_v2` không thấy (`0.822`). Giả thuyết vẫn để ngỏ. |

## 4. Giới hạn

- Grad-CAM++ cho IoU thấp hơn Grad-CAM nhiều (`0.13`–`0.40`): hai phương pháp không đồng thuận về vị trí chi tiết, nên chỉ nên đọc xu hướng chung.
- CAM ở lưới 7 × 7 nên chỉ định vị thô.
- 6 ca mỗi loại, chọn theo kết quả đúng sai, không đại diện cho tập test; con số chỉ là gợi ý, không phải kiểm định.
- Nhận xét về vết bệnh chỉ đọc bằng mắt trên hình và là định tính.

## 5. File trong thư mục

- `cases.csv`: 48 ca với điều kiện, họ, chỉ số ảnh, nhãn, dự đoán của ba hệ, hành động bộ chọn và mọi chỉ số từng ca.
- `summary.csv`: trung bình chỉ số theo phạm vi và loại.
- `gradcam_<phạm vi>_<loại>.png`: 8 hình, mỗi hàng một ca, bốn cột: ảnh sạch, ảnh suy giảm (không xử lý), ảnh sau hành động bộ chọn, nhánh `degradation` trên ảnh suy giảm; tiêu đề mỗi ô ghi điều kiện và dự đoán.
- `cams.npz`: bản đồ CAM thô của mọi ca.
- `run_context.json`: ngữ cảnh chạy và cấu hình.
