"""Sinh bộ slide thuyết trình: slides/nhom_thuyet_trinh.pptx (8 trang, 16:9).

CẢNH BÁO — chỉ chạy MỘT LẦN trước khi bàn giao. Sau khi cả nhóm chỉnh
sửa .pptx trực tiếp trong PowerPoint, file .pptx là nguồn sự thật; chạy
lại script này sẽ GHI ĐỀ mọi chỉnh sửa tay. Chỉ chạy lại khi file chưa
từng được chỉnh tay (sửa lỗi build trước khi bàn giao).

Số liệu trong slide chép từ các CSV trong results/tables/ (xem design doc
của Nhịp 2) — không tính lại. Ảnh nhúng lấy nguyên file từ results/.

Chạy từ bất kỳ đâu (script tự resolve repo root):
    python scripts/build_slides.py
Yêu cầu: python-pptx (cài vào .venv; requirements.txt do Giáp quản lý).
"""

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "slides" / "nhom_thuyet_trinh.pptx"

PLOTS = ROOT / "results" / "plots"
RESTORED = ROOT / "results" / "restored_images"


def fmt(v: float, d: int = 2) -> str:
    """Số kiểu Việt Nam: 54.19 -> '54,19'."""
    return f"{v:.{d}f}".replace(".", ",")


def _pic_path(p: Path) -> Path:
    if not p.exists():
        raise FileNotFoundError(f"Ảnh thiếu cho slide: {p}")
    return p


