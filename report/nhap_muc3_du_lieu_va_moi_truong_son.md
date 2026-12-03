# BẢN NHÁP MỤC 3: DỮ LIỆU, KIỂM TRA NHẬP LIỆU & MÔI TRƯỜNG THỰC NGHIỆM
**Người thực hiện: Sơn (Dữ liệu & Môi trường thực nghiệm)**

---

## 3.1. Dữ liệu đầu vào

Toàn bộ thực nghiệm dùng **4 ảnh grayscale $256 \times 256$** và **4 mask cố định** cùng shape $(256, 256)$, đều được sinh/tải bằng script trong `scripts/` để đảm bảo tái lập được.

**Bảng 3.1a — 4 ảnh đầu vào (`data/original/`)**

| File | Loại | Nguồn / license | Đặc điểm đã kiểm chứng |
| :--- | :--- | :--- | :--- |
| `image1_smooth.png` | Tự sinh | `scripts/generate_data.py` (`make_smooth_image`: hàm $\sin \cdot \cos$) | Nền mượt: $\max\|\Delta\| < 10$ giữa các pixel lân cận |
| `image2_edges.png` | Tự sinh | `scripts/generate_data.py` (`make_edges_image`: bàn cờ 16 px + hình học) | Nhiều cạnh: $\geq 500$ pixel có $\|\Delta\| > 50$ |
| `image3_real_smooth.png` | **Ảnh thật** | Wikimedia Commons — *Morning mist on lake* (Rosendahl), **Public domain** | Ảnh gốc 1280×960; cắt cửa sổ $(0, 136)$; chỉ số `edge>50` = **0** |
| `image4_real_edges.png` | **Ảnh thật** | Wikimedia Commons — *Red-brick-wall-texture-clean* (MartinThoma), **CC0** | Ảnh gốc 2560×1920; cắt cửa sổ $(1000, 984)$; chỉ số `edge>50` = **480** |

*Chỉ số `edge>50` (hàm `_edge_count` trong `test_real_images`): với mỗi chiều của ảnh, lấy sai phân $|\Delta|$, lấy cực đại dọc theo trục đầu của mảng sai phân, đếm số vị trí vượt 50 rồi cộng kết quả hai chiều — càng lớn thì ảnh càng nhiều chi tiết cạnh.*

**Bảng 3.1b — 4 mask cố định (`data/masks/`)**

| File | Hình dạng | Số pixel khuyết $n$ | Dùng trong |
| :--- | :--- | :--- | :--- |
| `mask_scratch_2x50.npy` | Vết xước $2 \times 50$ tại $(127, 103)$ | 100 | TN1 |
| `mask_sq_10x10.npy` | Vuông $10 \times 10$ tại $(123, 123)$ | 100 | TN1, TN2, TN3, kiểm chứng Ảnh 2 |
| `mask_sq_30x30.npy` | Vuông $30 \times 30$ tại $(113, 113)$ | 900 | TN1, TN3 |
| `mask_realistic.npy` | Vết xước cong (cung $200^\circ \to 340^\circ$, dày 2 px) | 389 | Demo mô phỏng thực tế |

**Quy ước dữ liệu:**
1. **Mask:** `0` = pixel đã biết, `1` = pixel bị khuyết, `dtype uint8`, mọi pixel khuyết **cách mép ảnh ≥ 1 pixel** (vi phạm sẽ bị `build_system` từ chối bằng `ValueError`).
2. **Ảnh:** tính toán trên `float64` miền $[0.0, 255.0]$; chỉ ép `uint8` khi lưu PNG (`save_image`: clip → làm tròn → `uint8`).
3. **Cố định tái lập:** 2 ảnh tự sinh + 3 mask cố định sinh bằng `scripts/generate_data.py`; 2 ảnh thật tải và cắt bằng `scripts/prepare_real_images.py` (quy tắc cắt deterministic: cửa sổ 256×256, bước 8 px, chọn extremum số pixel $\|\Delta\| > 50$, hòa bằng lấy cửa sổ trái-trên). Nguồn, license và ngày tải ghi tại `data/SOURCES.md`.

---

## 3.2. Kiểm tra nhập liệu và kiểu số

Mọi hàm công khai trong `src/` đều tự kiểm tra đầu vào và ném `ValueError` với thông báo mô tả đúng lỗi, cụ thể:

