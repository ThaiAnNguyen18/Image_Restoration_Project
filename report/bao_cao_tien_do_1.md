# Báo cáo tiến độ 1 — Tuần 3

**Người thực hiện:** Giáp
**Nhánh làm việc:** `zap`
**Thời điểm:** Tuần 3

## 1. Đã hoàn thành

- Đồng bộ nhánh `zap` với `main` (commit `a5adc46`), bao gồm dữ liệu ảnh
  thật và mask thực tế từ công việc của Sơn.
- Dựng môi trường chạy chuẩn: Python 3.12 + `.venv`, cài đầy đủ thư viện
  theo `requirements.txt` và bổ sung `pytest`.
- Chạy kiểm thử: `python -m tests.test_2x2` cho kết quả
  `ALL TESTS PASSED!` sau 16 vòng lặp, `MSE_mask = 216,8403`,
  `PSNR = 24,77 dB`; toàn bộ `pytest -q tests/` đều đạt.
- Chạy lại toàn bộ notebook trên một nhánh review riêng để kiểm chứng
  kết quả thực nghiệm của nhóm, không ảnh hưởng nhánh `zap`.
- Hoàn thành bản nháp Mục 4 (phân tích TN1 và TN3).

## 2. Kết quả chính

TN1 (ảnh 1, `TOL = 1e-4`, khởi tạo `boundary_mean`):

| Mask | Vòng lặp | PSNR (dB) | PSNR baseline (dB) | `e_ref` |
|---|---|---|---|---|
| 2×50 | 13 | 58,19 | 30,57 | 0,014 |
| 10×10 | 42 | 50,85 | 25,75 | 0,138 |
| 30×30 | 186 | 34,36 | 16,80 | 1,001 |

TN3 (mask 10×10):

| Dung sai | Vòng lặp | PSNR (dB) |
|---|---|---|
| 1e-2 | 7 | 38,16 |
| 1e-3 | 20 | 47,45 |
| 1e-4 | 42 | 50,85 |
| 1e-5 | 70 | 51,60 |

Kiểm chứng ngưỡng vòng lặp: mask 30×30 ở `TOL = 1e-5` hội tụ sau 342
vòng, `r_rel = 9,977e-6`. Chạy trực tiếp với `max_iter = 1000` vẫn cho
`converged = True`, tức ngưỡng 1000 **đủ dùng** (34,2% ngân sách).

Kết quả chạy lại trùng khớp với số liệu nhóm đã có; chỉ thời gian đo
thay đổi theo máy.

## 3. Vấn đề phát hiện

- `e_ref` ở cấu hình 30×30 xấp xỉ 1,0 mức xám dù `r_rel` chỉ cỡ 1e-4.
  Cần nêu rõ trong báo cáo rằng phần dư nhỏ không đồng nghĩa sai số
  nghiệm nhỏ.
- PSNR ở TN3 bão hoà quanh 51,69 dB, là giới hạn của mô hình chứ không
  phải của solver. Cần tránh diễn giải "dung sai càng nhỏ càng tốt".
- Baseline `boundary_mean` chỉ là phép điền hằng số, không phải thuật
  toán đối chứng ngang hàng; khi viết cần giữ đúng mức phát biểu.
- `requirements.txt` chưa pin phiên bản và thiếu `pytest`.

## 4. Kế hoạch Tuần 4

- Ghép Mục 4 đã duyệt vào báo cáo tổng, thống nhất số liệu với các mục
  khác của nhóm.
- Bổ sung `pytest` và pin phiên bản vào `requirements.txt` (nếu được
  giao).
- Rà soát lại toàn bộ checklist trước khi xuất số liệu chính thức.
- Phối hợp review các PR còn mở trước khi chốt báo cáo.