"""Hand-made masks for the Farmlands' second field (room 5), for the near things SAM 3 leaves out.

A tool for the Rey project, in tools/room_cutting/. Run it with Blender's built-in Python:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 farmlands_east_hand_masks.py

It writes farmlands_east_night_hand/masks/vines_01.png, under_sky_01.png and sky_clean_01.png (white
inside), in the same form as find_objects.py's masks, so make_layers.py can take them with --masks and
--near or --sky (with --skip sky_01 sky_02: sky_clean_01 stands in for them).
- SAM's mask of the big tree stops at its canopy, and the thin vines hanging from it stay out: in the
  sky layer they would drift off the tree as the layers slide. They are as dark blue as the canopy,
  not a colour of their own, so they are picked by darkness: inside a box under each canopy, the
  pixels darker than the misty forest behind them that hang, unbroken, from the tree's own mask.
- Under the big tree's canopy the far forest is misty pines seen between the vines, its top hidden by
  the canopy. Left to make_layers.py, the far layer's top there ran from one gap in the vines to the
  next in tall points of painted-in forest, which slid apart from the pines as the layers moved. So
  from the canopy down to the first near thing or kept far tree, it is sky: the back layer keeps the
  misty pines as painted, and the far layer starts at the bushes and trees below. It runs on left to
  the tallest pine, which stays in the far layer, so the change follows its outline: the misty pines
  between go to the sky layer too (kept far, they left thin slits of mist between them).
- SAM's sky has specks deep in the forest (light between two pines). make_layers.py takes the lowest
  sky in each column as the far layer's top, so each speck cut a thin slit down into that layer:
  sky_clean_01 is SAM's sky without its specks.
Boxes and columns are in the picture's pixels (1969 x 799).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "blender"))

import numpy as np  # noqa: E402

from rey_art.raster import Array, dilate, erode, load_image, region_labels, save_image  # noqa: E402

FOLDER: Path = Path(__file__).resolve().parent
PICTURE: Path = FOLDER / "inputs" / "farmlands_east_night.png"
SAM_MASKS: Path = FOLDER / "farmlands_east_night" / "masks"
OUT_DIR: Path = FOLDER / "farmlands_east_night_hand" / "masks"
DARK: float = 0.105        # Mean of red, green and blue: the mist behind the vines is 0.13 to 0.21.
CLEAN: int = 1             # Holes this size (px) are filled.
MAX_STEPS: int = 400       # A vine is never longer than this (px): the growing stops by then.
UNDER_COLUMNS: tuple[int, int] = (60, 1000)    # From inside the tallest pine at the left to past the trunk.
STANDING: tuple[str, ...] = ("tree_03",)       # That pine stays far: the change follows its outline.
MIN_SKY: int = 400         # A piece of SAM's sky smaller than this (px) is a speck, not sky.
UNDER_TOP: int = 140       # Inside the canopy (its own pixels stay near).
UNDER_FROM: int = 250      # A column's sky ends at its first near or kept far pixel below this row...
UNDER_GAP: int = 3         # ...less this many rows (px), so the line meets that thing's top.
SLOT: int = 8             # A column's sky stops as high as any within this many columns (px) of it,
                           # so no thin slot of sky runs down between two bushes.
TRUNK_FROM: int = 380      # The big tree's mask ends the sky only from this row down (its trunk): above
                           # it, its canopy and vines hang in front of the mist, which goes on behind.
# The near things and the far trees that end the misty part (their tops are the far layer's line).
UNDER_ENDS: tuple[str, ...] = (
    "tree_02", "tree_04", "tree_08", "tree_09", "tree_10", "tree_11", "tree_12", "tree_13", "tree_14", "tree_15",
    "tree_16", "pergola_01", "mushroom", "lantern", "lamp_post",
)
# x0, y0, x1, y1: under the big tree's canopy, from its left tip past its right one; under the vine
# tree's canopy at the right edge (the room is cut at x 1772, but the mask is made whole).
BOXES: tuple[tuple[tuple[int, int, int, int], str], ...] = (
    ((280, 150, 1150, 470), "tree_07"),
    ((1530, 60, 1969, 330), "tree_22"),
)


def grown(seed: Array, allowed: Array) -> Array:
    """The allowed pixels reached from the seed through allowed pixels (8 neighbours)."""
    reached = seed & allowed
    for _ in range(MAX_STEPS):
        bigger = dilate(reached, 1) & allowed
        if bigger.sum() == reached.sum():
            break
        reached = bigger
    return reached


def hanging(picture: Array, tree: Array, box: tuple[int, int, int, int]) -> Array:
    """Inside the box, the dark pixels joined to the tree's mask, the tree left out, holes filled."""
    x0, y0, x1, y1 = box
    inside = np.zeros(tree.shape, bool)
    inside[y0:y1, x0:x1] = True
    dark = picture.mean(axis=2) < DARK
    seed = dilate(tree, 1) & inside
    found = grown(seed, (dark & inside) | (tree & inside)) & ~tree
    return erode(dilate(found, CLEAN), CLEAN) & inside


def under_canopy(ends: Array) -> Array:
    """In each of the columns, the rows from the top down to the first end pixel past UNDER_FROM."""
    height, width = ends.shape
    columns = range(*UNDER_COLUMNS)
    bottoms = []
    for column in columns:
        rows = np.flatnonzero(ends[UNDER_FROM:, column])
        bottoms.append(UNDER_FROM + int(rows[0]) - UNDER_GAP if rows.size else UNDER_FROM)
    padded = np.pad(np.array(bottoms), SLOT, mode="edge")
    shallowest = np.lib.stride_tricks.sliding_window_view(padded, 2 * SLOT + 1).min(axis=1)
    found = np.zeros((height, width), bool)
    for column, bottom in zip(columns, shallowest):
        found[UNDER_TOP:max(int(bottom), UNDER_TOP), column] = True
    return found


def masks_starting(names: tuple[str, ...], shape: tuple[int, int]) -> Array:
    """All of SAM's masks whose file names start with one of the names, joined."""
    joined = np.zeros(shape, bool)
    for name in names:
        for path in sorted(SAM_MASKS.glob(f"{name}*.png")):
            joined = joined | (load_image(path, channels=1)[..., 0] > 0.5)
    return joined


def without_specks(mask: Array) -> Array:
    """The mask less its pieces smaller than MIN_SKY px."""
    labels = region_labels(mask)
    sizes = np.bincount(labels.ravel())
    return mask & (sizes[labels] >= MIN_SKY)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    picture = load_image(PICTURE, channels=3)
    vines = np.zeros(picture.shape[:2], bool)
    for box, tree_name in BOXES:
        tree = load_image(SAM_MASKS / f"{tree_name}.png", channels=1)[..., 0] > 0.5
        vines = vines | hanging(picture, tree, box)
    trunk = masks_starting(("tree_07",), vines.shape)
    trunk[:TRUNK_FROM] = False
    ends = dilate(masks_starting(UNDER_ENDS, vines.shape) | trunk, 1)
    standing = masks_starting(STANDING, vines.shape)
    sky = without_specks(masks_starting(("sky_01", "sky_02"), vines.shape))
    masks = {"vines_01": vines, "under_sky_01": under_canopy(ends) & ~vines & ~standing, "sky_clean_01": sky}
    for name, mask in masks.items():
        save_image(OUT_DIR / f"{name}.png", mask.astype(np.float32))
        print(f"{name}: {int(mask.sum())} px")


if __name__ == "__main__":
    main()