def _bullets(slide, items, left, top, width, height, size):
    box = slide.shapes.add_textbox(Inches(left), Inches(top),
                                   Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(size)
        p.space_after = Pt(8)
    return box


def _notes(slide, lines):
    tf = slide.notes_slide.notes_text_frame
    tf.text = lines[0]
    for line in lines[1:]:
        tf.add_paragraph().text = line


def _slide(prs, title, items, notes, pictures=(), size=18):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    t = s.shapes.add_textbox(Inches(0.5), Inches(0.3),
                             Inches(12.3), Inches(0.9))
    p = t.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(28)
    p.font.bold = True
    if not pictures:
        _bullets(s, items, 0.5, 1.4, 12.3, 5.6, size)
    else:
        _bullets(s, items, 0.5, 1.4, 6.6, 5.6, size)
        tops = [1.4, 4.3] if len(pictures) == 2 else [1.5]
        for pic, top in zip(pictures, tops):
            s.shapes.add_picture(str(_pic_path(pic)),
                                 Inches(7.3), Inches(top), width=Inches(5.5))
    _notes(s, notes)
    return s


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # --- 1. Bìa ---
    s = prs.slides.add_slide(prs.slide_layouts[6])
    tb = s.shapes.add_textbox(Inches(1.0), Inches(1.8),
                              Inches(11.3), Inches(3.8))
    tf = tb.text_frame
    tf.word_wrap = True
    lines = [
        ("Khôi Phục Vùng Ảnh Grayscale Bị Khuyết", 36, True),
        ("Phương pháp tính (Hướng B) — Nhóm: An · Giáp · Sơn · Hiếu",
         20, False),
        ("", 16, False),
        ("[Họ tên — MSSV]", 18, False),
        ("[Họ tên — MSSV]", 18, False),
        ("[Họ tên — MSSV]", 18, False),
        ("[Họ tên — MSSV]", 18, False),
    ]
    for i, (text, size, bold) in enumerate(lines):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.text = text
        para.font.size = Pt(size)
        para.font.bold = bold
        para.space_after = Pt(10)
    _notes(s, [
        "Chào thầy cô và các bạn — nhóm em trình bày đề tài khôi phục vùng ảnh grayscale bị khuyết.",
        "Bài toán: mô hình hóa vùng khuyết bằng phương trình Laplace rời rạc, giải bằng Gauss–Seidel tự cài.",
        "Thời lượng 7 phút; bốn thành viên: An, Giáp, Sơn, Hiếu.",
        "Bộ slide do nhóm chuẩn bị — mỗi thành viên trình bày phần của mình.",
    ])

    # --- 2. Vấn đề & mô hình ---
    _slide(prs, "1. Vấn đề & mô hình Laplace", [
        "Ảnh xám 256×256, một vùng bị khuyết (mask = 1) cần điền lại",
        "Quy tắc 4 lân cận (sơ đồ 5 điểm): pixel = trung bình 4 ô kề",
        "Vế phải lấy từ dữ liệu thật quanh vùng khuyết — không cần biết giá trị bên trong",
        "Giới hạn cố hữu: nghiệm là nội suy harmonic, không tạo cực trị mới → cạnh sắc bị làm mờ",
        "(Trục chính của phần phân tích kết quả — Mục 4.4)",
    ], [
        "Bài toán: ảnh xám 256×256, một vùng bị khuyết do mask chỉ định.",
        "Quy tắc 4 lân cận đặt pixel trong vùng khuyết bằng trung bình 4 ô kề.",
        "Vế phải lấy từ dữ liệu thật ngoài vùng khuyết — không cần biết giá trị bên trong.",
        "Giới hạn cố hữu: nghiệm là nội suy harmonic, không tạo cực trị mới nên cạnh sắc bị làm mờ — đây là trục chính của phần phân tích kết quả.",
    ])

    # --- 3. Giải pháp ---
    _slide(prs, "2. Giải pháp: Gauss–Seidel tự cài", [
        "Hệ thưa: mỗi hàng chỉ 5 phần tử khác 0 — lưu dạng CSR (scipy)",
        "Gauss–Seidel tự cài trong src/, dừng khi r_rel ≤ TOL = 1e-4",
        "Kiểm chứng: test 2×2 với nghiệm tính tay + so sánh spsolve (scipy)",
        "Test mask/ảnh 256×256 và integration ảnh thật — toàn bộ pass",
    ], [
        "Hệ phương trình thưa, mỗi hàng chỉ 5 phần tử khác 0 — lưu dạng CSR.",
        "Gauss–Seidel tự cài, dừng khi sai số tương đối r_rel ≤ TOL = 1e-4.",
        "Kiểm chứng bằng test 2×2 với nghiệm tính tay và so sánh với scipy.sparse.linalg.spsolve.",
        "Toàn bộ các suite test (2×2, Gauss–Seidel, mask/ảnh, integration ảnh thật) đều pass.",
    ])

    # --- 4. Thiết kế thực nghiệm ---
    _slide(prs, "3. Thiết kế thực nghiệm", [
        "4 ảnh: image1 (nền mượt), image2 (bàn cờ), image3 (sương mù thật), image4 (gạch thật) — 256×256",
        "4 mask: vuông 10×10, vuông 30×30, xước 2×50, vết xước cong thật 389 pixel",
        "3 thí nghiệm: TN1 đổi kích thước · TN2 đổi khởi tạo · TN3 đổi dung sai",
        "Quy ước: PSNR/MSE chỉ trên pixel có mask = 1; thời gian = trung vị 5 lần chạy",
        "Nguồn ảnh thật & license ghi tại data/SOURCES.md",
    ], [
        "Bốn ảnh: hai ảnh tự sinh (nền mượt, bàn cờ) và hai ảnh chụp thật 256×256 (sương mù, tường gạch) — nguồn ghi trong data/SOURCES.md.",
        "Bốn mask: vuông 10×10, vuông 30×30, đường xước 2×50 và vết xước cong thật 389 pixel.",
        "Ba thí nghiệm đổi từng biến một: TN1 kích thước vùng hỏng, TN2 cách khởi tạo, TN3 dung sai.",
        "Quy ước đo: PSNR/MSE chỉ trên các pixel bị khuyết; thời gian là trung vị 5 lần chạy.",
    ])

    # --- 5. TN1 & TN3 ---
    _slide(prs, "4. Kết quả TN1 & TN3", [
        "TN1 — đổi kích thước vùng hỏng (ảnh 1, TOL = 1e-4):",
        f"  2×50 (n=100): 13 vòng → {fmt(58.18608532476713)} dB  ·  baseline {fmt(30.565203178612276)}  ·  Δ {fmt(27.62088214615485)} dB",
        f"  10×10 (n=100): 42 vòng → {fmt(50.85073404343834)} dB  ·  baseline {fmt(25.751447281879972)}  ·  Δ {fmt(25.099286761558364)} dB",
        f"  30×30 (n=900): 186 vòng → {fmt(34.35620230204776)} dB  ·  baseline {fmt(16.802959668298037)}  ·  Δ {fmt(17.553242633749726)} dB",
        "TN3 — đổi dung sai (mask 10×10): 1e-2 → 38,16 · 1e-3 → 47,45 · 1e-4 → 50,85 · 1e-5 → 51,60 dB",
        "Dung sai siết thêm nữa bão hòa ≈ 51,69 dB — ngưỡng của mô hình",
    ], [
        "TN1 đổi kích thước vùng hỏng trên ảnh 1: càng to càng khó — 58,19 → 50,85 → 34,36 dB.",
        "So với baseline điền trung bình biên, lợi ích giảm dần khi vùng hỏng to: +27,62 → +17,56 dB.",
        "TN3 đổi dung sai: 38,16 → 47,45 → 50,85 → 51,60 dB — hội tụ nhưng bão hòa khoảng 51,69 dB.",
        "Bão hòa cho thấy ngưỡng của mô hình: siết dung sai thêm nữa không đưa kết quả lại gần ảnh gốc hơn.",
    ], pictures=(PLOTS / "TN1_convergence.png",))

    # --- 6. TN2 ---
    _slide(prs, "5. Kết quả TN2 — cách khởi tạo", [
        f"zero: 85 vòng → {fmt(52.56904922791641)} dB",
        f"random: 70 vòng → {fmt(50.84616368029298)} dB",
        f"boundary_mean: 42 vòng → {fmt(50.85073404343834)} dB  ← chọn làm chuẩn",
        "Cả 3 đều hội tụ: khác biệt chính là số vòng lặp (42–85), PSNR 50,85–52,57 dB",
        "Khởi tạo không ảnh hưởng tới khả năng hội tụ của GS",
    ], [
        "TN2 đổi cách khởi tạo trên cùng bài toán (ảnh 1, mask vuông 10×10, TOL = 1e-4).",
        "Ba cách đều hội tụ: zero 85 vòng đạt 52,57 dB; random 70 vòng đạt 50,85 dB; boundary_mean 42 vòng đạt 50,85 dB.",
        "Khởi tạo chủ yếu ảnh hưởng số vòng lặp — boundary_mean nhanh nhất nên được chọn làm chuẩn cho các thí nghiệm khác.",
        "Biểu đồ TN2_convergence.png cho thấy ba đường cùng hội tụ về sai số tương tự nhau.",
    ], pictures=(PLOTS / "TN2_convergence.png",))

    # --- 7. Ảnh thật & mask_realistic (Mục 4.4) ---
    _slide(prs, "6. Ảnh thật & mask_realistic (Mục 4.4)", [
        f"Nền mượt (ảnh sương mù): {fmt(54.18871167586591)} dB (vuông 10×10) · {fmt(54.79457093751044)} dB (mask thật) — 10–11 vòng",
        f"Có cạnh (ảnh gạch): {fmt(25.626767441244528)} dB (vuông 10×10) · {fmt(28.93070158258565)} dB (mask thật)",
        f"Đối chiếu Ảnh 2 (cùng cấu hình): {fmt(50.85073404343834)} dB nền mượt → {fmt(8.612669422771788)} dB bàn cờ",
        "Hành vi nhất quán trên cả ảnh tự sinh và ảnh thật",
        "PSNR thấp ở cạnh = giới hạn mô hình Laplace (làm mờ), không phải lỗi Gauss–Seidel",
    ], [
        "Phần riêng của nhóm em trên ảnh thật: ảnh sương mù và ảnh tường gạch 256×256, kèm vết xước cong thật 389 pixel.",
        "Nền mượt: 54,19 và 54,79 dB chỉ sau 10–11 vòng — xấp xỉ 4-lân cận rất tốt trong vùng mượt.",
        "Vùng có cạnh: 25,63 và 28,93 dB — kém hơn 26–29 dB dù cùng solver, cùng tham số.",
        "Đối chiếu ảnh 2 tự sinh: 50,85 dB ở nền mượt nhưng chỉ 8,61 dB ở bàn cờ — hành vi nhất quán trên cả hai nguồn dữ liệu.",
        "Kết luận: Gauss–Seidel đã hội tụ đến nghiệm mô hình (r_rel ≤ TOL, e_ref nhỏ) — PSNR thấp là giới hạn bản chất của mô hình Laplace, không phải lỗi thuật toán.",
    ], pictures=(RESTORED / "real_edges_realistic_mask_compare.png",
                 RESTORED / "image2_square_10x10_compare.png"), size=16)

    # --- 8. Kết luận ---
    _slide(prs, "7. Kết luận & hướng mở rộng", [
        "Mô hình Laplace + GS: ổn định, kiểm chứng bằng test, hội tụ 10–186 vòng",
        "Vùng mượt: 50–58 dB · vùng nhiều cạnh: 8,6–29 dB — do nội suy harmonic làm mờ cạnh",
        "Hướng mở rộng: SOR (hội tụ nhanh hơn), CG, mô hình có thành phần đứt gãy để giữ cạnh",
        "Xin cảm ơn thầy cô và các nhóm — nhóm em sẵn sàng trả lời câu hỏi",
    ], [
        "Tổng kết: mô hình Laplace + Gauss–Seidel ổn định, được kiểm chứng bằng test, hội tụ sau 10–186 vòng lặp.",
        "Vùng mượt đạt 50–58 dB, vùng nhiều cạnh chỉ 8,6–29 dB — giới hạn do nội suy harmonic làm mờ cạnh.",
        "Hướng mở rộng để giữ cạnh: SOR để hội tụ nhanh hơn, CG, và mô hình có thành phần đứt gãy — sẽ nêu ở mục kết luận chung của báo cáo.",
        "Xin cảm ơn thầy cô và các nhóm — nhóm em sẵn sàng trả lời câu hỏi.",
    ])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT))
    print(f"OK: {OUT.relative_to(ROOT)} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
