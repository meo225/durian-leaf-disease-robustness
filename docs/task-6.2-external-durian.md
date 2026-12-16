# Task 6.2. Đánh giá ngoài miền trên bộ lá sầu riêng Việt Nam (Mendeley)

Nhánh `external-durian`. Cấu hình `configs/external_durian.yaml`, mã `src/evaluation/external_domain.py`, notebook `17_external_durian.ipynb`, test `tests/test_external_domain.py`. Kết quả sẽ nằm ở `reports/external_durian/`.

**Viết trước khi chạy.** Mọi kỳ vọng ở mục 5 được ghi khi chưa có số nào của bộ ngoài cho bất kỳ hệ nào. Phân tích khác với mục 4 ghi là thăm dò.

## 1. Vì sao làm

Mọi kết quả độ bền tới giờ đo trên ảnh DurianLDD có suy giảm mô phỏng: 14 họ đã thấy (4.1), bộ họ chưa thấy v1 và v2 (5.5, 5.8). Suy giảm mô phỏng chỉ đổi chất lượng ảnh, còn lá, vườn, máy chụp và người gán nhãn vẫn là của DurianLDD. Bộ ngoài là bằng chứng miền chưa thấy thật nhất của đề tài: ảnh thật, nguồn khác. Phần này ưu tiên cao và chạy trước Grad-CAM.

Bộ dùng: *A Durian Leaf Image Dataset of Common Diseases in Vietnam for Agricultural Diagnosis*, Mendeley Data, bản v4, DOI 10.17632/pxzvksbwnj.4 (bài dữ liệu ở Data in Brief 2025). Có 2.595 ảnh, 6 lớp, chụp bằng điện thoại ở Bình Phước và Tiền Giang tháng 1 năm 2025, gán nhãn có chuyên gia hướng dẫn. Ảnh được cắt vuông, resize về 400×400 và theo mô tả của bài đã tách nền.

## 2. Phạm vi và quy tắc dữ liệu

| Mục | Quyết định |
|---|---|
| Vai trò | **Chỉ đo.** Không fine-tune, không hiệu chỉnh lại bộ chọn, không chọn checkpoint, ngưỡng hay hệ nào bằng bộ này. Không gộp vào train, val hay test |
| Thời điểm | Chạy sau khi pipeline đã khóa: reference (4.4), bộ chọn (5.3, `locked: true`), các nhánh huấn luyện lại (5.9, 5.10). Notebook ghi sha256 của bộ chọn và của từng checkpoint vào `run_context.json` |
| Lớp giữ | Bốn lớp map được: `Leaf_Algal` → `ALGAL_LEAF_SPOT`, `Leaf_Blight` → `LEAF_BLIGHT`, `Leaf_Healthy` → `HEALTHY_LEAF`, `Leaf_Phomopsis` → `PHOMOPSIS_LEAF_SPOT` (1.797 ảnh) |
| Lớp loại | `Leaf_Colletotrichum` (400) và `Leaf_Rhizoctonia` (398): không có lớp tương ứng trong DurianLDD. Bộ ngoài không có `ALLOCARIDARA_ATTACK` |
| Số ảnh | Khóa theo bản v4 trong config. Lệch thì notebook dừng. Điều này cũng chặn việc nhầm sang AI-Driven, bộ có cùng tên lớp nhưng 6.119 ảnh |
| Bộ không dùng | AI-Driven 2026 (6.119 ảnh, gộp chính DurianLDD nên rò rỉ) và Ten durian diseases (5.452 ảnh, khác hệ lớp) không dùng làm tập đánh giá |
| Trùng với DurianLDD | dHash 64 bit so với mọi ảnh DurianLDD và bản lật ngang (ngưỡng 5 bit, như kiểm tra dữ liệu). Ảnh trùng bị loại khỏi thước đo chính và báo ở `near_duplicates.csv`. Chỉ đọc mã băm đã tính sẵn, không đọc ảnh test |
| Mốc trong miền | Validation DurianLDD, ảnh sạch, chỉ ảnh của bốn lớp có mặt. **Không mở tập test DurianLDD.** Notebook dừng nếu `FINAL_EVAL` hoặc `FINAL_FAMILY_EVAL` bật |
| Tiền xử lý | Xoay theo EXIF, cắt giữa thành vuông, `ConditionalResize` về 224, chuẩn hóa ImageNet như pipeline chuẩn. Ảnh Mendeley đã vuông nên chỉ resize |
| Ảnh chụp thực | 20 đến 50 ảnh, tùy chọn, báo riêng, **chỉ đối chiếu định tính**: bảng dự đoán từng ảnh và lưới ảnh, không tính chỉ số, không gộp vào bộ Mendeley |

