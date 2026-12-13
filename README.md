# Khôi Phục Vùng Ảnh Grayscale Bị Khuyết (Phương Pháp Số)

Dự án học phần **Phương pháp tính (INT3102)** — Nhóm 4 sinh viên: **An (Nhóm trưởng), Giáp, Sơn, Hiếu**.

## 1. Giới thiệu & Phạm vi thực nghiệm
Mô hình hóa bài toán khôi phục vùng ảnh xám $256 \times 256$ bị khuyết bằng quy tắc trung bình cộng 4 pixel lân cận (phương trình Laplace rời rạc 5 điểm) thành hệ phương trình tuyến tính thưa $Ax = b$ ở định dạng CSR, tự cài đặt bộ giải lặp **Gauss–Seidel** và khảo sát thực nghiệm theo các kịch bản:
- **TN1:** Ảnh hưởng của hình dạng & kích thước vùng khuyết (`scratch_2x50`, `square_10x10`, `square_30x30`) và đối chiếu bán kính phổ $\rho(T_{GS})$, số điều kiện $\kappa_\infty(A)$.
- **TN2:** Ảnh hưởng của vector khởi tạo $x^{(0)}$ (`zero`, `random` với `seed=42`, `boundary_mean`).
- **TN3:** Ảnh hưởng của ngưỡng dừng `TOL` ($\{10^{-2}, 10^{-3}, 10^{-4}, 10^{-5}\}$) và trần chất lượng của mô hình.
- **Mở rộng & Đối chứng:** Kiểm chứng trên ảnh tổng hợp nhiều cạnh (`image2_edges.png`), 2 ảnh chụp thật (`image3_real_smooth.png`, `image4_real_edges.png`), mặt nạ vết xước thực tế (`mask_realistic.npy`) và so sánh với phương pháp cơ sở (điền trung bình biên).

## 2. Cấu trúc thư mục chính
- `src/`: 5 module lõi (`image_processing.py`, `mask.py`, `laplace_model.py`, `gauss_seidel.py`, `evaluation.py`).
- `tests/`: 4 bộ kiểm thử tự động từ bài giải tay $2\times 2$ đến kiểm thử tích hợp ảnh thật $256\times 256$.
- `data/`: Ảnh gốc (`original/`), mặt nạ cố định (`masks/`) và thông tin nguồn/giấy phép (`SOURCES.md`).
- `scripts/`: Script tạo dữ liệu tổng hợp, tiền xử lý ảnh thật và tính chỉ số lý thuyết bổ trợ.
- `experiments/experiments.ipynb`: Notebook tái lập toàn bộ thực nghiệm, bảng CSV và đồ thị.
- `results/`: Kết quả xuất ra gồm `tables/` (CSV), `plots/` (đồ thị) và `restored_images/` (ảnh đối chiếu).

## 3. Quy ước dùng chung
- **Mask:** `0` = pixel đã biết (nguyên vẹn), `1` = pixel bị khuyết (ẩn số).
- **Ảnh tính toán:** `float64` miền `[0.0, 255.0]`; chỉ ép kiểu `uint8` khi lưu/hiển thị.
- **Thứ tự ẩn số:** Dùng duy nhất `unknown_pixels = np.argwhere(mask == 1)` từ `build_system`.
- **Chỉ số chất lượng:** `MSE` và `PSNR` chỉ tính trên tập pixel bị khuyết (`mask == 1`).

## 4. Cài đặt môi trường

    python -m venv .venv
    # Windows (Git Bash):
    source .venv/Scripts/activate
    # Windows (PowerShell):
    .\.venv\Scripts\Activate.ps1

    pip install -r requirements.txt

## 5. Chạy toàn bộ 4 bộ kiểm thử tự động
Chạy từ thư mục gốc dự án:

    python -m tests.test_2x2
    python -m tests.test_gauss_seidel
    python -m tests.test_image_mask
    python -m tests.test_integration_real_256

## 6. Tái lập toàn bộ thực nghiệm và chỉ số lý thuyết
Mở Jupyter Notebook và chọn **Kernel -> Restart & Run All**:

    jupyter notebook experiments/experiments.ipynb

Chạy script kiểm chứng chỉ số lý thuyết ($\rho(T_{GS})$, $\|A^{-1}\|_\infty$, $\kappa_\infty(A)$, fill-in, thời gian `spsolve`):

    python -m scripts.verify_theory_metrics
