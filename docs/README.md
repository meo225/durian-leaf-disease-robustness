# Tài liệu nghiên cứu

Đề tài: Nghiên cứu ảnh hưởng của các kỹ thuật xử lý ảnh đến khả năng nhận diện bệnh trên lá sầu riêng trong điều kiện chất lượng ảnh biến đổi.

Không có một bài báo nào trùng câu hỏi nghiên cứu của đồ án. Hướng đang follow là ghép vài nguồn theo vai trò.

| Vai trò | Nguồn | Dùng ở |
|---|---|---|
| Cách đánh giá | Reliability Gap 2026 | Khung thí nghiệm: clean, corrupted, processed |
| Cách chọn baseline | Richter và Kim 2025 | Phase 3 |
| External generalization | DG-PLDR 2025, Frozen Foundation-Model Features 2026 | Phase 6 |
| Giải thích lỗi field | From Laboratory to Field 2023, Background Recomposition 2026 | Failure analysis |
| Bài toán sầu riêng | DurianLSNet 2026, AI-Driven 2026, ETASR 2025 | Dataset, baseline candidate, gap |

## Bản tổng hợp

- [Task 1.2. Nhận diện bệnh thực vật ngoài thực địa](task-1.2-field-recognition.md)
- [Task 1.3. Nhận diện bệnh lá sầu riêng](task-1.3-durian-literature.md)
- [Task 1.4. Experimental protocol](task-1.4-experimental-protocol.md)
- [Phase 3. Baseline candidates](phase-3-baseline-candidates.md)
- [Task 5.1. Thiết kế bộ chọn xử lý ảnh thích ứng](task-5.1-selector-design.md)
- [Task 5.4. Ablation của bộ chọn](task-5.4-selector-ablation.md)

- [Task 5.5. Bộ họ suy giảm chưa thấy](task-5.5-unseen-families.md)
- [Task 5.6. Đối chứng augmentation tổng quát](task-5.6-generic-augmentation-control.md)
- [Task 5.7. Khoảng cách MSD giữa họ suy giảm và augmentation](task-5.7-msd-family-distance.md)
- [Task 5.8. Bộ họ chưa thấy v2](task-5.8-unseen-families-v2.md)
- [Task 5.9. Huấn luyện lại ba nhánh cùng giao thức, 3 seed](task-5.9-retrain-controls.md)
- [Task 5.10. Đối chứng tách trùng lặp: TrivialAugment hình học và leave-group-out](task-5.10-ta-geometric-and-leave-group.md)
- [Task 5.11. Chạy lại Thực nghiệm 6 và 7 trên bộ họ v2](task-5.11-robustness-v2.md)
- [Task 6.1. Đánh giá cuối trên tập test](task-6.1-final-evaluation.md)
- [Task 6.2. Đánh giá ngoài miền trên bộ lá sầu riêng Việt Nam (Mendeley)](task-6.2-external-durian.md)
- [Task 6.2b. Kiểm chứng lại kết luận trên bộ dữ liệu độc lập](task-6.2b-replication.md)
- [Task 6.3. Phân tích lỗi và Grad-CAM](task-6.3-gradcam.md)
- [Task 6.4. Kết luận, đóng góp và giới hạn (bản nháp)](../reports/summary/conclusions.md)
- [Ghi chú nội bộ về demo](noi-bo-demo.md)
- [Tài liệu tham khảo cho phương pháp và công cụ](references.md)

## Từng nguồn đã đọc

- [DG-PLDR 2025](sources/dg-pldr-2025.md)
- [From Laboratory to Field 2023](sources/from-laboratory-to-field-2023.md)
- [Reliability Gap 2026](sources/reliability-gap-2026.md)
- [Background Recomposition 2026](sources/background-recomposition-2026.md)
- [Frozen Foundation-Model Features 2026](sources/frozen-foundation-features-2026.md)
- [Richter và Kim 2025](sources/richter-kim-2025.md)
- [DurianLSNet 2026](sources/durianlsnet-2026.md)
- [AI-Driven Durian Leaf Disease Classification 2026](sources/ai-driven-durian-2026.md)
- [Classification of Durian Foliar Diseases 2025](sources/etasr-durian-2025.md)

## Có trong plan, chưa có bản phân tích riêng

Các mục này xuất hiện ở phase sau của plan. Chưa viết thành tài liệu đọc vì chưa nằm trong bản literature review đã chốt.

- LeafCLIP 2026, DOI 10.1016/j.compag.2026.111770. Plan ghi nhận illumination và bóng phức tạp. Không dùng để kết luận Gamma, CLAHE hay Retinex là tối ưu.
- Robust Fusion–Pruning for Apple Leaf Disease 2026, DOI 10.1016/j.rineng.2026.110612. Plan dùng cho cách đo corruption và Grad-CAM++. Không lấy severity của bài đó sang sầu riêng.
- DS-MENet 2022, DOI 10.3389/fpls.2022.884464.
- PlantRefineDet 2023, DOI 10.1016/j.eswa.2023.120717.
- Deep learning for guava anthracnose 2026, DOI 10.1186/s12870-026-09125-1.

## Bổ sung về độ bền suy giảm ảnh

Các nguồn này gần nhất với phần benchmark và xử lý ảnh. Chưa có bản phân tích riêng.

- ImageNet-C 2019, arXiv 1903.12261. Họ suy giảm chuẩn, năm mức, chỉ số mCE.
- From Code to Field, MangoLeafDB-C 2025, arXiv 2512.13641. Benchmark suy giảm kiểu ImageNet-C cho bệnh lá xoài, không đánh giá xử lý ảnh. Vì vậy benchmark không phải đóng góp riêng của đồ án.
- DPA-Net 2025, https://www.mdpi.com/2504-3110/9/11/691. Thiếu sáng kèm nhiễu, xử lý bằng kiến trúc mạng.
- KDID-Net 2026, DOI 10.1007/s44443-026-01080-z. Khử mờ chuyển động bằng mạng học sâu rồi phân loại.
- Robust identification of plant diseases, củ cải, PLOS ONE 2026, DOI 10.1371/journal.pone.0353374. So sánh bộ lọc tiền xử lý, độ bền chỉ kiểm tra trong cùng dataset.

Khoảng trống đồ án nhắm tới: đánh giá kỹ thuật xử lý ảnh cổ điển theo chỉ số nhận diện trên cặp mẫu ghép, và chọn kỹ thuật thích ứng khi không biết trước loại suy giảm.
