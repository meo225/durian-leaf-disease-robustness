# Kết quả task 6.2b: kiểm chứng lại trên bộ dữ liệu độc lập

- **Bước 0 (`notebooks/19_replication_data.ipynb`) đã hoàn tất.** Dữ liệu từ Mendeley v4 (`10.17632/pxzvksbwnj.4`, 2.595 ảnh, 6 lớp gốc) đã kiểm tra trùng lặp và chia split vào [`manifests/replication/`](../../manifests/replication/) (`train` 1.733, `val` 249, `test` 492; tổng 2.474 ảnh sau khi loại 121 ảnh trùng chéo với DurianLDD).
- Điều kiện sử dụng đạt chuẩn (`reports/replication/data/eligibility.json`): tỉ lệ trùng chéo `4.66%` ($\le 5\%$), lớp nhỏ nhất còn `319` ảnh ($\ge 100$).
- **Bước 2 và 3 (`notebooks/20_replication_run.ipynb`) chưa chạy trên Kaggle.** Đặc tả và kỳ vọng K1 đến K5 đăng ký trước ở [`docs/task-6.2b-replication.md`](../../docs/task-6.2b-replication.md). Cấu hình khóa ở [`configs/replication.yaml`](../../configs/replication.yaml).

Sau khi chạy `20_replication_run.ipynb`, giải nén `replication_outputs.zip` vào thư mục này và bổ sung bảng đánh giá lặp lại K1 đến K5 vào file này.