**Ánh xạ là theo tên lớp.** Leaf_Blight của bộ ngoài gồm triệu chứng cháy lá do nhiều nguyên nhân hoặc chưa rõ nguyên nhân, không chắc cùng định nghĩa với `LEAF_BLIGHT` của DurianLDD. Vì vậy mọi so sánh đều đo thêm một lần sau khi bỏ Leaf_Blight (gọi là "độ nhạy").

## 3. Các hệ

| Hệ | Model nền | Cách đo |
|---|---|---|
| Không xử lý | Reference đóng băng của 4.4 (`swin_tiny_seed42.pt`) | Dự đoán trên ảnh ngoài nguyên bản |
| Bộ chọn | Cùng reference | Bộ chọn đã khóa ở 5.3, không hiệu chỉnh lại, nhìn đặc trưng chất lượng của ảnh ngoài |
| Hành động cố định | Cùng reference | Bốn hành động của bộ chọn áp cho mọi ảnh: `unsharp_strong`, `unsharp_mild`, `bilateral_wide`, `bilateral_narrow` |
| Oracle theo hành động | Cùng reference | Hành động cố định tốt nhất cho cả bộ, chọn bằng nhãn. Không triển khai được, chỉ là cận trên của bốn hành động |
| Huấn luyện lại | Swin-Tiny của 5.9 và 5.10 | Baseline, suy giảm, TrivialAugment (3 seed), TrivialAugment hình học và suy giảm bỏ nhóm (1 seed) |
| Kiểm tra phụ | Baseline 5.9 seed 42 | Không xử lý, bộ chọn, oracle. Chỉ để tham khảo, như 5.11 |

Như 5.11, không so điểm tuyệt đối giữa bộ chọn (nền reference v1) và huấn luyện lại (nền baseline mới). Mỗi hệ so với nền của chính nó.

## 4. Thước đo và quy tắc kết luận

- **Thước đo chính:** macro F1 trên các lớp có mặt ở bộ ngoài (bốn lớp), tức `f1_score(labels=present, average="macro", zero_division=0)`. Dự đoán rơi vào lớp vắng mặt (`ALLOCARIDARA_ATTACK`) vẫn tính là sai, vì làm giảm recall của lớp thật, và được báo riêng ở `absent_share`. **Không che logit của lớp vắng mặt**, vì làm vậy là dùng thông tin về hệ nhãn của bộ ngoài.
- Báo kèm balanced accuracy trên lớp có mặt, accuracy, entropy lớp dự đoán (chia log 5), recall từng lớp kèm khoảng Wilson 95%, và ma trận nhầm lẫn (bốn lớp thật × năm lớp dự đoán).
- **Khoảng cách miền** của mỗi hệ = macro F1 trong miền − macro F1 ngoài miền. Trong miền là validation DurianLDD, cùng thước đo, cùng bốn lớp.
- **Hệ cùng nền so với không xử lý** (bộ chọn, hành động cố định, oracle): bootstrap theo ảnh ghép cặp, 1000 lần, cùng chỉ số cho mọi hệ. Kết luận "tốt hơn" hay "kém hơn" khi khoảng 95% của hiệu không chứa 0, ngược lại là "chưa phân biệt được".
- **Nhánh nhiều seed:** quy tắc 5.9, chỉ kết luận khi |hiệu trung bình| lớn hơn 2,5 lần SD seed gộp. Nhánh một seed lấy SD của nhánh tham chiếu, như 5.10. Báo kèm khoảng bootstrap theo ảnh của trung bình seed (sai số lấy mẫu ảnh, tách khỏi SD seed).
- **Độ nhạy:** lặp lại hai quy tắc trên sau khi bỏ Leaf_Blight (ba lớp, 1.357 ảnh).
- Thăm dò, không kết luận: tỉ lệ kích hoạt từng hành động của bộ chọn trên ảnh ngoài và trên validation, phân vị các đặc trưng chất lượng trên hai miền (`feature_shift.csv`), kiểm tra phụ trên baseline mới, và mọi phân tích theo lớp ngoài recall.

