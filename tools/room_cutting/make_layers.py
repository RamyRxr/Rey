"""Cut a room picture into three layers from SAM's masks, fill in behind each, and save them for Godot.

A tool for the Rey project, in tools/room_cutting/. It runs with Blender's built-in Python, which has
the picture library the project's image code needs. No Blender window opens:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 make_layers.py PICTURE OUT_DIR \\
        --masks MASKS_DIR [MASKS_DIR ...] --near house_01 willow_tree ... --ground-top 640 \\
        --size 1968 1104 --lift 9 --check CHECK_DIR [--crop 1968 1104] \\
        [--sky sky moon] [--skip laundry_04] [--near-box X0 Y0 X1 Y1 ...] [--names sky forest gameplay] \\
        [--fade-left tree_01 160 ...] [--erase arch_04 ...] [--erase-fill cart ...] [--far windmill ...] \\
        [--blur-behind tree_04 ...] [--smooth-behind tree_24 ...] [--flat 144]

Masks are SAM's (find_objects.py), chosen by the start of their file names. The layers, back to front:
- back: the sky (--sky), with the sky painted in behind everything else; further down, behind the
  middle layer, a blur of that layer (not the picture: where the game blends two rooms' backgrounds
  at a join, a little of the back layer shows through, and the picture's near things showed there
  faintly, a lantern beside its own);
- middle: everything else that is far away, painted in behind the room down from the skyline;
- front: the room itself: the near finds (--near, less --skip), whatever isn't sky inside each
  --near-box, and all of the ground (picture rows from --ground-top down).
Far pixels above the skyline join the sky: gaps between SAM's masks, not things of their own. A far
thing that rises above the skyline (--far NAME ...: a windmill's sails) stays whole in the middle
layer instead, so its top doesn't come apart from the rest as the layers slide.
Behind a far thing that stands up into a sky made of misty forest (--blur-behind NAME ...: a tree
under a canopy, where the room's own sky mask takes the mist into the back layer), the back layer is
that blur too, as below the line: painted-in sky there is pale, and peeked out beside the thing as the
layers slid.
Behind a big near thing that the layers behind slide out from (--smooth-behind NAME ...: a wide trunk
and its canopy, with any --near-box that overlaps them), the layers behind are painted in smoothly
instead of from patches: the back layer from the open sky around it, the middle layer from the far
things around it only (not the sky), and where it hides the skyline, the middle layer's top carries on
the bumps of the skyline beside it (mirrored from each side) instead of running straight across. A
pocket of sky it closes in all round (a hole in the leaves) joins the room's layer, whole: the light
in it (a lantern's or a door's glow on the mist) then stays with the thing instead of sliding off.
Round such a thing the room's layer reaches the REPAINT px over the paint-in's edge, so the picture
shows there as painted when the layers are at rest (the smooth paint-in was lighter than the dark
outlines it took the place of: a pale rim round a bush).
Patches came out blotchy in the sky behind the leaves and lighter than the forest beside the trunk, and
showed as the layers slid (pale patches in the canopy's gaps, a misty column beside the trunk); a
mirror image of what stands beside it came out in streaks wherever its outline slants.
A near thing that runs off the picture's left edge (--fade-left NAME WIDTH, its mask's name start and
a width in picture px) fades out toward that edge in the front layer, so in the game it doesn't end
in a straight line against the room beside it: the backgrounds there blend into that room's.
A near thing the next room shows whole (--erase NAME ...: a repeat cut off this room) leaves the front
layer, so the layer painted in behind it shows instead of a sliver of it at the cut. With
--erase-fill NAME ... its place is painted in instead, from the front layer's own pixels around it
(its see-through gaps too), as if it weren't there: the fence, grass and path behind a cart carry on
to the cut instead of leaving a hole in the ground.
A room shown flat (--flat WIDTH, in picture px) has the whole picture in its front layer, solid: nothing
behind it shows, so nothing slides, and every tree looks as painted wherever the camera is. Only in its
first and last WIDTH px does what is see-through in the front layer fade in, from nothing at the
room's edge: there the layers behind still show, and blend into the room's beside it.
SAM's masks stop a pixel or two inside a thing's painted outline. So each layer in front reaches
OUTLINE px past its mask, outline included, and the layers behind it are painted in REPAINT px under
it: no outline is left behind in a back layer, to show beside the thing when the layers slide.
Stacked, the layers give back the picture but for a soft pixel or two along each outline. They are
saved at --size as NAME_0.webp (the names the project's layers.json uses), moved up --lift px
(so the painted path lands on the room's floor line; a negative lift moves it down, its top rows
mirrored above it), then cut to --crop from the top-left if given
(a picture scaled past the room loses only its bottom, plain earth). CHECK_DIR, kept out of git, gets check.png
(the picture above the stack) and each layer alone on a checkerboard, to judge the cut and the fill.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np

PROJECT_BLENDER_FOLDER = Path(__file__).resolve().parents[2] / "blender"
sys.path.insert(0, str(PROJECT_BLENDER_FOLDER))

from rey_art.patch_fill import fill_hidden, smooth_fill  # noqa: E402  (needs the path above)
from rey_art.raster import Array, blur, dilate, erode, load_image, region_labels, resized, save_image  # noqa: E402

UNDER_GROUND: int = 60       # The middle layer carries on this far (px) below the ground's top, then stops.
SOFT_EDGE: float = 1.0       # Blur (px) of each layer's outline.
OUTLINE: int = 2             # A layer in front reaches this far (px) past its mask...
REPAINT: int = 5             # ...and is painted in this far under, behind it (dark outlines reach ~4 px).
SKYLINE_LOOK: int = 4        # Rows below the sky's lowest pixel that are looked at for the far layer.
THIN: int = 3                # Far strips under about twice this wide are gaps between SAM's masks.
SKY_SEARCH: float = 0.65     # The skyline is looked for in this top share of the picture.
SKY_REACH: int = 200         # The back layer is painted in down to the lowest skyline this far around...
SKY_MARGIN: int = 60         # ...plus this much.
CHECK_GAP: int = 12
CHECKER: int = 16            # Checkerboard square size (px) behind the layers shown alone.
MIN_ALPHA: float = 1.0e-3    # Painted-in colours are divided by their alpha, at least this.
FAR_BLUR: float = 8.0        # Below the painted-in sky, the back layer is the middle layer blurred this much (px)...
FAR_FEATHER: int = 40        # ...fading in over the sky's last this many rows (still well under the skyline).
BEHIND_REACH: int = 4        # --blur-behind: the blur reaches this far (px) past the far thing's mask.
BUMPS_ACROSS: int = 24       # --smooth-behind: the skyline's bumps are what it has over its average across this many columns.
RELAX_STEPS: int = 40        # --smooth-behind: steps that settle the paint-in on each level, coarse to fine.


def masks_of(folders: list[Path], names: list[str], skip: list[str], shape: tuple[int, int]) -> Array:
    """Every mask whose file name starts with one of the names (and isn't skipped), joined into one.
    A name no file starts with is reported: misspelled, its thing would quietly stay where it was."""
    joined = np.zeros(shape, bool)
    for name in names:
        paths = [path for folder in folders for path in sorted(folder.glob(f"{name}*.png"))]
        if not paths:
            print(f"Warning: no mask's file name starts with {name!r}", file=sys.stderr)
        for path in paths:
            if path.stem not in skip:
                joined = joined | (load_image(path, channels=1)[..., 0] > 0.5)
    return joined


def boxes_mask(boxes: list[list[int]], shape: tuple[int, int]) -> Array:
    """True inside each box (left, top, right, bottom; picture pixels)."""
    inside = np.zeros(shape, bool)
    for left, top, right, bottom in boxes:
        inside[top:bottom, left:right] = True
    return inside


def skyline(sky: Array, far: Array) -> tuple[Array, Array]:
    """For each column, the first row below the sky, and whether it is seen there. Where the room hides
    it, it runs straight across."""
    height, width = sky.shape
    search = round(height * SKY_SEARCH)
    solid_far = dilate(erode(far, THIN), THIN)
    known_columns: list[int] = []
    known_rows: list[int] = []
    for column in range(width):
        rows = np.flatnonzero(sky[:search, column])
        if rows.size == 0:
            continue
        below = int(rows[-1]) + 1
        if solid_far[below:below + SKYLINE_LOOK, column].any():
            known_columns.append(column)
            known_rows.append(below)
    if not known_columns:
        raise ValueError("The sky never meets the far layer: no skyline to follow")
    line = np.interp(np.arange(width), known_columns, known_rows)
    seen = np.zeros(width, bool)
    seen[known_columns] = True
    return np.round(line).astype(int), seen


def bumpy_across(line: Array, seen: Array, columns: Array) -> Array:
    """The skyline with each stretch it runs straight across (unseen columns, among the columns given)
    carrying on the bumps of the skyline beside it, mirrored: those on the left fading out toward the
    right end, those on the right toward the left end. A new line."""
    width = line.size
    padded = np.pad(line.astype(np.float32), BUMPS_ACROSS // 2, mode="edge")
    average = np.lib.stride_tricks.sliding_window_view(padded, 2 * (BUMPS_ACROSS // 2) + 1).mean(axis=1)
    bumps = line - average
    out = line.astype(np.float32)
    flags = np.concatenate([[False], ~seen & columns, [False]])
    edges = np.flatnonzero(flags[1:] != flags[:-1])
    for start, end in zip(edges[::2], edges[1::2]):
        if start == 0 or end == width:
            continue
        steps = np.arange(end - start)
        share = (steps + 0.5) / (end - start)
        from_left = bumps[np.clip(start - 1 - steps, 0, width - 1)]
        from_right = bumps[np.clip(end + steps[::-1], 0, width - 1)]
        straight = average[start - 1] + (average[end] - average[start - 1]) * share
        out[start:end] = straight + (1.0 - share) * from_left + share * from_right
    return np.round(out).astype(int)


def rows_above(line: Array, shape: tuple[int, int]) -> Array:
    """True above the line (one row per column)."""
    return np.arange(shape[0])[:, None] < line[None, :]


def lowest_around(line: Array, reach: int) -> Array:
    """Each column's lowest (largest) row of the line within reach columns."""
    padded = np.pad(line, reach, mode="edge")
    windows = np.lib.stride_tricks.sliding_window_view(padded, 2 * reach + 1)
    return windows.max(axis=1)


def back_layer(picture: Array, sky: Array, line: Array) -> Array:
    """The sky, painted in behind the far layer and the room down past the skyline."""
    needed = rows_above(lowest_around(line, SKY_REACH) + SKY_MARGIN, sky.shape)
    open_sky = erode(sky, REPAINT)
    filled = fill_hidden(picture, open_sky | ~needed, usable=open_sky)
    return np.concatenate([filled, np.ones((*sky.shape, 1), np.float32)], axis=2)


def far_below(back: Array, middle: Array, line: Array, behind: Array) -> Array:
    """The back layer with the picture it keeps below the painted-in sky swapped for a blur of the
    middle layer, where that layer covers it: a new layer. The blur works on colours times alpha, so
    the sky in the middle layer's gaps doesn't tint it. Behind the far things in behind (a mask), it
    is the blur too, however high they are, not painted-in sky."""
    rows = np.arange(back.shape[0], dtype=np.float32)[:, None]
    picture_starts = lowest_around(line, SKY_REACH) + SKY_MARGIN
    below = np.clip((rows - (picture_starts - FAR_FEATHER)[None, :]) / FAR_FEATHER, 0.0, 1.0)
    if behind.any():
        below = np.maximum(below, blur(dilate(behind, BEHIND_REACH).astype(np.float32), SOFT_EDGE))
    alpha = middle[..., 3:]
    weight = below[..., None] * alpha
    soft = blur(middle[..., :3] * alpha, FAR_BLUR) / np.maximum(blur(alpha, FAR_BLUR), MIN_ALPHA)
    colours = back[..., :3] * (1.0 - weight) + np.clip(soft, 0.0, 1.0) * weight
    return np.concatenate([colours, back[..., 3:]], axis=2).astype(np.float32)


def middle_layer(picture: Array, back: Array, sky: Array, near: Array, far: Array, line: Array,
                 ground_top: int) -> Array:
    """The far forest and houses, painted in behind the room from the skyline down."""
    shape = sky.shape
    above_line = rows_above(line, shape)
    in_use = rows_above(np.full(shape[1], ground_top + UNDER_GROUND), shape)
    hidden = dilate(near, REPAINT) & ~sky & ~above_line & in_use
    start = np.where((near & above_line)[..., None], back[..., :3], picture)
    filled = fill_hidden(start, ~hidden, usable=far & ~hidden)
    outline = dilate(far | hidden, OUTLINE)
    return np.concatenate([filled, blur(outline.astype(np.float32), SOFT_EDGE)[..., None]], axis=2)


def front_layer(picture: Array, near: Array, over: Array | None = None) -> Array:
    """The room: the picture's own pixels, with a soft outline, over the area given too (if any)."""
    outline = dilate(near, OUTLINE)
    if over is not None:
        outline = outline | over
    return np.concatenate([picture, blur(outline.astype(np.float32), SOFT_EDGE)[..., None]], axis=2)


def boxes_touching(boxes: list[list[int]], mask: Array) -> Array:
    """True inside each box that overlaps the mask."""
    inside = np.zeros(mask.shape, bool)
    for box in boxes:
        area = boxes_mask([box], mask.shape)
        if (area & mask).any():
            inside |= area
    return inside


def enclosed(sky: Array, things: Array) -> Array:
    """The sky's pockets that things close in all round: its regions that neither touch the picture's
    edge nor anything but things."""
    labels = region_labels(sky)
    is_open = np.zeros(int(labels.max()) + 1, bool)
    is_open[labels[dilate(~things & ~sky, 1) & sky]] = True
    edge = np.ones(sky.shape, bool)
    edge[1:-1, 1:-1] = False
    is_open[labels[edge & sky]] = True
    is_open[0] = True
    return ~is_open[labels]


def smoothed(layer: Array, known: Array, hidden: Array) -> Array:
    """The layer's colours with those where hidden painted in smoothly from the known ones."""
    return np.where(hidden[..., None], membrane_fill(layer[..., :3], known & ~hidden), layer[..., :3])


def membrane_fill(image: Array, known: Array) -> Array:
    """The image with its unknown pixels painted in as smoothly as can be from the known ones (each the
    average of its four neighbours, like a membrane stretched over the known pixels), so the nearest
    known pixels count most. Worked out on a half-size copy first, then settled RELAX_STEPS times."""
    height, width = known.shape
    if known.all() or min(height, width) <= 4:
        return smooth_fill(image, known)
    pad = ((0, height % 2), (0, width % 2))
    weight = np.pad(known.astype(np.float32), pad)
    held = np.pad(image * known[..., None], (*pad, (0, 0)))
    total = weight[0::2, 0::2] + weight[1::2, 0::2] + weight[0::2, 1::2] + weight[1::2, 1::2]
    summed = held[0::2, 0::2] + held[1::2, 0::2] + held[0::2, 1::2] + held[1::2, 1::2]
    small = membrane_fill(summed / np.maximum(total, 1.0)[..., None], total > 0.0)
    out = np.where(known[..., None], image, resized(small, width, height, "triangle"))
    for _ in range(RELAX_STEPS):
        padded = np.pad(out, ((1, 1), (1, 1), (0, 0)), mode="edge")
        average = (padded[:-2, 1:-1] + padded[2:, 1:-1] + padded[1:-1, :-2] + padded[1:-1, 2:]) * 0.25
        out = np.where(known[..., None], out, average)
    return out


def smoothed_behind(back: Array, middle: Array, things: Array, sky: Array, far: Array, near: Array,
                    tops: Array, ground_top: int) -> tuple[Array, Array]:
    """The back and middle layers painted in smoothly behind things (near things and the REPAINT px
    around them): the back layer from the open sky, the middle layer from the far things not near them,
    its top there at tops (a skyline). New layers."""
    shape = sky.shape
    open_sky = erode(sky, REPAINT)
    back = np.concatenate([smoothed(back, open_sky, things & ~open_sky), back[..., 3:]], axis=2)
    in_use = rows_above(np.full(shape[1], ground_top + UNDER_GROUND), shape)
    below = dilate(near, REPAINT) & ~sky & ~rows_above(tops, shape) & in_use
    solid = blur(dilate(far | below, OUTLINE).astype(np.float32), SOFT_EDGE)
    colours = smoothed(middle, far & ~dilate(near, REPAINT), things & ~far)
    alpha = np.where(things, solid, middle[..., 3])
    return back, np.concatenate([colours, alpha[..., None]], axis=2).astype(np.float32)


def faded_left(front: Array, mask: Array, width: int) -> Array:
    """The front layer with a near thing (its mask) fading out toward the picture's left edge over
    width px, its outline included: a new layer."""
    ramp = np.clip(np.arange(front.shape[1], dtype=np.float32) / width, 0.0, 1.0)
    ramp = ramp * ramp * (3.0 - 2.0 * ramp)   # Smoothstep: no crease where the fade starts.
    alpha = np.where(dilate(mask, OUTLINE + 1), front[..., 3] * ramp[None, :], front[..., 3])
    return np.concatenate([front[..., :3], alpha[..., None]], axis=2)


def erased(front: Array, mask: Array) -> Array:
    """The front layer without a near thing (its mask, outline included): a new layer."""
    alpha = np.where(dilate(mask, OUTLINE + 1), 0.0, front[..., 3])
    return np.concatenate([front[..., :3], alpha[..., None]], axis=2)


def erased_and_filled(front: Array, mask: Array) -> Array:
    """The front layer without a near thing (its mask, outline included), its place painted in from
    the layer's own pixels around it, see-through ones too: a new layer. The fill works on colours
    times alpha, so what shows through the gaps (the far layers' colours) doesn't tint it."""
    hole = dilate(mask, OUTLINE + 1)
    alpha = front[..., 3:]
    filled = fill_hidden(np.concatenate([front[..., :3] * alpha, alpha], axis=2), ~hole)
    new_alpha = np.clip(filled[..., 3:], 0.0, 1.0)
    colours = np.clip(filled[..., :3] / np.maximum(new_alpha, MIN_ALPHA), 0.0, 1.0)
    painted = np.concatenate([colours, new_alpha], axis=2)
    return np.where(hole[..., None], painted, front)


def flat(front: Array, width: int) -> Array:
    """The front layer solid all over (the picture's own pixels), but for its first and last width px,
    where its see-through parts fade in from nothing at the edge (smoothly): a new layer."""
    columns = np.arange(front.shape[1], dtype=np.float32) + 0.5
    ramp = np.clip(np.minimum(columns, front.shape[1] - columns) / width, 0.0, 1.0)
    ramp = ramp * ramp * (3.0 - 2.0 * ramp)   # Smoothstep: no crease where the fade starts.
    alpha = np.maximum(front[..., 3], ramp[None, :])
    return np.concatenate([front[..., :3], alpha[..., None]], axis=2)


def stacked(layers: list[Array]) -> Array:
    """The layers drawn back to front."""
    result = layers[0][..., :3] * layers[0][..., 3:]
    for layer in layers[1:]:
        alpha = layer[..., 3:]
        result = layer[..., :3] * alpha + result * (1.0 - alpha)
    return result


def scaled(layer: Array, width: int, height: int, lift: int) -> Array:
    """The layer at a new size, its colour weighted by its alpha (no dark fringes), moved up lift px
    (its bottom rows repeated to fill in under it), or down -lift px (its top rows mirrored above it,
    so the sky goes on as painted; its bottom rows, plain earth, go)."""
    alpha = layer[..., 3:]
    weighted = np.clip(resized(np.concatenate([layer[..., :3] * alpha, alpha], axis=2), width, height), 0.0, 1.0)
    new_alpha = weighted[..., 3:]
    colour = np.where(new_alpha > 1e-4, weighted[..., :3] / np.maximum(new_alpha, 1e-4), 0.0)
    result = np.concatenate([np.clip(colour, 0.0, 1.0), new_alpha], axis=2)
    if lift > 0:
        return np.concatenate([result[lift:], np.repeat(result[-1:], lift, axis=0)], axis=0)
    if lift < 0:
        drop = -lift
        return np.concatenate([result[:drop][::-1], result[:-drop]], axis=0)
    return result


def on_checkerboard(layer: Array) -> Array:
    """The layer drawn over grey squares, so its see-through parts show."""
    rows, columns = np.indices(layer.shape[:2]) // CHECKER
    board = np.where((rows + columns) % 2 == 0, 0.35, 0.55).astype(np.float32)[..., None]
    alpha = layer[..., 3:]
    return layer[..., :3] * alpha + board * (1.0 - alpha)


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("picture", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--masks", type=Path, nargs="+", required=True)
    parser.add_argument("--near", nargs="+", required=True)
    parser.add_argument("--sky", nargs="+", default=["sky", "moon"])
    parser.add_argument("--skip", nargs="*", default=[])
    parser.add_argument("--near-box", type=int, nargs=4, action="append", default=[],
                        metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    parser.add_argument("--ground-top", type=int, required=True)
    parser.add_argument("--size", type=int, nargs=2, metavar=("WIDTH", "HEIGHT"), required=True)
    parser.add_argument("--lift", type=int, default=0)
    parser.add_argument("--crop", type=int, nargs=2, metavar=("WIDTH", "HEIGHT"))
    parser.add_argument("--names", nargs=3, default=["back", "middle", "front"])
    parser.add_argument("--check", type=Path, required=True)
    parser.add_argument("--fade-left", nargs=2, action="append", default=[], metavar=("NAME", "WIDTH"))
    parser.add_argument("--erase", nargs="+", default=[])
    parser.add_argument("--erase-fill", nargs="+", default=[])
    parser.add_argument("--far", nargs="+", default=[])
    parser.add_argument("--blur-behind", nargs="+", default=[])
    parser.add_argument("--smooth-behind", nargs="+", default=[])
    parser.add_argument("--flat", type=int, default=0, metavar="WIDTH")
    return parser.parse_args()


def main() -> None:
    arguments = parse_arguments()
    picture = load_image(arguments.picture)
    shape = picture.shape[:2]
    found_sky = masks_of(arguments.masks, arguments.sky, arguments.skip, shape)
    near = masks_of(arguments.masks, arguments.near, arguments.skip, shape)
    near = near | (boxes_mask(arguments.near_box, shape) & ~found_sky)
    near[arguments.ground_top:] = True
    sky = found_sky & ~near
    far = ~sky & ~near
    line, seen = skyline(sky, far)
    above_line = rows_above(line, shape)
    sky = sky | (far & above_line)
    far = far & ~above_line
    whole = masks_of(arguments.masks, arguments.far, arguments.skip, shape) & ~near
    sky = sky & ~whole
    far = far | whole

    things = np.zeros(shape, bool)
    if arguments.smooth_behind:
        named = masks_of(arguments.masks, arguments.smooth_behind, arguments.skip, shape)
        named = (named | boxes_touching(arguments.near_box, named)) & near
        pockets = enclosed(sky, dilate(named, REPAINT))
        near, sky = near | pockets, sky & ~pockets
        things = dilate(named | pockets, REPAINT)

    start = time.perf_counter()
    back = back_layer(picture, sky, line)
    middle = middle_layer(picture, back, sky, near, far, line, arguments.ground_top)
    if things.any():
        tops = bumpy_across(line, seen, things.any(axis=0))
        back, middle = smoothed_behind(back, middle, things, sky, far, near, tops, arguments.ground_top)
    behind = masks_of(arguments.masks, arguments.blur_behind, arguments.skip, shape) & far
    back = far_below(back, middle, line, behind)
    front = front_layer(picture, near, things)
    for name, width in arguments.fade_left:
        front = faded_left(front, masks_of(arguments.masks, [name], [], shape), int(width))
    for name in arguments.erase:
        front = erased(front, masks_of(arguments.masks, [name], [], shape))
    for name in arguments.erase_fill:
        front = erased_and_filled(front, masks_of(arguments.masks, [name], [], shape))
    if arguments.flat > 0:
        front = flat(front, arguments.flat)
    seconds = time.perf_counter() - start

    layers = dict(zip(arguments.names, (back, middle, front)))
    difference = np.abs(stacked(list(layers.values())) - picture)
    print(f"Filled in {seconds:.1f} s. Stacked vs picture: largest difference "
          f"{difference.max() * 255:.1f}/255, average {difference.mean() * 255:.3f}/255")

    width, height = arguments.size
    for name, layer in layers.items():
        sized = scaled(layer, width, height, arguments.lift)
        if arguments.crop:
            sized = sized[:arguments.crop[1], :arguments.crop[0]]
        save_image(arguments.out / f"{name}_0.webp", sized)
    gap = np.ones((CHECK_GAP, shape[1], 3), np.float32)
    save_image(arguments.check / "check.png", np.concatenate([picture, gap, stacked(list(layers.values()))]))
    for name, layer in layers.items():
        save_image(arguments.check / f"layer_{name}.png", on_checkerboard(layer))
    print(f"Saved {', '.join(layers)} at {width}x{height} (lifted {arguments.lift} px) in {arguments.out}")


if __name__ == "__main__":
    main()
