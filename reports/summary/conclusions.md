# Kết luận, đóng góp và giới hạn (task 6.4, bản nháp)

> Bản nháp chờ nhóm duyệt. Mỗi kết luận chỉ dựa trên số đã commit. Số là macro F1 trên test DurianLDD (888 ảnh) nếu không ghi khác.

## 1. Trả lời ba câu hỏi nghiên cứu

1. **Ảnh kém chất lượng làm mô hình giảm bao nhiêu?** Mô hình tham chiếu giảm từ 0,962 trên ảnh sạch xuống trung bình 0,869 trên 42 điều kiện. Nặng nhất là nén JPEG mức 3, còn 0,587.
2. **Xử lý ảnh hay huấn luyện lại hiệu quả hơn?** Huấn luyện lại. Augmentation suy giảm tăng 0,070 so với baseline cùng giao thức. Ngay cả khi biết trước họ suy giảm, chọn kỹ thuật tốt nhất cho từng họ chỉ tăng 0,020 so với không xử lý.
3. **Chọn cách xử lý theo từng ảnh có ích không?** Có, nhưng ít. Bộ chọn tăng 0,017 và không làm giảm điểm ảnh sạch của DurianLDD. Nó không có ích trên ảnh từ nguồn khác.

## 2. Bảng kết luận

Cột "Bộ thứ hai" cho biết kết luận có lặp lại khi huấn luyện và đo lại từ đầu trên bộ Mendeley hay không (task 6.2b, 1 seed).

| # | Kết luận | Bằng chứng | Seed | Bộ thứ hai | Mức khẳng định |
|---|---|---|---|---|---|
| 1 | Suy giảm chất lượng ảnh làm giảm nhận diện, mức giảm khác nhau nhiều giữa các họ | 34/42 điều kiện giảm có ý nghĩa (McNemar, hiệu chỉnh Holm). Nặng nhất: JPEG, mờ, độ phân giải thấp, quá sáng | 1 | Lặp lại: thứ tự họ có Spearman 0,80 [0,34; 0,99] | Chắc |
| 2 | Không kỹ thuật xử lý cố định nào hơn không xử lý khi tính trung bình mọi điều kiện | Cả 4 hành động của bộ chọn đều kém hơn, từ −0,022 đến −0,120. Gamma, kỹ thuật cố định tốt nhất trong 10 kỹ thuật, chỉ +0,001 | 1 | Lặp lại một phần: không kỹ thuật nào hơn, nhưng cặp kỹ thuật và họ có lợi khác nhau | Chắc cho trung bình, vừa cho từng cặp |
| 3 | Chỉ 5 trên 33 cặp kỹ thuật và họ có bằng chứng phục hồi | Unsharp cho độ phân giải thấp (+0,089), mờ chuyển động (+0,056), mờ (+0,038). Bilateral cho nhiễu cảm biến (+0,038), nhiễu (+0,030) | 1 | Có 6 cặp có lợi khác nằm ngoài danh sách này | Vừa, phụ thuộc bộ dữ liệu |
| 4 | Bộ chọn hơn không xử lý trên các họ đã thấy | +0,0168 [0,0140; 0,0196]. Lấy được 86% mức tăng của oracle theo họ. Điểm ảnh sạch không đổi | 1 | Lặp lại: +0,0196 [0,0148; 0,0248] | Chắc, nhưng mức tăng nhỏ |
| 5 | Augmentation suy giảm hơn TrivialAugment, và cả hai hơn baseline, trên các họ đã thấy | +0,0697, +0,0445 so với baseline. Cả ba cặp vượt 2,5 lần SD | 3 | Lặp lại cùng thứ tự | Chắc |
| 6 | Trên 4 họ chưa thấy có độ khó trung bình tương đương 14 họ gốc, TrivialAugment hơn baseline. Augmentation suy giảm không cho thấy lợi thế so với TrivialAugment | TrivialAugment +0,0299 (3,40 lần SD). Suy giảm +0,0241 (2,33 lần SD, dưới ngưỡng 2,5). Suy giảm trừ TrivialAugment −0,0058 (0,67 lần SD). Độ khó xem mục 3 | 3 | Chưa kiểm | Vừa |
| 7 | TrivialAugment chỉ giữ phép hình học không hơn baseline | Test −0,0144 (1,78 lần SD, chưa kết luận). Lợi ích của TrivialAugment nhiều khả năng đến từ phép quang học, vốn gần với các họ suy giảm được đo | 1 | Lặp lại: +0,0029 [−0,0083; 0,0143] | Vừa, vì 1 seed |
| 8 | Không nên đặt bộ chọn trước mô hình đã huấn luyện lại | −0,0019 [−0,0029; −0,0009] trên họ đã thấy, −0,0048 [−0,0061; −0,0036] trên 9 họ của bộ v2 | 3 | Chưa kiểm | Chắc cho bộ chọn này |
| 9 | Đổi nguồn ảnh làm điểm giảm nhiều hơn đa số suy giảm mô phỏng, và chưa cách nào khắc phục được | 0,969 xuống 0,756 trên bộ Mendeley (4 lớp chung). TrivialAugment +0,021 và suy giảm +0,016 so với baseline, đều chưa kết luận | 1 và 3 | Không áp dụng | Chắc về mức giảm |
| 10 | Huấn luyện lại bằng ảnh suy giảm làm độ tin cậy đúng hơn | ECE trên 42 điều kiện giảm từ 0,049 (tham chiếu) và 0,069 (baseline huấn luyện lại) xuống 0,014 | 3 | Chưa kiểm | Vừa |

