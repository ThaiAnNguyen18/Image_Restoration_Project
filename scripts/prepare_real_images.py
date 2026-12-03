"""Tải 2 ảnh thật từ Wikimedia Commons và cắt thành ảnh 256x256 grayscale.

Quy tắc cắt (deterministic): chuyển grayscale -> duyệt cửa sổ 256x256 bước 8 px,
chọn cửa sổ có chỉ số edge>50 cực trị theo mode ('min' cho ảnh mượt,
'max' cho ảnh nhiều cạnh); hòa bằng thì lấy cửa sổ trái-trên cùng.

Chạy từ thư mục gốc dự án:
    python scripts/prepare_real_images.py
"""
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.image_processing import save_image

DATA = Path(__file__).resolve().parents[1] / "data"
CACHE = Path(__file__).resolve().parent / "_cache"
USER_AGENT = "ImageRestorationProject/1.0 (student project)"

SOURCES = [
    {
        "name": "image3_real_smooth.png",
        "url": "https://upload.wikimedia.org/wikipedia/commons/0/06/Morning_mist_on_lake.jpg",
        "page": "https://commons.wikimedia.org/wiki/File:Morning_mist_on_lake.jpg",
        "author": "Rosendahl",
        "license": "Public domain",
        "mode": "min",
    },
    {
        "name": "image4_real_edges.png",
        "url": "https://upload.wikimedia.org/wikipedia/commons/a/a8/Red-brick-wall-texture-clean.jpg",
        "page": "https://commons.wikimedia.org/wiki/File:Red-brick-wall-texture-clean.jpg",
        "author": "MartinThoma",
        "license": "CC0",
        "mode": "max",
    },
]


def download(url: str, dest: Path) -> Path:
    """Tải url về dest; nếu dest đã tồn tại thì dùng lại (cache)."""
    if dest.exists():
        return dest
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = resp.read()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return dest


def edge_count(a: np.ndarray) -> int:
    """Số vị trí vượt 50 khi lấy cực đại dọc trục đầu của sai phân |Δ|, cộng cả hai trục (đồng nghĩa với test)."""
    d = np.abs(np.diff(a, axis=0)).max(axis=0)
    e = np.abs(np.diff(a, axis=1)).max(axis=0)
    return int((d > 50).sum() + (e > 50).sum())


def best_window(a: np.ndarray, mode: str, size: int = 256, step: int = 8) -> tuple[int, int]:
    """Tọa độ (row, col) của cửa sổ size x size cực trị theo mode ('min'|'max').

    Duyệt tăng dần row rồi col, chỉ nhận cực trị chặt nên hòa bằng giữ cửa sổ đầu tiên
    (tức cửa sổ trái-trên cùng) -> kết quả tái lập được.
    """
    height, width = a.shape
    best_key = None
    best_rc = (0, 0)
    for row in range(0, height - size + 1, step):
        for col in range(0, width - size + 1, step):
            window = a[row:row + size, col:col + size]
            key = edge_count(window)
            if best_key is None or (key > best_key if mode == "max" else key < best_key):
                best_key, best_rc = key, (row, col)
    return best_rc


def main() -> None:
    for spec in SOURCES:
        src = download(spec["url"], CACHE / spec["url"].rsplit("/", 1)[-1])
        image = np.asarray(Image.open(src).convert("L"), dtype=np.float64)
        row, col = best_window(image, spec["mode"])
        crop = image[row:row + 256, col:col + 256]
        save_image(crop, str(DATA / "original" / spec["name"]))

        n = edge_count(crop)
        max_d = max(
            np.abs(np.diff(crop, axis=0)).max(),
            np.abs(np.diff(crop, axis=1)).max(),
        )
        print(
            f"{spec['name']}: orig={image.shape} window=(row={row}, col={col}) "
            f"edge>50={n} max|Δ|={max_d:.1f} "
            f"mean={crop.mean():.1f} std={crop.std():.1f}"
        )
        if spec["mode"] == "min":
            assert n <= 10, f"{spec['name']}: expected smooth (edge>50 <= 10), got {n}"
        else:
            assert n >= 400, f"{spec['name']}: expected edges (edge>50 >= 400), got {n}"
        assert crop.shape == (256, 256)


if __name__ == "__main__":
    main()
