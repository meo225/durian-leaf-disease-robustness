# Demo: ghi chú nội bộ

Cập nhật 2026-12-27. **Trạng thái: tạm dừng.** Slide thuyết trình không còn nhắc tới demo.

## Chạy lại

```
.venv/Scripts/python.exe app/demo.py      # http://127.0.0.1:7860
```

- Checkpoint đã có trong `outputs/checkpoints/`: `swin_tiny_seed42.pt` (bắt buộc) và `swin_tiny_aug_seed42.pt` (nhánh huấn luyện lại). File thứ hai do `notebooks/07_augmentation_control.ipynb` tạo ra. 200/200 dự đoán trên ảnh test sạch trùng với kết quả đã lưu.
- `.venv` đã cài thêm `imagecorruptions==1.1.2`, `scikit-image`, `numba` và `setuptools<81` để sinh 9 kiểu ảnh xấu mới. Máy thiếu các gói này thì demo tự ẩn nhóm kiểu mới.

## Giao diện mới (2026-12-30)

Bố cục ba cột thay cho bản ba bước. Mục "Đã làm" và "Dừng ở đâu" bên dưới nói về bản cũ; các lỗi CSS ở đó không còn áp dụng.

- Mã: `app/demo.py` (giao diện), `app/methods.py` (phương pháp), `app/evidence.py` (dữ liệu, dự đoán đã lưu), `app/views.py` (HTML).
- Đối chiếu trên 888 ảnh test, ba tình trạng (ảnh gốc, mờ mức 3, tuyết mức 3), 8 phương pháp: dự đoán trùng 888/888 với P6.1, dù mã băm checkpoint khác.
- Ảnh Mendeley (bản tải về tên `Durian_Leaf_Diseases_Release_20261017_v2`): có 1675/1676 ảnh của P6.2, thiếu `Leaf_Blight_302.jpg`. Dự đoán trùng P6.2 ở 1622 đến 1635 ảnh tùy phương pháp (khoảng 97%). Bản đang dùng là v5, còn P6.2 đo trên v4, nên lệch một phần là chấp nhận được.

## Đã làm

| Việc | File |
|---|---|
| Chọn lá có sẵn từ 888 ảnh test, lọc theo lớp, bốc ngẫu nhiên. Vẫn tải ảnh riêng lên được | `app/demo.py`, `configs/demo.yaml` |
| Chia ba bước. Chưa chọn lá thì bước 2 ẩn, chưa chọn tình trạng ảnh thì chưa có kết quả. Đổi lá thì kết quả cũ bị xóa | `app/demo.py` |
| So ba cách cạnh nhau: không xử lý, có bộ chọn, mô hình huấn luyện lại. Kèm tỉ lệ đúng trên cả 888 ảnh test, lấy từ dự đoán đã lưu ở P6.1 | `app/demo.py` |
| Thêm 9 kiểu mới của bộ v2, ở thẻ riêng "9 kiểu mới, chưa học" | `app/demo.py`, `src/inference.py`, `configs/demo.yaml` |
| Sửa lỗi "Che ô bàn cờ" không chạy trên Windows (`randint` mặc định 32 bit). Trên Linux không đổi gì. Cả 10 họ ImageNet-C-bar khớp mã băm của bản gốc khi gọi qua `apply_external_array` | `src/corruption/external.py` |
| Test cho demo | `tests/test_demo.py` |

Đã kiểm tra: `test_demo.py` 11 đạt, `test_inference.py` 11 đạt. Bấm thử trên Chrome qua đủ các bước, không có lỗi.

## Dừng ở đâu, lần sau làm tiếp

1. **Cột kết quả bị trôi khi cuộn trang.** `position: sticky` không có tác dụng vì `.gradio-container` đặt `overflow: hidden`. Hướng sửa: thêm `.gradio-container{overflow:clip!important}` vào `STYLE`. Chưa thử.
2. **Số thứ tự trong vòng tròn các bước bị tối màu.** CSS của Gradio ghi đè. Hướng sửa: thêm `!important` cho `color` của `.buoc b`. Chưa thử.
3. **Chưa so xong dự đoán của 9 kiểu mới với kết quả P6.1.** Script chạy quá giờ hai lần nên chưa có số. Nên chạy một tiến trình, ít ảnh, in tiến độ. Hiện mới có bằng chứng ở mức ảnh, cho các họ ImageNet-C-bar.
4. **Một test vẫn lỗi trên Windows:** `test_vendored_imagenet_c_bar_matches_upstream_byte_for_byte`. Test này gọi thẳng code gốc nên không đi qua chỗ đã sửa. Cần quyết định sửa test hay bỏ qua trên Windows.
5. Chạy lại `test_demo.py` và `test_inference.py` sau khi xong các mục trên.
6. Hình demo trong báo cáo vẫn là giao diện cũ (ca có độ tin cậy 99,6%), cần chụp lại nếu dùng.
7. Slide đã đổi từ "ảnh xấu" sang "ảnh hỏng". Demo vẫn ghi "ảnh xấu" và "Mức độ xấu", cần đổi theo.

## Cần nhớ khi trình bày

- **Mục đích của các kiểu mới:** mô hình huấn luyện lại đã học đúng 14 kiểu, nên điểm cao trên 14 kiểu đó chưa chứng minh nó bền. Kiểu mới cho biết nó chịu được ảnh xấu nói chung hay chỉ quen kiểu đã học. Ví dụ ở mức nặng, tỉ lệ đúng của mô hình này là 94,9% với ảnh mờ (đã học) nhưng 62,2% với tuyết (chưa học).
- Trong 9 kiểu mới, chỉ 4 kiểu dùng cho kết luận RQ4: tăng sáng, nhiễu xung, mờ chuyển động, tuyết. Năm kiểu còn lại để minh họa.
- Demo đọc cấu hình họ mới với `split="val"` nhưng áp lên ảnh test để minh họa. Tập test của bộ v2 đã mở chính thức ở P6.1, demo không tính điểm hay chỉnh tham số trên đó.
- Ca 99,6% trong báo cáo là một ảnh validation thuận lợi, không đại diện. Trên cả 888 ảnh test mờ nặng, bộ chọn nâng tỉ lệ đúng từ 71,4% lên 75,7%.
