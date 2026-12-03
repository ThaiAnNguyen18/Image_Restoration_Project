# NGUỒN DỮ LIỆU (SOURCES)

## 1. Ảnh gốc (`data/original/`)

| File | Nguồn | Ngày tạo | Thông số |
| :--- | :--- | :--- | :--- |
| `image1_smooth.png` | **Tự sinh** bởi `scripts/generate_data.py` (hàm `make_smooth_image`: hàm `127.5 * (1 + sin(2πX/160) * cos(2πY/160))`) | 2026-11-26 | 256×256, grayscale, PNG 8-bit |
| `image2_edges.png` | **Tự sinh** bởi `scripts/generate_data.py` (hàm `make_edges_image`: bàn cờ 16 px + hình chữ nhật/vòng tròn rỗng + đường chéo) | 2026-11-26 | 256×256, grayscale, PNG 8-bit |
| `image3_real_smooth.png` | **Ảnh thật** — [Morning mist on lake.jpg](https://commons.wikimedia.org/wiki/File:Morning_mist_on_lake.jpg) (tác giả Rosendahl, Wikimedia Commons) | 2026-12-03 (ngày tải & cắt) | 256×256, grayscale, PNG 8-bit; ảnh gốc 1280×960 px; cắt cửa sổ (row=0, col=136), `edge>50` = 0 |
| `image4_real_edges.png` | **Ảnh thật** — [Red-brick-wall-texture-clean.jpg](https://commons.wikimedia.org/wiki/File:Red-brick-wall-texture-clean.jpg) (tác giả MartinThoma, Wikimedia Commons) | 2026-12-03 (ngày tải & cắt) | 256×256, grayscale, PNG 8-bit; ảnh gốc 2560×1920 px; cắt cửa sổ (row=1000, col=984), `edge>50` = 480 |

- 2 ảnh tự sinh (`image1`, `image2`) **không lấy từ tài nguyên bên thứ ba** → không có giới hạn bản quyền; 2 ảnh thật (`image3`, `image4`) có nguồn & license ghi rõ ở ngay bên dưới.
- Ảnh 1 dùng cho TN1/TN2/TN3 (nền mượt); ảnh 2 dùng cho phần validation (nhiều cạnh sắc nét).
- Chạy lại script là tái tạo đúng 2 file trên: `.venv/Scripts/python.exe scripts/generate_data.py`.

**2 ảnh thật (Nhánh B — bổ sung ngày 2026-12-03):**

- `image3_real_smooth.png`: [Morning mist on lake.jpg](https://commons.wikimedia.org/wiki/File:Morning_mist_on_lake.jpg) — tác giả Rosendahl (Wikimedia Commons), license **Public domain** (không bắt buộc ghi công); tải ngày 2026-12-03; ảnh gốc 1280×960 px.
- `image4_real_edges.png`: [Red-brick-wall-texture-clean.jpg](https://commons.wikimedia.org/wiki/File:Red-brick-wall-texture-clean.jpg) — tác giả MartinThoma (Wikimedia Commons), license **CC0** (không bắt buộc ghi công); tải ngày 2026-12-03; ảnh gốc 2560×1920 px.
- Quy tắc cắt tái lập (deterministic): chuyển grayscale → duyệt cửa sổ 256×256 với bước 8 px → chọn cửa sổ có số pixel nhảy |Δ| > 50 cực trị **min** (ảnh mượt) / **max** (ảnh nhiều cạnh), hòa bằng thì lấy cửa sổ trái-trên cùng. Thực hiện bởi `scripts/prepare_real_images.py`.
- Đối chiếu với test `test_real_images`: chỉ số `edge>50` = **0** (ảnh mượt) và **480** (ảnh nhiều cạnh) — với mỗi chiều, lấy sai phân |Δ|, lấy cực đại dọc trục đầu rồi đếm phần tử vượt 50, cộng cả hai chiều (hàm `_edge_count`). Chạy lại: `.venv/Scripts/python.exe scripts/prepare_real_images.py`.

## 2. Mask cố định (`data/masks/`)

| File | Hình dạng | Tọa độ gốc (row, col) | Số pixel khuyết | Dạng |
| :--- | :--- | :--- | :--- | :--- |
| `mask_scratch_2x50.npy` | Vết xước 2×50 | (127, 103) | 100 | `.npy`, `uint8` 0/1, shape (256, 256) |
| `mask_sq_10x10.npy` | Vuông 10×10 | (123, 123) | 100 | `.npy`, `uint8` 0/1, shape (256, 256) |
| `mask_sq_30x30.npy` | Vuông 30×30 | (113, 113) | 900 | `.npy`, `uint8` 0/1, shape (256, 256) |
| `mask_realistic.npy` | Vết xước cong (cung tròn, dày 2 px) | cung trong hộp (40, 60)–(210, 230), góc 200°→340° | 389 | `.npy`, `uint8` 0/1, shape (256, 256) |

- Quy ước: `0` = pixel đã biết, `1` = pixel bị khuyết; cả 4 mask đều nằm trong ảnh 256×256 và cách mép ≥ 1 pixel (3 mask đầu căn giữa).
- Sinh cố định bởi `scripts/generate_data.py` (3 mask đầu dùng `create_scratch_mask` / `create_square_mask` từ `src/mask.py`; `mask_realistic` vẽ bằng `ImageDraw.arc` ngay trong script), **lưu trước khi chạy thí nghiệm** (bảng thiết kế TN1, quy ước "cố định tái lập").
- 3 mask cố định phục vụ **TN1** (ảnh hưởng hình dạng & kích thước vùng khuyết); `mask_realistic` mô phỏng vết xước cong thực tế cho demo.

## 3. Ghi chú phát triển sau (Nhánh B)

- Hiện tại (nhánh A) dùng ảnh **tự sinh** để đảm bảo tái lập được và không ràng buộc bản quyền.
- **Nhánh B — đã thực hiện ngày 2026-12-03:** đã bổ sung 2 ảnh thật từ Wikimedia Commons vào mục 1 (URL nguồn, license, ngày tải, quy tắc cắt đúng 256×256): `image3_real_smooth.png` (Public domain) và `image4_real_edges.png` (CC0).
