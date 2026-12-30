"""Hand-drawn masks for the Village Square's night picture, for the near things SAM 3 doesn't find there.

A tool for the Rey project, in tools/room_cutting/. Run it with Blender's built-in Python:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 square_hand_masks.py

It writes village_square_night_hand/masks/crystal_glow_01.png, tower_bush_01.png and arch_vine_01.png
(white inside), in the same form as find_objects.py's masks, so make_layers.py can take them with
--masks and --near. The outlines are in the picture's pixels (2017 x 780), traced on 3x close-ups with
a 10 px grid. SAM finds none of the dark bushes by the path: they melt into the mist.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "blender"))

import numpy as np  # noqa: E402

from rey_art.raster import polygons_mask, save_image  # noqa: E402

PICTURE_SIZE: tuple[int, int] = (780, 2017)   # Height, width.
OUT_DIR: Path = Path(__file__).resolve().parent / "village_square_night_hand" / "masks"

# Between the cottage and the hall: the hitching post by the cottage's corner, the bushes on both sides
# of the crystal's pedestal, and the crystal's glow, so the glow stays on the crystal as the layers
# slide. Its sides are hidden behind the cottage and the hall's first post; only its top runs through
# the mist, and the dark tree behind the crystal (SAM's tree_20) goes with it, so it isn't cut.
CRYSTAL_GLOW: tuple[tuple[tuple[float, float], ...], ...] = (
    ((676, 468), (700, 455), (715, 432), (745, 420), (790, 420), (822, 432), (845, 470), (848, 600),
     (645, 600), (645, 500), (660, 480)),
)
# The bush at the watchtower's foot, between its left leg and the fence.
TOWER_BUSH: tuple[tuple[tuple[float, float], ...], ...] = (
    ((1612, 592), (1612, 556), (1622, 540), (1640, 534), (1660, 540), (1668, 556), (1668, 592)),
)
# The vine hanging from the arch's right lantern down to the fence, and two of its leaves above.
ARCH_VINE: tuple[tuple[tuple[float, float], ...], ...] = (
    ((1928, 595), (1928, 540), (1932, 505), (1945, 498), (1972, 498), (1976, 560), (1976, 595)),
    ((1930, 438), (1955, 438), (1955, 462), (1930, 462)),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    masks = {"crystal_glow": CRYSTAL_GLOW, "tower_bush": TOWER_BUSH, "arch_vine": ARCH_VINE}
    for name, polygons in masks.items():
        mask = polygons_mask(PICTURE_SIZE, polygons).astype(np.float32)
        save_image(OUT_DIR / f"{name}_01.png", mask)
        print(f"{name}: {int(mask.sum())} px")


if __name__ == "__main__":
    main()
