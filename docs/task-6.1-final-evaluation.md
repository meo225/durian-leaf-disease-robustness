# Task 6.1. Đánh giá cuối trên tập test

Nhánh `external-durian`. Cấu hình `configs/final_eval.yaml`, mã `src/evaluation/final_eval.py`, notebook `18_final_test_eval.ipynb`, test `tests/test_final_eval.py`. Kết quả sẽ nằm ở `reports/final_eval/`.

> **Bản nháp, cần nhóm duyệt trước khi chạy.** Kỳ vọng ở mục 5 dựa trên kết quả validation đã có (5.3, 5.9, 5.10, 5.11) và phải được chốt, commit trước khi thêm dòng mở test vào nhật ký. Sau khi đã thấy số trên test thì không sửa mục 4 và 5 nữa.

## 1. Vì sao làm

Mọi quyết định ở Phase 5 dùng validation: hiệu chỉnh bộ chọn, chọn checkpoint, khớp mức họ v2, MSD. Cùng 444 ảnh đó được dùng nhiều lần, nên điểm trên validation lạc quan. 6.1 đo mọi hệ một lần trên 888 ảnh test với cấu hình đã khóa, để có con số báo cáo.

Test đã mở ở 4.2 và 4.5 (xem `manifests/SPLIT_PROTOCOL.md`, mục 3 điểm 4). 6.1 không phải lần mở đầu tiên, nhưng là lần đầu cho bộ chọn, các nhánh huấn luyện lại của 5.9, 5.10, và họ vai trò test của bộ v2.

## 2. Phạm vi

| Mục | Quyết định |
|---|---|
| Ảnh | 888 ảnh test DurianLDD, split đã khóa |
| Điều kiện đã thấy | 14 họ × 3 mức của 4.1 (42 điều kiện), mức khóa ở 4.1 |
| Họ chưa thấy | Bộ v2 của 5.8 (khóa sha256). **Họ vai trò test** (`inc_brightness`, `inc_impulse_noise`, `inc_motion_blur`, `inc_snow`) là thước đo chính. Họ vai trò train, val đo lại trên ảnh test, báo riêng |
| Model | Reference 4.4, bộ chọn 5.3, các nhánh 5.9 (3 seed) và 5.10 (1 seed). Không train hay hiệu chỉnh gì thêm |
| Cổng | `FINAL_EVAL=1`, `FINAL_FAMILY_EVAL=1`, và một dòng `| 6.1 ...` trong nhật ký mở test. `load_settings` kiểm cả ba |
| Số lần mở | Một lần, có thể chia nhiều phiên Kaggle cùng commit. Notebook dừng nếu các phiên khác commit |

Việc "huấn luyện lại thêm seed 43 và 44" ghi trong plan đã làm xong ở 5.9, nên không lặp lại. Bản đồ phục hồi 10 kỹ thuật × 42 điều kiện đã đo trên test ở 4.5, nên 6.1 chỉ đo lại bốn hành động của bộ chọn.

## 3. Các hệ

| Hệ | Model nền | Ghi chú |
|---|---|---|
| Không xử lý | Reference (`swin_tiny_seed42.pt`) | Nền của mọi CE, rCE |
| Bộ chọn | Reference | Đã khóa ở 5.3 |
| Hành động cố định | Reference | `unsharp_strong`, `unsharp_mild`, `bilateral_wide`, `bilateral_narrow` áp cho mọi ảnh |
| Oracle theo họ, điều kiện, ảnh | Reference | Dùng nhãn, chỉ là cận trên |
| Huấn luyện lại | Swin-Tiny 5.9, 5.10 | Baseline, suy giảm, TrivialAugment (3 seed); TA hình học, suy giảm bỏ nhóm (1 seed) |
| Kết hợp | Nhánh suy giảm 5.9, 3 seed | Bộ chọn đã khóa đặt trước model. Tham khảo, vì bộ chọn hiệu chỉnh trên reference |

## 4. Thước đo và quy tắc kết luận

- **Thước đo chính:** macro F1 trung bình ba mức của từng họ, và trung bình các họ (mỗi họ một phiếu).
- **Hệ cùng nền** (bộ chọn, hành động cố định, oracle, kết hợp): bootstrap theo ảnh ghép cặp, 1000 lần, dùng chung chỉ số. "Tốt hơn" hay "kém hơn" khi khoảng 95% của hiệu không chứa 0. Ngược lại là "chưa phân biệt được".
- **Nhánh nhiều seed:** quy tắc 5.9. Chỉ kết luận khi |hiệu trung bình| lớn hơn 2,5 lần SD seed gộp. Nhánh một seed lấy SD của nhánh tham chiếu.
- **CE, rCE** theo Hendrycks và Dietterich (2019), với lỗi = 1 − macro F1. Nền là reference không xử lý. Báo cả độ sụt trung bình (F1 sạch − F1 suy giảm).
- **Chi phí ảnh sạch:** macro F1 ảnh sạch của mọi hệ.
- **Từ xác suất** (chỉ hệ triển khai được): Accuracy, Precision, Recall, F1 macro, balanced accuracy, PR-AUC macro, ECE (15 khoảng), AURC. Tính trên ảnh sạch, trên mọi điều kiện gộp, và theo vai trò họ của bộ v2.
- **Nhánh từ chối:** độ chính xác phần giữ lại ở coverage 100%, 95%, 90%, 80%, 70%, cùng đường risk-coverage.
- **Lớp nhỏ:** recall `ALLOCARIDARA_ATTACK` kèm khoảng Wilson 95%, entropy lớp dự đoán.
- **Độ trễ:** model (GPU, batch 1), đặc trưng của bộ chọn và từng hành động (CPU). Kích thước: số tham số model, dung lượng checkpoint, số luật và số ngưỡng của bộ chọn.
- Thăm dò, không kết luận: tỉ lệ kích hoạt từng hành động, so sánh theo mức, các phân tích theo lớp ngoài recall lớp nhỏ.

