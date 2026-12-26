# Kết quả task 5.11: bốn hệ trên bộ họ chưa thấy v2

Trên 444 ảnh validation, TrivialAugment cải thiện macro F1 so với baseline ở cả năm họ suy giảm. Augmentation suy giảm có lợi thế rõ nhất trên mờ do zoom. Chênh lệch điểm trung bình giữa hai cách huấn luyện nằm dưới ngưỡng so sánh đã đăng ký. Với Swin-Tiny đóng băng, bộ chọn tiền xử lý có lợi ở cả hai họ mờ, nhưng có thể kích hoạt gần như liên tục trên một họ lạ mà vẫn không cải thiện F1.

## Kết quả chính

Mỗi họ có ba mức. Bảng ghi mức thay đổi macro F1 trên thang 0–1, lấy trung bình ba mức. Bộ chọn và oracle dùng reference v1 làm nền. Hai nhánh huấn luyện dùng baseline 5.9 cùng giao thức, trung bình ba seed 42–44.

| Họ suy giảm | Bộ chọn | Oracle theo điều kiện | TrivialAugment | Augmentation suy giảm |
|---|---:|---:|---:|---:|
| Che ô bàn cờ | −0,0030 | 0,0000 | +0,0392 | +0,0060 |
| Sóng sin đồng tâm | −0,0072 | +0,0057 | +0,0497 | +0,0429 |
| Mờ mất nét | +0,0582 | +0,0680 | +0,0522 | +0,0652 |
| Phủ sương giá (frost) | −0,0032 | +0,0072 | +0,0664 | +0,0614 |
| Mờ do zoom | +0,0470 | +0,0575 | +0,0566 | +0,0761 |
| **Trung bình năm họ** | **+0,0184** | **+0,0277** | **+0,0528** | **+0,0503** |

Baseline 5.9 đạt 0,8721 trên ảnh suy giảm và 0,9686 trên ảnh sạch. TrivialAugment đạt lần lượt 0,9249 và 0,9791. Augmentation suy giảm đạt 0,9224 và 0,9761. Chênh lệch trung bình 0,0025 giữa hai nhánh augmentation bằng 0,71 lần độ lệch chuẩn (SD) gộp giữa các seed, dưới ngưỡng 2,5. Trên mờ do zoom, augmentation suy giảm hơn TrivialAugment 0,0195, bằng 6,29 lần SD gộp.

Trên reference v1, mức tăng trung bình của bộ chọn có khoảng bootstrap ghép cặp 95% từ +0,0126 đến +0,0240. Macro F1 ảnh sạch của cả hai hệ đều là 0,9664. Oracle dùng nhãn để chọn cách xử lý tốt nhất đạt mức tăng +0,0240 khi chọn theo họ, +0,0277 khi chọn theo điều kiện và +0,0618 khi chọn riêng từng ảnh. Giá trị cuối chỉ biểu thị dư địa lý tưởng khi đã biết nhãn thật.

## Đối chiếu kỳ vọng đăng ký trước

