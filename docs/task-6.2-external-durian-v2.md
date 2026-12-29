# Task 6.2 v2: đánh giá ngoài miền, đưa ảnh về cùng điều kiện và đo chiều ngược

Notebook: `notebooks/17_external_durian_v2.ipynb`. Tham số khóa: `configs/external_durian_v2.yaml`. Code: `src/evaluation/external_domain_v2.py`, test ở `tests/test_external_domain_v2.py`. Kết quả: `reports/external_durian_v2/`.

## 1. Vì sao có v2

Ở v1 (`docs/task-6.2-external-durian.md`, kết quả ở `reports/external_durian/`), reference không xử lý đạt 0,969 trên validation DurianLDD (4 lớp chung) nhưng chỉ 0,756 trên Mendeley v4, dù cả hai đều là ảnh sạch. Khảo sát bộ Mendeley sau v1 cho thấy:

- **Hai bộ lưu ảnh khác nhau.** Đo bảng lượng tử JPEG trên 300 ảnh mỗi bộ: DurianLDD là JPEG chất lượng 75, 224×224, lấy mẫu màu 4:2:0 (300/300 ảnh, trung bình 10,9 KB). Mendeley là JPEG chất lượng 95, 400×400, 4:2:0 (300/300 ảnh, trung bình 69,8 KB). v1 chỉ resize ảnh Mendeley về 224, không nén lại.
- **Mô hình vẫn phân biệt khỏe/bệnh tốt.** Trên Mendeley, recall lá khỏe 0,919, chỉ 1,9% ảnh bệnh bị đoán là khỏe. Phần sụt nằm ở gọi đúng tên bệnh: trong số ảnh bệnh không bị đoán là khỏe, 68,2% gọi đúng (DurianLDD val: 96,8%).
- **121/121 ảnh trùng gần với DurianLDD đều thuộc Leaf_Blight**, trùng với ảnh train `LEAF_BLIGHT` của DurianLDD. v1 đã loại chúng.

v2 tách riêng yếu tố "cách lưu ảnh", và đo chiều ngược để biết sự lệch là của cả hai bộ hay chỉ một bộ.

**v2 không thay kết quả v1.** v2 đặt ra sau khi đã thấy kết quả v1 và khảo sát dữ liệu, nên là phân tích bổ sung. Kết quả v1 giữ nguyên. Báo cáo phải ghi rõ thứ tự này.

## 2. Hai phép đo

**A, chiều xuôi.** Các model train trên DurianLDD (reference `swin_tiny_seed42.pt`, bộ chọn đã khóa ở 5.3, nhánh baseline, degradation, trivialaugment của 5.9 × seed 42, 43, 44) đo trên cùng 1.676 ảnh Mendeley của v1 ở hai điều kiện:

- `original`: đúng đường đọc ảnh của v1 (xoay EXIF, cắt giữa, resize 224). Notebook kiểm reference `original` trùng ít nhất 99% dự đoán với v1, không trùng thì dừng.
- `matched`: ảnh `original` nén JPEG chất lượng 75, 4:2:0, rồi giải nén. Đây là điều kiện ảnh DurianLDD trên đĩa.

**B, chiều ngược.** Train Swin-Tiny theo nhánh baseline của giao thức 5.9 (30 epoch, chọn checkpoint bằng macro F1 trên validation hỗn hợp của bộ đang train), seed 42, 43, 44, trên Mendeley 4 lớp chung, ảnh `matched`. Split lấy từ manifest 6.2b (theo nhóm trùng, đã loại 121 ảnh trùng gần với DurianLDD), chỉ giữ 4 lớp chung: train 1.178, val 167, test 331 (không dùng). Manifest đã khóa ở `manifests/external_durian_v2/`. Đo trên validation Mendeley (mốc trong miền) và validation DurianLDD 4 lớp (352 ảnh, ngoài miền).

Tham khảo, nếu có checkpoint: model 6 lớp của 6.2b (`rep_swin_tiny_ctrl_baseline_seed42.pt`, train trên ảnh Mendeley để nguyên) đo trên validation DurianLDD. Dự đoán vào Colletotrichum, Rhizoctonia tính là sai.

**Không mở tập test nào.** Không hiệu chỉnh lại bộ chọn. Không chọn checkpoint chiều xuôi bằng bộ ngoài.

## 3. Thước đo

Cùng thước đo với v1: macro F1 trên 4 lớp có mặt, dự đoán vào lớp vắng mặt tính là sai và báo riêng ở `absent_share`. Thêm hai tầng lỗi:

