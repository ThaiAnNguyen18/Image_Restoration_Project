# BẢN NHÁP MỤC 2.1: MÔ HÌNH HÓA TOÁN HỌC BÀI TOÁN KHÔI PHỤC ẢNH
**Người thực hiện: An (Nhóm trưởng — Mô hình & Tích hợp)**
*(Phần này ghép trực tiếp phía trước `nhap_muc2_thuat_toan_giap.md` để hoàn thiện Mục 2 của báo cáo).*

---

## 2.1. Mô hình hóa bài toán khôi phục ảnh thành hệ phương trình tuyến tính thưa $Ax = b$

### 1. Biểu diễn miền ảnh và vùng khuyết
Xét ảnh grayscale kích thước $H \times W$ (trong thực nghiệm chuẩn là $256 \times 256$), biểu diễn dưới dạng ma trận cường độ sáng $U \in [0.0, 255.0]^{H \times W}$, với $u(i,j)$ là mức xám tại hàng $i$, cột $j$. Vùng bị khuyết dữ liệu được mô tả bởi mặt nạ nhị phân $M \in \{0, 1\}^{H \times W}$:

$$\Omega = \{ (i, j) \mid M(i, j) = 1 \}, \qquad \Omega^c = \{ (i, j) \mid M(i, j) = 0 \}$$

Đặt $n = |\Omega|$ là tổng số pixel cần khôi phục. Trong phạm vi mô hình điều kiện biên Dirichlet của dự án, vùng khuyết $\Omega$ nằm hoàn toàn bên trong khung ảnh (không chạm mép ngoài $i \in \{0, H-1\}$ hoặc $j \in \{0, W-1\}$), do đó mọi pixel khuyết $(i, j) \in \Omega$ đều có đủ 4 pixel lân cận trực tiếp:

$$\mathcal{N}(i, j) = \{ (i-1, j),\; (i+1, j),\; (i, j-1),\; (i, j+1) \}$$

---

### 2. Rời rạc hóa phương trình Laplace 5 điểm (5-point stencil)
Tại mỗi pixel khuyết $(i, j) \in \Omega$, yêu cầu độ sáng bằng trung bình cộng 4 pixel lân cận trực tiếp tương đương với phương trình Laplace rời rạc $\Delta_h u(i, j) = 0$:

$$u(i, j) = \frac{u(i-1, j) + u(i+1, j) + u(i, j-1) + u(i, j+1)}{4}$$

Quy đồng mẫu số và chuyển toàn bộ các ẩn số về vế trái, các giá trị biên đã biết về vế phải, ta thu được phương trình tuyến tính tại $(i, j)$:

$$4u(i, j) - \sum_{(p, q) \in \mathcal{N}(i, j) \cap \Omega} u(p, q) = \sum_{(p, q) \in \mathcal{N}(i, j) \cap \Omega^c} u(p, q)$$

---

### 3. Đánh chỉ số ẩn số (`unknown_pixels`) và lắp ráp hệ $Ax = b$
Để chuyển tập phương trình trên lưới 2 chiều thành hệ phương trình đại số tuyến tính $Ax = b$ với $A \in \mathbb{R}^{n \times n}$ và $x, b \in \mathbb{R}^n$, nhóm sắp xếp các pixel khuyết trong $\Omega$ theo thứ tự duyệt từng hàng (row-major: từ trên xuống dưới, từ trái sang phải):

$$\text{unknown\_pixels} = \big[(i_0, j_0),\; (i_1, j_1),\; \dots,\; (i_{n-1}, j_{n-1})\big]$$

Gán ánh xạ chỉ số $k = \text{idx}(i_k, j_k) \in \{0, 1, \dots, n-1\}$ và đặt ẩn số $x_k = u(i_k, j_k)$. Khi đó, hàng thứ $k$ của ma trận hệ số $A$ và phần tử thứ $k$ của vector vế phải $b$ được lắp ráp như sau (tương ứng hàm `build_system` trong `src/laplace_model.py`):

