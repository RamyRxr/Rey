"""Paint the Village Square's trapdoor into its night painting's room layer: a closed wooden hatch.

A tool for the Rey project, in tools/room_cutting/. Run it with Blender's built-in Python after the
Square is cut (make_layers.py), then run finish_joins.py, which reads the new cut folder:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 paint_trapdoor.py

The night picture has no trapdoor. Since 2026-12-07 the Square's is the Main House Hall's painted hatch
(a closed wooden hatch on the floor, chosen over an open hole). It is cut from the Hall's room layer
by its outline (the floor stones in front of its foot stay out), at the same size (both rooms are 48 px a
tile), and set on the trapdoor's columns (37 to 40) with the middle of its top on the Square's floor line,
as Rey stands on it in the Hall. Its colours are matched a little to the Square's path round it. Rey goes
down through it with a press of down (a door, world.json), so the floor under it is solid.
The sky and far-forest layers are copied as they are. The open trapdoor this tool painted before (an open
leaf, a frame and a shaft down through the earth) is kept in paint_trapdoor_open.py.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "blender"))

import OpenImageIO as oiio  # noqa: E402
from rey_art.raster import Array, blur, load_image, save_image  # noqa: E402

CUTS = Path(__file__).resolve().parent
HALL = PROJECT / "assets/art/main_house_hall/gameplay_0.webp"   # The Hall's room layer, with the hatch.
SOURCE = CUTS / "square_erase_out/layers"     # The Square's last cut.
OUT = CUTS / "square_trapdoor/layers"
CHECK = CUTS / "square_trapdoor/check.png"
FRONT = "gameplay_0.webp"
BACKS = ("sky_0.webp", "forest_0.webp")

TILE = 48                  # px a tile, in both rooms.
# The Hall's hatch (its room layer, px): its outline's corners, clockwise from the top-left: the top
# edge, then down its slanted right end (the dark wall above that slant stays out), down its right side,
# along its foot and up its left side; under BAND_TOP the floor's warm stones in front of its foot are
# left out too. The outline must stay convex (polygon_mask).
OUTLINE: tuple[tuple[float, float], ...] = ((1925.0, 996.0), (2068.0, 996.0), (2106.0, 1019.0), (2107.5, 1040.5),
                                            (1926.0, 1040.5))
BAND_TOP = 1024.0          # Below this row, inside the outline, only the hatch's dark front face is its own...
STONE_WARMTH = 0.04        # ...not the stones (redder than blue by this much).
HALL_FLOOR = 21 * TILE     # The Hall's floor line over its hatch (px): the middle of the hatch's top.
SQUARE_FLOOR = 19 * TILE   # The Square's floor line, where the middle of its top goes.
COLUMNS = (37, 41)         # The Square's trapdoor columns (its door, world.json): the hatch is centred on them.
HALL_FLOOR_AROUND = (1880, 1041, 2150, 1056)   # x0, y0, x1, y1: the Hall's floor stones in front of it...
SQUARE_PATH = (1700, 895, 2050, 922)           # ...and the Square's path round its place, to match its colours...
MATCH = 0.5                # ...this much (0: the Hall's own colours, 1: all the path's).
EDGE_SOFTNESS = 0.7        # Blur (px) of the hatch's cut edge.


def main() -> None:
    front = straight_rgba(SOURCE / FRONT)
    hall = load_image(HALL, 3)
    hatch, alpha, corner = hall_hatch(hall)
    hatch = matched(hatch, hall, front)
    at = (int(round((COLUMNS[0] + COLUMNS[1]) * TILE / 2.0 - hatch.shape[1] / 2.0)),
          int(round(corner[1] + SQUARE_FLOOR - HALL_FLOOR)))
    painted = paste(front, hatch, alpha, at)
    OUT.mkdir(parents=True, exist_ok=True)
    save_image(OUT / FRONT, painted)
    for name in BACKS:
        shutil.copyfile(SOURCE / name, OUT / name)
    save_check(front, painted)
    print(f"Saved the Square's room layer with its closed hatch at {at} in {OUT}")


def straight_rgba(path: Path) -> Array:
    """The RGBA image with its colours as stored (straight alpha, not multiplied by it)."""
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    buffer = oiio.ImageBuf(str(path), 0, 0, config)
    pixels = buffer.get_pixels(oiio.FLOAT)
    if buffer.has_error or pixels is None or pixels.ndim != 3:
        raise OSError(f"Could not read {path}: {buffer.geterror()}")
    if pixels.shape[2] == 3:
        pixels = np.concatenate([pixels, np.ones(pixels.shape[:2] + (1,), np.float32)], axis=2)
    return pixels.astype(np.float32)


def hall_hatch(hall: Array) -> tuple[Array, Array, tuple[int, int]]:
    """The Hall's hatch: its colours and alpha in a box round its outline, and the box's top-left (px)."""
    left = int(np.floor(min(x for x, _ in OUTLINE))) - 1
    top = int(np.floor(min(y for _, y in OUTLINE))) - 1
    right = int(np.ceil(max(x for x, _ in OUTLINE))) + 2
    bottom = int(np.ceil(max(y for _, y in OUTLINE))) + 2
    patch = hall[top:bottom, left:right]
    inside = polygon_mask(patch.shape[:2], [(x - left, y - top) for x, y in OUTLINE]) > 0.5
    rows = np.arange(top, bottom)[:, None]
    stone = (rows >= BAND_TOP) & (patch[..., 0] - patch[..., 2] > STONE_WARMTH)
    alpha = blur((inside & ~stone).astype(np.float32), EDGE_SOFTNESS) * inside
    return patch, alpha, (left, top)


def matched(hatch: Array, hall: Array, front: Array) -> Array:
    """The hatch's colours moved MATCH of the way from the Hall's light to the Square's, by the floor
    round each: a new array."""
    x0, y0, x1, y1 = HALL_FLOOR_AROUND
    hall_light = hall[y0:y1, x0:x1].reshape(-1, 3).mean(axis=0)
    x0, y0, x1, y1 = SQUARE_PATH
    square_light = front[y0:y1, x0:x1, :3].reshape(-1, 3).mean(axis=0)
    gain = (square_light / np.maximum(hall_light, 1.0e-3)) ** MATCH
    return np.clip(hatch * gain[None, None, :], 0.0, 1.0).astype(np.float32)


def paste(layer: Array, patch: Array, alpha: Array, at: tuple[int, int]) -> Array:
    """The layer with the patch laid over it (its colours, by alpha) with its top-left at (x, y): a new layer."""
    result = layer.copy()
    x, y = at
    height, width = alpha.shape
    region = result[y:y + height, x:x + width]
    share = alpha[:region.shape[0], :region.shape[1], None]
    region[..., :3] = patch[:region.shape[0], :region.shape[1]] * share + region[..., :3] * (1.0 - share)
    region[..., 3:] = np.maximum(region[..., 3:], share)
    return result


def polygon_mask(shape: tuple[int, int], corners: list[tuple[float, float]]) -> Array:
    """1 inside the convex polygon (corners in order, px), 0 outside, sampled at pixel middles."""
    rows, columns = np.indices(shape).astype(np.float32) + 0.5
    inside = np.ones(shape, bool)
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        inside &= (bx - ax) * (rows - ay) - (by - ay) * (columns - ax) >= 0.0
    return inside.astype(np.float32)


def save_check(before: Array, after: Array) -> None:
    """Before over after, round the trapdoor, three times as big."""
    def view(layer: Array) -> Array:
        crop = layer[840:1000, 1660:2090]
        return crop[..., :3] * crop[..., 3:] + 0.2 * (1.0 - crop[..., 3:])
    both = np.concatenate([view(before), np.ones((6, 430, 3), np.float32), view(after)])
    save_image(CHECK, np.repeat(np.repeat(both, 3, axis=0), 3, axis=1))


if __name__ == "__main__":
    main()