## 5. Kỳ vọng đăng ký trước

Căn cứ: 5.3 (bộ chọn trên validation, 42 điều kiện), 4.5 (bản đồ phục hồi trên test), 5.9 và 5.10 (nhánh huấn luyện lại trên validation), 5.11 (bộ v2 họ vai trò train, val). Mỗi dòng nói cả kết quả ngược lại có nghĩa gì.

| # | Kỳ vọng | Nếu ngược lại |
|---|---|---|
| T1 | Trên 42 điều kiện, bộ chọn tốt hơn không xử lý (khoảng chứa toàn số dương), và macro F1 ảnh sạch giảm không quá 0,005 | Mức tăng trên validation là do hiệu chỉnh trên chính tập đó. Hạ mức khẳng định về bộ chọn |
| T2 | Không hành động cố định nào tốt hơn không xử lý khi tính trung bình 42 điều kiện | Ghi hành động đó. Không đổi bộ chọn theo kết quả này |
| T3 | Trên 42 điều kiện: suy giảm > TrivialAugment > baseline, cả ba cặp vượt 2,5 SD | Thứ tự của 5.9 không giữ được trên ảnh mới |
| T4 | Trên bốn họ vai trò test, TrivialAugment và suy giảm đều hơn baseline vượt 2,5 SD. Hiệu giữa hai nhánh này chưa kết luận được | Lợi thế trên họ lạ ở 5.11 là do họ vai trò train, val. Ghi họ nào làm đổi kết luận |
| T5 | Trên bốn họ vai trò test, bộ chọn không kém không xử lý (khoảng chứa 0 hoặc dương). Có lợi rõ ở `inc_motion_blur` | Kém rõ: bộ chọn có hại trên họ lạ, nêu là giới hạn chính. Không có lợi ở `inc_motion_blur`: luật mờ không chuyển sang mờ chuyển động của ImageNet-C |
| T6 | Nhánh suy giảm cộng bộ chọn chưa phân biệt được với nhánh suy giảm trên 42 điều kiện | Có lợi: hai cách bổ sung cho nhau. Có hại: không nên đặt bộ chọn trước model đã huấn luyện lại |
| T7 | ECE trên điều kiện gộp của nhánh suy giảm thấp hơn reference không xử lý | Huấn luyện lại tăng F1 nhưng không cải thiện độ tin cậy, nêu khi bàn nhánh từ chối |
| T8 | Mọi kết luận T1 đến T4 cùng dấu với validation | Liệt kê kết luận đổi dấu và đưa vào giới hạn ở 6.4 |

Không đăng ký kỳ vọng cho độ trễ, PR-AUC, AURC và họ vai trò train, val của bộ v2. Các số này chỉ báo.

## 6. Cách chạy

1. Nhóm duyệt mục 4 và 5, commit tài liệu này.
2. Thêm một dòng vào bảng nhật ký ở `manifests/SPLIT_PROTOCOL.md` (mục 3 điểm 4), ví dụ `| 6.1 đánh giá cuối | Swin-Tiny | <ngày> | <commit>, cấu hình final_eval.yaml |`, rồi commit và push.
3. Chạy `18_final_test_eval.ipynb` trên Kaggle (GPU). Input: `cthng123/durian-leaf-disease-dataset` và dataset checkpoint giống notebook 16. Nếu không đủ 12 giờ, chia phiên bằng `RUN_STAGES` (`seen`, `unseen_v2`, `report`). Mỗi phiên sau thêm output của phiên trước làm input.
4. Tải `final_eval_outputs.zip`, giải vào repo, commit `reports/final_eval/`.
5. Viết `reports/final_eval/README.md`, ghi từng dòng T1 đến T8 là "xảy ra" hay "không".

## 7. Giới hạn đã biết

- Test đã mở ở 4.2 và 4.5, và quyết định đổi reference sang Swin-Tiny được đưa ra sau khi đã thấy test của ConvNeXt-Tiny. Số trên 42 điều kiện vì vậy không hoàn toàn "chưa thấy".
- Ba seed cho mỗi nhánh. Quy tắc 2,5 SD với ba seed vẫn có thể bỏ sót khác biệt nhỏ.
- Bộ chọn hiệu chỉnh trên reference v1. Kết quả của điều kiện kết hợp chỉ để tham khảo.
- Độ trễ đo trên một T4 và một CPU Kaggle, không phải thiết bị triển khai thật.
