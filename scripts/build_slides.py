"""Sinh bộ slide thuyết trình 11 trang: slides/nhom_thuyet_trinh.pptx (16:9).

Theo "Kịch bản thuyết trình — bản 12–14 phút, đơn giản, một mạch (không SOR)":
11 slide · thanh tiến trình 5 chặng trên mọi slide · slide 6–9 dùng khuôn
bốn ô (Câu hỏi → Dự đoán → Kết quả → Giải thích) · speaker notes = lời
thoại kịch bản + dòng người nói/thời lượng/câu chốt.

CẢNH BÁO — chỉ chạy MỘT LẦN trước khi bàn giao. Sau khi cả nhóm chỉnh
sửa .pptx trực tiếp trong PowerPoint, file .pptx là nguồn sự thật; chạy
lại script này sẽ GHI ĐỀ mọi chỉnh sửa tay.

Mọi số liệu chép từ results/tables/*.csv (đã đối chiếu với kịch bản);
frame k = 0/2/5/10 ở slide 5 sinh tại chỗ bằng đúng solver trong src/
(boundary_mean, tol không chặn,10 vòng) — caption r_rel lấy từ
residual_history; k = 10 khớp CSV: PSNR 54,79 dB.

Chạy từ bất kỳ đâu (script tự resolve repo root):
    python scripts/build_slides.py
Yêu cầu: python-pptx, pillow, numpy, scipy (requirements.txt + python-pptx).
"""

import sys
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.gauss_seidel import gauss_seidel
from src.image_processing import load_grayscale, restore_pixels
from src.laplace_model import build_system, make_initial_guess

OUT = ROOT / "slides" / "nhom_thuyet_trinh.pptx"
PLOTS = ROOT / "results" / "plots"
RESTORED = ROOT / "results" / "restored_images"
DATA = ROOT / "data"

SEGMENTS = ["Bài toán", "Mô hình Ax = b", "Gauss–Seidel", "Thí nghiệm", "Kết luận"]

WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLUE = RGBColor(0x1F, 0x4E, 0x79)
GRAY_BG = RGBColor(0xED, 0xEF, 0xF2)
GRAY_FG = RGBColor(0x8A, 0x93, 0x9E)
C_Q = RGBColor(0x2E, 0x75, 0xB6)   # Câu hỏi
C_P = RGBColor(0xC5, 0x5A, 0x11)   # Dự đoán
C_R = RGBColor(0x54, 0x82, 0x35)   # Kết quả
C_E = RGBColor(0x70, 0x30, 0xA0)   # Giải thích
GRID_KNOWN = RGBColor(0xD9, 0xD9, 0xD9)
GRID_UNKNOWN = RGBColor(0xC0, 0x00, 0x00)


def fmt(v: float, d: int = 2) -> str:
    """Số kiểu Việt Nam: 54.19 -> '54,19'."""
    return f"{v:.{d}f}".replace(".", ",")


def sci(v: float) -> str:
    """Khoa học kiểu Việt Nam: 0.021 -> '2,1e-2'."""
    mant, e = f"{v:.1e}".split("e")
    return mant.replace(".", ",") + "e" + str(int(e))


def _tb(slide, x, y, w, h):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    return tf


def _para(tf, text, size=14, bold=False, color=None, first=False, space=5,
          align=None, italic=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.text = text
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.italic = italic
    if color is not None:
        p.font.color.rgb = color
    if align is not None:
        p.alignment = align
    p.space_after = Pt(space)
    return p


def progress_bar(slide, active):
    x, y, w, h, gap = 0.4, 0.10, 12.53, 0.30, 0.06
    seg_w = (w - gap * (len(SEGMENTS) - 1)) / len(SEGMENTS)
    for i, label in enumerate(SEGMENTS):
        shp = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x + i * (seg_w + gap)), Inches(y), Inches(seg_w), Inches(h))
        shp.fill.solid()
        shp.fill.fore_color.rgb = BLUE if i == active else GRAY_BG
        shp.line.fill.background()
        tf = shp.text_frame
        tf.word_wrap = False
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_top = Pt(0)
        tf.margin_bottom = Pt(0)
        p = tf.paragraphs[0]
        p.text = label
        p.font.size = Pt(10)
        p.font.bold = i == active
        p.font.color.rgb = WHITE if i == active else GRAY_FG
        p.alignment = PP_ALIGN.CENTER


def title(slide, text, size=24):
    tf = _tb(slide, 0.4, 0.46, 12.5, 0.65)
    _para(tf, text, size=size, bold=True, color=BLUE, first=True, space=0)


def obox(slide, x, y, w, h, header, color, body_lines=(), body_size=12):
    """Box có viền + tiêu đề màu (khuôn bốn ô / khung chú thích)."""
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = WHITE
    shp.line.color.rgb = color
    shp.line.width = Pt(1.5)
    tf = shp.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.05)
    _para(tf, header, size=13, bold=True, color=color, first=True, space=4)
    for line in body_lines:
        _para(tf, line, size=body_size, space=3)
    return shp


def add_table(slide, x, y, w, h, data, col_w, font=11):
    rows, cols = len(data), len(data[0])
    gf = slide.shapes.add_table(rows, cols, Inches(x), Inches(y),
                                Inches(w), Inches(h))
    tbl = gf.table
    for i, cw in enumerate(col_w):
        tbl.columns[i].width = Inches(cw)
    for r, row in enumerate(data):
        tbl.rows[r].height = Inches(h / rows)
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.text = str(val)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = BLUE
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(font)
                p.font.bold = r == 0
                p.font.color.rgb = WHITE if r == 0 else RGBColor(0, 0, 0)
                p.alignment = PP_ALIGN.CENTER
    return tbl


def pic_fit(slide, src, x, y, max_w, max_h):
    """Nhúng ảnh co vừa khung, giữ tỷ lệ, căn giữa khung."""
    img = Image.open(src)
    iw, ih = img.size
    scale = min(max_w / iw, max_h / ih)
    w, h = iw * scale, ih * scale
    payload = str(src) if isinstance(src, Path) else src
    return slide.shapes.add_picture(
        payload, Inches(x + (max_w - w) / 2), Inches(y + (max_h - h) / 2),
        width=Inches(w))


