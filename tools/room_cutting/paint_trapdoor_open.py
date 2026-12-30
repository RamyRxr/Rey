"""Paint the Village Square's open trapdoor into its night painting's room layer.

A tool for the Rey project, in tools/room_cutting/. Run it with Blender's built-in Python after the
Square is cut (make_layers.py), then run finish_joins.py, which reads the new cut folder:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 paint_trapdoor_open.py

The night picture has no trapdoor; the old (dusk) picture of the Square has one on its path, a hatch of two
wooden leaves, drawn over the storage cellar's ladder. Its painting is taken from there:
1. The hatch, from the old picture, at its own place across (the two pictures are the same size), on the
   night path's middle (the floor line), recoloured to the night path's colours.
2. Its left leaf is open: inside its frame there is the dark shaft, and the leaf lies open on the path,
   left of the hole, flipped over its hinge.
3. Under the hole, the shaft goes down through the path's kerb and the earth to the room's bottom, where
   the cellar's shaft starts. It has no ladder (2026-12-07): the ladder is only in the cellar, and at
   its top Rey presses up to come out onto the Square.
The sky and far-forest layers are copied as they are.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "blender"))

import OpenImageIO as oiio  # noqa: E402
from rey_art.raster import Array, blur, load_image, resized, save_image  # noqa: E402

CUTS = Path(__file__).resolve().parent
OLD_PICTURE = PROJECT / "rooms/old rooms/room-3.png"
SOURCE = CUTS / "square_erase_out/layers"     # The Square's last cut.
OUT = CUTS / "square_trapdoor/layers"
CHECK = CUTS / "square_trapdoor/check.png"
FRONT = "gameplay_0.webp"
BACKS = ("sky_0.webp", "forest_0.webp")

SCALE = (2880.0 / 2017.0, 1114.0 / 780.0)   # Room px per picture px (x, y): the Square's cut.
OLD_MIDDLE = 655.0     # The old hatch's middle row (old picture px)...
FLOOR_LINE = 912.0     # ...goes on the floor line (room px), the middle of the night path.

# The old hatch (old picture px): the corners of both leaves with their frame, top-left, top-right,
# bottom-right, bottom-left; the left leaf's opening inside its frame; and the old path round it.
HATCH: tuple[tuple[float, float], ...] = ((1235.5, 645.0), (1434.0, 645.0), (1449.0, 666.5), (1248.5, 666.5))
OPENING: tuple[tuple[float, float], ...] = ((1243.0, 649.0), (1338.0, 649.0), (1351.0, 662.0), (1254.0, 662.0))
OLD_PATH = (1120, 643, 1560, 668)      # x0, y0, x1, y1: the old path the hatch lies on...
NIGHT_PATH = (1580, 898, 2160, 926)    # ...and the night path in the room (room px), to match its colours.
LEAF_SHIFT = -150.0    # The open leaf lies this far across (room px) from where it was shut.

HOLE = np.array([0.025, 0.028, 0.045], np.float32)    # The opening on the path: looking down into the dark.
ROCK_SHADE = 0.32      # Down the shaft, its back wall is the rock face's own paint this dark...
GLOW = np.array([0.15, 0.08, 0.03], np.float32)       # ...lit from below by the cellar's lamps, this much at
GLOW_POWER = 2.0       # the room's bottom, fading upward (depth to this power).
OUTLINE = np.array([0.012, 0.012, 0.02], np.float32)  # The painting's dark outlines.
OUTLINE_WIDTH = 2      # px of dark outline round the shaft and the opening.
OUTLINE_SOFTNESS = 0.7 # Blur (px) of the outline's edge.
FRAME_WIDTH = 5        # px of the hatch's wooden frame round the opening (its back and sides, on the path)...
FRAME_WOOD = np.array([0.27, 0.2, 0.14], np.float32)     # ...its wood, lit a little by the hall's fire,
FRAME_EDGE = np.array([0.42, 0.31, 0.2], np.float32)     # ...its top edge catching the light.
WOOD_HUE = 0.8         # How much of the old light's colour the hatch keeps (0: all the night's, 1: none).
LIP_WIDTH = 8          # px of shade on the shaft's walls...
LIP_SHADE = 0.45       # ...this dark at the wall (share of the shaft's own colour).

def main() -> None:
    front = straight_rgba(SOURCE / FRONT)
    old = load_image(OLD_PICTURE, 3)
    hatch, hatch_alpha, offset = old_hatch(old, front)
    painted = paste(front, hatch, hatch_alpha, offset)
    leaf = leaf_mask(hatch.shape[:2]) * hatch_alpha
    painted = paste(painted, hatch, leaf, (offset[0] + int(round(LEAF_SHIFT)), offset[1]))
    opening = polygon_mask(front.shape[:2], [to_room(point) for point in OPENING])
    painted = with_shaft(painted, opening)
    OUT.mkdir(parents=True, exist_ok=True)
    save_image(OUT / FRONT, painted)
    for name in BACKS:
        shutil.copyfile(SOURCE / name, OUT / name)
    save_check(front, painted)
    print(f"Saved the Square's room layer with its open trapdoor in {OUT}")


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


def to_room(point: tuple[float, float]) -> tuple[float, float]:
    """An old picture point's place in the room (px): across as the cut puts it, on the night path."""
    return point[0] * SCALE[0], (point[1] - OLD_MIDDLE) * SCALE[1] + FLOOR_LINE


