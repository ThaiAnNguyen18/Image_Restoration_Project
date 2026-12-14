import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from src.image_processing import load_grayscale

os.makedirs("presentation/slide_assets", exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5})

img2 = load_grayscale("data/original/image2_edges.png")
restored = load_grayscale("results/restored_images/image2_square_10x10.png")
mask = (np.load("data/masks/mask_sq_10x10.npy") > 0).astype(np.uint8)

masked_img = img2.copy()
masked_img[mask == 1] = 0.0

coords = np.argwhere(mask == 1)
r0, c0 = coords.min(axis=0)
r1, c1 = coords.max(axis=0) + 1
pad = 10  # Vùng ROI 30x30 quanh ô khuyết 10x10
rs, re = r0 - pad, r1 + pad
cs, ce = c0 - pad, c1 + pad

fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.3), dpi=300)
panels = [
    (img2[rs:re, cs:ce], "Ảnh gốc (ROI 30×30)\nGiao điểm bàn cờ + đường chéo"),
    (masked_img[rs:re, cs:ce], "Vùng khuyết 10×10\n(18/100 px thuộc đường chéo)"),
    (restored[rs:re, cs:ce], "Khôi phục Gauss–Seidel\n(Bề mặt trơn, PSNR = 8,61 dB)"),
]

for ax, (patch, title) in zip(axes, panels):
    ax.imshow(patch, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
    ax.add_patch(Rectangle((pad - 0.5, pad - 0.5), 10, 10, fill=False, edgecolor="#e63946", ls="--", lw=1.6))
    ax.set_title(title, fontsize=10, fontweight="bold")
    ax.axis("off")

plt.tight_layout()
out_path = "presentation/slide_assets/slide20_image2_roi.png"
plt.savefig(out_path, dpi=300, bbox_inches="tight")
plt.close()
print(f"Saved: {out_path}")
