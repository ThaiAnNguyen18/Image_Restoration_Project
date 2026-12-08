import numpy as np
from src.image_processing import load_grayscale, restore_pixels
from src.mask import create_square_mask
from src.laplace_model import build_system, make_initial_guess, solve_reference
from src.gauss_seidel import gauss_seidel
from src.evaluation import (
    compute_relative_residual,
    compute_solution_error,
    compute_mse_psnr,
)


def run_case(name: str, image: np.ndarray, mask: np.ndarray, tol: float = 1e-6) -> None:
    A, b, unknown_pixels = build_system(image, mask)
    expected_pixels = np.argwhere(mask == 1)

    # 1. Xác thực thứ tự ánh xạ row-major và số lượng ẩn số
    assert np.array_equal(unknown_pixels, expected_pixels), f"[{name}] Sai thứ tự unknown_pixels!"
    n = len(unknown_pixels)
    assert A.shape == (n, n) and b.shape == (n,), f"[{name}] Sai kích thước hệ A, b!"

    # 2. Xác thực cấu trúc ma trận Laplace rời rạc (đối xứng, đường chéo = 4, tối đa 5 phần tử/hàng)
    assert (A - A.T).nnz == 0, f"[{name}] Ma trận A không đối xứng!"
    assert np.allclose(A.diagonal(), 4.0), f"[{name}] Đường chéo chính của A khác 4!"
    row_nnz = np.diff(A.indptr)
    assert np.all((row_nnz >= 1) & (row_nnz <= 5)), f"[{name}] Số phần tử khác 0 mỗi hàng vượt quá 5!"

    # 3. Giải bằng Gauss-Seidel (khởi tạo boundary_mean) và đối chiếu nghiệm tham chiếu spsolve
    x0 = make_initial_guess(image, mask, unknown_pixels, mode="boundary_mean")
    x_gs, iters, _, converged = gauss_seidel(A, b, x0=x0, tol=tol, max_iter=10000)
    x_ref = solve_reference(A, b)

    r_rel = compute_relative_residual(A, b, x_gs)
    e_ref = compute_solution_error(x_gs, x_ref)

    assert converged, f"[{name}] Gauss-Seidel chưa hội tụ trong 10000 vòng!"
    assert r_rel <= tol, f"[{name}] Phần dư tương đối {r_rel:.2e} > {tol:.2e}!"
    assert e_ref < 5e-2, f"[{name}] Sai số so với spsolve quá lớn: {e_ref:.4e}!"

    # 4. Xác thực restore_pixels giữ nguyên tuyệt đối vùng ảnh nguyên vẹn (mask == 0)
    restored = restore_pixels(image, mask, unknown_pixels, x_gs)
    assert np.array_equal(restored[mask == 0], image[mask == 0]), f"[{name}] Vùng nguyên vẹn bị thay đổi!"
    assert np.all((restored >= 0.0) & (restored <= 255.0)), f"[{name}] Giá trị pixel vượt ngoài [0, 255]!"

    metrics = compute_mse_psnr(image, restored, mask)
    print(
        f"[PASS] {name:34s} | n={n:4d} | iters={iters:4d} | "
        f"r_rel={r_rel:.2e} | e_ref={e_ref:.2e} | PSNR={metrics['psnr']:.2f} dB"
    )


def main() -> None:
    img_smooth = load_grayscale("data/original/image3_real_smooth.png")
    img_edges = load_grayscale("data/original/image4_real_edges.png")
    assert img_smooth.shape == (256, 256) and img_edges.shape == (256, 256)

    mask_sq = create_square_mask((256, 256), row=123, col=123, size=10)
    mask_real = (np.load("data/masks/mask_realistic.npy") > 0).astype(np.uint8)

    run_case("real_smooth + square_10x10", img_smooth, mask_sq)
    run_case("real_smooth + mask_realistic", img_smooth, mask_real)
    run_case("real_edges  + square_10x10", img_edges, mask_sq)
    run_case("real_edges  + mask_realistic", img_edges, mask_real)

    # Kiểm tra cả 3 chế độ khởi tạo hội tụ về cùng một nghiệm trên ảnh thật
    A, b, unknown_pixels = build_system(img_smooth, mask_sq)
    x_ref = solve_reference(A, b)
    for mode in ("zero", "random", "boundary_mean"):
        x0 = make_initial_guess(img_smooth, mask_sq, unknown_pixels, mode=mode, seed=42)
        x_gs, iters, _, converged = gauss_seidel(A, b, x0=x0, tol=1e-6, max_iter=10000)
        e_ref = compute_solution_error(x_gs, x_ref)
        assert converged and e_ref < 1e-2, f"Mode {mode} không khớp nghiệm tham chiếu!"
        print(f"[PASS] init_mode={mode:14s} | iters={iters:4d} | e_ref={e_ref:.2e}")

    print("\n>>> TẤT CẢ BÀI TEST TÍCH HỢP ẢNH THẬT 256x256 ĐÃ PASS 100%! <<<")


if __name__ == "__main__":
    main()