| File | Chốt chặn `ValueError` |
| :--- | :--- |
| `src/laplace_model.py` | `image`/`mask` phải là mảng 2 chiều và cùng kích thước; mask chỉ chứa 0/1; mask không được có pixel khuyết chạm mép ngoài cùng; mask phải có ít nhất 1 pixel khuyết ($n > 0$); `unknown_pixels` không rỗng; nghiệm biên phải tồn tại pixel đã biết kề bên; loại khởi tạo hợp lệ |
| `src/gauss_seidel.py` | Ma trận $A$ vuông và tương thích với $b$; `tol > 0` và `max_iter > 0`; phần tử đường chéo chính của $A$ khác 0; `len(x0)` khớp số ẩn $n$ |
| `src/evaluation.py` | $A$ vuông 2 chiều, $b$/$x$ mảng 1 chiều; `eps > 0`; `x` và `x_ref` cùng độ dài; `original`/`restored`/`mask` cùng kích thước; mask chỉ 0/1 và phải có pixel khuyết; `repeats ≥ 1` |
| `src/image_processing.py` | Ảnh đọc vào phải là mảng 2 chiều grayscale; `image.shape` khớp `mask.shape`; `len(unknown_pixels)` khớp `len(x)` |
| `src/mask.py` | Mask tạo ra phải nằm trọn trong ảnh (vị trí + kích thước không vượt mép) |

**Quy ước kiểu số:**
- `load_grayscale`: đọc PNG → mảng 2D `float64` miền $[0, 255]$ (từ chối ảnh không phải 2 chiều).
- `restore_pixels`: luôn tạo bản sao `float64` trước khi điền nghiệm — **không ghi đè ảnh gốc**; ép `float64` giữ nguyên phần thập phân (không cắt thành `uint8` sớm).
- `save_image`: `clip [0, 255]` → `round` → `uint8` → PNG mode `L`.

---

## 3.3. Quy ước tính toán và đo lặp

1. **Thứ tự pixel khuyết:** `unknown_pixels = np.argwhere(mask == 1)` (duyệt tăng dần theo dòng) — thứ tự này thống nhất giữa `build_system`, nghiệm $x$ và `restore_pixels`.
2. **Phạm vi đánh giá:** chỉ tính $MSE_{mask}$ và $PSNR_{mask}$ trên vùng `mask == 1`, trực tiếp trên mảng `float64` **trước** khi ép `uint8` (`src/evaluation.py`).
3. **Đo thời gian:** `time.perf_counter()` chỉ bọc riêng hàm `gauss_seidel`, chạy `repeats = 5` lần trên cùng dữ liệu và lấy **trung vị** (`median_time`).
4. **Khởi tạo ngẫu nhiên:** cố định `seed = 42` (`make_initial_guess`) để tái lập được.
5. **Tiêu dừng:** dừng khi $r_{rel} \leq tol$ (mặc định của bộ giải $10^{-6}$; các TN dùng $TOL = 10^{-4}$) hoặc chạm `max_iter = 10000`.

> ⚠️ *Mục 3.3 chưa thấy tài liệu nào trong nhóm định nghĩa — cần đối chiếu outline với An trước khi chốt.*

---

## 3.4. Thông số môi trường

**Bảng 3.4 — Thông số máy chạy thực nghiệm (ghi nhận ngày 2026-12-03):**

| Hạng mục | Thông số |
| :--- | :--- |
| Hệ điều hành | Windows 11 (build 26200), AMD64 |
| CPU | Intel Core Ultra 5 225H — 14 nhân / 14 luồng |
| RAM | 31.5 GB |
| Python | 3.14.3 (`.venv` của dự án) |
| NumPy / SciPy | 2.5.5 / 1.18.1 |
| Pillow / Matplotlib | 13.0.0 / 3.11.2 |

**Ghi chú đối chiếu:** Bảng Tuần 2 (`report/bang_thiet_ke_thuc_nghiem.md` §5) ghi Python 3.12.10, CPU 16 luồng, RAM 15.69 GB — **khác** số liệu đo được ở trên (máy ghi nhận Tuần 2 không phải máy hiện tại). Theo ghi chú sẵn có của bảng Tuần 2, nhóm cần **chốt lại bảng môi trường khi chạy số liệu chính thức** (dự kiến Tuần 4) và cập nhật thống nhất vào báo cáo.
