import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from src.image_processing import load_grayscale
from src.laplace_model import build_system, make_initial_guess, solve_reference
from src.gauss_seidel import gauss_seidel
from src.evaluation import compute_mse_psnr

OUT_DIR = "presentation/slide_assets"
os.makedirs(OUT_DIR, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})


def export_slide03_image_and_mask():
    img = load_grayscale("data/original/image4_real_edges.png")
    mask = (np.load("data/masks/mask_realistic.npy") > 0).astype(np.uint8)
    fig, axes = plt.subplots(1, 2, figsize=(8, 4), dpi=300)
    axes[0].imshow(img, cmap="gray", vmin=0, vmax=255)
    axes[0].set_title("Ảnh thực tế U (image4_real_edges, 256×256)")
    axes[0].axis("off")

    axes[1].imshow(mask, cmap="gray", vmin=0, vmax=1)
    axes[1].set_title(f"Mặt nạ nhị phân M (mask_realistic, n = {int(mask.sum())})")
    axes[1].axis("off")

    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/slide03_image4_and_mask.png", dpi=300, bbox_inches="tight")
    plt.close()


def export_slide05_grid_2x2():
    I_orig = np.array([
        [100, 120, 140, 160],
        [ 80, 110, 120, 180],
        [ 60,  90, 100, 200],
        [ 40,  50,  70,  90],
    ], dtype=np.float64)
    labels = {
        (1, 1): r"$x_0$",
        (1, 2): r"$x_1$",
        (2, 1): r"$x_2$",
        (2, 2): r"$x_3$",
    }
    fig, ax = plt.subplots(figsize=(4.5, 4.5), dpi=300)
    ax.imshow(I_orig, cmap="gray", vmin=0, vmax=255)
    for r in range(4):
        for c in range(4):
            if (r, c) in labels:
                ax.add_patch(Rectangle((c - 0.5, r - 0.5), 1, 1, facecolor="#fde2e4", edgecolor="#d90429", lw=2.2))
                ax.text(c, r, labels[(r, c)], ha="center", va="center", color="#b5173d", fontsize=16, fontweight="bold")
            else:
                val = int(I_orig[r, c])
                txt_color = "white" if val < 125 else "black"
                ax.text(c, r, str(val), ha="center", va="center", color=txt_color, fontsize=14, fontweight="bold")
    ax.set_xticks(range(4))
    ax.set_yticks(range(4))
    ax.set_xticks(np.arange(-0.5, 4, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, 4, 1), minor=True)
    ax.grid(which="minor", color="#495057", linestyle="-", linewidth=1.2)
    ax.tick_params(which="minor", bottom=False, left=False)
    ax.set_title("Lưới cường độ sáng 4×4 (tests/test_2x2.py)", pad=10)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/slide05_grid_2x2.png", dpi=300, bbox_inches="tight")
    plt.close()


def export_slide07_spy_30x30():
    img1 = load_grayscale("data/original/image1_smooth.png")
    m30 = (np.load("data/masks/mask_sq_30x30.npy") > 0).astype(np.uint8)
    A_csr, _, _ = build_system(img1, m30)

    fig, ax = plt.subplots(figsize=(5, 5), dpi=300)
    ax.spy(A_csr, markersize=0.6, color="#1d3557")
    ax.set_title(f"Cấu trúc thưa A_csr (square_30×30, n = 900, nnz = {A_csr.nnz:,})")
    ax.set_xlabel("Chỉ số cột")
    ax.set_ylabel("Chỉ số hàng")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/slide07_spy_30x30.png", dpi=300, bbox_inches="tight")
    plt.close()


