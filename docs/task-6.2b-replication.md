# Task 6.2b. Kiểm chứng lại kết luận trên một bộ dữ liệu độc lập

Nhánh `external-durian`. Cấu hình `configs/replication.yaml`, mã `src/evaluation/replication.py`. Notebook `19_replication_data.ipynb` (bước 0, CPU) và `20_replication_run.ipynb` (bước 2, 3, GPU). Test `tests/test_replication.py`. Kết quả sẽ nằm ở `manifests/replication/` (split) và `reports/replication/`.

> **Bản nháp, cần nhóm duyệt trước khi chạy notebook 20.** K1 đến K5 lấy từ plan (góp ý của thầy) và phải được chốt, commit trước khi mở test của bộ thứ hai.

## 1. Vì sao làm

Góp ý của thầy: đề tài chạy nhiều thực nghiệm trên cùng DurianLDD. Test đã mở nhiều lần. Validation được dùng lại để khớp mức, tính MSD, chọn checkpoint và hiệu chỉnh ngưỡng bộ chọn. Vì vậy các kết luận có thể chỉ đúng với bộ này.

6.2b chạy lại các thực nghiệm chính trên một bộ khác, không chỉnh gì, để xem kết luận có lặp lại không.

**Khác 6.2.** 6.2 đem model đã train trên DurianLDD đi đo trên bộ ngoài (khái quát hóa, cần map lớp). 6.2b train lại từ đầu trên bộ thứ hai với nhãn gốc của nó, nên không cần map lớp.

## 2. Bộ dữ liệu và bước 0

| Mục | Quyết định |
|---|---|
| Bộ thứ hai | Mendeley v4 (D2, 2.595 ảnh, 6 lớp), cũng là bộ ngoài của 6.2. Dùng đủ 6 lớp gốc |
| Kiểm tra dữ liệu | Đếm ảnh theo bản phát hành đã khóa. dHash 64 bit cả bản lật, ngưỡng 5 bit như P2.2 |
| Trùng trong bộ | Gom thành nhóm, chia split theo nhóm (StratifiedGroupKFold) |
| Trùng với DurianLDD | So với mã băm của mọi ảnh DurianLDD, kể cả test, nhưng không đọc ảnh test. Ảnh trùng bị loại khỏi manifest |
| Điều kiện dùng được | Sau khi loại ảnh trùng, mỗi lớp còn ít nhất 100 ảnh, **và** tỉ lệ ảnh trùng với DurianLDD không quá 5%. Không đạt thì dùng một bộ bệnh lá chụp thực địa khác. Replication không cần cùng loại cây. Không nới ngưỡng |
| Split | Hai bước StratifiedGroupKFold, seed 42: test khoảng 20%, val khoảng 10%, train khoảng 70%. Ghi ở `manifests/replication/` kèm sha256. Không chia lại |

## 3. Chạy với cấu hình đã khóa

Mọi tham số lấy nguyên từ DurianLDD, không chỉnh trên bộ thứ hai:

- 42 điều kiện của 4.1, giữ nguyên mức. Báo kèm ΔF1 thực trên bộ mới, vì cùng mức có thể khó dễ khác nhau.
- Bốn hành động của bộ chọn (tham số 4.3, 4.4) và ngưỡng bộ chọn (5.3).
- Giao thức 5.9: 30 epoch, chọn checkpoint trên validation hỗn hợp của bộ thứ hai, cùng optimizer.

Nhánh train: baseline, suy giảm, TrivialAugment, TrivialAugment hình học. Tối thiểu 1 seed. Thêm seed 43, 44 nếu còn GPU.

"Reference" trên bộ thứ hai là nhánh baseline seed 42, đóng băng. Đây là chỗ lệch so với DurianLDD: ở đó reference là Swin-Tiny của 4.4, chọn checkpoint trên validation sạch. Lý do lệch: bộ thứ hai không có bước chọn reference riêng.

Chỉ dùng validation của bộ thứ hai để chọn checkpoint. Test của bộ thứ hai mở một lần ở phiên `evaluate` của notebook 20. Tập test DurianLDD không mở.

## 4. Quy tắc kết luận

