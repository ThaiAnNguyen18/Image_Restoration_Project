import csv
import time
import numpy as np
from scipy.sparse.linalg import splu
from src.image_processing import load_grayscale
from src.laplace_model import build_system, make_initial_guess, solve_reference
from src.gauss_seidel import gauss_seidel
from src.evaluation import compute_solution_error


def median_time_ms(fn, repeats: int = 5) -> float:
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        times.append((time.perf_counter() - t0) * 1000.0)
    return float(np.median(times))


def main() -> None:
    img1 = load_grayscale("data/original/image1_smooth.png")
    masks = [
        ("scratch_2x50", "data/masks/mask_scratch_2x50.npy"),
        ("square_10x10", "data/masks/mask_sq_10x10.npy"),
        ("square_30x30", "data/masks/mask_sq_30x30.npy"),
        ("mask_realistic", "data/masks/mask_realistic.npy"),
    ]

    rows = []
    for name, path in masks:
        mask = (np.load(path) > 0).astype(np.uint8)
        A_csr, b, unknown_pixels = build_system(img1, mask)
        x0 = make_initial_guess(img1, mask, unknown_pixels, mode="boundary_mean")

        x_ref = solve_reference(A_csr, b)
        x_gs, iters, _, converged = gauss_seidel(A_csr, b, x0=x0, tol=1e-4, max_iter=10000)

        t_spsolve_ms = median_time_ms(lambda: solve_reference(A_csr, b), repeats=5)
        t_gs_ms = median_time_ms(
            lambda: gauss_seidel(A_csr, b, x0=x0, tol=1e-4, max_iter=10000), repeats=5
        )

        Ad = A_csr.toarray()
        D = np.diag(np.diag(Ad))
        L = np.tril(Ad, -1)
        U = np.triu(Ad, 1)
        T_gs = np.linalg.solve(D + L, -U)
        rho_gs = float(np.max(np.abs(np.linalg.eigvals(T_gs))))

        inv_norm = float(np.linalg.norm(np.linalg.inv(Ad), np.inf))
        cond_inf = float(np.linalg.norm(Ad, np.inf) * inv_norm)
        r_inf = float(np.linalg.norm(b - A_csr.dot(x_gs), np.inf))
        e_ref = compute_solution_error(x_gs, x_ref)
        err_bound = inv_norm * r_inf

        A_csc = A_csr.tocsc()
        lu_mmd = splu(A_csc, permc_spec="MMD_AT_PLUS_A")
        lu_col = splu(A_csc, permc_spec="COLAMD")
        lu_nat = splu(A_csc, permc_spec="NATURAL")

        row = {
            "mask_name": name,
            "n_unknowns": int(A_csr.shape[0]),
            "iters_tol_1e4": int(iters),
            "converged": bool(converged),
            "rho_gs_exact": round(rho_gs, 6),
            "norm_A_inv_inf": round(inv_norm, 4),
            "cond_inf": round(cond_inf, 2),
            "e_ref_actual": round(e_ref, 6),
            "e_ref_bound": round(err_bound, 6),
            "A_nnz": int(A_csr.nnz),
            "lu_nnz_mmd_at_plus_a": int(lu_mmd.L.nnz + lu_mmd.U.nnz),
            "lu_nnz_colamd": int(lu_col.L.nnz + lu_col.U.nnz),
            "lu_nnz_natural": int(lu_nat.L.nnz + lu_nat.U.nnz),
            "spsolve_median_ms": round(t_spsolve_ms, 3),
            "gs_median_ms": round(t_gs_ms, 3),
        }
        rows.append(row)
        print(
            f"{name:15s} | nnz={row['A_nnz']} -> LU(MMD={row['lu_nnz_mmd_at_plus_a']}, "
            f"COLAMD={row['lu_nnz_colamd']}, NAT={row['lu_nnz_natural']})"
        )

    out_path = "results/tables/theory_diagnostics.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    main()