## 3. Độ khó của các họ bổ sung

Báo cáo giữa kỳ dùng 6 họ bổ sung do nhóm tự cài và ghi "chưa đủ cơ sở để kết luận", vì nghi các họ này hỏng nhẹ hơn 14 họ gốc. Nghi ngờ đó đúng, nên nhóm thay bằng bộ v2: 9 họ từ ImageNet-C và ImageNet-C-bar, mức khớp độ khó bằng ConvNeXt-Tiny và khóa trước khi đo các hệ. Bốn họ được giữ riêng để đánh giá trên test.

| Bộ họ bổ sung | Nền | Tập | 14 họ gốc | Họ bổ sung | Hiệu |
|---|---|---|---:|---:|---|
| Cũ, mức 3 | Tham chiếu | validation | 0,774 | 0,809 | +0,035, dễ hơn |
| v2, mức 3 | Tham chiếu | test | 0,782 | 0,739 | −0,044 [−0,056; −0,032], khó hơn |
| v2, mọi mức | Tham chiếu | test | 0,869 | 0,850 | −0,019 [−0,024; −0,012], khó hơn |
| v2, mọi mức | Baseline huấn luyện lại | test | 0,898 | 0,897 | −0,001 [−0,007; +0,004], chưa phân biệt được |

![Độ khó của họ bổ sung so với 14 họ gốc](figures/difficulty_unseen.png)

- Hàng cuối là nền của phép so sánh ba cách huấn luyện. Ở nền này hai bộ khó ngang nhau, nên khoảng cách giữa augmentation suy giảm và TrivialAugment thu hẹp từ +0,025 trên 14 họ gốc còn −0,006 trên họ chưa thấy **không phải do họ mới dễ hơn**.
- Độ khó ngang nhau là ở mức trung bình. Từng họ vẫn khác nhau: F1 của baseline là 0,952 ở nhiễu xung và 0,822 ở tuyết.
- **So sánh họ gần với họ xa vẫn chưa công bằng.** Ở mức 3 trên test, 4 họ gần của bộ v2 làm mô hình tham chiếu mất 0,167 F1, 3 họ xa mất 0,311. Bốn họ giữ riêng chỉ có một họ xa là tuyết. Vì vậy chỉ mô tả, không kết luận về gần và xa.
- Bộ cũ chỉ được dùng ở TN6 và phần họ bổ sung của TN7. Bộ chọn được hiệu chỉnh trên 14 họ gốc. Các task 5.11, 6.1 và 6.3 đều dùng bộ v2, nên không bị bộ cũ ảnh hưởng.

## 4. Thay đổi so với báo cáo giữa kỳ

| Báo cáo giữa kỳ | Báo cáo cuối |
|---|---|
| 6 họ bổ sung chưa đủ cơ sở để kết luận | Thay bằng bộ v2 đã khớp độ khó, xem mục 3 |
| Huấn luyện lại tăng 0,096 (0,869 lên 0,965) | Hai mô hình đó khác số epoch và cách chọn checkpoint. So cùng giao thức, 3 seed: **+0,070** (0,898 lên 0,968) |
| 73% mức tăng từ augmentation tổng quát, 27% từ nhắm đích (1 seed) | 63% và 37% trên validation, 64% và 36% trên test (3 seed) |
| Mô hình được lợi chủ yếu nhờ thấy nhiều kiểu biến đổi, không nhờ học trước đúng loại hỏng | Quá mạnh. TrivialAugment có sẵn phép đổi sáng, tương phản và màu, gần với benchmark. Khi chỉ giữ phép hình học thì không hơn baseline (1 seed) |
| Bộ chọn chỉ đo trên validation (+0,0195, 78% oracle theo họ) | Trên test +0,0168, 86% oracle theo họ. Kém hơn không xử lý trên dữ liệu ngoài |
| Mỗi mô hình huấn luyện 1 lần | Ba nhánh huấn luyện lại có 3 seed. Mô hình tham chiếu và bộ chọn vẫn 1 seed |
| "Dồn dự đoán về ALLOCARIDARA với recall 0,25", "dồn về ALGAL_LEAF_SPOT với recall 0,36 và 0,35" | Ngược nghĩa. Recall thấp nghĩa là mô hình **bỏ sót** các lớp này |
| Kết luận chỉ đúng với Swin-Tiny | Vẫn là giới hạn. Bộ dữ liệu thứ hai cũng dùng Swin-Tiny |

## 5. Kết quả âm cần nêu

