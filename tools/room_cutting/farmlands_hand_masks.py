"""Hand-made masks for the Farmlands' night picture (room 4), for the near things SAM 3 doesn't find.

A tool for the Rey project, in tools/room_cutting/. Run it with Blender's built-in Python:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 farmlands_hand_masks.py

It writes farmlands_west_night_hand/masks/bush_01.png and arch_chains_01.png (white inside), in the
same form as find_objects.py's masks, so make_layers.py can take them with --masks and --near.
- The bush between the vine arch and the corn is an outline traced on a 3x close-up with a 10 px grid.
- The chains under the arch's lanterns and the vines hanging from it are thin and hang over the far
  forest seen through the arch, so an outline would carry a patch of that forest with them. Instead,
  inside a small box round each, the pixels that aren't the forest's plain dark blue are picked: the
  chains are gold, the leaves green.
Outlines and boxes are in the picture's pixels (1672 x 941).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "blender"))

import numpy as np  # noqa: E402

from rey_art.raster import Array, dilate, erode, load_image, polygons_mask, save_image  # noqa: E402

FOLDER: Path = Path(__file__).resolve().parent
PICTURE: Path = FOLDER / "inputs" / "farmlands_west_night.png"
OUT_DIR: Path = FOLDER / "farmlands_west_night_hand" / "masks"
BLUE_LEAD: float = 0.06    # A pixel whose blue leads its red and green by less than this isn't the forest.
CLEAN: int = 1             # Specks this size (px) are dropped, and holes this size filled.

# From the arch's right post to where the corn starts, down to the path.
BUSH: tuple[tuple[tuple[float, float], ...], ...] = (
    ((362, 735), (362, 568), (375, 556), (392, 548), (405, 540), (432, 538), (448, 547), (462, 566),
     (488, 571), (498, 590), (500, 606), (522, 612), (540, 628), (552, 642), (552, 735)),
)
# x0, y0, x1, y1: the left lantern's chain and vine, the right one's, and the vines hanging from the
# arch's inner top on each side.
CHAIN_BOXES: tuple[tuple[int, int, int, int], ...] = (
    (74, 566, 102, 668),
    (272, 566, 331, 668),
    (104, 466, 124, 516),
    (266, 476, 290, 536),
)


def picked(picture: Array, boxes: tuple[tuple[int, int, int, int], ...]) -> Array:
    """Inside each box, the pixels that aren't plain dark blue, cleaned of specks and holes."""
    red, green, blue = picture[..., 0], picture[..., 1], picture[..., 2]
    not_blue = (blue - np.maximum(red, green)) < BLUE_LEAD
    inside = np.zeros(picture.shape[:2], bool)
    for x0, y0, x1, y1 in boxes:
        inside[y0:y1, x0:x1] = True
    found = not_blue & inside
    opened = dilate(erode(found, CLEAN), CLEAN)          # Drop specks...
    return erode(dilate(opened, CLEAN), CLEAN) & inside   # ...and fill holes.


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    picture = load_image(PICTURE, channels=3)
    masks = {
        "bush_01": polygons_mask(picture.shape[:2], BUSH),
        "arch_chains_01": picked(picture, CHAIN_BOXES),
    }
    for name, mask in masks.items():
        save_image(OUT_DIR / f"{name}.png", mask.astype(np.float32))
        print(f"{name}: {int(mask.sum())} px")


if __name__ == "__main__":
    main()
