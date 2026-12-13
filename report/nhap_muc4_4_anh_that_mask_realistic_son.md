# Mục 4.4. Phân tích kết quả trên ảnh thật và mask_realistic

> Bản nháp. Số liệu lấy từ `results/tables/real_images_and_realistic_mask.csv`
> và `results/tables/image2_verification.csv`.

## 4.4.1 Cấu hình chung

Các kết quả dưới đây dùng cùng một bộ giải Gauss–Seidel (GS) trên hệ
phương trình thưa sinh bởi sơ đồ 5 điểm cho phương trình Laplace rời rạc,
khác với các thí nghiệm ở trên ở chỗ ảnh đầu vào gồm hai ảnh chụp thật
256×256 (`image3_real_smooth.png`, `image4_real_edges.png`) và một vết
xước cong thực tế (`mask_realistic.npy`, 389 pixel khuyết). Tham số chung:

| Tham số | Giá trị |
|---|---|
| Dung sai tương đối | `TOL = 1e-4` |
| Số vòng lặp tối đa | `max_iter = 10000` |
| Khởi tạo | `boundary_mean` |
| Điều kiện dừng | `r_rel <= TOL` |
| Thời gian | trung vị của 5 lần chạy |
| PSNR / MSE | chỉ tính trên các pixel có `mask == 1` |

Nguồn hai ảnh thật: *Morning mist on lake* (Rosendahl, Wikimedia Commons
— **Public domain**) và *Red-brick-wall-texture-clean* (MartinThoma,
Wikimedia Commons — **CC0**); URL, ngày tải và quy tắc cắt 256×256 ghi tại
`data/SOURCES.md`.

## 4.4.2 Kết quả trên ảnh thật

| Cấu hình | Số ẩn `n` | Vòng lặp | PSNR (dB) | PSNR baseline (dB) | ΔPSNR (dB) |
|---|---:|---:|---:|---:|---:|
| Ảnh sương mù + vuông 10×10 | 100 | 11 | 54,19 | 51,03 | +3,16 |
| Ảnh gạch + vuông 10×10 | 100 | 25 | 25,63 | 24,61 | +1,02 |
| Ảnh sương mù + mask thật | 389 | 10 | 54,79 | 34,84 | +19,95 |
| Ảnh gạch + mask thật | 389 | 12 | 28,93 | 22,69 | +6,24 |
| Ảnh 1 (tự sinh) + mask thật | 389 | 16 | 57,25 | 11,52 | +45,73 |

1. **Vùng nền mượt được khôi phục xuất sắc.** Cả ảnh thật lẫn ảnh tự sinh
   đều đạt 54–57 dB chỉ sau 10–16 vòng lặp: trong vùng gần như không đổi
   độ sáng, quy tắc trung bình 4 lân cận là xấp xỉ rất tốt nên GS hội tụ
   nhanh và nghiệm gần đúng giá trị thật. Lượng hóa bằng bán kính phổ:
   với `mask_realistic` (389 ẩn) ρ(T_GS) ≈ **0,554**, thấp hơn nhiều so
   với ô vuông 10×10 (ρ = 0,9206) — vết xước mảnh nên mọi ẩn đều kề điểm
   ảnh lành, thông tin lan rất nhanh nên chỉ cần 10 vòng. *(ρ tính trực
   tiếp từ trị riêng của T_GS; `spectral_radius_comparison.csv` chưa có
   dòng `mask_realistic`.)*
2. **Vùng có cạnh rơi mạnh.** Cùng solver, cùng tham số, ảnh gạch chỉ đạt
   25,63 dB (vuông 10×10) và 28,93 dB (mask thật) — thấp hơn 26–29 dB so
   với vùng mượt. So sánh trực tiếp trong `results/restored_images/
   real_edges_square_10x10_compare.png` và `real_edges_realistic_mask_compare.png`.
