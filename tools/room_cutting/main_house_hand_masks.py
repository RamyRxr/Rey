"""Hand-made masks for the Main House at night (room 6), for the near things SAM 3 leaves out.

A tool for the Rey project, in tools/room_cutting/. Run it with Blender's built-in Python:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 main_house_hand_masks.py

It writes main_house_night_hand/masks/well_01.png, poles_01.png, shed_01.png, tree_base_01.png and
sky_clean_01.png (white inside), in the same form as find_objects.py's masks, so make_layers.py can
take them with --masks and --near or --sky (with --skip sky_01 sky_02: sky_clean_01 stands in for them).
- SAM finds the well's roof and its bucket, but not its posts, braces and stone base: in the far layer
  they would slide away from the roof. They are straight, so they are drawn as boxes, and joined to
  SAM's roof and bucket.
- SAM finds the two banners but not the poles and crossbars they hang from, nor the post and beam of
  the little shed by the house (only its roof and lanterns): boxes too.
- The roots, rocks and bushes at the foot of the big tree and the lamp post are not SAM's tree: in the
  far layer they would slide under the trunk and the post. A polygon round them.
- SAM's sky has specks in the forest (light between two pines, and the mist under the big tree's
  canopy); make_layers.py takes the lowest sky in each column as the far layer's top, so each speck cut
  a thin slit down into that layer: sky_clean_01 is SAM's sky without its specks.
Boxes and polygons are in the picture's pixels (2172 x 724).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "blender"))

import numpy as np  # noqa: E402

from rey_art.raster import Array, Point, load_image, polygons_mask, region_labels, save_image  # noqa: E402

FOLDER: Path = Path(__file__).resolve().parent
PICTURE: Path = FOLDER / "inputs" / "main_house_night.png"
SAM_MASKS: Path = FOLDER / "main_house_night" / "masks"
OUT_DIR: Path = FOLDER / "main_house_night_hand" / "masks"
MIN_SKY: int = 400         # A piece of SAM's sky smaller than this (px) is a speck, not sky.

Box = tuple[int, int, int, int]   # x0, y0, x1, y1 (x1 and y1 left out).

# The well: the beam under its roof, its four posts, the braces between each pair and beside the
# bucket, the bucket's rope, the ivy at the roof's ends and the stone base down to the path.
WELL_BOXES: tuple[Box, ...] = (
    (1038, 446, 1236, 462),
    (1050, 450, 1068, 535), (1081, 450, 1098, 535), (1179, 450, 1196, 535), (1209, 450, 1228, 535),
    (1068, 450, 1081, 485), (1196, 450, 1209, 485),
    (1127, 455, 1137, 495),
    (1037, 455, 1051, 495), (1227, 455, 1241, 495),
)
WELL_POLYGONS: tuple[tuple[Point, ...], ...] = (
    ((1097.0, 452.0), (1118.0, 452.0), (1097.0, 478.0)),          # Brace beside the bucket, left...
    ((1180.0, 452.0), (1160.0, 452.0), (1180.0, 478.0)),          # ...and right.
    ((1046.0, 530.0), (1232.0, 530.0), (1235.0, 600.0), (1043.0, 600.0)),   # The stone base.
)
WELL_FOUND: tuple[str, ...] = ("roof_01", "lantern_02", "barrel_01")   # SAM's roof and bucket.
# The banners' poles and crossbars (the second banner is the first one moved 471 px right).
POLE_BOXES: tuple[Box, ...] = (
    (893, 337, 907, 552), (863, 359, 937, 378),
    (1364, 337, 1378, 552), (1334, 359, 1408, 378),
)
# The little shed: its post, the beam under its roof, and the chains of its two lanterns.
SHED_BOXES: tuple[Box, ...] = (
    (1457, 478, 1477, 600), (1437, 478, 1520, 487), (1435, 480, 1443, 495), (1496, 480, 1504, 493),
)
SHED_FOUND: tuple[str, ...] = ("roof_05",)
# Round the roots, rocks and bushes at the foot of the big tree and the lamp post.
TREE_BASE: tuple[Point, ...] = (
    (0.0, 415.0), (150.0, 440.0), (165.0, 452.0), (185.0, 458.0), (205.0, 462.0), (222.0, 476.0),
    (245.0, 477.0), (258.0, 489.0), (263.0, 514.0), (272.0, 521.0), (278.0, 543.0), (285.0, 560.0),
    (291.0, 576.0), (300.0, 600.0), (0.0, 600.0),
)


def boxes_mask(shape: tuple[int, int], boxes: tuple[Box, ...]) -> Array:
    """True inside any of the boxes."""
    mask = np.zeros(shape, bool)
    for x0, y0, x1, y1 in boxes:
        mask[y0:y1, x0:x1] = True
    return mask


def masks_named(names: tuple[str, ...], shape: tuple[int, int]) -> Array:
    """SAM's masks of those exact names, joined."""
    joined = np.zeros(shape, bool)
    for name in names:
        joined = joined | (load_image(SAM_MASKS / f"{name}.png", channels=1)[..., 0] > 0.5)
    return joined


def without_specks(mask: Array) -> Array:
    """The mask less its pieces smaller than MIN_SKY px."""
    labels = region_labels(mask)
    sizes = np.bincount(labels.ravel())
    return mask & (sizes[labels] >= MIN_SKY)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    shape = load_image(PICTURE, channels=3).shape[:2]
    masks = {
        "well_01": boxes_mask(shape, WELL_BOXES) | polygons_mask(shape, WELL_POLYGONS) | masks_named(WELL_FOUND, shape),
        "poles_01": boxes_mask(shape, POLE_BOXES),
        "shed_01": boxes_mask(shape, SHED_BOXES) | masks_named(SHED_FOUND, shape),
        "tree_base_01": polygons_mask(shape, (TREE_BASE,)),
        "sky_clean_01": without_specks(masks_named(("sky_01", "sky_02"), shape)),
    }
    for name, mask in masks.items():
        save_image(OUT_DIR / f"{name}.png", mask.astype(np.float32))
        print(f"{name}: {int(mask.sum())} px")


if __name__ == "__main__":
    main()