- `healthy_recall`, `healthy_precision`, `disease_called_healthy`: phân biệt lá khỏe với lá bệnh.
- `disease_type_accuracy`: trong số ảnh bệnh không bị đoán là khỏe, tỉ lệ gọi đúng tên bệnh.

Hiệu `matched − original` của cùng model, cùng seed tính trên cùng ảnh, khoảng bootstrap 95% ghép theo ảnh (1000 lần, seed 42).

## 4. Quy tắc đọc kết quả (ghi trước khi chạy)

**A. Cách lưu ảnh giải thích được bao nhiêu.** Đọc trên reference không xử lý và trung bình 3 seed của nhánh baseline.

| Kết quả | Đọc là |
|---|---|
| Khoảng của `matched − original` nằm trên 0 | Khác biệt cách lưu ảnh làm giảm điểm. Báo phần khoảng cách v1 (0,213) được giải thích: `(matched − original) / 0,213`. |
| Khoảng chứa 0 | Cách lưu ảnh không giải thích được khoảng cách miền. |
| Khoảng nằm dưới 0 | Nén như DurianLDD làm điểm thấp hơn nữa. Ghi nhận, không suy diễn thêm. |

**B. Lệch một chiều hay hai chiều.** So khoảng cách miền (trong miền − ngoài miền) của nhánh baseline hai chiều, cùng giao thức 5.9, cùng điều kiện ảnh `matched`, trung bình 3 seed.

| Chiều ngược | Đọc là |
|---|---|
| Khoảng cách ≥ 0,10 | Lệch hai chiều: hai bộ khác nhau thật (cách chụp, nền, cách gán nhãn bệnh). Train trên một nguồn không đủ, cần dữ liệu nhiều nguồn. |
| Khoảng cách < 0,05 trong khi chiều xuôi ≥ 0,10 | Lệch một chiều: model train trên Mendeley chuyển sang DurianLDD được, model DurianLDD thì không. Nghiêng về DurianLDD kém đa dạng hơn, hoặc model DurianLDD dựa vào đặc thù của bộ đó. |
| Giữa hai mức trên | Ghi nhận mức chênh, không kết luận chiều nào. |

Ngưỡng 0,10 là ngưỡng của kỳ vọng X1 ở v1.

## 5. Giới hạn đã biết

- Chiều ngược train trên 1.178 ảnh, ít hơn DurianLDD (3.105 ảnh train). Điểm thấp hơn một phần có thể do ít dữ liệu, không chỉ do lệch miền.
- Mốc trong miền của chiều ngược là 167 ảnh validation Mendeley, nên dao động lớn.
- `matched` chỉ khớp cách lưu ảnh (cỡ, chất lượng JPEG, lấy mẫu màu). Cách resize gốc của DurianLDD không biết, v2 giữ đúng phép resize của v1.
- Ánh xạ lớp theo tên như v1. Leaf_Blight của Mendeley gồm triệu chứng do nhiều nguyên nhân.
- Một cặp bộ dữ liệu. Kết luận về "lệch hai chiều" chỉ nói về cặp DurianLDD và Mendeley.

## 6. Chạy trên Kaggle

1. Đẩy nhánh `external-durian-v2` lên GitHub (notebook clone nhánh này).
2. Trên Kaggle, mở notebook mới, File → Import Notebook, chọn `notebooks/17_external_durian_v2.ipynb` (hoặc import từ GitHub, nhánh `external-durian-v2`).
3. Session options: Accelerator GPU T4, Internet On.
4. Add Input giống notebook 17 v1: `cthng123/durian-leaf-disease-dataset`, dataset Mendeley v4 (zip), dataset checkpoint (`swin_tiny_seed42.pt` và 9 checkpoint `swin_tiny_ctrl_{baseline,degradation,trivialaugment}_seed{42,43,44}.pt`). Tùy chọn: dataset có `rep_swin_tiny_ctrl_baseline_seed42.pt`.
5. Giữ `RUN_STAGES = ["forward", "reverse_train", "reverse_eval"]` để chạy hết trong một phiên (khoảng 2 đến 2,5 giờ), rồi **Save Version → Save & Run All (Commit)**.
6. Xong, tab Output có `external_durian_v2_outputs.zip` (bảng, dự đoán, ngữ cảnh chạy) và `durian-leaf-disease-robustness/outputs/checkpoints/rev_*.pt`. Tải zip về, giải vào repo, commit.

Nếu phiên bị ngắt giữa chừng: tạo một dataset từ output của version trước (có `rev_*.pt`), thêm vào Input, chạy lại. Checkpoint đã có thì bước train bỏ qua.
