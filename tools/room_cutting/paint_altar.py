"""Paint the scroll and the key off the Secret Room's altar: they float there as pickups now.

A tool for the Rey project, in tools/room_cutting/. Run it with Blender's built-in Python, which
has the picture library the project's image code needs. No Blender window opens:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 paint_altar.py

It reads the project's assets/art/secret_room/gameplay_0.webp, fills the two drawings with the
altar's glow around them (as smooth as it can be while meeting the pixels round each) and the
glow's fine grain from just above them, and writes the picture back, with a
before/after check in secret_altar/check.png. The first run keeps a copy of the picture it read in
secret_altar/before.webp, and every run starts from that copy, so running it again changes nothing.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "blender"))

from rey_art.patch_fill import smooth_fill  # noqa: E402  (needs the path above)
from rey_art.raster import Array, blur, dilate, load_image, polygons_mask, save_image  # noqa: E402

PICTURE = PROJECT / "assets/art/secret_room/gameplay_0.webp"
OUT = Path(__file__).resolve().parent / "secret_altar"
GROW = 4                           # Pixels added round each drawing, so no outline is left.
AROUND = (860, 470, 1170, 640)     # The glow round the altar's top (room px: left, top, right, bottom).
GRAIN_SIGMA = 2.5                  # The glow's grain: what a blur this wide takes away...
LIFT = 90                          # ...from this far above each drawing, where the glow is clear.
SCROLL = ((917.5, 582.5), (927.5, 575.0), (982.5, 531.0), (1000.0, 529.0), (1009.0, 542.5),
          (1008.0, 560.0), (995.0, 575.0), (997.0, 590.0), (988.0, 596.0), (980.0, 606.0),
          (965.0, 603.0), (947.5, 608.0), (927.5, 609.0), (917.0, 600.0))
KEY = ((1062.0, 537.0), (1075.0, 531.0), (1090.0, 531.5), (1102.0, 543.0), (1102.0, 565.0),
       (1090.0, 573.0), (1075.0, 573.0), (1065.0, 580.0), (1063.0, 597.0), (1053.0, 614.5),
       (1042.0, 614.5), (1035.0, 608.0), (1028.0, 605.5), (1026.5, 598.0), (1040.0, 584.0),
       (1062.0, 569.0), (1061.0, 550.0))
GAP = 12                           # Pixels between the before and after crops in the check.
SMOOTHING = 3000                   # Rounds of evening out the filled pixels (enough for them to settle).


def painted_over(picture: Array) -> tuple[Array, Array]:
    """The picture with the scroll and the key filled from the glow round them, and their mask."""
    left, top, right, bottom = AROUND
    crop = picture[top:bottom, left:right]
    shifted = [tuple((x - left, y - top) for x, y in outline) for outline in (SCROLL, KEY)]
    holes = dilate(polygons_mask(crop.shape[:2], shifted), GROW)
    grain = (picture - blur(picture, GRAIN_SIGMA))[top - LIFT:bottom - LIFT, left:right]
    filled = picture.copy()
    filled[top:bottom, left:right] = np.where(holes[..., None], evened(crop, holes) + grain, crop)
    return np.clip(filled, 0.0, 1.0), holes


def evened(image: Array, holes: Array) -> Array:
    """The image with its holes made as smooth as they can be while meeting the pixels round them:
    each hole pixel becomes the average of its four neighbours, again and again (holes must not
    touch the image's edge)."""
    result = smooth_fill(image, ~holes)
    for _ in range(SMOOTHING):
        neighbours = (np.roll(result, 1, 0) + np.roll(result, -1, 0) + np.roll(result, 1, 1)
                      + np.roll(result, -1, 1)) / 4.0
        result = np.where(holes[..., None], neighbours, result)
    return result


def check_image(before: Array, after: Array) -> Array:
    """The glow round the altar before and after, side by side."""
    left, top, right, bottom = AROUND
    crops = (before[top:bottom, left:right], after[top:bottom, left:right])
    height, width = crops[0].shape[:2]
    sheet = np.zeros((height, width * 2 + GAP, 3), np.float32)
    sheet[:, :width] = crops[0]
    sheet[:, width + GAP:] = crops[1]
    return sheet


def main() -> None:
    OUT.mkdir(exist_ok=True)
    backup = OUT / "before.webp"
    if not backup.exists():
        shutil.copyfile(PICTURE, backup)
    picture = load_image(backup)
    filled, holes = painted_over(picture)
    save_image(PICTURE, filled)
    save_image(OUT / "check.png", check_image(picture, filled))
    print(f"Filled {int(holes.sum())} px; wrote {PICTURE} and {OUT / 'check.png'}")


if __name__ == "__main__":
    main()
