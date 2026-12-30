"""Hand-drawn masks for Village Lane's night picture, for the things SAM 3 doesn't find there.

A tool for the Rey project, in tools/room_cutting/. Run it with Blender's built-in Python:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 lane_hand_masks.py

It writes village_lane_night_hand/masks/well_01.png and lookout_01.png (white inside), in the same form
as find_objects.py's masks, so make_layers.py can take them with --masks and --near. The outlines are
in the picture's pixels (1774 x 887), traced on 3x close-ups with a 20 px grid.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "blender"))

import numpy as np  # noqa: E402

from rey_art.raster import polygons_mask, save_image  # noqa: E402

PICTURE_SIZE: tuple[int, int] = (887, 1774)   # Height, width.
OUT_DIR: Path = Path(__file__).resolve().parent / "village_lane_night_hand" / "masks"

# The well's roof, its two posts with their braces, the winch's axle and its rope. Its stone base is
# SAM's (stone_wall_02), and the open frame between the posts is left to show the forest behind.
WELL: tuple[tuple[tuple[float, float], ...], ...] = (
    ((483, 526), (515, 459), (530, 456), (650, 464), (688, 530), (686, 542), (483, 542)),
    ((519, 540), (563, 540), (545, 563), (543, 613), (519, 613)),
    ((605, 540), (649, 540), (649, 613), (626, 613), (624, 563)),
    ((517, 577), (646, 577), (646, 595), (517, 595)),
    ((582, 540), (593, 540), (593, 575), (582, 575)),
)
# The big tree's lookout: its deck and railing with the glowing tablet, and the beams under it (the
# deck's dark underside at its east end and the brace's east edge too: left out, they slid off with
# the sky, a dark speck beside the deck; traced on an 8x close-up with a 10 px grid).
LOOKOUT: tuple[tuple[tuple[float, float], ...], ...] = (
    ((1186, 252), (1192, 246), (1201, 247), (1205, 256), (1262, 256), (1263, 224), (1272, 212), (1294, 211),
     (1304, 222), (1305, 256), (1407, 253), (1411, 246), (1421, 246), (1426, 256), (1429, 312), (1190, 314),
     (1183, 300)),
    ((1338, 308), (1398, 308), (1388, 332), (1364, 354), (1347, 354)),
    ((1394, 309), (1429, 309), (1429, 312), (1421, 318), (1404, 318), (1402, 321), (1390, 333), (1379, 344),
     (1371, 352), (1362, 352)),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, polygons in {"well": WELL, "lookout": LOOKOUT}.items():
        mask = polygons_mask(PICTURE_SIZE, polygons).astype(np.float32)
        save_image(OUT_DIR / f"{name}_01.png", mask)
        print(f"{name}: {int(mask.sum())} px")


if __name__ == "__main__":
    main()
