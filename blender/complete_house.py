"""Finishes the Main House's painting, whose right side was cut off: writes blender/paintings/main_house.png.

Run from the project folder, with the painting as it came:
    blender -b --factory-startup --python blender/complete_house.py -- room-6.png

The painting is widened by 67 px, so the room is 62 tiles wide at the other village rooms' scale.
The house's front is nearly symmetric about its door, so its walls, path and ground are its left half
mirrored, joined to the painting where the two match best. The gable's roof slope is carried on along
itself, the roof behind it row by row, and the sky mirrored about the old edge. The dark leaves in the
corner are mirrored and stretched, so they don't make a matching pair.
"""
from __future__ import annotations

import logging
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rey_art import raster  # noqa: E402
from rey_art.raster import Array  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "blender" / "paintings" / "main_house.png"
WIDTH = 2084                     # 62 tiles at the village rooms' scale.
PEAK = (1893.0, 28.0)            # The gable's peak...
SLOPE = 1.2                      # ...and how steeply its right side falls (px down per px right).
SLOPE_STEP = 48                  # Along the slope, copied this many px at a time.
RIDGE_Y = 103                    # The top of the roof behind the gable.
ROOF_STEP = (32, 12)             # Its shingles repeat every this many px across and down.
ROOF_MARGIN = 2                  # Roof rows are taken at least this far above the slope.
BEAM_Y = 230                     # Below this, the house's walls.
# Each band of wall and its mirror axis, doubled: the door's middle at 1879 px, the banners' at 1870.
BANDS = ((BEAM_Y, 253, 3758), (253, 428, 3740), (428, None, 3758))
SEAM_FROM = 1985                 # The join may wander this far into the painting.
LEAVES_Y = 640                   # Below this, the corner's dark leaves...
LEAVES_DARK = 0.075              # ...are darker than this...
LEAVES_STRETCH = 0.55            # ...and are mirrored this much narrower.


def completed(painting: Array) -> Array:
    height, width = painting.shape[:2]
    image = np.zeros((height, WIDTH, painting.shape[2]), np.float32)
    image[:, :width] = painting
    _add_roof(image, width)
    for top, bottom, axis2 in BANDS:
        _add_mirrored(image, painting, top, height if bottom is None else bottom, axis2)
    _add_leaves(image, painting)
    return image


def _slope_y(x: float) -> float:
    return PEAK[1] + (x - PEAK[0]) * SLOPE


def _add_roof(image: Array, width: int) -> None:
    for x in range(width, WIDTH):
        reach = x - (width - 1)
        for y in range(BEAM_Y):
            if y >= _slope_y(x):
                shift = SLOPE_STEP * math.ceil(reach / SLOPE_STEP)
                source = (round(y - shift * SLOPE), x - shift)
            elif y >= RIDGE_Y:
                source_x = x - ROOF_STEP[0] * math.ceil(reach / ROOF_STEP[0])
                source_y = y
                while source_y >= _slope_y(source_x) - ROOF_MARGIN:
                    source_y -= ROOF_STEP[1]
                source = (source_y, source_x)
            else:
                source = (y, 2 * width - 1 - x)
            image[y, x] = image[source]


def _add_mirrored(image: Array, painting: Array, top: int, bottom: int, axis2: int) -> None:
    """The band mirrored, joined to the painting along the path where the two differ least."""
    width = painting.shape[1]
    columns = np.clip(axis2 - np.arange(WIDTH), 0, width - 1)
    mirrored = painting[top:bottom][:, columns]
    cost = np.abs(mirrored[:, SEAM_FROM:width] - painting[top:bottom, SEAM_FROM:width]).sum(2)
    total = cost.copy()
    step = np.zeros(cost.shape, int)
    for row in range(1, total.shape[0]):
        above = total[row - 1]
        options = np.stack([np.r_[np.inf, above[:-1]], above, np.r_[above[1:], np.inf]])
        step[row] = options.argmin(0) - 1
        total[row] += options.min(0)
    column = int(total[-1].argmin())
    for row in range(total.shape[0] - 1, -1, -1):
        image[top + row, SEAM_FROM + column:] = mirrored[row, SEAM_FROM + column:]
        column = int(np.clip(column + step[row, column], 0, total.shape[1] - 1))


def _add_leaves(image: Array, painting: Array) -> None:
    width = painting.shape[1]
    added = np.arange(width, WIDTH)
    columns = np.clip(np.round(width - 1 - (added - width + 1) * LEAVES_STRETCH).astype(int), 0, width - 1)
    for y in range(LEAVES_Y, painting.shape[0]):
        row = painting[y, columns]
        dark = row[:, :3].mean(1) < LEAVES_DARK
        image[y, width:][dark] = row[dark]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    arguments = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(arguments) != 1:
        raise SystemExit("Give the painting as it came: ... complete_house.py -- room-6.png")
    painting = raster.load_image(Path(arguments[0]))
    raster.save_image(OUTPUT, completed(painting))
    logging.getLogger("complete_house").info("Wrote %s", OUTPUT)


if __name__ == "__main__":
    main()