def old_hatch(old: Array, front: Array) -> tuple[Array, Array, tuple[int, int]]:
    """The old hatch at room size, recoloured to the night path: its colours, its alpha (its outline,
    softened) and where its top-left goes in the room (px)."""
    x0, y0, x1, y1 = OLD_PATH
    left, top = to_room((x0, y0))
    right, bottom = to_room((x1, y1))
    width, height = int(round(right - left)), int(round(bottom - top))
    patch = np.clip(resized(old[y0:y1, x0:x1], width, height), 0.0, 1.0)
    hatch = polygon_mask((height, width), [(px - left, py - top) for px, py in map(to_room, HATCH)])
    path_x0, path_y0, path_x1, path_y1 = NIGHT_PATH
    night = front[path_y0:path_y1, path_x0:path_x1, :3].reshape(-1, 3)
    around = patch[~(blur(hatch, 2.0) > 0.01)]
    contrast = night.mean(axis=1).std() / max(float(around.mean(axis=1).std()), 1.0e-3)
    middle = around.mean(axis=0)
    ratio = night.mean(axis=0) / np.maximum(middle, 1.0e-3)   # The old light's colour to the night's...
    brightness = float(night.mean()) / max(float(middle.mean()), 1.0e-3)
    tint = brightness * (ratio / brightness) ** (1.0 - WOOD_HUE)   # ...partly: the wood stays wood.
    matched = ((patch - middle) * contrast + middle) * tint
    return np.clip(matched, 0.0, 1.0).astype(np.float32), blur(hatch, 0.8), (int(round(left)), int(round(top)))


def leaf_mask(shape: tuple[int, int]) -> Array:
    """The left leaf (its opening, out to its frame's middle) in the hatch patch: 0 to 1."""
    x0, y0, _, _ = OLD_PATH
    left, top = to_room((x0, y0))
    corners = [to_room(point) for point in OPENING]
    widened = [(px - left + dx, py - top + dy) for (px, py), (dx, dy) in zip(corners, ((-3, -3), (3, -3), (3, 3), (-3, 3)))]
    return blur(polygon_mask(shape, widened), 0.8)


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


def with_shaft(layer: Array, opening: Array) -> Array:
    """The layer with the shaft: the hatch's opening, dark, and under its bottom edge straight down to the
    room's bottom, the rock face's own paint darkened as its back wall, lit from below, its walls shaded
    and outlined: a new layer."""
    height = layer.shape[0]
    rows = np.where(opening.any(axis=1))[0]
    bottom_row = int(rows.max())
    columns = np.where(opening[bottom_row] > 0.5)[0]
    left, right = int(columns.min()), int(columns.max()) + 1
    hole = opening > 0.5
    shaft = hole.copy()
    shaft[bottom_row:, left:right] = True
    depth = np.clip((np.arange(height, dtype=np.float32) - bottom_row) / (height - bottom_row), 0.0, 1.0)
    glow = GLOW[None, :] * (depth ** GLOW_POWER)[:, None]
    colours = layer[..., :3] * ROCK_SHADE + glow[:, None, :]
    across = np.arange(layer.shape[1], dtype=np.float32)
    side = np.clip(np.minimum(across - left, right - 1 - across) / LIP_WIDTH, 0.0, 1.0)
    colours = colours * (LIP_SHADE + (1.0 - LIP_SHADE) * side)[None, :, None]
    colours = np.where(hole[..., None], HOLE[None, None, :], colours)
    ring = blur((grown(shaft, OUTLINE_WIDTH) & ~shaft).astype(np.float32), OUTLINE_SOFTNESS) * ~shaft
    result = layer.copy()
    result[..., :3] = np.where(shaft[..., None], colours, result[..., :3])
    result[..., :3] = OUTLINE[None, None, :] * ring[..., None] + result[..., :3] * (1.0 - ring[..., None])
    result[..., 3] = np.where(shaft, 1.0, np.maximum(result[..., 3], ring))
    return with_frame(result, hole, bottom_row)


def with_frame(layer: Array, hole: Array, bottom_row: int) -> Array:
    """The layer with the hatch's wooden frame round its opening, on the path (its back and sides: in
    front, the shaft is cut open), outlined: a new layer."""
    outer = grown(hole, FRAME_WIDTH)
    outer[bottom_row:] = False
    frame = outer & ~grown(hole, 1)
    rows = np.arange(layer.shape[0])[:, None]
    top_row = int(np.where(frame.any(axis=1))[0].min())
    wood = np.where((rows < top_row + 2)[..., None], FRAME_EDGE[None, None, :], FRAME_WOOD[None, None, :])
    edge = (grown(outer, 1) & ~outer) | (grown(hole, 1) & ~hole & ~frame)
    edge[bottom_row:] = False
    result = layer.copy()
    result[..., :3] = np.where(frame[..., None], wood, result[..., :3])
    result[..., :3] = np.where(edge[..., None], OUTLINE[None, None, :], result[..., :3])
    result[..., 3] = np.where(frame | edge, 1.0, result[..., 3])
    return result


def grown(mask: Array, steps: int) -> Array:
    """The mask grown by steps px (a square reach)."""
    out = mask.copy()
    for _ in range(steps):
        padded = np.pad(out, 1)
        out = (padded[1:-1, 1:-1] | padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
               | padded[:-2, :-2] | padded[:-2, 2:] | padded[2:, :-2] | padded[2:, 2:])
    return out


def save_check(before: Array, after: Array) -> None:
    """Before over after, round the trapdoor, three times as big."""
    def view(layer: Array) -> Array:
        crop = layer[820:1104, 1560:2200]
        return crop[..., :3] * crop[..., 3:] + 0.2 * (1.0 - crop[..., 3:])
    both = np.concatenate([view(before), np.ones((8, 640, 3), np.float32), view(after)])
    save_image(CHECK, np.repeat(np.repeat(both, 2, axis=0), 2, axis=1))


if __name__ == "__main__":
    main()