def export_slide09_tn1_4curves():
    img1 = load_grayscale("data/original/image1_smooth.png")
    configs = [
        ("scratch_2x50 (n=100)", "data/masks/mask_scratch_2x50.npy", "#2a9d8f"),
        ("mask_realistic (n=389)", "data/masks/mask_realistic.npy", "#0077b6"),
        ("square_10x10 (n=100)", "data/masks/mask_sq_10x10.npy", "#4361ee"),
        ("square_30x30 (n=900)", "data/masks/mask_sq_30x30.npy", "#d90429"),
    ]
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=300)
    for label, path, color in configs:
        m = (np.load(path) > 0).astype(np.uint8)
        A, b, unk = build_system(img1, m)
        x0 = make_initial_guess(img1, m, unk, mode="boundary_mean")
        _, iters, hist, _ = gauss_seidel(A, b, x0=x0, tol=1e-4, max_iter=10000)
        ax.semilogy(range(1, len(hist) + 1), hist, lw=2.2, color=color, label=f"{label} — {iters} vòng")
    ax.axhline(1e-4, color="#6c757d", ls="--", lw=1.4, label=r"Ngưỡng dừng $TOL = 10^{-4}$")
    ax.set_xlabel("Số vòng lặp k")
    ax.set_ylabel(r"Phần dư tương đối $r_{\mathrm{rel}}^{(k)}$ (thang log)")
    ax.set_title(r"Đường cong hội tụ theo hình học miền khuyết (Ảnh 1, $TOL = 10^{-4}$)")
    ax.grid(True, which="both", ls=":", alpha=0.5)
    ax.legend(frameon=True, fontsize=9.5)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/slide09_tn1_4curves.png", dpi=300, bbox_inches="tight")
    plt.close()


def export_slide11_tn3_psnr():
    img1 = load_grayscale("data/original/image1_smooth.png")
    m10 = (np.load("data/masks/mask_sq_10x10.npy") > 0).astype(np.uint8)
    A, b, unk = build_system(img1, m10)
    x0 = make_initial_guess(img1, m10, unk, mode="boundary_mean")
    x_ref = solve_reference(A, b)
    from src.image_processing import restore_pixels
    psnr_ref = compute_mse_psnr(img1, restore_pixels(img1, m10, unk, x_ref), m10)["psnr"]

    tols = [1e-2, 1e-3, 1e-4, 1e-5]
    psnrs, iters_list = [], []
    for tol in tols:
        x_gs, iters, _, _ = gauss_seidel(A, b, x0=x0, tol=tol, max_iter=10000)
        psnr = compute_mse_psnr(img1, restore_pixels(img1, m10, unk, x_gs), m10)["psnr"]
        psnrs.append(psnr)
        iters_list.append(iters)

    fig, ax = plt.subplots(figsize=(6.5, 4.3), dpi=300)
    x_pos = np.arange(len(tols))
    ax.plot(x_pos, psnrs, "-o", color="#1d3557", lw=2.4, ms=8, label=r"Gauss–Seidel ($\mathrm{PSNR}_{\mathrm{mask}}$)")
    ax.axhline(psnr_ref, color="#d90429", ls="--", lw=1.8, label=f"Nghiệm tham chiếu spsolve ({psnr_ref:.2f} dB)")
    for i, (p, it) in enumerate(zip(psnrs, iters_list)):
        ax.annotate(f"{p:.2f} dB\n({it} vòng)", (x_pos[i], p), textcoords="offset points",
                    xytext=(0, -26 if i >= 2 else 10), ha="center", fontsize=9.5, fontweight="bold")
    ax.set_xticks(x_pos)
    ax.set_xticklabels([r"$10^{-2}$", r"$10^{-3}$", r"$10^{-4}$", r"$10^{-5}$"])
    ax.set_xlabel("Ngưỡng dung sai TOL")
    ax.set_ylabel(r"$\mathrm{PSNR}_{\mathrm{mask}}$ (dB)")
    ax.set_ylim(35, 55)
    ax.set_title("TN3: Tiệm cận nghiệm tham chiếu khi giảm TOL (ô 10×10)")
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(loc="lower right", frameon=True)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/slide11_tn3_psnr.png", dpi=300, bbox_inches="tight")
    plt.close()