def notes(slide, speaker, time_range, catch, speech):
    tf = slide.notes_slide.notes_text_frame
    lines = [f"Người nói: {speaker} · {time_range}",
             f"Câu chốt: {catch}", ""]
    lines += speech
    tf.text = lines[0]
    for line in lines[1:]:
        tf.add_paragraph().text = line


def scratch_frames():
    """5 khung crop phóng to vùng vết xước: k = 0 → 2 → 5 → 10 → ảnh gốc."""
    img = load_grayscale(str(DATA / "original/image3_real_smooth.png"))
    mask = np.load(DATA / "masks/mask_realistic.npy")
    A, b, unk = build_system(img, mask)
    x0 = make_initial_guess(img, mask, unk, mode="boundary_mean")
    _, _, hist, _ = gauss_seidel(A, b, x0=x0, tol=1e-12, max_iter=10)

    ys, xs = np.where(mask == 1)
    m = 12
    r0 = max(0, ys.min() - m)
    r1 = min(img.shape[0] - 1, ys.max() + m)
    c0 = max(0, xs.min() - m)
    c1 = min(img.shape[1] - 1, xs.max() + m)

    def crop(state):
        region = state[r0:r1 + 1, c0:c1 + 1]
        big = np.repeat(np.repeat(region, 3, axis=0), 3, axis=1)
        arr = np.clip(big, 0, 255).astype(np.uint8)
        buf = BytesIO()
        Image.fromarray(arr).save(buf, format="PNG")
        buf.seek(0)
        return buf

    frames = []
    for k in (0, 2, 5, 10):
        xk = x0 if k == 0 else gauss_seidel(A, b, x0=x0, tol=1e-12, max_iter=k)[0]
        restored = restore_pixels(img, mask, unk, xk)
        cap = f"k = {k}" + (f" · r_rel {sci(hist[k - 1])}" if k else "")
        frames.append((cap, crop(restored)))
    frames.append(("Ảnh gốc — đáp án đối chiếu", crop(img)))
    return frames


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    def new_slide(active, heading, size=24):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        progress_bar(s, active)
        title(s, heading, size=size)
        return s

    # ================= Slide 1 — Bài toán và câu hỏi (An) =================
    s = new_slide(0, "Khôi phục vùng ảnh khuyết bằng mô hình Laplace rời rạc "
                     "và phương pháp lặp Gauss–Seidel", size=18)
    tf = _tb(s, 0.4, 1.35, 6.3, 3.0)
    _para(tf, "INT3102 — Phương pháp tính (Hướng B)", size=14, bold=True,
          color=C_Q, first=True, space=8)
    _para(tf, "Nhóm: An · Giáp · Sơn · Hiếu", size=16, bold=True, space=14)
    for _ in range(4):
        _para(tf, "[Họ tên — MSSV]", size=13, color=GRAY_FG, space=4)
    pic_fit(s, RESTORED / "real_smooth_realistic_mask_compare.png",
            7.0, 1.35, 5.9, 2.5)
    tf = _tb(s, 7.0, 3.95, 5.9, 0.5)
    _para(tf, "Vết xước 389 pixel được tạo trên ảnh nguyên vẹn để có đáp án "
              "đối chiếu.", size=10, italic=True, color=GRAY_FG, first=True)
    tf = _tb(s, 0.4, 4.45, 12.5, 0.75)
    _para(tf, "Câu hỏi nghiên cứu: nếu giải bằng Gauss–Seidel, hình dạng vùng "
              "khuyết, điểm xuất phát và ngưỡng dừng ảnh hưởng thế nào đến "
              "tốc độ, sai số và chất lượng ảnh?", size=14, bold=True,
          first=True)
    for i, (tag, q) in enumerate([
            ("TN1", "Vùng khuyết nào hội tụ chậm?"),
            ("TN2", "Bắt đầu từ đâu?"),
            ("TN3", "Dừng khi nào là đủ?")]):
        obox(s, 0.4 + i * 4.24, 5.35, 4.05, 1.15, tag, C_Q, [q], body_size=13)
    notes(s, "An", "0:00–0:55", "Một câu hỏi, ba thí nghiệm.", [
        "Kính chào cô Hường và các bạn. Khi một bức ảnh số bị trầy xước, các điểm ảnh trong vết xước mất giá trị, và ta phải điền lại chỉ từ các điểm ảnh lành xung quanh. Chương 3 có nêu xử lý ảnh là một nguồn của hệ phương trình lớn và thưa; nhóm làm đúng bài toán đó.",
        "(Bấm nhịp) Bên phải là ảnh thật với vết xước 389 điểm ảnh và kết quả khôi phục. Vết xước do nhóm tự tạo trên ảnh nguyên vẹn, để có đáp án mà đo sai số.",
        "Câu hỏi của nhóm: nếu giải bằng Gauss–Seidel, thì hình dạng vùng khuyết, điểm xuất phát và ngưỡng dừng ảnh hưởng thế nào đến tốc độ, sai số và chất lượng ảnh? (Bấm nhịp) Đó là ba thí nghiệm: vùng khuyết nào hội tụ chậm, nên bắt đầu từ đâu, và dừng khi nào là đủ. Với mỗi thí nghiệm, nhóm dự đoán từ lý thuyết Chương 3 rồi kiểm chứng bằng số liệu.",
    ])

    # ================= Slide 2 — Từ ảnh đến hệ Ax = b (An) =================
    s = new_slide(1, "Từ ảnh đến hệ Ax = b")
    tf = _tb(s, 0.6, 1.2, 5.9, 0.4)
    _para(tf, "Lưới ảnh 4×4 — viền xám: điểm ảnh đã biết, đỏ: ẩn", size=11,
          color=GRAY_FG, first=True)
    cell, gx, gy = 0.62, 0.7, 1.6
    labels = {(1, 1): "x₀", (1, 2): "x₁", (2, 1): "x₂", (2, 2): "x₃"}
    for r in range(4):
        for c in range(4):
            unknown = (r, c) in labels
            shp = s.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(gx + c * cell), Inches(gy + r * cell),
                Inches(cell), Inches(cell))
            shp.fill.solid()
            shp.fill.fore_color.rgb = GRID_UNKNOWN if unknown else GRID_KNOWN
            shp.line.color.rgb = WHITE
            shp.line.width = Pt(1.5)
            if unknown:
                p = shp.text_frame.paragraphs[0]
                p.text = labels[(r, c)]
                p.font.size = Pt(12)
                p.font.bold = True
                p.font.color.rgb = WHITE
                p.alignment = PP_ALIGN.CENTER
    tf = _tb(s, 0.6, 4.25, 5.9, 1.6)
    _para(tf, "u(i, j) = [u(i−1, j) + u(i+1, j) + u(i, j−1) + u(i, j+1)] / 4",
          size=15, bold=True, color=BLUE, first=True, space=8)
    _para(tf, "Mỗi điểm khuyết = trung bình 4 điểm hàng xóm (sơ đồ 5 điểm "
              "của phương trình Laplace).", size=12, space=4)
    _para(tf, "Điểm khuyết kề nhau → phụ thuộc nhau → chuyển hết ẩn sang "
              "trái, ảnh lành sang phải.", size=12)
    obox(s, 6.9, 1.35, 6.0, 5.3, "Cụm 2×2 → hệ Ax = b (n = 4 ẩn)", C_Q, [
        "A = [[ 4, −1, −1,  0],",
        "     [−1,  4,  0, −1],",
        "     [−1,  0,  4, −1],",
        "     [ 0, −1, −1,  4]]",
        "",
        "Nghiệm giải tay (bài kiểm thử của chương trình):",
        "x* = (105,42;  137,08;  84,58;  122,92)  ✔",
        "",
        "Đường chéo bằng 4 · hàng xóm kề mang −1 · mỗi hàng nhiều nhất "
        "năm số khác 0 — đúng một hệ thưa.",
    ], body_size=13)
    notes(s, "An", "0:55–2:05", "Mỗi điểm khuyết là một phương trình; n điểm "
        "khuyết là một hệ n×n thưa.", [
        "Trước hết, làm sao đưa một bức ảnh về bài toán giải tích số? Ảnh xám là một bảng số từ 0 đến 255. Để lấp một điểm bị mất, cách tự nhiên nhất là đặt độ sáng của nó bằng trung bình cộng bốn điểm hàng xóm: trên, dưới, trái, phải. Đó là mô hình sai phân năm điểm của phương trình Laplace, cùng họ với bài toán ghép ảnh bằng phương trình Poisson trong bài giảng.",
        "(Bấm nhịp) Nếu chỉ thiếu một điểm thì cộng bốn hàng xóm chia bốn là xong. Nhưng khi các điểm khuyết kề nhau, như cụm 2×2 trên hình, x₀ phụ thuộc x₁ và x₂, mà chúng cũng là ẩn. Chuyển các ẩn sang vế trái, các điểm ảnh lành sang vế phải, ta được hệ Ax = b, với n là số điểm khuyết.",
        "(Bấm nhịp) Ma trận A có đường chéo bằng 4, các ẩn kề nhau mang hệ số −1, và mỗi hàng nhiều nhất năm số khác 0: đúng một hệ thưa. Cụm 2×2 này nhóm giải tay ra 105,42; 137,08; 84,58; 122,92, và dùng làm bài kiểm thử cho cả chương trình.",
    ])

    # ================= Slide 3 — Vì sao dùng phương pháp lặp (Giáp) =======
    s = new_slide(2, "Vì sao dùng phương pháp lặp")
    tf = _tb(s, 0.4, 1.3, 12.5, 2.2)
    items = [
        "1.  Ma trận đặc: Gauss/LU tốn cỡ 2n³/3 phép toán, Cholesky cỡ n³/3 "
        "(Chương 3) — với n = 900 là gần nửa tỉ phép toán.",
        "2.  Khai thác dạng thưa vẫn sinh thêm số khác 0 (fill-in): ô 30×30 — "
        "A có 4.380 số khác 0, L+U của SuperLU là 54.058 (NATURAL) hoặc "
        "30.338 (COLAMD), ma trận đặc cần 810.000 ô.",
        "3.  Gauss–Seidel trên CSR chỉ lưu và tính trên các số khác 0 — mỗi "
        "vòng lặp chi phí cỡ n.",
    ]
    for i, t in enumerate(items):
        _para(tf, t, size=14, bold=i == 0, first=i == 0, space=10)
    obox(s, 0.4, 3.75, 12.5, 1.85, "Thẳng thắn", C_P, [
        "Với n nhỏ, spsolve nhanh hơn: ≈ 2 ms so với ≈ 240 ms của "
        "Gauss–Seidel ở ô 30×30 (trung vị 5 lần — TN1_summary.csv).",
        "Nhóm dùng spsolve làm nghiệm tham chiếu (đối chứng); tự cài đặt "
        "Gauss–Seidel để quan sát hành vi hội tụ (ρ, x⁽⁰⁾, TOL) — và khi ảnh "
        "lớn lên thì bộ nhớ chỉ tăng theo n.",
    ], body_size=13)
    tf = _tb(s, 0.4, 5.85, 12.5, 1.2)
    _para(tf, "Tự cài đặt = lắp ráp A, b và bộ giải Gauss–Seidel · Dùng thư "
              "viện: scipy.sparse (lưu CSR), spsolve, NumPy, Pillow",
          size=11, color=GRAY_FG, first=True)
    notes(s, "Giáp", "2:05–2:50", "Chỉ lưu và tính trên các số khác 0.", [
        "Vì sao nhóm chọn phép lặp mà không dùng Gauss hay Cholesky? Theo Chương 3, với ma trận đặc hai phương pháp này tốn cỡ n lập phương phép toán; với n bằng 900 là gần nửa tỉ. Khai thác dạng thưa thì rẻ hơn, nhưng vẫn sinh thêm các số khác 0. Phép lặp chỉ lưu và tính trên các số khác 0, mỗi vòng chi phí cỡ n.",
        "Xin nói thẳng: với n nhỏ như ở đây, hàm spsolve của SciPy chạy nhanh hơn. Nhóm dùng nó làm nghiệm tham chiếu, còn tự cài đặt Gauss–Seidel để quan sát hành vi hội tụ, và vì khi ảnh lớn lên thì bộ nhớ chỉ tăng theo n.",
    ])

    # ================= Slide 4 — Gauss–Seidel và hội tụ (Giáp) ============
    s = new_slide(2, "Gauss–Seidel và vì sao hội tụ")
    obox(s, 0.4, 1.3, 6.15, 3.1, "Cập nhật một vòng lặp", C_Q, [
        "x_i⁽ᵏ⁺¹⁾ = (b_i − Σ_{j<i} a_ij·x_j⁽ᵏ⁺¹⁾ − Σ_{j>i} a_ij·x_j⁽ᵏ⁾) / 4",
        "→ dùng ngay giá trị mới vừa tính cho các điểm sau trong cùng vòng "
        "(khác Jacobi phải chờ hết vòng).",
        "Dừng khi phần dư tương đối theo chuẩn ℓ∞:",
        "r_rel = ‖b − Ax⁽ᵏ⁾‖∞ / ‖b‖∞ ≤ TOL = 1e-4",
    ], body_size=13)
    obox(s, 0.4, 4.6, 6.15, 2.6, "Ghi chú điều kiện hội tụ", GRAY_FG, [
        "Điều kiện chéo trội nghiêm ngặt của bài giảng chỉ đúng với vết "
        "xước mảnh: ‖T_J‖∞ = 0,75 ✔.",
        "Với ô vuông lớn, điểm ở tâm cách biên nên ‖T_J‖∞ = 1 → điều kiện "
        "đủ ‖T‖ < 1 của bài giảng chưa dùng được; nhóm dùng định lý "
        "Ostrowski–Reich ở cột phải.",
    ], body_size=12)
    tf = _tb(s, 6.75, 1.3, 6.15, 0.4)
    _para(tf, "Vì sao hội tụ?", size=15, bold=True, color=BLUE, first=True)
    obox(s, 6.75, 1.75, 6.15, 1.7, "① A đối xứng, xác định dương", C_Q, [
        "Không điểm khuyết nào bị thả nổi: mọi cụm khuyết đều chạm điểm "
        "ảnh lành → xᵀAx > 0 với mọi x ≠ 0.",
    ], body_size=12)
    obox(s, 6.75, 3.6, 6.15, 1.6, "② Ostrowski–Reich với ω = 1", C_Q, [
        "SOR khi ω = 1 chính là Gauss–Seidel → hội tụ với mọi điểm xuất "
        "phát x⁽⁰⁾.",
    ], body_size=12)
    obox(s, 6.75, 5.35, 6.15, 1.85, "③ Tốc độ: e⁽ᵏ⁾ = Tᵏ · e⁽⁰⁾", C_P, [
        "Sai số co theo hệ số là bán kính phổ ρ(T_GS); ρ càng gần 1 càng "
        "chậm. Đây là dự đoán cho TN1.",
    ], body_size=12)
    notes(s, "Giáp", "2:50–4:10", "Chắc chắn hội tụ; nhanh hay chậm do ρ.", [
        "Gauss–Seidel làm một việc rất đơn giản: duyệt từng điểm khuyết, đặt giá trị bằng trung bình bốn hàng xóm, và dùng ngay giá trị mới vừa tính cho các điểm sau trong cùng vòng lặp, khác Jacobi phải chờ hết vòng. Trên mảng CSR, mỗi hàng chỉ duyệt tối đa năm phần tử. Nhóm dừng khi phần dư tương đối theo chuẩn ℓ∞ không vượt quá TOL, đúng đại lượng ở slide Residual của bài giảng.",
        "Vậy có chắc hội tụ không? Ma trận A đối xứng, và xác định dương vì không điểm khuyết nào bị thả nổi: mọi cụm khuyết đều chạm điểm ảnh lành. Định lý Ostrowski–Reich cho SOR với ω bằng 1, tức chính là Gauss–Seidel, bảo đảm hội tụ với mọi x⁽⁰⁾.",
        "Còn nhanh hay chậm? Từ e⁽ᵏ⁾ bằng T mũ k nhân e⁽⁰⁾ trong bài giảng, sai số co theo hệ số là bán kính phổ ρ của T. ρ càng gần 1 càng chậm. Đó là dự đoán mà nhóm sẽ kiểm chứng ở thí nghiệm 1.",
    ])

    # ================= Slide 5 — Khôi phục trên ảnh thật (Sơn) ============
    s = new_slide(3, "Quá trình khôi phục trên ảnh thật")
    tf = _tb(s, 0.4, 1.12, 12.5, 0.35)
    _para(tf, "Ảnh thật nền mượt — vết xước 389 pixel (n = 389): hiện lần "
              "lượt k = 0 → 2 → 5 → 10 rồi ảnh gốc", size=11, color=GRAY_FG,
          first=True)
    frames = scratch_frames()
    cell_w, gap = 2.4, 0.13
    for i, (cap, buf) in enumerate(frames):
        cx = 0.45 + i * (cell_w + gap)
        pic_fit(s, buf, cx, 1.5, cell_w, 1.75)
        tf = _tb(s, cx, 3.3, cell_w, 0.5)
        _para(tf, cap, size=10, color=GRAY_FG, first=True,
              align=PP_ALIGN.CENTER)
    pic_fit(s, RESTORED / "real_smooth_realistic_mask.png", 0.45, 3.9, 3.0, 2.7)
    tf = _tb(s, 0.45, 6.65, 3.0, 0.6)
    _para(tf, "Nền mượt: 10 vòng · 4,1 ms · PSNR 54,79 dB", size=11,
          bold=True, color=C_R, first=True, align=PP_ALIGN.CENTER)
    pic_fit(s, RESTORED / "real_edges_realistic_mask.png", 3.7, 3.9, 3.0, 2.7)
    tf = _tb(s, 3.7, 6.65, 3.0, 0.6)
    _para(tf, "Nhiều cạnh: 12 vòng · 7,6 ms · PSNR 28,93 dB", size=11,
          bold=True, color=C_P, first=True, align=PP_ALIGN.CENTER)
    obox(s, 7.0, 3.9, 5.9, 2.4, "Đọc nhanh", C_Q, [
        "k = 0 chính là baseline trung bình biên: PSNR 34,84 dB.",
        "k = 10: r_rel 9,6e-5 ≤ 1e-4 — hội tụ sau 4,1 ms, PSNR 54,79 dB.",
        "Vết xước 389 điểm chỉ cần 10–12 vòng, trong khi ô vuông 100 điểm "
        "cần tới 42 vòng — vì sao? Mời Giáp trả lời ở TN1.",
    ], body_size=12)
    tf = _tb(s, 7.0, 6.5, 5.9, 0.7)
    _para(tf, "Nguồn & giấy phép hai ảnh thật: data/SOURCES.md (Wikimedia "
              "Commons — public domain / CC0)", size=10, color=GRAY_FG,
          first=True)
    notes(s, "Sơn", "4:10–5:25", "10 vòng, 4 mili-giây, vết xước biến mất.", [
        "Cảm ơn Giáp. Để thấy hệ Ax = b làm gì trên một bức ảnh, nhóm dùng hai ảnh chụp thật 256×256, và tự tạo trên mỗi ảnh một vết xước 389 điểm ảnh.",
        "(Bấm nhịp từng khung) Ở vòng 0, vết xước là một vệt đen. Sau 2 vòng, độ sáng từ hai mép lành đã lan vào trong. Sau 5 vòng, phần lõi gần liên mạch. Sau 10 vòng, mất 4,1 mili-giây, phần dư xuống dưới 10⁻⁴ và vết xước gần như không còn phân biệt được với ảnh gốc, PSNR 54,79 dB.",
        "(Bấm nhịp hiện dải dưới) Với ảnh nhiều cạnh, thuật toán vẫn hội tụ sau 12 vòng, nhưng PSNR chỉ còn 28,93 dB: chỗ vết xước cắt qua đường viền thì vùng khôi phục bị làm mượt. Nhóm sẽ giải thích điều này ở cuối bài. Còn một điều đáng chú ý: vết xước 389 điểm chỉ cần 10 đến 12 vòng, trong khi ô vuông chỉ 100 điểm lại cần tới 42 vòng. Vì sao? Mời Giáp trả lời ở thí nghiệm 1.",
    ])

    # ================= Slide 6 — TN1a: vùng khuyết (Giáp) =================
    s = new_slide(3, "TN1a: vùng khuyết nào hội tụ chậm?")
    obox(s, 0.4, 1.15, 6.15, 1.1, "Câu hỏi", C_Q, [
        "Cùng số ẩn, hình dạng vùng khuyết có quan trọng không?",
    ], body_size=13)
    obox(s, 6.78, 1.15, 6.15, 1.1, "Dự đoán", C_P, [
        "Tốc độ do ρ(T_GS) quyết định; với lưới vuông m×m: "
        "ρ = cos²(π/(m+1)) — càng rộng càng sát 1.",
    ], body_size=13)
    obox(s, 0.4, 2.4, 6.15, 2.5, "Kết quả", C_R, body_size=12)
    add_table(s, 0.55, 2.9, 5.85, 1.9, [
        ["Vùng khuyết", "n", "Vòng lặp", "ρ lý thuyết", "ρ thực nghiệm"],
        ["2×50", "100", "13", "0,561", "0,581"],
        ["10×10", "100", "42", "0,9206", "0,9206"],
        ["30×30", "900", "186", "0,9898", "0,9898"],
        ["mask_realistic", "389", "10", "—", "0,554 *"],
    ], col_w=[1.7, 0.65, 1.05, 1.2, 1.25], font=10)
    obox(s, 0.4, 5.05, 6.15, 2.2, "Giải thích", C_E, [
        "Vết xước mảnh: mọi ẩn sát điểm ảnh lành → thông tin lan rất nhanh; "
        "tâm ô lớn cách biên xa → cần nhiều vòng.",
        "* ρ(T_GS) tính trực tiếp cho mask_realistic (CSV phổ chưa có dòng "
        "này) — nối với Slide 5: 389 ẩn nhưng chỉ 10 vòng.",
    ], body_size=12)
    pic_fit(s, PLOTS / "TN1_convergence.png", 6.78, 2.4, 6.15, 4.85)
    notes(s, "Giáp", "5:25–6:55", "Cùng số ẩn, hình dạng quyết định tốc độ.", [
        "Thí nghiệm 1 hỏi: cùng số ẩn, hình dạng vùng khuyết có quan trọng không? Nhóm so ba vùng, cố định ảnh và TOL bằng 10⁻⁴.",
        "Dự đoán từ Chương 3: tốc độ do bán kính phổ ρ của ma trận lặp quyết định, và với lưới vuông m×m, ρ bằng cosin bình phương của pi chia m cộng một, nên càng rộng càng sát 1. (Bấm nhịp) Kết quả: vết xước 2×50 và ô 10×10 đều có 100 ẩn, nhưng vết xước chỉ cần 13 vòng, ô vuông cần 42, và ô 30×30 cần 186. Bán kính phổ lý thuyết lần lượt là 0,56; 0,92; 0,99. Nhóm đo ρ từ tốc độ giảm của phần dư và được 0,9206 và 0,9898, trùng lý thuyết đến năm chữ số thập phân.",
        "Hàng mask_realistic: 389 ẩn nhưng chỉ 10 vòng — ρ trực tiếp chỉ 0,554, vì vết xước mảnh nên mọi ẩn đều gần điểm lành; hàng này nối với Slide 5.",
        "Giải thích bằng hình ảnh: ở vết xước mảnh, mọi điểm đều sát điểm ảnh lành nên thông tin lan rất nhanh; ở ô lớn, tâm ô cách biên xa nên cần nhiều vòng. Vậy cùng số ẩn, hình dạng vùng khuyết quyết định tốc độ.",
    ])

    # ================= Slide 7 — TN1b: phần dư (Hiếu) =====================
    s = new_slide(3, "TN1b: phần dư nhỏ có nghĩa là nghiệm chính xác?")
    obox(s, 0.4, 1.15, 6.15, 1.1, "Câu hỏi", C_Q, [
        "Cùng dừng khi r_rel ≤ 1e-4, ba vùng có chính xác như nhau không?",
    ], body_size=13)
    obox(s, 6.78, 1.15, 6.15, 1.1, "Dự đoán", C_P, [
        "Không. Vì x − x* = −A⁻¹r nên ‖e‖ ≤ ‖A⁻¹‖·‖r‖ — độ nhạy này đo "
        "bằng K(A) = ‖A‖·‖A⁻¹‖.",
    ], body_size=13)
    obox(s, 0.4, 2.4, 6.15, 2.5, "Kết quả", C_R, body_size=12)
    add_table(s, 0.55, 2.9, 5.85, 1.6, [
        ["Vùng khuyết", "Sai số nghiệm e_ref", "Số điều kiện K∞(A)"],
        ["2×50", "0,014", "7,0"],
        ["10×10", "0,138", "69,9"],
        ["30×30", "1,001", "564,9"],
    ], col_w=[1.85, 2.1, 1.9], font=11)
    obox(s, 0.4, 5.05, 6.15, 2.2, "Giải thích", C_E, [
        "Vùng càng rộng, A càng “nhạy”: cùng một phần dư cho sai số nghiệm "
        "lớn hơn.",
        "Chặn sai số theo ‖A⁻¹‖∞ = 1,0 / 8,7 / 70,6 cho 0,018 / 0,20 / "
        "2,29 — sát sai số thật 0,014 / 0,138 / 1,001.",
    ], body_size=12)
    obox(s, 6.78, 2.4, 6.15, 4.85, "Kết luận của thí nghiệm", C_E, [
        "Phần dư nhỏ chưa chắc nghiệm đã chính xác.",
        "Cùng TOL = 1e-4: sai số nghiệm lệch nhau gần 70 lần "
        "(0,014 → 1,001 mức xám) chỉ vì hình dạng vùng khuyết.",
        "Bài học: đọc r_rel luôn đi kèm số điều kiện K∞(A) của hệ.",
    ], body_size=13)
    notes(s, "Hiếu", "6:55–8:00", "Phần dư nhỏ chưa chắc nghiệm chính xác.", [
        "Cùng thí nghiệm 1, nhưng nhìn sang sai số của nghiệm. Câu hỏi: cùng dừng khi phần dư nhỏ hơn 10⁻⁴, ba vùng có chính xác như nhau không? Dự đoán từ Chương 3: không. Vì sai số bằng trừ A nghịch đảo nhân phần dư, nên bị chặn bởi chuẩn của A nghịch đảo, và đó chính là điều mà số điều kiện đo.",
        "(Bấm nhịp) Kết quả: sai số so với nghiệm đúng tăng từ 0,014 ở vết xước lên 0,138 ở ô 10×10 và 1,0 mức xám ở ô 30×30; số điều kiện tương ứng là 7, 70 và 565. Vậy phần dư nhỏ chưa chắc nghiệm đã chính xác, và vùng khuyết càng rộng càng phải dè chừng.",
        "Câu hỏi tiếp theo: nên bắt đầu từ đâu, và dừng khi nào?",
    ])

    # ================= Slide 8 — TN2: điểm xuất phát (Hiếu) ===============
    s = new_slide(3, "TN2: bắt đầu từ đâu?")
    obox(s, 0.4, 1.15, 6.15, 1.1, "Câu hỏi", C_Q, [
        "Điểm xuất phát x⁽⁰⁾ có làm đổi kết quả không?",
    ], body_size=13)
    obox(s, 6.78, 1.15, 6.15, 1.1, "Dự đoán", C_P, [
        "A đối xứng xác định dương nên mọi x⁽⁰⁾ về cùng nghiệm; vì "
        "e⁽ᵏ⁾ = Tᵏe⁽⁰⁾, xuất phát càng gần nghiệm càng ít vòng.",
    ], body_size=13)
    obox(s, 0.4, 2.4, 6.15, 2.5, "Kết quả (ảnh 1, ô 10×10, TOL 1e-4)",
         C_R, body_size=12)
    add_table(s, 0.55, 2.9, 5.85, 1.6, [
        ["x⁽⁰⁾", "Vòng lặp", "e_ref"],
        ["zero", "85", "0,137"],
        ["random (seed = 42)", "70", "0,139"],
        ["boundary_mean", "42", "0,138"],
    ], col_w=[2.6, 1.5, 1.75], font=11)
    obox(s, 0.4, 5.05, 6.15, 2.2, "Giải thích", C_E, [
        "Khởi tạo thông minh tiết kiệm 40–50% số vòng lặp.",
        "Nhưng không đổi nghiệm cuối: cả ba dừng với e_ref ≈ 0,14 mức xám "
        "— đổi điểm xuất phát chỉ đổi số vòng.",
    ], body_size=13)
    pic_fit(s, PLOTS / "TN2_convergence.png", 6.78, 2.4, 6.15, 2.6)
    obox(s, 6.78, 5.15, 6.15, 2.1, "Đọc biểu đồ", C_E, [
        "Ba đường phần dư cùng hội tụ; boundary_mean (xanh) chạm ngưỡng "
        "sớm nhất — chọn làm chuẩn cho các thí nghiệm khác.",
    ], body_size=13)
    notes(s, "Hiếu", "8:00–8:50", "Khởi tạo thông minh tiết kiệm 40–50% số "
        "vòng, nhưng không đổi nghiệm cuối.", [
        "Thí nghiệm 2: bắt đầu từ đâu? Dự đoán: vì A đối xứng xác định dương, mọi điểm xuất phát đều hội tụ về cùng một nghiệm; nhưng vì e⁽ᵏ⁾ bằng T mũ k nhân e⁽⁰⁾, điểm xuất phát càng gần nghiệm thì càng ít vòng.",
        "(Bấm nhịp) Kết quả trên ô 10×10: khởi tạo toàn 0 cần 85 vòng, ngẫu nhiên 70 vòng, còn lấy trung bình độ sáng của biên chỉ 42 vòng, tức giảm 40 đến 50 phần trăm. Cả ba dừng với sai số so với nghiệm đúng gần như bằng nhau, khoảng 0,14 mức xám: đổi điểm xuất phát chỉ đổi số vòng, không đổi kết quả.",
    ])

    # ================= Slide 9 — TN3: ngưỡng dừng (Hiếu) ==================
    s = new_slide(3, "TN3: dừng khi nào là đủ?")
    obox(s, 0.4, 1.15, 6.15, 1.1, "Câu hỏi", C_Q, [
        "Ngưỡng dừng TOL nên chọn thế nào?",
    ], body_size=13)
    obox(s, 6.78, 1.15, 6.15, 1.1, "Dự đoán", C_P, [
        "① Mỗi lần giảm TOL mười lần tốn thêm ~1/(−log₁₀ρ) ≈ 28 vòng "
        "(ρ = 0,9206); ② PSNR dừng ở một trần vì mô hình chỉ là xấp xỉ.",
    ], body_size=13)
    obox(s, 0.4, 2.4, 6.15, 2.85, "Kết quả (ảnh 1, ô 10×10, boundary_mean)",
         C_R, body_size=12)
    add_table(s, 0.55, 2.9, 5.85, 2.2, [
        ["TOL", "Vòng lặp", "Tăng thêm", "e_ref", "PSNR"],
        ["10⁻²", "7", "—", "5,75", "38,16 dB"],
        ["10⁻³", "20", "+13", "0,96", "47,45 dB"],
        ["10⁻⁴", "42", "+22", "0,14", "50,85 dB"],
        ["10⁻⁵", "70", "+28", "0,014", "51,60 dB"],
        ["spsolve (nghiệm đúng)", "—", "—", "0", "51,69 dB"],
    ], col_w=[1.7, 1.0, 1.0, 1.05, 1.1], font=10)
    obox(s, 0.4, 5.4, 6.15, 1.85, "Giải thích", C_E, [
        "Mỗi chữ số chính xác thêm ≈ 28 vòng; TOL = 1e-5 tốn +67% vòng "
        "chỉ để thêm 0,75 dB.",
        "51,69 dB là PSNR của nghiệm đúng — trần của mô hình, không phải "
        "của thuật toán.",
    ], body_size=12)
    pic_fit(s, PLOTS / "TN3_psnr.png", 6.78, 2.4, 6.15, 2.6)
    obox(s, 6.78, 5.15, 6.15, 2.1, "Chọn TOL", C_E, [
        "Ô 10×10: TOL = 1e-4 hợp lý (e_ref 0,14 < nửa bậc làm tròn).",
        "Ô 30×30 cùng TOL còn sai số ~1 mức xám → phải siết 1e-5 "
        "(bài học của TN1 quay lại).",
    ], body_size=13)
    notes(s, "Hiếu", "8:50–10:10", "Mỗi chữ số chính xác thêm ≈ 28 vòng; ảnh "
        "chạm trần của mô hình.", [
        "Thí nghiệm 3: dừng khi nào là đủ? Nhóm có hai dự đoán. Một: mỗi lần giảm TOL mười lần thì tốn thêm một số vòng gần cố định, bằng số vòng để ρ mũ k giảm mười lần; với ρ bằng 0,9206 là khoảng 28 vòng. Hai: chất lượng ảnh sẽ dừng ở một trần, vì quy tắc trung bình bốn hàng xóm chỉ là một mô hình xấp xỉ.",
        "(Bấm nhịp) Kết quả: giảm TOL từ 10⁻² xuống 10⁻⁵, số vòng là 7, 20, 42 rồi 70; mỗi bước tăng thêm 13, 22 rồi 28, tiến đúng tới 28. PSNR đi từ 38 lên 47, 51 rồi 51,6 dB, tiệm cận 51,69 dB là PSNR của nghiệm đúng: đó là trần của mô hình, không phải của thuật toán. Vì vậy TOL 10⁻⁵ tốn thêm 67 phần trăm vòng mà chỉ tăng 0,75 dB.",
        "Với ô 10×10, TOL bằng 10⁻⁴ là hợp lý: sai số 0,14 mức xám, nhỏ hơn nửa bậc làm tròn của ảnh. Nhưng ô 30×30 cùng TOL còn sai số 1 mức xám, phải siết xuống 10⁻⁵ mới đạt; đó là bài học của thí nghiệm 1 quay lại.",
    ])

    # ================= Slide 10 — Giới hạn mô hình (Sơn) ==================
    s = new_slide(3, "Thuật toán đúng, nhưng mô hình có giới hạn", size=24)
    tf = _tb(s, 0.4, 1.12, 6.15, 0.4)
    _para(tf, "So với cách cơ sở: điền một màu trung bình biên", size=12,
          bold=True, color=BLUE, first=True)
    pic_fit(s, PLOTS / "baseline_vs_gs_psnr.png", 0.4, 1.5, 6.15, 3.2)
    obox(s, 0.4, 4.85, 6.15, 2.4, "Gauss–Seidel hơn cơ sở", C_R, [
        "Ảnh tự sinh: +45,73 dB · Ảnh thật mượt: +19,95 dB · Ảnh thật "
        "nhiều cạnh: +6,24 dB.",
        "Hơn ở mọi trường hợp, nhưng lợi ích giảm khi ảnh có nhiều cạnh.",
    ], body_size=13)
    tf = _tb(s, 6.78, 1.12, 6.15, 0.4)
    _para(tf, "Ca khó nhất: ô 10×10 đặt đúng ngã tư bốn ô đen–trắng của "
              "bàn cờ", size=12, bold=True, color=BLUE, first=True)
    pic_fit(s, RESTORED / "image2_square_10x10_compare.png", 6.78, 1.5,
            6.15, 2.3)
    obox(s, 6.78, 4.0, 6.15, 3.25, "Đối chiếu nghiệm đúng", C_Q, [
        "PSNR Gauss–Seidel = 8,613 dB · PSNR nghiệm đúng spsolve = "
        "8,611 dB · e_ref = 0,145.",
        "Sai số do thuật toán gần như bằng 0 — hai nghiệm gần trùng nhau.",
        "Vậy chỗ mờ là sai số của mô hình: quy tắc trung bình không thể "
        "tạo ra cạnh sắc nét mới. Muốn giữ cạnh phải đổi mô hình, không "
        "phải đổi bộ giải.",
    ], body_size=13)
    notes(s, "Sơn", "10:10–11:15", "Mờ cạnh là giới hạn của mô hình, không "
        "phải lỗi của bộ giải.", [
        "Cuối cùng, một câu hỏi công bằng: kết quả khôi phục tốt đến đâu, và giới hạn ở đâu? Bên trái, nhóm so với cách đơn giản nhất là điền một màu trung bình biên. Giải hệ bằng Gauss–Seidel hơn tới 46 dB trên ảnh tự sinh, 20 dB trên ảnh thật mượt và 6 dB trên ảnh thật nhiều cạnh: hơn ở mọi trường hợp, nhưng lợi ích giảm khi ảnh có nhiều cạnh.",
        "(Bấm nhịp) Bên phải là ca khó nhất: một ô 10×10 đặt đúng ngã tư bốn ô đen–trắng của ảnh bàn cờ, PSNR chỉ 8,61 dB. Nhưng nghiệm đúng của spsolve cũng cho 8,61 dB, và Gauss–Seidel chỉ lệch nghiệm đúng 0,145 mức xám. Vậy sai số do thuật toán gần như bằng 0; chỗ mờ là sai số của mô hình, vì quy tắc trung bình không thể tạo ra cạnh sắc nét mới. Muốn giữ cạnh phải đổi mô hình, không phải đổi bộ giải.",
    ])

    # ================= Slide 11 — Kết luận (An) ===========================
    s = new_slide(4, "Ba câu hỏi, ba câu trả lời")
    tf = _tb(s, 0.4, 1.2, 12.5, 2.7)
    _para(tf, "1.  Vùng khuyết: hình dạng quyết định tốc độ (13 → 42 → 186 "
              "vòng, qua ρ) và độ chính xác của nghiệm (e_ref 0,014 → 1,001, "
              "qua số điều kiện K∞).", size=14, first=True, space=10)
    _para(tf, "2.  Điểm xuất phát: khởi tạo thông minh giảm 40–50% số vòng, "
              "nghiệm cuối không đổi.", size=14, space=10)
    _para(tf, "3.  Ngưỡng dừng: mỗi chữ số chính xác thêm ≈ 28 vòng "
              "(ô 10×10); PSNR dừng ở trần 51,69 dB của mô hình.",
          size=14, space=10)
    _para(tf, "Cả ba đều được dự đoán từ lý thuyết Chương 3 rồi kiểm chứng "
              "bằng số liệu.", size=13, bold=True, color=C_Q, space=6)
    obox(s, 0.4, 4.1, 6.15, 2.0, "Hạn chế", C_P, [
        "Mô hình làm mờ cạnh · vùng lớn hội tụ chậm (ρ → 1) · vùng khuyết "
        "chưa được chạm mép ảnh · mỗi ảnh mới thử vài vị trí mask.",
    ], body_size=13)
    obox(s, 6.78, 4.1, 6.15, 2.0, "Hướng đi", C_R, [
        "Bộ giải lặp nhanh hơn · ảnh màu RGB dùng chung A cho ba kênh · "
        "mô hình giữ cạnh (Total Variation).",
    ], body_size=13)
    tf = _tb(s, 0.4, 6.3, 12.5, 1.0)
    _para(tf, "Phân công: An — mô hình, tích hợp · Giáp — bộ giải, TN1 · "
              "Sơn — dữ liệu, mask, ảnh · Hiếu — đánh giá, TN2, TN3",
          size=11, color=GRAY_FG, first=True, space=4)
    _para(tf, "repo: github.com/ThaiAnNguyen18/Image_Restoration_Project  ·  "
              "Xin cảm ơn, mời cô và các bạn đặt câu hỏi", size=13, bold=True,
          color=BLUE)

    notes(s, "An", "11:15–12:25", "Dự đoán từ lý thuyết Chương 3, kiểm "
        "chứng bằng số liệu.", [
        "Tổng kết, nhóm trả lời ba câu hỏi ban đầu. Một: hình dạng vùng khuyết quyết định tốc độ qua bán kính phổ, 13, 42 rồi 186 vòng, và quyết định độ chính xác của nghiệm qua số điều kiện, nên phần dư nhỏ chưa chắc nghiệm đã chính xác. Hai: điểm xuất phát tốt giảm 40 đến 50 phần trăm số vòng nhưng không đổi kết quả cuối. Ba: mỗi chữ số chính xác thêm tốn thêm khoảng 28 vòng với ô 10×10, còn chất lượng ảnh dừng ở trần của mô hình. Cả ba kết quả đều được dự đoán từ lý thuyết Chương 3 rồi kiểm chứng bằng số liệu.",
        "Hạn chế của nhóm: mô hình làm mờ cạnh, vùng khuyết lớn hội tụ chậm vì bán kính phổ gần 1, và vùng khuyết chưa được chạm mép ảnh. Hướng tiếp theo là bộ giải nhanh hơn, ảnh màu bằng cách dùng chung ma trận A cho ba kênh, và mô hình giữ được cạnh. Nhóm xin cảm ơn cô và các bạn, và rất mong nhận câu hỏi.",
    ])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT))
    print(f"OK: {OUT.relative_to(ROOT)} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