## 5. Kỳ vọng đăng ký trước

Viết khi chưa có số nào của bộ ngoài. Căn cứ: kết quả 4.4, 5.3, 5.9, 5.10 trên DurianLDD, và mô tả của bộ ngoài (ảnh điện thoại, nguồn khác, đã tách nền). Mỗi dòng nói cả kết quả ngược lại có nghĩa gì.

| # | Kỳ vọng | Nếu ngược lại |
|---|---|---|
| X1 | Reference không xử lý giảm rõ khi sang bộ ngoài: khoảng cách miền ít nhất 0,10 macro F1 | Bộ ngoài gần DurianLDD hơn dự kiến (cùng Việt Nam, cùng kiểu lá). Kết quả ngoài miền khi đó nói ít về độ bền, phải ghi rõ |
| X2 | Bộ chọn kích hoạt trên dưới 10% ảnh ngoài và chưa phân biệt được với không xử lý, vì ảnh ngoài không mờ hay nhiễu theo kiểu 4.1 | Kích hoạt nhiều mà không có lợi: luật kích hoạt nhầm do ảnh tách nền làm lệch đặc trưng độ nét hay độ sáng, ghi đặc trưng gây ra từ `feature_shift.csv`. Có lợi rõ: bất ngờ, cần xem ảnh nào được xử lý |
| X3 | Không hành động cố định nào tốt hơn không xử lý. Xử lý ảnh cổ điển không sửa được dịch chuyển miền do đổi nguồn | Ghi hành động đó. Không được dùng kết quả này để đổi bộ chọn hay đổi luật |
| X4 | TrivialAugment hơn baseline vượt ngưỡng 2,5 SD trên bộ ngoài, vì augmentation tổng quát (màu, tương phản, hình học) gần với dịch chuyển do đổi nguồn hơn là suy giảm | Chưa kết luận: lợi thế của TrivialAugment trên họ suy giảm không chuyển sang miền thật |
| X5 | Suy giảm so với baseline chưa kết luận (dưới 2,5 SD) | Vượt và dương: augmentation suy giảm giúp cả dịch chuyển miền thật, mạnh hơn mong đợi. Vượt và âm: augmentation suy giảm có hại ngoài miền |
| X6 | Trong bốn lớp, recall `LEAF_BLIGHT` của reference không xử lý thấp nhất, vì Leaf_Blight của bộ ngoài gồm nhiều nguyên nhân | Ánh xạ Leaf_Blight hợp hơn dự kiến |
| X7 | Bỏ Leaf_Blight không đổi kết luận của X2 đến X5 | Kết luận phụ thuộc vào ánh xạ Leaf_Blight, phải nói rõ khi viết |

Không đăng ký kỳ vọng cho `absent_share` và entropy lớp dự đoán: chỉ báo, và đọc là thăm dò. Không đăng ký kỳ vọng cho ảnh chụp thực.

## 6. Cách chạy