def export_slide12_tn3_roi_errormap():
    img1 = load_grayscale("data/original/image1_smooth.png")
    m10 = (np.load("data/masks/mask_sq_10x10.npy") > 0).astype(np.uint8)
    coords = np.argwhere(m10 == 1)
    r0, c0 = coords.min(axis=0)
    r1, c1 = coords.max(axis=0) + 1
    pad = 7  # 10 + 2*7 = 24x24 ROI
    rs, re = r0 - pad, r1 + pad
    cs, ce = c0 - pad, c1 + pad

    tags = [("1e-02", r"$TOL = 10^{-2}$ (7 vòng)"),
            ("1e-03", r"$TOL = 10^{-3}$ (20 vòng)"),
            ("1e-04", r"$TOL = 10^{-4}$ (42 vòng)"),
            ("1e-05", r"$TOL = 10^{-5}$ (70 vòng)")]

    fig, axes = plt.subplots(2, 4, figsize=(11, 5.6), dpi=300)
    im_err = None
    for idx, (tag, title) in enumerate(tags):
        restored = load_grayscale(f"results/restored_images/TN3_tol_{tag}.png")
        roi_img = restored[rs:re, cs:ce]
        roi_err = np.abs(restored[rs:re, cs:ce] - img1[rs:re, cs:ce])

        axes[0, idx].imshow(roi_img, cmap="gray", vmin=0, vmax=255)
        axes[0, idx].add_patch(Rectangle((pad - 0.5, pad - 0.5), 10, 10, fill=False, edgecolor="#e63946", ls="--", lw=1.2))
        axes[0, idx].set_title(title, fontsize=10.5, fontweight="bold")
        axes[0, idx].axis("off")

        im_err = axes[1, idx].imshow(roi_err, cmap="inferno", vmin=0, vmax=7)
        max_d = int(roi_err.max())
        cnt3 = int(np.sum(np.abs(restored[m10 == 1] - img1[m10 == 1]) >= 3))
        axes[1, idx].set_title(f"Lệch tối đa: {max_d} | ≥3 mức: {cnt3}/100", fontsize=9.5)
        axes[1, idx].axis("off")

    axes[0, 0].text(-3, 12, "ROI 24×24", rotation=90, va="center", ha="center", fontweight="bold")
    axes[1, 0].text(-3, 12, "|Khôi phục − Gốc|", rotation=90, va="center", ha="center", fontweight="bold")
    cbar_ax = fig.add_axes([0.92, 0.12, 0.018, 0.36])
    fig.colorbar(im_err, cax=cbar_ax, label="Sai lệch mức xám")
    plt.subplots_adjust(left=0.05, right=0.90, wspace=0.12, hspace=0.22)
    plt.savefig(f"{OUT_DIR}/slide12_tn3_roi_errormap.png", dpi=300, bbox_inches="tight")
    plt.close()


def export_slide17_dataset_2x2():
    items = [
        ("Ảnh 1 (tổng hợp mượt)\nimage1_smooth.png", "data/original/image1_smooth.png"),
        ("Ảnh 2 (bàn cờ + đường chéo)\nimage2_edges.png", "data/original/image2_edges.png"),
        ("Ảnh 3 (chụp thực tế mượt)\nimage3_real_smooth.png", "data/original/image3_real_smooth.png"),
        ("Ảnh 4 (chụp thực tế nhiều cạnh)\nimage4_real_edges.png", "data/original/image4_real_edges.png"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(7.5, 7.5), dpi=300)
    for ax, (title, path) in zip(axes.flat, items):
        ax.imshow(load_grayscale(path), cmap="gray", vmin=0, vmax=255)
        ax.set_title(title, fontsize=10.5)
        ax.axis("off")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/slide17_dataset_2x2.png", dpi=300, bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    export_slide03_image_and_mask()
    export_slide05_grid_2x2()
    export_slide07_spy_30x30()
    export_slide09_tn1_4curves()
    export_slide11_tn3_psnr()
    export_slide12_tn3_roi_errormap()
    export_slide17_dataset_2x2()
    print(f"Đã xuất xong 7 hình thực tế 300 DPI vào {OUT_DIR}/")