| Kỳ vọng | Kết quả | Bằng chứng và cách đọc |
|---|---|---|
| E1. Augmentation suy giảm giúp ở hai họ gần | Đạt | Mờ mất nét tăng 0,0652 và mờ do zoom tăng 0,0761 so với baseline. Cả hai vượt ngưỡng 2,5 SD. |
| E2. Mức tăng ở hai họ xa thấp hơn hai họ gần | Đạt trong năm họ đã đo | Mức tăng 0,0060 ở ô bàn cờ và 0,0429 ở sóng sin đều thấp hơn hai họ mờ. Với sóng sin, khoảng bootstrap theo ảnh dương nhưng tỷ số giữa mức tăng và SD giữa các seed chỉ đạt 2,42. |
| E3. Augmentation suy giảm hơn TrivialAugment ở hai họ gần | Đạt một phần | Chênh lệch cùng chiều ở cả hai họ. Chỉ mờ do zoom vượt ngưỡng. Mờ mất nét chênh 0,0130, bằng 1,32 lần SD. |
| E4. TrivialAugment chỉ dùng hình học gần baseline ở cả năm họ | Trái kỳ vọng | Nhánh hình học thấp hơn baseline 0,0715 ở ô bàn cờ và 0,0116 ở mờ mất nét, đều vượt ngưỡng theo chiều giảm. Trung bình giảm 0,0219. Nhánh này chỉ có seed 42. |
| E5. Bỏ nhóm quanh blur vẫn giúp ở họ gần và gần nhánh đầy đủ ở họ xa | Đạt ở họ gần, chưa phân biệt được ở họ xa | Trên mờ mất nét và mờ do zoom, nhánh bỏ nhóm hơn baseline 0,0293 và 0,0534, đồng thời thấp hơn nhánh đầy đủ 0,0359 và 0,0227. Ở ô bàn cờ và sóng sin, chênh với nhánh đầy đủ là +0,0023 và −0,0374, cả hai dưới ngưỡng. Một seed chưa đủ xác nhận hai nhánh tương đương. |
| E6. Bộ chọn giúp mờ mất nét và không gây hại rõ ở họ nào trên reference | Đạt theo tiêu chí | Khoảng 95% của hiệu trên mờ mất nét là [+0,0428, +0,0739] và trên mờ do zoom là [+0,0317, +0,0618]. Ba họ còn lại có khoảng chứa 0. |
| E7. Bộ chọn ít kích hoạt và khó phân biệt với giữ nguyên ở hai họ xa | Đạt một phần | Chênh lệch F1 đều có khoảng chứa 0. Tuy vậy, bộ lọc bilateral rộng được bật trên 72,3%, 96,6% và 97,7% ảnh sóng sin qua ba mức. Với ô bàn cờ, tỷ lệ ảnh qua xử lý tăng từ 1,8% lên 21,4%. |
| E8. Oracle theo điều kiện tăng không quá 0,02 ở hai họ xa | Đạt | Mức tăng là 0,0000 ở ô bàn cờ và 0,0057 ở sóng sin. Ngay cả khi biết họ và mức suy giảm, việc chọn một cách xử lý chung trong các lựa chọn hiện có chỉ đem lại lợi ích nhỏ. |
| E9. Huấn luyện lại hơn nền nhiều hơn bộ chọn và oracle ở họ gần | Đạt một phần | Ở mờ mất nét, augmentation suy giảm tăng 0,0652, sát bộ chọn (+0,0582) và oracle theo điều kiện (+0,0680). Khoảng cách rõ hơn ở mờ do zoom. Augmentation suy giảm lấy lại 80,0% phần F1 nền bị mất, bộ chọn 38,2% và oracle theo điều kiện 46,7%. |
| E10. Khoảng cách MSD dự báo lợi ích của TrivialAugment | Chưa đủ bằng chứng | Trên 19 họ, Spearman ρ = −0,247, khoảng 95% [−0,523, +0,141]. Với augmentation suy giảm, ρ = −0,800 [−1,000, −0,111] chỉ trên năm họ v2. Mối liên hệ thứ hai mang tính mô tả. |

## Kiểm tra phụ và phạm vi suy luận

Khi chuyển nguyên bộ chọn sang baseline 5.9 seed 42, mức tăng trung bình còn +0,0128, khoảng 95% [+0,0067, +0,0191]. Hai họ mờ vẫn được lợi. Sóng sin giảm 0,0154 và frost giảm 0,0085, cả hai có khoảng nằm dưới 0. Vì vậy kết luận E6 phụ thuộc vào checkpoint.

Ở mức suy giảm nặng nhất, trong 92 ảnh lớp `ALLOCARIDARA_ATTACK`, recall của reference tăng từ 43,5% lên 92,4% khi dùng bộ chọn cho mờ mất nét, và từ 40,2% lên 78,3% cho mờ do zoom. Riêng mờ mất nét, khoảng Wilson 95% lần lượt là 33,8–53,7% và 85,1–96,3%. Số ảnh lấy từ đầu ra notebook. Đặc tả ban đầu ghi 46 ảnh.

Năm họ gồm hai họ gần (đều là mờ), hai họ xa và một họ chưa phân nhóm rõ. Cùng 444 ảnh validation đã được dùng để hiệu chỉnh mức suy giảm, tính MSD và chọn checkpoint. Kết quả này phục vụ giai đoạn phát triển. Tập ảnh test và bốn họ giữ riêng thuộc P6.1.

Phân tích dựa trên các bảng đã lưu trong [notebook 16](../../notebooks/16_robustness_v2.ipynb) và [đặc tả trước thí nghiệm](../../docs/task-5.11-robustness-v2.md). Các bảng CSV, dự đoán từng ảnh (`predictions_val.npz`) và ngữ cảnh chạy (`run_context.json`, commit `f93d456`) lấy từ `robustness_v2_outputs.zip` của lần chạy đó và nằm trong thư mục này. Bản notebook có output chưa được lưu vào repo.