1. Tải zip bản v4 ở https://data.mendeley.com/datasets/pxzvksbwnj, đưa lên Kaggle thành một dataset private (upload nguyên file zip).
2. Chạy `17_external_durian.ipynb` trên Kaggle (GPU). Input: `cthng123/durian-leaf-disease-dataset`, dataset Mendeley vừa tạo, và dataset checkpoint giống notebook 16 (`swin_tiny_seed42.pt` cùng 11 checkpoint của 5.9, 5.10). Tùy chọn: dataset chứa thư mục `durian-field-photos` (ảnh chụp thực, thư mục con mang tên lớp DurianLDD nếu có nhãn).
3. Tải `external_durian_outputs.zip`, giải vào repo, commit `reports/external_durian/`.
4. Đọc kết quả theo mục 5. Viết `reports/external_durian/README.md`, ghi từng dòng X1 đến X7 là "xảy ra" hay "không".

## 7. Giới hạn đã biết

- Một bộ ngoài, hai tỉnh, một mùa, bốn lớp. Đây là một mẫu của dịch chuyển miền, không phải mọi dịch chuyển.
- Ảnh đã tách nền, còn DurianLDD chụp ngoài vườn có nền. Khoảng cách miền vì vậy gộp cả tác động của nền lẫn tác động của nguồn, không tách được hai phần. Ảnh chụp thực (mục 9 của notebook) cho một góc nhìn định tính về ảnh còn nền.
- Ánh xạ lớp theo tên. Leaf_Blight có thể khác định nghĩa (đo thêm phần độ nhạy). Không có `ALLOCARIDARA_ATTACK`, nên không nói được gì về lớp ít ảnh nhất ngoài miền.
- Kiểm tra trùng bằng dHash chỉ bắt bản sao gần y nguyên. Ảnh đã tách nền của cùng một lá có thể không bị bắt.
- Bộ chọn và oracle trên một model, một seed. Bộ chọn chỉ có bốn hành động.
- Reference v1 và baseline mới khác nhau (dừng sớm, quy tắc chọn checkpoint), nên hai nhóm hệ chỉ so qua mức hơn nền.

## 8. Đầu ra

| File | Nội dung |
|---|---|
| `reports/external_durian/scores.csv` | Mọi hệ và mọi seed: macro F1 trên lớp có mặt, balanced accuracy, accuracy, `absent_share`, entropy, macro F1 trong miền, khoảng cách, macro F1 độ nhạy |
| `reports/external_durian/systems_vs_none.csv` | Bộ chọn, hành động cố định và oracle so với không xử lý, kèm khoảng, cả phép đo chính và độ nhạy |
| `reports/external_durian/retrained_comparison.csv` | Các cặp nhánh huấn luyện lại, quy tắc 2,5 SD, cả phép đo chính và độ nhạy |
| `reports/external_durian/retrained_vs_baseline_ci.csv` | Trung bình seed của mỗi nhánh so với baseline, khoảng bootstrap theo ảnh |
| `reports/external_durian/per_class_recall.csv` | Recall từng lớp có mặt kèm khoảng Wilson |
| `reports/external_durian/confusion.csv`, `confusion.png` | Ma trận nhầm lẫn, bốn lớp thật × năm lớp dự đoán |
| `reports/external_durian/action_rates.csv` | Tỉ lệ mỗi hành động của bộ chọn trên ảnh ngoài và trên validation |
| `reports/external_durian/feature_shift.csv` | Phân vị đặc trưng chất lượng trên hai miền (thăm dò) |
| `reports/external_durian/near_duplicates.csv` | Ảnh ngoài trùng gần với DurianLDD, đã loại |
| `reports/external_durian/field_photos.csv`, `field_photos.png` | Ảnh chụp thực, chỉ định tính (nếu có) |
| `reports/external_durian/predictions.npz`, `run_context.json` | Dự đoán từng ảnh, commit, sha256 của bộ chọn và checkpoint |
