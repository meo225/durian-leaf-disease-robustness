# Tài liệu tham khảo cho các phương pháp và công cụ đã dùng

Danh sách này bổ sung cho 33 tài liệu R1 đến R33 trong sheet "Tài liệu tham khảo". Thông tin lấy từ bản ghi DOI hoặc arXiv, trừ mục có dấu †. Cột cuối cho biết trích ở đâu trong báo cáo.

## Dữ liệu

| Mã | Tài liệu | Trích ở |
|---|---|---|
| D1 | T. B. Nguyen-Tat, D. T. Nong. Lightweight deep learning framework and real-world dataset for durian leaf disease detection in smart agriculture. *Displays*, 93, 103451, 2026. https://doi.org/10.1016/j.displa.2026.103451. Dữ liệu: https://www.kaggle.com/datasets/cthng123/durian-leaf-disease-dataset (CC BY 4.0) | Dataset. Cùng bài với R10 |
| D2 | T. N. Thanh, L. X. Nguyen, T. Cap, T. Le. A durian leaf image dataset of common diseases in Vietnam for agricultural diagnosis. *Data in Brief*, 61, 111845, 2025. https://doi.org/10.1016/j.dib.2025.111845. Dữ liệu, bản v4: https://doi.org/10.17632/pxzvksbwnj.4 (CC BY 4.0) | Dataset, dữ liệu ngoài và bộ thứ hai |

Bộ D2 theo mô tả trên Mendeley: chụp tháng 1/2025 ở Bình Phước và Tiền Giang, 2.595 ảnh, 6 lớp, cắt vuông và đưa về 400×400.

## Mô hình và huấn luyện

| Mã | Tài liệu | Trích ở |
|---|---|---|
| R34 | Z. Liu và cộng sự. Swin Transformer: Hierarchical Vision Transformer using Shifted Windows. *ICCV*, 9992–10002, 2021. https://doi.org/10.1109/ICCV48922.2021.00986 | Mô hình tham chiếu |
| R35 | K. He, X. Zhang, S. Ren, J. Sun. Deep Residual Learning for Image Recognition. *CVPR*, 770–778, 2016. https://doi.org/10.1109/CVPR.2016.90 | Baseline ResNet-50 |
| R36 | Z. Liu và cộng sự. A ConvNet for the 2020s. *CVPR*, 11966–11976, 2022. https://doi.org/10.1109/CVPR52688.2022.01167 | Baseline ConvNeXt-Tiny |
| R37 | A. Howard và cộng sự. Searching for MobileNetV3. *ICCV*, 1314–1324, 2019. https://doi.org/10.1109/ICCV.2019.00140 | Baseline MobileNetV3-Small |
| R38 | N. Dalal, B. Triggs. Histograms of Oriented Gradients for Human Detection. *CVPR*, 1, 886–893, 2005. https://doi.org/10.1109/CVPR.2005.177 | Baseline HOG + SVM |
| R39 | C. Cortes, V. Vapnik. Support-vector networks. *Machine Learning*, 20(3), 273–297, 1995. https://doi.org/10.1007/BF00994018 | Baseline HOG + SVM |
| R40 | O. Russakovsky và cộng sự. ImageNet Large Scale Visual Recognition Challenge. *IJCV*, 115(3), 211–252, 2015. https://doi.org/10.1007/s11263-015-0816-y | Trọng số khởi tạo |
| R41 | I. Loshchilov, F. Hutter. Decoupled Weight Decay Regularization. *ICLR*, 2019†. https://arxiv.org/abs/1711.05101 | Optimizer AdamW |

TrivialAugment là R31, ImageNet-C là R7, ImageNet-C-bar và MSD là R33.

## Xử lý ảnh và đặc trưng chất lượng