- **Hệ cùng nền** (bộ chọn, hành động cố định, oracle so với không xử lý): bootstrap theo ảnh ghép cặp, 1000 lần.
- **Các nhánh:** từ 2 seed mỗi nhánh thì dùng quy tắc 2,5 lần SD seed (5.9). Với 1 seed thì dùng khoảng bootstrap theo ảnh. Cách này hẹp hơn vì không tính sai khác giữa seed, nên khi viết phải ghi là bằng chứng yếu hơn.
- **"Lặp lại"** nghĩa là cùng dấu và vượt ngưỡng của quy tắc tương ứng. **"Một phần"** nghĩa là cùng dấu nhưng không vượt ngưỡng, hoặc chỉ đúng một nửa kỳ vọng. **"Không lặp lại"** nghĩa là ngược dấu, hoặc kết quả trái kỳ vọng vượt ngưỡng. Cách chấm từng dòng nằm trong `replication.replication_table`.

## 5. Kỳ vọng đăng ký trước

| # | Kết luận trên DurianLDD | Lặp lại khi | Một phần khi |
|---|---|---|---|
| K1 | Thứ tự độ nhạy theo họ (4.2) | Spearman giữa độ sụt theo họ của hai bộ có khoảng bootstrap 95% nằm trên 0 | ρ dương nhưng khoảng chứa 0 |
| K2 | Không kỹ thuật cố định nào hơn không xử lý; chỉ unsharp cho mờ và bilateral cho nhiễu có bằng chứng (4.5) | Không hành động nào hơn không xử lý ở trung bình 42 điều kiện, và mọi cặp (hành động, họ) có lợi đều nằm trong danh sách `evidence` của `configs/selector.yaml` | Điều kiện đầu đúng nhưng có cặp có lợi ngoài danh sách |
| K3 | Bộ chọn đã khóa tăng F1 trung bình 42 điều kiện và giữ F1 ảnh sạch (5.3) | Khoảng của hiệu trên 0, và F1 ảnh sạch giảm không quá 0,005 | Hiệu dương nhưng khoảng chứa 0, hoặc ảnh sạch giảm quá 0,005 |
| K4 | Suy giảm > TrivialAugment > baseline (5.9) | Cả ba cặp dương và vượt ngưỡng | Cả ba dương nhưng có cặp không vượt |
| K5 | TrivialAugment chỉ phép hình học không hơn baseline (5.10) | Không hơn baseline vượt ngưỡng | — (không train nhánh này thì ghi "không đo") |

Kết luận không lặp lại thì đưa vào giới hạn và hạ mức khẳng định ở 6.4. Không quay lại chỉnh trên DurianLDD.

## 6. Cách chạy

1. Nhóm duyệt mục 4 và 5, commit tài liệu này.
2. Chạy `19_replication_data.ipynb` trên Kaggle, Accelerator None. Input: DurianLDD và dataset Mendeley của 6.2. Tải zip, giải vào repo, commit `manifests/replication/` và `reports/replication/data/`.
   - Nếu notebook dừng ở mục 4 (bộ không đạt), ghi lý do vào tài liệu này, chọn bộ khác, sửa `configs/replication.yaml`, rồi chạy lại.
3. Chạy `20_replication_run.ipynb` (GPU). Có thể chia phiên `train` và `evaluate` (`RUN_STAGES`). Phiên sau thêm output của phiên trước làm input để dùng lại checkpoint.
4. Tải `replication_outputs.zip`, giải vào repo, commit `reports/replication/`. Viết `reports/replication/README.md` từ bảng `replication.csv`.

## 7. Giới hạn đã biết

- Ít seed. Với 1 seed, K4 và K5 dựa trên khoảng bootstrap theo ảnh, không phản ánh sai khác giữa các lần train.
- Mức suy giảm khóa trên DurianLDD có thể nhẹ hoặc nặng hơn trên bộ thứ hai. ΔF1 thực được báo kèm.
- Ảnh của D2 đã tách nền. Độ sụt dưới cùng một họ có thể khác DurianLDD chỉ vì nền, không phải vì kết luận sai.
- Reference trên bộ thứ hai là baseline của giao thức 5.9, không phải reference 4.4. K1 so độ nhạy của hai model khác nhau về cách chọn checkpoint.