* **Phần tử trên đường chéo chính:** luôn cố định $a_{kk} = 4$.
* **Với mỗi lân cận $(p, q) \in \mathcal{N}(i_k, j_k)$:**
  * Nếu $(p, q) \in \Omega$ với chỉ số $m = \text{idx}(p, q)$: gán phần tử ngoài đường chéo $a_{km} = -1$.
  * Nếu $(p, q) \in \Omega^c$ (pixel nguyên vẹn đã biết): cộng dồn độ sáng $u(p, q)$ vào $b_k$.
* **Tất cả các vị trí cột khác:** $a_{km} = 0$.

Như vậy, mỗi hàng của $A$ có **tối đa 5 phần tử khác không** (một giá trị $4$ và tối đa bốn giá trị $-1$), mật độ khác không $\le \frac{5}{n}$. Vì quan hệ lân cận 4 hướng có tính hai chiều ($(p,q) \in \mathcal{N}(i,j) \Leftrightarrow (i,j) \in \mathcal{N}(p,q)$), ma trận $A$ luôn đối xứng ($A = A^T$), chéo trội không khả quy và xác định dương khi mọi thành phần liên thông của $\Omega$ tiếp giáp với $\Omega^c$ — đây là tiền đề trực tiếp bảo đảm sự hội tụ duy nhất của thuật toán Gauss–Seidel trình bày ở Mục 2.2.

---

### 4. Minh họa lắp ráp trên vùng khuyết $2 \times 2$
Xét vùng khuyết vuông $2 \times 2$ nằm ở bên trong ảnh với 4 pixel khuyết được đánh chỉ số theo thứ tự hàng từ $0$ đến $3$:
* $x_0 = u(i, j)$, $x_1 = u(i, j+1)$, $x_2 = u(i+1, j)$, $x_3 = u(i+1, j+1)$.

Hệ phương trình $Ax = b$ kích thước $4 \times 4$ thu được có dạng:

$$\begin{pmatrix} 4 & -1 & -1 & 0 \\ -1 & 4 & 0 & -1 \\ -1 & 0 & 4 & -1 \\ 0 & -1 & -1 & 4 \end{pmatrix} \begin{pmatrix} x_0 \\ x_1 \\ x_2 \\ x_3 \end{pmatrix} = \begin{pmatrix} u(i-1,j) + u(i,j-1) \\ u(i-1,j+1) + u(i,j+2) \\ u(i+1,j-1) + u(i+2,j) \\ u(i+1,j+2) + u(i+2,j+1) \end{pmatrix}$$

Cấu trúc này được nhóm dùng làm bài kiểm thử đơn vị giải tay (`tests/test_2x2.py`) để xác thực tính đúng đắn của cả `build_system` lẫn bộ giải `gauss_seidel`.

---

### 5. Chiến lược khởi tạo $x^{(0)}$ và tái tạo ảnh
Trước khi đưa vào bộ giải lặp, vector khởi tạo $x^{(0)} \in \mathbb{R}^n$ được xây dựng bởi hàm `make_initial_guess` (`src/laplace_model.py`) theo 3 chế độ phục vụ thí nghiệm TN2:
1. **`zero`:** $x_k^{(0)} = 0$ với mọi $k$.
2. **`random`:** $x_k^{(0)} \sim \mathcal{U}(0, 255)$ với `seed = 42` cố định để đảm bảo khả năng tái lập thực nghiệm.
3. **`boundary_mean`:** $x_k^{(0)} = \bar{u}_{\partial \Omega}$, với $\bar{u}_{\partial \Omega}$ là trung bình mức xám các pixel nguyên vẹn nằm ngay trên biên ngoài của $\Omega$.

Sau khi tìm được nghiệm xấp xỉ $x^*$, hàm `restore_pixels` (`src/image_processing.py`) ánh xạ ngược từng giá trị $x_k^*$ về đúng tọa độ $(i_k, j_k) \in \text{unknown\_pixels}$ trên bản sao của ảnh gốc (giữ nguyên tuyệt đối các pixel thuộc $\Omega^c$) và giới hạn về miền $[0.0, 255.0]$.
