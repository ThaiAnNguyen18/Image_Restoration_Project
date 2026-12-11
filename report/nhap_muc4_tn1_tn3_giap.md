# Mục 4. Phân tích kết quả thực nghiệm TN1 và TN3

> Bản thảo Mục 4. Số liệu lấy từ `results/tables/TN1_summary.csv`,
> `results/tables/TN3_summary.csv` và `results/tables/spectral_radius_comparison.csv`
> sau khi chạy lại notebook.

## 4.1. Cấu hình chung

Hai thí nghiệm dưới đây dùng cùng một bộ giải Gauss–Seidel (GS) trên hệ
phương trình thưa sinh bởi sơ đồ 5 điểm cho phương trình Laplace rời rạc,
với ảnh đầu vào là `image1_smooth.png` (256×256). Các tham số chung:

| Tham số | Giá trị |
|---|---|
| Dung sai tương đối | `TOL = 1e-4` |
| Số vòng lặp tối đa | `max_iter = 10000` |
| Khởi tạo | `boundary_mean` |
| Điều kiện dừng | `r_rel <= TOL` |
| Thời gian | trung vị của 5 lần chạy |

Thí nghiệm TN1 thay đổi kích thước vùng hỏng (số ẩn của hệ), giữ nguyên
dung sai. Thí nghiệm TN3 thay đổi dung sai, giữ nguyên vùng hỏng hình
vuông 10×10. Cách tách biến này cho phép quy ảnh hưởng của từng yếu tố
về đúng một tham số.

## 4.2. TN1 — Ảnh hưởng của kích thước vùng hỏng

| Mask | Số ẩn `n` | Vòng lặp | Thời gian (ms) | `r_rel` | `e_ref` | PSNR (dB) | PSNR baseline (dB) | ΔPSNR (dB) |
|---|---|---|---|---|---|---|---|---|
| 2×50 | 100 | 13 | 1,56 | 7,54e-5 | 0,014 | 58,19 | 30,57 | +27,62 |
| 10×10 | 100 | 42 | 6,00 | 9,88e-5 | 0,138 | 50,85 | 25,75 | +25,10 |
| 30×30 | 900 | 186 | 240,3 | 9,97e-5 | 1,001 | 34,36 | 16,80 | +17,55 |

Ba quan sát chính:

1. **Số vòng lặp tăng chậm hơn số ẩn.** Từ 10×10 lên 30×30, số ẩn tăng
   9 lần nhưng số vòng lặp chỉ tăng 4,4 lần (42 → 186). Xu hướng này phù
   hợp với việc bán kính phổ của ma trận lặp tiến dần về 1 khi miền tính
   toán lớn lên: miền càng rộng thì thông tin từ biên càng lâu lan tới
   tâm, nên GS cần nhiều bước lặp hơn để san phẳng nghiệm. So sánh 2×50
   với 10×10 (cùng 100 ẩn nhưng 13 so với 42 vòng) cho thấy hình dạng
   vùng hỏng quan trọng không kém kích thước: vùng dài và mảnh hội tụ
   nhanh hơn vùng vuông cùng diện tích.

2. **Chất lượng ảnh giảm khi vùng hỏng lớn.** PSNR giảm từ 58,19 dB
   xuống 34,36 dB. Nguyên nhân là số điểm phải nội suy tăng, trong khi
   thông tin biên không tăng tương ứng; `e_ref` (sai số so với nghiệm
   tham chiếu) tăng từ 0,014 lên 1,001, tức khoảng một mức xám.

3. **GS vượt baseline rất xa, nhưng cần đọc con số này đúng.** Baseline
   `boundary_mean` chỉ điền giá trị trung bình biên vào mọi điểm chưa
   biết, không có bước lặp nào. Vì vậy ΔPSNR 17–28 dB không phải bằng
   chứng "GS thắng một thuật toán khác", mà là bằng chứng "lặp có ý
   nghĩa hơn điền hằng số". Khi viết báo cáo cần giữ đúng mức phát biểu
   này.