| Mã | Tài liệu | Trích ở |
|---|---|---|
| R42 | K. Zuiderveld. Contrast Limited Adaptive Histogram Equalization. *Graphics Gems IV*, 474–485, 1994. https://doi.org/10.1016/B978-0-12-336156-1.50061-6 | CLAHE |
| R43 | D. J. Jobson, Z. Rahman, G. A. Woodell. A multiscale retinex for bridging the gap between color images and the human observation of scenes. *IEEE TIP*, 6(7), 965–976, 1997. https://doi.org/10.1109/83.597272 | Multi-scale Retinex |
| R44 | G. Buchsbaum. A spatial processor model for object colour perception. *Journal of the Franklin Institute*, 310(1), 1–26, 1980. https://doi.org/10.1016/0016-0032(80)90058-7 | Cân bằng trắng gray-world |
| R45 | C. Tomasi, R. Manduchi. Bilateral filtering for gray and color images. *ICCV*, 839–846, 1998. https://doi.org/10.1109/ICCV.1998.710815 | Lọc bilateral |
| R46 | A. Buades, B. Coll, J.-M. Morel. A Non-Local Algorithm for Image Denoising. *CVPR*, 2, 60–65, 2005. https://doi.org/10.1109/CVPR.2005.38 | Non-local means |
| R47 | J. Immerkær. Fast Noise Variance Estimation. *Computer Vision and Image Understanding*, 64(2), 300–302, 1996. https://doi.org/10.1006/cviu.1996.0060 | Đặc trưng `noise_sigma` của bộ chọn |
| R48 | A. Mittal, A. K. Moorthy, A. C. Bovik. No-Reference Image Quality Assessment in the Spatial Domain. *IEEE TIP*, 21(12), 4695–4708, 2012. https://doi.org/10.1109/TIP.2012.2214050 | Đặc trưng `mscn_var` (thống kê nền của BRISQUE) |

Gamma, lọc Gauss, lọc trung vị và unsharp mask là kỹ thuật cơ bản, trích giáo trình của môn học.

## Đánh giá và thống kê

| Mã | Tài liệu | Trích ở |
|---|---|---|
| R49 | Q. McNemar. Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika*, 12(2), 153–157, 1947. https://doi.org/10.1007/BF02295996 | So sánh ghép cặp ở 4.2, 4.5 |
| R50 | S. Holm. A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70, 1979† | Hiệu chỉnh nhiều phép thử |
| R51 | B. Efron. Bootstrap Methods: Another Look at the Jackknife. *The Annals of Statistics*, 7(1), 1–26, 1979. https://doi.org/10.1214/aos/1176344552 | Khoảng tin cậy bootstrap |
| R52 | E. B. Wilson. Probable Inference, the Law of Succession, and Statistical Inference. *JASA*, 22(158), 209–212, 1927. https://doi.org/10.1080/01621459.1927.10502953 | Khoảng tin cậy cho recall |
| R53 | C. Guo, G. Pleiss, Y. Sun, K. Q. Weinberger. On Calibration of Modern Neural Networks. *ICML*, 2017†. https://arxiv.org/abs/1706.04599 | ECE |
| R54 | Y. Geifman, R. El-Yaniv. Selective Classification for Deep Neural Networks. *NeurIPS*, 2017†. https://arxiv.org/abs/1705.08500 | Risk-coverage, đề nghị chụp lại |
| R55 | R. R. Selvaraju và cộng sự. Grad-CAM: Visual Explanations from Deep Networks via Gradient-Based Localization. *ICCV*, 618–626, 2017. https://doi.org/10.1109/ICCV.2017.74 | Giải thích dự đoán |
| R56 | A. Chattopadhay, A. Sarkar, P. Howlader, V. N. Balasubramanian. Grad-CAM++: Generalized Gradient-Based Visual Explanations for Deep Convolutional Networks. *WACV*, 839–847, 2018. https://doi.org/10.1109/WACV.2018.00097 | Giải thích dự đoán |

## Phần mềm

| Mã | Tài liệu | Trích ở |
|---|---|---|
| R57 | A. Paszke và cộng sự. PyTorch: An Imperative Style, High-Performance Deep Learning Library. *NeurIPS*, 2019†. https://arxiv.org/abs/1912.01703 | Môi trường |
| R58 | C. Michaelis và cộng sự. Benchmarking Robustness in Object Detection: Autonomous Driving when Winter is Coming. 2019. https://arxiv.org/abs/1907.07484 | Thư viện `imagecorruptions` tạo các họ ImageNet-C |

† Nơi công bố hoặc bản ghi này không tra được qua DOI. Kiểm lại trước khi nộp.
