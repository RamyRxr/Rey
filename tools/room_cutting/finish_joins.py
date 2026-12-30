"""Finish the joins between the outdoor night rooms: the game shows two rooms' paintings side by side, and
where they touch, the paintings should run on without a line.

A tool for the Rey project, in tools/room_cutting/. Run it with Blender's built-in Python after the rooms
are cut (make_layers.py). It starts from the cuts' own front layers, never from the game's, so running it
again gives the same pictures:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 finish_joins.py

1. Rey's Home | Village Lane. The Home's bush at its east end is cut off by its picture's edge, and the Lane's
   picture starts with its raised bank and a block of bushes, both cut off straight. The Home's bush carries
   on into the Lane (its mirror image, so the two meet without a line) to a round, outlined edge, with the
   bank starting behind it, and so does the Home's path under it, up to the bank's face (where the step
   up onto the bank starts in the Lane's grid); the flat top of the Lane's bushes above the bank gets a
   leafy, outlined edge.
2. Every join. The two front layers' colours are matched row by row: each side is tinted toward the other's
   colour at the join (they meet halfway), less and less over BAND px. Then, right at the join, the two
   paintings' colours blend into each other over SEAM px where both are solid, so their touching columns
   are the same. Each side keeps its own alpha: a thing that ends at the join on one side, with clear sky
   on the other, stays as painted, and no see-through mirror copy of it shows on the other side.
The finished front layers go to the project's assets/art/<room>/gameplay_0.webp.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import OpenImageIO as oiio

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "blender"))

from rey_art.raster import Array, blur, dilate, distance_to, load_image, save_image, smoothstep  # noqa: E402

CUTS = Path(__file__).resolve().parent
ART = PROJECT / "assets/art"
LAYOUT = PROJECT / "scenes/rooms/world_layout.json"
FRONT = "gameplay_0.webp"
ROOMS: tuple[tuple[str, str], ...] = (   # The outdoor rooms, west to east, each with its last cut's folder.
    ("reys_home", "home_big/layers"),
    ("village_lane", "lane_smooth/layers"),
    ("village_square", "square_trapdoor/layers"),
    ("farmlands", "far_back2/farm/layers"),
    ("farmlands_east", "farmlands_east_flat"),
    ("main_house", "main_house_out"),
)

BAND = 240          # px each side of a join over which the colours are matched, less and less...
SAMPLE = 48         # ...from the colour of this many px each side, row by row...
ROW_BLUR = 16.0     # ...smoothed over the rows (sigma, px), so no row stands out...
MIN_SOLID = 0.5     # ...in rows where at least this share of both strips is solid.
GAIN_LIMIT = 2.0    # The two sides' colour ratio matched at most (each side moves by half: its square root).
SEAM = 24           # px each side of a join over which the two paintings blend into each other.
EPSILON = 1.0e-3

LANE_MASKS = (CUTS / "village_lane_night/masks",)
LANE_SCALE = 2304.0 / 1774.0   # The Lane's cut: room px per picture px (no lift, cut from the top-left).
KEEP = (("lamp_post_01", 3), ("house_01", 2))   # Masks (and px grown) the leafy top never cuts.
BUSH_FOOT = 905     # The Lane's row (px) where the Home's bush stands on the path...
BUSH_BASE = 30      # ...and how far (px) it carries on into the Lane, plus its leaf clumps (x, y, radius):
BUSH_CLUMPS: tuple[tuple[float, float, float], ...] = ((30, 760, 12), (36, 780, 12), (32, 800, 12), (38, 820, 12),
                                                       (33, 840, 12), (39, 860, 12), (34, 880, 12), (28, 898, 10))
PATH_FOOT = 940     # Under it, the Home's path and the top of its earth carry on to this row...
FACE = 48           # ...as far as the Lane's bank's face (px), where the step up onto the bank starts.
PATH_FADE = 15      # The path's bottom edge fades into the Lane's earth over twice this many rows.
BLOCK_TOP = 721     # The Lane's bushes over the bank end in a flat top on this row (its soft edge
FRINGE = 8          # reaching this many px above it)...
CARVE_WIDTH = 150   # ...cut into leaf clumps this far into the room...
LEAF_RADIUS = 9.0   # ...each this big...
LEAF_STEP = 13      # ...this far apart, standing on a line from (x, y) to (x, y):
LEAF_LINE: tuple[tuple[float, float], tuple[float, float]] = ((30.0, 752.0), (150.0, 740.0))
OUTLINE: tuple[float, ...] = (0.35, 0.55, 0.8)   # A drawn edge's darkening, 1, 2 and 3 px inside it.
LEAF_OUTLINE: tuple[float, ...] = (0.5, 0.7, 0.88)


@dataclass(frozen=True)
class Room:
    key: str
    front: Array     # The front layer, RGBA, straight alpha.
    top: int         # World position of its top edge (px).


def main() -> None:
    layout = json.loads(LAYOUT.read_text())
    rooms = [Room(key, straight_rgba(CUTS / folder / FRONT), int(layout[key]["rect"][1])) for key, folder in ROOMS]
    home, lane = rooms[0], rooms[1]
    rooms[1] = Room(lane.key, lane_west_end(home, lane), lane.top)
    for index in range(len(rooms) - 1):
        left, right = joined(rooms[index], rooms[index + 1])
        rooms[index], rooms[index + 1] = left, right
    for room in rooms:
        save_image(ART / room.key / FRONT, room.front)
        print(f"Saved {room.key}'s front layer")


def straight_rgba(path: Path) -> Array:
    """The RGBA image with its colours as stored (straight alpha). The project's load_image gives them
    multiplied by alpha (OpenImageIO's default), and saving those as they were darkened every soft edge."""
    if not path.is_file():
        raise FileNotFoundError(f"There is no image {path}")
    config = oiio.ImageSpec()
    config.attribute("oiio:UnassociatedAlpha", 1)
    buffer = oiio.ImageBuf(str(path), 0, 0, config)
    pixels = buffer.get_pixels(oiio.FLOAT)
    if buffer.has_error or pixels is None or pixels.ndim != 3 or pixels.shape[2] != 4:
        raise OSError(f"Could not read {path} as RGBA: {buffer.geterror()}")
    return pixels.astype(np.float32)


# --- Rey's Home | Village Lane ---------------------------------------------------------------------------

def lane_west_end(home: Room, lane: Room) -> Array:
    """The Lane's front layer with the Home's bush carried on into it, and its bushes' flat top made leafy."""
    carved = leafy_top(lane.front, kept_parts(lane.front.shape[:2]))
    mirror = mirrored_strip(home, lane, CARVE_WIDTH)
    share = blur(carried_on(mirror.shape[:2]), 0.7)
    weight = share[..., None]
    strip = premultiplied(mirror) * weight + premultiplied(carved[:, :CARVE_WIDTH]) * (1.0 - weight)
    inside = share > 0.5
    strip = outlined(straight(strip), inside, right_of(inside), OUTLINE)
    return np.concatenate([strip, carved[:, CARVE_WIDTH:]], axis=1)


def mirrored_strip(left: Room, right: Room, width: int) -> Array:
    """The left room's last columns mirrored about the join, on the right room's rows (none: see-through)."""
    height = right.front.shape[0]
    strip = np.zeros((height, width, 4), np.float32)
    flipped = left.front[:, ::-1][:, :width]
    offset = left.top - right.top                     # The right room's row for the left room's row 0.
    first, last = max(0, offset), min(height, left.front.shape[0] + offset)
    strip[first:last] = flipped[first - offset:last - offset]
    return strip


def carried_on(shape: tuple[int, int]) -> Array:
    """How much of the Home (0 to 1) shows at the Lane's start: its bush, to BUSH_BASE px into the Lane and
    its leaf clumps, down to its foot; under it, its path, as far as the bank's face, fading out downward."""
    rows, columns = np.indices(shape).astype(np.float32) + 0.5
    bush = columns < BUSH_BASE
    for x, y, radius in BUSH_CLUMPS:
        bush |= (columns - x) ** 2 + (rows - y) ** 2 <= radius * radius
    path = (columns < FACE) * (1.0 - smoothstep(PATH_FOOT - PATH_FADE, PATH_FOOT + PATH_FADE, rows))
    return np.where(rows <= BUSH_FOOT, bush.astype(np.float32), np.where(rows <= PATH_FOOT + PATH_FADE, path, 0.0))


def right_of(region: Array) -> Array:
    """The pixels just past the region's east side (not under it): its edges drawn against the Lane."""
    past = np.zeros_like(region)
    past[:, 1:] = region[:, :-1] & ~region[:, 1:]
    return dilate(past, 1) & ~region


def kept_parts(shape: tuple[int, int]) -> Array:
    """The Lane's lamp post and cottage (masks scaled to the room, grown a little): the leafy top skips them."""
    kept = np.zeros(shape, bool)
    for name, grow in KEEP:
        for folder in LANE_MASKS:
            for path in folder.glob(f"{name}*.png"):
                mask = load_image(path, 1)[..., 0] > 0.5
                rows = (np.arange(shape[0]) / LANE_SCALE).astype(int).clip(0, mask.shape[0] - 1)
                columns = (np.arange(shape[1]) / LANE_SCALE).astype(int).clip(0, mask.shape[1] - 1)
                kept |= dilate(mask[rows][:, columns], grow)
    return kept


def leafy_top(front: Array, kept: Array) -> Array:
    """The layer with its bushes' flat top (BLOCK_TOP) cut into leaf clumps, outlined, where open sky is
    above it and nothing kept is there: a new layer."""
    height = front.shape[0]
    rows = np.arange(height, dtype=np.float32)[:, None] + 0.5
    columns = np.arange(CARVE_WIDTH, dtype=np.float32)[None, :] + 0.5
    (x0, y0), (x1, y1) = LEAF_LINE
    line = y0 + (columns - x0) * (y1 - y0) / (x1 - x0)
    kept_rows = rows >= line
    for x in np.arange(x0 % LEAF_STEP, CARVE_WIDTH + LEAF_STEP, LEAF_STEP):
        centre_y = y0 + (x - x0) * (y1 - y0) / (x1 - x0) + 2.0
        kept_rows |= (columns - x) ** 2 + (rows - centre_y) ** 2 <= LEAF_RADIUS * LEAF_RADIUS
    is_open = front[BLOCK_TOP - 2 * FRINGE, :CARVE_WIDTH, 3] < 0.5   # Sky over the flat top: it shows.
    cut = ~kept_rows & (rows >= BLOCK_TOP - FRINGE) & is_open[None, :] & ~kept[:, :CARVE_WIDTH]
    result = front.copy()
    result[:, :CARVE_WIDTH, 3] = np.where(cut, 0.0, front[:, :CARVE_WIDTH, 3])
    solid = result[:, :CARVE_WIDTH, 3] > 0.5
    edge = cut & dilate(solid, 1)
    result[:, :CARVE_WIDTH] = outlined(result[:, :CARVE_WIDTH], solid & ~kept[:, :CARVE_WIDTH], edge, LEAF_OUTLINE)
    return result


def outlined(layer: Array, inside: Array, edge: Array, darkening: tuple[float, ...]) -> Array:
    """The layer darkened just inside `inside`, along the `edge` pixels outside it, as the painting's own
    outlines are: a new layer."""
    distance = distance_to(edge, len(darkening) + 1)
    factor = np.ones(distance.shape, np.float32)
    for step, value in enumerate(darkening, start=1):
        factor = np.where(inside & (distance == step), value, factor)
    return np.concatenate([layer[..., :3] * factor[..., None], layer[..., 3:]], axis=2)


# --- Every join ------------------------------------------------------------------------------------------

def joined(left: Room, right: Room) -> tuple[Room, Room]:
    """The two rooms with their colours matched toward the join and their paintings blended at it."""
    offset = left.top - right.top                     # right row = left row + offset
    first = max(0, offset)
    last = min(right.front.shape[0], left.front.shape[0] + offset)
    gain = row_gains(left.front[first - offset:last - offset, -SAMPLE:], right.front[first:last, :SAMPLE])
    distance = np.arange(BAND, dtype=np.float32) + 0.5
    fade = (1.0 - smoothstep(0.0, BAND, distance))[None, :, None]   # 1 at the join, 0 BAND px away.
    tinted_left = left.front.copy()
    tinted_right = right.front.copy()
    band_left = tinted_left[first - offset:last - offset, -BAND:]
    band_left[..., :3] *= np.exp(0.5 * gain[:, None, :] * fade[:, ::-1])
    band_right = tinted_right[first:last, :BAND]
    band_right[..., :3] *= np.exp(-0.5 * gain[:, None, :] * fade)
    np.clip(tinted_left, 0.0, 1.0, out=tinted_left)
    np.clip(tinted_right, 0.0, 1.0, out=tinted_right)
    seam_left, seam_right = blended_seam(tinted_left[first - offset:last - offset, -SEAM:],
                                         tinted_right[first:last, :SEAM])
    tinted_left[first - offset:last - offset, -SEAM:] = seam_left
    tinted_right[first:last, :SEAM] = seam_right
    return Room(left.key, tinted_left, left.top), Room(right.key, tinted_right, right.top)


def row_gains(left: Array, right: Array) -> Array:
    """Per row, the log of the right strip's colour over the left's (both solid enough; smoothed over the
    rows; rows with neither side measured get none)."""
    def mean_colour(strip: Array) -> tuple[Array, Array]:
        alpha = strip[..., 3:]
        total = alpha.sum(axis=1)
        return (strip[..., :3] * alpha).sum(axis=1) / np.maximum(total, EPSILON), total[:, 0] / strip.shape[1]

    left_colour, left_solid = mean_colour(left)
    right_colour, right_solid = mean_colour(right)
    valid = ((left_solid >= MIN_SOLID) & (right_solid >= MIN_SOLID)).astype(np.float32)[:, None]
    gain = (np.log(right_colour + EPSILON) - np.log(left_colour + EPSILON)) * valid
    weight = blur(valid[:, None, :], ROW_BLUR)[:, 0]
    smooth = blur(gain[:, None, :], ROW_BLUR)[:, 0] / np.maximum(weight, EPSILON)
    smooth = np.where(weight > 0.05, smooth, 0.0)
    limit = float(np.log(GAIN_LIMIT))
    return np.clip(smooth, -limit, limit).astype(np.float32)


def blended_seam(left: Array, right: Array) -> tuple[Array, Array]:
    """The two strips at the join, each one's colours blended with the other's mirror image where that is
    solid: half and half at the join, each its own SEAM px away. Each keeps its own alpha."""
    distance = np.arange(SEAM, dtype=np.float32) + 0.5
    share = (0.5 * (1.0 - smoothstep(0.0, SEAM, distance)))[None, :, None]   # The other side's share.
    mirror_of_right = right[:, ::-1]               # Its column next to the join lines up with the left's last.
    mirror_of_left = left[:, ::-1]
    return blended(left, mirror_of_right, share[:, ::-1]), blended(right, mirror_of_left, share)


def blended(layer: Array, other: Array, share: Array) -> Array:
    """The layer's colours blended toward the other's by share, as much as the other is solid; its alpha
    kept, so where it is clear it stays clear (no copy of the other side shows there)."""
    weight = share * other[..., 3:]
    colour = layer[..., :3] * (1.0 - weight) + other[..., :3] * weight
    return np.concatenate([colour, layer[..., 3:]], axis=2).astype(np.float32)


def premultiplied(layer: Array) -> Array:
    return np.concatenate([layer[..., :3] * layer[..., 3:], layer[..., 3:]], axis=2)


def straight(layer: Array) -> Array:
    alpha = layer[..., 3:]
    colour = np.where(alpha > EPSILON, layer[..., :3] / np.maximum(alpha, EPSILON), 0.0)
    return np.concatenate([np.clip(colour, 0.0, 1.0), np.clip(alpha, 0.0, 1.0)], axis=2).astype(np.float32)


if __name__ == "__main__":
    main()