## 4.3. Bán kính phổ và tốc độ hội tụ

Với vùng khuyết dạng lưới chữ nhật $m_1 \times m_2$ và điều kiện biên
Dirichlet, bán kính phổ của ma trận lặp Gauss–Seidel là

$$\rho(T_{GS}) =
\left[\frac{1}{2}\left(\cos\frac{\pi}{m_1+1}
+ \cos\frac{\pi}{m_2+1}\right)\right]^2,$$

rút gọn thành $\rho(T_{GS}) = \cos^2\left(\frac{\pi}{m+1}\right)$ cho lưới
vuông $m \times m$. Bán kính phổ càng gần 1 thì hội tụ càng chậm.

| Mask | Lưới | Vòng lặp @1e-5 | Vòng lặp @1e-10 | ρ lý thuyết | ρ thực nghiệm (10 bước cuối) | Lệch tương đối | Vòng/decade lý thuyết | Vòng/decade thực nghiệm |
|---|---|---|---|---|---|---|---|---|
| 2×50 | 2×50 | 17 | 38 | 0,561078 | 0,581492 | 3,638% | 3,984 | 4,247 |
| 10×10 | 10×10 | 70 | 209 | 0,920627 | 0,920627 | 0,000006% | 27,842 | 27,842 |
| 30×30 | 30×30 | 342 | 1459 | 0,989765 | 0,989765 | 0,000006% | 223,818 | 223,816 |

Ba nhận xét:

1. Với hai mask vuông, bán kính phổ thực nghiệm trùng khớp lý thuyết tới
   sai lệch tương đối cỡ $6 \times 10^{-6}\%$. Đây là bằng chứng định lượng
   rằng bộ giải Gauss–Seidel cài đặt đúng và đang hội tụ theo đúng tốc độ
   tiệm cận của ma trận lặp.
2. Mask 2×50 lệch khoảng 3,6%. Nguyên nhân là vết xước chỉ cần 38 vòng để
   đạt `TOL = 1e-10`, chưa đủ dài để pha quá độ tắt hẳn trước khi bước vào
   vùng tiệm cận đơn trị; vì vậy tỉ số phần dư cuối chưa tiến sát bán kính
   phổ lý thuyết.
3. Số vòng trên mỗi decade tăng từ 27,84 (10×10) lên 223,82 (30×30), tức
   khoảng 8 lần. Điều này giải thích vì sao vùng khuyết lớn hơn hội tụ chậm
   hơn rõ rệt: thông tin từ biên cần nhiều vòng hơn để lan tới tâm vùng
   khuyết. Số vòng thực đo tại `TOL = 1e-4` chỉ tăng 4,4 lần (42 → 186) vì
   còn chịu ảnh hưởng của hằng số và pha quá độ, chưa phải tốc độ tiệm cận.

## 4.4. Kiểm chứng cấu hình 30×30 ở `TOL = 1e-5`

| Mask | Vòng lặp | `r_rel` | `e_ref` | `converged` | Thời gian (ms) |
|---|---|---|---|---|---|
| 30×30 @ 1e-5 | 342 | 9,98e-6 | 0,155 | True | 1071 |

Kết quả này xác nhận ba điều.

Thứ nhất, cấu hình khó nhất trong kế hoạch vẫn hội tụ trong ngân sách
vòng lặp nhỏ. Chạy riêng cùng cấu hình với `max_iter = 1000` cho kết quả
`converged = True`, 342 vòng, `r_rel = 9,977e-6`, tức chỉ dùng 34,2%
ngân sách. Như vậy `max_iter = 1000` **đã đủ** cho yêu cầu hội tụ, còn
`max_iter = 10000` là dư rất nhiều (3,4%).

