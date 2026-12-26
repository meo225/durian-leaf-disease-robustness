# Tổng hợp số liệu cho báo cáo

Thư mục này gom số và hình đã chốt để viết báo cáo. Mọi số lấy từ CSV trong `reports/`. Tạo lại bằng `python -m src.evaluation.report_summary`, không cần GPU hay ảnh.

| File | Nội dung |
|---|---|
| [tables.md](tables.md) | Các bảng dùng được ngay: so sánh mô hình, các hệ chính, phép so sánh, chi phí |
| [conclusions.md](conclusions.md) | Bản nháp kết luận, đóng góp và giới hạn (task 6.4), chờ nhóm duyệt |
| `systems.csv`, `comparisons.csv`, `difficulty.csv` | Số đầy đủ chữ số, mỗi phép so sánh ghi file gốc |
| `figures/` | Hình cho chương Kết quả |

## Tên gọi và số nên dùng

Có vài con số gần giống nhau nhưng đo khác cách. Báo cáo nên dùng thống nhất như sau.

| Tên trong báo cáo | F1 ảnh sạch | F1 trung bình 42 điều kiện | Ghi chú |
|---|---:|---:|---|
| Mô hình tham chiếu | 0,962 | 0,869 | Swin-Tiny đóng băng, seed 42. Nền cho xử lý ảnh, bộ chọn, oracle |
| Baseline huấn luyện lại | 0,983 | 0,898 | Swin-Tiny, 3 seed, 30 epoch. Nền cho TrivialAugment và suy giảm |
| Huấn luyện lại, suy giảm | 0,988 | 0,968 | 3 seed. Số 0,965 ở `reports/augmentation/` là 1 seed của task 4.5 |

- Hai nền khác nhau ở số epoch và cách chọn checkpoint. Vì vậy so mỗi hệ với nền của chính nó, không lấy 0,968 trừ 0,869 rồi gọi là lợi ích của augmentation.
- 0,869 là trung bình điểm của 42 điều kiện. Số 0,873 trong `seen__metrics.csv` tính trên mọi ảnh gộp lại, không dùng lẫn.
- Oracle dùng nhãn thật để chọn cách xử lý nên không triển khai được. Theo họ là 0,889, theo điều kiện là 0,892. Số 0,891 ở `reports/recovery_map/` có 10 kỹ thuật, khác với 4 hành động của bộ chọn.
- TrivialAugment lấy được 63% mức tăng của augmentation suy giảm trên validation và 64% trên test. Tỉ lệ 73% của task 5.6 dùng baseline lệch số epoch, không dùng nữa.
- Họ chưa thấy: dùng bộ v2. Nhãn gần, xa của bộ v1 (0,732 và 0,847) đặt theo tên họ, không dùng làm bằng chứng.
- Luôn ghi **validation** hay **test** cạnh mỗi số. Tập test được mở nhiều lần, bảng nhật ký ở `manifests/SPLIT_PROTOCOL.md` mục 3.4. Không viết là test chỉ mở một lần.

## Hình

| Hình | Trả lời câu hỏi | Lưu ý khi chú thích |
|---|---|---|
| `figures/systems_test.png` | Hệ nào bền nhất trên họ đã thấy và chưa thấy | Vạch ngang là ±1 độ lệch chuẩn giữa 3 seed. Chấm rỗng là oracle. Trục không bắt đầu từ 0 |
| `figures/families_test.png` | Mỗi hệ giúp ở họ nào | Hai chấm trùng nhau thì chấm vẽ sau che chấm trước, ví dụ bộ chọn che không xử lý ở họ chói và lệch màu |
| `figures/severity_test.png` | Điểm giảm thế nào theo mức | Trung bình 14 họ đã thấy |
| `figures/difficulty_unseen.png` | Họ bổ sung có dễ hơn 14 họ gốc không | Bộ cũ đo trên validation, bộ v2 trên test. Trục không bắt đầu từ 0 |
| `figures/confusion_test.png` | Lớp nào hay nhầm | Phần trăm theo hàng, seed 42 |
| `figures/replication.png` | Kết luận có lặp lại trên bộ thứ hai không | Khoảng bootstrap theo ảnh, không gồm dao động giữa các seed. Bộ Mendeley chỉ có 1 seed |
| `figures/external_domain.png` | Điểm giảm bao nhiêu khi đổi bộ ảnh | Trong miền là validation DurianLDD, 4 lớp chung |
| `../robustness_v2/delta_by_family.png` | Task 5.11, năm họ chưa thấy trên validation | Mỗi hệ so với nền của chính nó |

Ví dụ ca đúng, ca sai và Grad-CAM nằm ở `reports/gradcam/`. Ảnh mẫu của từng lớp và phân bố dữ liệu nằm ở `reports/data_quality/figures/`.