- Bộ chọn **kém hơn** không xử lý trên dữ liệu ngoài: 0,748 so với 0,756, hiệu −0,0074 [−0,0137; −0,0016]. Khi đặt trước baseline huấn luyện lại (seed 42), hiệu là +0,0016 và chưa phân biệt được. Nó kích hoạt trên 13,1% ảnh, so với 1,4% trên validation và 2,7% trên test của ảnh sạch DurianLDD.
- Bộ chọn kém hơn ở nhiễu xung chưa thấy: −0,0099 [−0,0184; −0,0012]. Trên họ đã thấy, nó làm giảm điểm rõ nhất ở tương phản thấp mức 3 và bóng đổ mức 3, mỗi điều kiện khoảng −0,030.
- Độ sụt tương đối (rCE) trung bình của bộ chọn là 1,14, lớn hơn 1, dù lỗi trung bình (CE) giảm còn 0,91. Lý do là nó làm hỏng những họ vốn chỉ giảm nhẹ.
- Đặc trưng kiểu BRISQUE (`mscn_var`) không chứng minh được giá trị thêm: bỏ nhóm này chỉ mất 0,0003 trên validation.
- Trên họ tuyết, augmentation suy giảm (0,783) thấp hơn baseline cùng giao thức (0,822), nhưng chưa kết luận được.
- Grad-CAM chỉ là quan sát định tính trên 48 ca. Giả thuyết mô hình nhìn lệch ra mép với lớp ALLOCARIDARA chưa được xác nhận.

## 6. Đóng góp

1. Benchmark 42 điều kiện suy giảm (14 họ, 3 mức) cho bệnh lá sầu riêng, có kiểm định thống kê ghép cặp và mức khóa trước khi mở test.
2. Bản đồ phục hồi cho biết kỹ thuật nào giúp họ nào. Phần lớn cặp không có bằng chứng.
3. Đối chứng công bằng giữa xử lý ảnh, augmentation chung và augmentation nhắm đích, cùng giao thức và 3 seed, trên họ đã thấy và chưa thấy. Kết quả phù hợp với nghiên cứu trước ở miền khác (Pei và cộng sự, 2018).
4. Bộ chọn 2 luật, 4 ngưỡng, thêm khoảng 2 đến 7 ms mỗi ảnh, không cần huấn luyện lại, kèm các trường hợp nó gây hại.
5. Kiểm chứng lại trên bộ dữ liệu thứ hai với kỳ vọng ghi trước: 4 trên 5 kết luận lặp lại, 1 kết luận lặp lại một phần.

**Không nên viết:** benchmark kiểu ImageNet-C cho bệnh lá là mới (MangoLeafDB-C đã làm với lá xoài), hay chọn xử lý thích ứng là ý tưởng mới. Bài gốc của DurianLDD nói có đánh giá theo ánh sáng và nền, nên cần nêu khác biệt: đồ án đo theo mức có kiểm soát, có so sánh cách khắc phục.

## 7. Giới hạn

- **Test mở nhiều lần.** Reference được đổi từ ConvNeXt-Tiny sang Swin-Tiny sau khi nhóm đã thấy điểm test của ConvNeXt-Tiny. Tiêu chí đổi chỉ dùng validation, nhưng không loại trừ được hoàn toàn ảnh hưởng.
- **Ít seed.** Mô hình tham chiếu, bộ chọn và mọi kết quả trên bộ thứ hai chỉ có 1 seed. Các nhánh huấn luyện lại có 3 seed.
- **Một kiến trúc.** Các cách cải thiện được so trên Swin-Tiny, chưa kiểm trên mạng khác.
- **Suy giảm là mô phỏng.** Ảnh "sạch" của DurianLDD có thể đã có suy giảm tự nhiên. Chưa đo trên ảnh nhóm tự chụp.
- **Rò rỉ có thể còn.** Ảnh được nhóm theo dHash để tránh ảnh gần trùng nằm ở hai tập, nhưng dữ liệu không có mã cây hay vườn.
- **Augmentation suy giảm dùng đúng 14 họ của phép đo chính**, nên điểm 0,968 đo độ bền trong phân phối đã huấn luyện. Khả năng khái quát phải đọc ở 4 họ chưa thấy và dữ liệu ngoài.
- **Trọng số khởi tạo từ ImageNet**, nên kết quả gồm cả độ bền có sẵn của trọng số này.
- **Ánh xạ lớp của dữ liệu ngoài theo tên**, định nghĩa `Leaf_Blight` có thể khác `LEAF_BLIGHT`. Bỏ lớp này thì kết luận không đổi.
- **Hai phép kiểm bộ thứ hai dùng cùng một bộ Mendeley**, nên không phải hai bằng chứng độc lập.
- **Chưa so với bộ tiền xử lý học được** theo loss của mô hình nhận diện.

## 8. Hướng phát triển

- Thu thập ảnh thực địa có ghi vườn, cây và thiết bị, rồi đo lại khoảng cách miền.
- Hiệu chỉnh bộ chọn trên nhiều nguồn ảnh, hoặc để nó giữ nguyên ảnh khi đặc trưng nằm ngoài khoảng đã thấy.
- Kết hợp TrivialAugment với augmentation suy giảm.
- Chạy lại bộ thứ hai với đủ 3 seed.
