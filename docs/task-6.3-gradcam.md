# Task 6.3. Phân tích lỗi và Grad-CAM (tùy chọn)

Nhánh `external-durian`. Cấu hình `configs/gradcam.yaml`, mã `src/evaluation/gradcam.py`, notebook `21_gradcam_error_analysis.ipynb`, test `tests/test_gradcam.py`. Kết quả sẽ nằm ở `reports/gradcam/`.

Task này làm sau cùng và bị cắt đầu tiên nếu trễ. Chạy sau 6.1, vì chọn ca từ dự đoán 6.1 đã lưu.

## 1. Câu hỏi

1. Ở mức suy giảm nặng nhất, model có còn nhìn cùng vùng như trên ảnh sạch không?
2. Khi bộ chọn sửa đúng, chú ý có quay về vùng của ảnh sạch không? Khi bộ chọn làm hỏng thì chú ý đi đâu?
3. Nhánh huấn luyện lại bằng suy giảm có giữ được chú ý của ảnh sạch tốt hơn reference không?
4. Lỗi dồn về hay khỏi `ALLOCARIDARA_ATTACK` khi ảnh mờ hoặc phân giải thấp (4.2) có đi kèm chú ý lệch ra mép ảnh, nơi thường là nền, không? Đây là giả thuyết, chưa xác minh.

## 2. Cách làm

| Mục | Quyết định |
|---|---|
| Ca | Từ dự đoán 6.1, ở mức 3. Bốn loại: bộ chọn sửa đúng, bộ chọn làm hỏng, lớp nhỏ bị đoán sai khi không xử lý, huấn luyện lại sửa đúng mà bộ chọn không. Lấy 6 ca mỗi loại, mỗi phạm vi (42 điều kiện, bộ v2), có seed, trải đều các họ |
| Ảnh | Dựng lại bằng cùng cache, seed và config như 6.1. Kiểm thứ tự ảnh với đường dẫn đã lưu |
| Model | Reference 4.4 (trên ảnh sạch, ảnh suy giảm, ảnh sau hành động bộ chọn đã chọn) và nhánh suy giảm 5.9 seed 42 (trên ảnh suy giảm) |
| CAM | Grad-CAM theo nhãn thật, tầng cuối của Swin-Tiny (`layers[-1]`, lưới 7 × 7). Grad-CAM++ chạy thêm trên ảnh sạch và ảnh suy giảm để kiểm tra |
| Chỉ số | IoU giữa 20% điểm nổi bật nhất của hai bản đồ, tương quan Pearson, và phần năng lượng ở giữa ảnh (bỏ 15% mỗi cạnh). Mọi chỉ số đều so bản đồ với bản đồ ảnh sạch hoặc so vị trí trong ảnh |

**Không có mặt nạ vết bệnh.** Chỉ số không đo "model nhìn đúng vết bệnh". Chúng chỉ đo chú ý có đổi so với ảnh sạch không, và có lệch ra mép không. Kết luận về vết bệnh chỉ đọc bằng mắt trên hình, và ghi là định tính.

**Chỉ để giải thích.** Không chọn hay chỉnh gì theo kết quả. Đọc ảnh test cần thêm một dòng `| 6.3 ...` trong nhật ký mở test, như 6.1.

## 3. Cách đọc

- IoU với ảnh sạch thấp ở ảnh suy giảm và cao lại ở ảnh sau xử lý, trong loại "bộ chọn sửa đúng": xử lý ảnh khôi phục chú ý, khớp câu chuyện của bộ chọn.
- IoU thấp ở cả hai: bộ chọn đúng nhưng chú ý vẫn khác. Có thể là đúng nhờ lý do khác, ghi là hạn chế.
- Phần năng lượng ở giữa của ca `ALLOCARIDARA_ATTACK` sai thấp hơn hẳn ca khác: ủng hộ giả thuyết chú ý lệch ra nền. Với 6 ca mỗi loại, đây chỉ là gợi ý, không phải kiểm định.

## 4. Cách chạy

1. Chạy xong 6.1 và commit `reports/final_eval/`, gồm hai file `final_eval_*.npz`.
2. Thêm dòng `| 6.3 Grad-CAM | Swin-Tiny | <ngày> | <commit>, chỉ đọc ảnh để giải thích |` vào nhật ký mở test, rồi commit.
3. Chạy `21_gradcam_error_analysis.ipynb` (GPU), input DurianLDD và dataset checkpoint.
4. Tải `gradcam_outputs.zip`, giải vào repo, commit `reports/gradcam/`.

## 5. Giới hạn

- CAM của Swin-Tiny ở lưới 7 × 7, phóng lên 224, nên chỉ định vị thô.
- Ít ca mỗi loại. Ca được chọn theo kết quả (đúng hay sai), nên không đại diện cho cả tập test.
- Grad-CAM không phải giải thích nhân quả. Hai phương pháp cho bản đồ khác nhau thì ghi rõ.