3. **Cẩn thận khi so sánh hai mask.** PSNR chỉ tính trên pixel của *từng*
   mask — hai mask khác vị trí nên khác tập điểm đo. Số PSNR cao hơn của
   mask thật trên ảnh gạch (28,93 so với 25,63 dB) phản ánh việc vết xước
   nằm ở vùng tương phản thấp hơn, **không** mâu thuẫn với thí nghiệm đổi
   kích thước vùng hỏng ở trên (nơi đổi kích thước tại *cùng* vị trí trên
   *cùng* ảnh 1). Số vòng lặp cũng thay đổi theo nội dung ảnh (11–25 vòng
   với cùng mask vuông 10×10) vì vế phải của hệ và giá trị khởi tạo phụ
   thuộc ảnh, trong khi ma trận hệ chỉ phụ thuộc mask.
4. **Baseline `boundary_mean` thay đổi mạnh theo vùng bị hỏng.** ΔPSNR so
   với baseline trải từ +1,02 đến +45,73 dB: điền một hằng số chỉ tốt khi
   giá trị thật trong vùng hỏng gần đều (nền mượt), và kém khi vùng hỏng
   phủ nhiều điểm tương phản mạnh.

## 4.4.3 Đối chiếu với Ảnh 2

Cùng một cấu hình (mask vuông 10×10, `TOL = 1e-4`, `boundary_mean`), đổi
riêng ảnh đầu vào:

| Ảnh | Đặc điểm | PSNR (dB) |
|---|---|---:|
| `image1_smooth` (tự sinh) | nền mượt, chuyển tiếp nhẹ | 50,85 |
| `image2_edges` (tự sinh) | bàn cờ, tương phản cực đại | **8,61** |
| `image3_real_smooth` (thật) | sương mù, nền mượt | 54,19 |
| `image4_real_edges` (thật) | tường gạch, nhiều cạnh | **25,63** |

Quan sát: với đúng một cấu hình, PSNR rơi từ ~51–54 dB xuống 25,63 dB ở
ảnh thật nhiều cạnh và xuống 8,61 dB ở bàn cờ tự sinh. Hành vi nhất quán
trên **cả hai nguồn dữ liệu** (ảnh chụp thật và ảnh tự sinh): kết quả xấu
không phụ thuộc việc ảnh tải từ đâu hay sinh ra thế nào, mà phụ thuộc
cấu trúc nội dung trong vùng khuyết.

## 4.4.4 Giới hạn mô hình, không phải lỗi thuật toán

Đối chiếu với phần phân tích mô hình ở đầu báo cáo: nghiệm của phương
trình Laplace rời rạc với dữ liệu trên biên là phép nội suy harmonic —
nó **không tạo cực trị mới** bên trong vùng khuyết, nên các cạnh sắc nét
bị san phẳng (làm mờ) một cách có hệ thống.

Song song đó, nghiệm thu được thỏa mãn `r_rel <= TOL` với `e_ref` nhỏ
(1,7e-2 … 1,5e-1, tính cả dòng Ảnh 2). Nghĩa là Gauss–Seidel **đã hội tụ
đến nghiệm của chính mô hình** — khoảng cách PSNR còn lại là khoảng cách
giữa *mô hình Laplace* và *ảnh gốc*, không phải do thuật toán chưa chạy
đủ. Nhận định bão hòa PSNR 51,69 dB ở thí nghiệm đổi dung sai (TN3) cũng
bắt nguồn từ cùng một lý do: siết dung sai thêm nữa không đưa mô hình lại
gần ảnh gốc hơn. Ảnh thật nay cung cấp bằng chứng thực nghiệm bổ sung
cho kết luận đó.

## 4.4.5 Kết luận

- Trên vùng nền mượt, mô hình + GS khôi phục rất tốt (54–57 dB, 10–16
  vòng lặp) — xấp xỉ 4-lân cận là phù hợp.
- Trên vùng nhiều cạnh, PSNR bị giữ lại ở mức thấp (8,61–28,93 dB) bất
  kể nguồn dữ liệu — đây là **giới hạn bản chất của mô hình Laplace**
  (nội suy harmonic làm mờ cạnh), không phải lỗi của Gauss–Seidel.
- Đối chiếu với Ảnh 2 xác nhận hành vi nhất quán giữa ảnh tự sinh và ảnh
  thật.
- Hướng mở rộng để vượt giới hạn này (SOR, CG, mô hình có thành phần
  đứt gãy/váy cạnh) đặt ở mục kết luận chung của báo cáo.