Thứ hai, `e_ref` giảm từ 1,001 xuống 0,155 khi siết dung sai ba bậc, tức
sai số so với nghiệm tham chiếu giảm theo, dù chậm hơn tốc độ giảm của
`r_rel`.

Thứ ba, thời gian chạy đo được dao động giữa các lần (402–1071 ms) do
tải máy, nên chỉ nên so sánh tương đối giữa các cấu hình trên cùng một
lần đo.

## 4.5. TN3 — Ảnh hưởng của dung sai

| Dung sai | Vòng lặp | `r_rel` | PSNR (dB) | PSNR tham chiếu (dB) |
|---|---|---|---|---|
| 1e-2 | 7 | 8,60e-3 | 38,16 | 51,69 |
| 1e-3 | 20 | 9,81e-4 | 47,45 | 51,69 |
| 1e-4 | 42 | 9,88e-5 | 50,85 | 51,69 |
| 1e-5 | 70 | 9,75e-6 | 51,60 | 51,69 |

Nhận xét:

1. Số vòng lặp tăng gần tuyến tính theo số bậc dung sai được siết
   (7 → 20 → 42 → 70). Đây là hành vi điển hình của GS: để giảm phần dư
   thêm một bậc độ lớn cần thêm một lượng vòng lặp xấp xỉ hằng số, phù
   hợp với tốc độ hội tụ hình học của phương pháp.

2. PSNR tăng nhanh ở hai mức dung sai đầu (38,16 → 47,45 dB) rồi chững
   lại (50,85 → 51,60 dB). Đường PSNR tiến sát giá trị tham chiếu
   51,69 dB, là PSNR của nghiệm hệ phương trình đầy đủ giải bằng phương
   pháp trực tiếp.
   Cụ thể, $MSE_{mask}$ giảm từ 0,5346 xuống 0,4497 khi siết `TOL` từ
   $10^{-4}$ xuống $10^{-5}$, nhưng không thể xuống dưới $MSE_{ref} = 0,4410$
   của nghiệm mô hình; tương ứng PSNR bị chặn trên bởi 51,69 dB.

3. Điểm chững này không phải lỗi của GS mà là **giới hạn của mô hình**:
   nghiệm đúng của hệ Laplace rời rạc vốn đã khác ảnh gốc, nên dù siết
   dung sai tới 0, PSNR cũng không vượt 51,69 dB. Kết luận đúng là
   "GS tiến tới nghiệm mô hình", không phải "dung sai càng nhỏ ảnh càng
   đẹp mãi".

## 4.6. Ghi chú về khả năng tái lập

Toàn bộ notebook được chạy lại độc lập trên một nhánh review riêng,
với notebook được chạy lại từ đầu.
Các cột `iterations`, `converged`, `r_rel`, `e_ref`, `mse_mask`, `psnr_mask_db`
và các giá trị baseline trùng khớp tới chữ số có nghĩa; chỉ cột thời
gian `median_time_s` thay đổi (ví dụ 30×30: 0,24 s so với 0,58 s). Điều
này cho thấy kết quả số học của solver là tất định, không phụ thuộc môi
trường chạy, còn thời gian đo chỉ mang ý nghĩa tương đối giữa các cấu
hình trên cùng một máy.

## 4.7. Kết luận

- Số vòng lặp của GS tăng theo kích thước vùng hỏng và theo độ siết
  dung sai, đúng như dự đoán từ phổ của ma trận lặp.
- Chất lượng khôi phục giảm khi vùng hỏng lớn, và bị chặn trên bởi chất
  lượng nghiệm mô hình chứ không bởi dung sai.
- Phần dư tương đối nhỏ không đồng nghĩa sai số nghiệm nhỏ: ở 30×30 với
  `TOL = 1e-4`, `r_rel` cỡ 1e-4 nhưng `e_ref` xấp xỉ 1,0 mức xám.
- Cấu hình 30×30 @ `TOL = 1e-5` hội tụ sau 342 vòng, thấp hơn nhiều so
  với `max_iter = 10000`.