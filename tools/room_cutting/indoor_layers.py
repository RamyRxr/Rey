"""Cuts a night picture of a room indoors into its layers for the game: the room, and (if it has
windows) the night seen through them, which slides a little behind the glass as the camera moves.

A tool for the Rey project, in tools/room_cutting/. Run it with Blender's built-in Python:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 indoor_layers.py \\
        PICTURE OUT --size 2208 1104 --lift 26 [--window X0 Y0 X1 Y1 ...] --check CHECK_DIR

Indoors there is no sky, far forest or skyline to cut along (make_layers.py's job outdoors): the
whole picture is the room's layer, gameplay_0.webp. A room with windows (--window, a box round each,
in picture px; repeat it) gets a back layer too, sky_0.webp: its glass (bright blue, well above red
and green, in those boxes) is cut out of the room's layer, and the night it shows is painted on past
the glass, behind the mullions and frames, so it never runs out as it slides. Both are scaled to
--size and moved up --lift px as make_layers.py's are (their bottom rows repeated under them).
CHECK_DIR gets check.png (the picture above the stacked layers) and each layer alone.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

import make_layers  # Puts the project's blender folder on the path for the imports below.
from make_layers import CHECK_GAP, REPAINT, front_layer, on_checkerboard, scaled, stacked
from rey_art.patch_fill import fill_hidden  # noqa: E402
from rey_art.raster import Array, dilate, erode, load_image, region_labels, save_image  # noqa: E402

GLASS_BLUE_EXCESS: float = 0.2   # Glass is this much bluer than its red and green...
GLASS_BLUE: float = 0.4          # ...and at least this blue.
MIN_PANE: int = 60               # A piece of glass smaller than this (px) is a glint on a frame...
MAX_SPECK: int = 120             # ...and a darker piece inside the glass smaller than this, a pine's tip.
VIEW_REACH: int = 32             # The night is painted on this far (picture px) past the glass: more
                                 # than the layer slides (about 20 game px each way).
DARK: tuple[float, float, float] = (0.03, 0.04, 0.09)   # The back layer away from the windows.

Box = tuple[int, int, int, int]   # Left, top, right, bottom (right and bottom left out).


def boxes_mask(shape: tuple[int, int], boxes: list[Box]) -> Array:
    """True inside any of the boxes."""
    inside = np.zeros(shape, bool)
    for left, top, right, bottom in boxes:
        inside[top:bottom, left:right] = True
    return inside


def without_small(mask: Array, least: int) -> Array:
    """The mask less its pieces smaller than least px."""
    labels = region_labels(mask)
    sizes = np.bincount(labels.ravel())
    return mask & (sizes[labels] >= least)


def glass_mask(picture: Array, windows: list[Box]) -> Array:
    """The windows' glass: what is bright blue in their boxes, in panes (no glints on the frames),
    with the darker specks inside it (pine tips seen through it) taken in."""
    inside = boxes_mask(picture.shape[:2], windows)
    red, green, blue = picture[..., 0], picture[..., 1], picture[..., 2]
    glass = without_small(inside & (blue - np.maximum(red, green) > GLASS_BLUE_EXCESS) & (blue > GLASS_BLUE), MIN_PANE)
    rest = inside & ~glass
    return glass | (rest & ~without_small(rest, MAX_SPECK))


def back_layer(picture: Array, glass: Array) -> Array:
    """The night through the windows, painted on past their glass, and dark away from them."""
    known = erode(glass, REPAINT)   # Away from the frames' dark outlines.
    needed = dilate(glass, VIEW_REACH)
    filled = fill_hidden(picture, known | ~needed, usable=known)
    colours = np.where(needed[..., None], filled, np.array(DARK, np.float32))
    return np.concatenate([colours, np.ones((*glass.shape, 1), np.float32)], axis=2).astype(np.float32)


def layers_of(picture: Array, windows: list[Box]) -> dict[str, Array]:
    """The back layer (only with windows) and the room's, by the names the project's layers.json uses."""
    if not windows:
        return {"gameplay": np.concatenate([picture, np.ones((*picture.shape[:2], 1), np.float32)], axis=2)}
    glass = glass_mask(picture, windows)
    print(f"Glass: {int(glass.sum())} px in {len(windows)} windows")
    return {"sky": back_layer(picture, glass), "gameplay": front_layer(picture, ~glass)}


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("picture", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--size", type=int, nargs=2, metavar=("WIDTH", "HEIGHT"), required=True)
    parser.add_argument("--lift", type=int, default=0)
    parser.add_argument("--window", type=int, nargs=4, action="append", default=[],
                        metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    parser.add_argument("--check", type=Path, required=True)
    return parser.parse_args()


def main() -> None:
    arguments = parse_arguments()
    arguments.out.mkdir(parents=True, exist_ok=True)
    arguments.check.mkdir(parents=True, exist_ok=True)
    picture = load_image(arguments.picture, channels=3)
    layers = layers_of(picture, [tuple(box) for box in arguments.window])
    difference = np.abs(stacked(list(layers.values())) - picture)
    print(f"Stacked vs picture: largest difference {difference.max() * 255:.1f}/255, "
          f"average {difference.mean() * 255:.3f}/255")
    width, height = arguments.size
    for name, layer in layers.items():
        save_image(arguments.out / f"{name}_0.webp", scaled(layer, width, height, arguments.lift))
        save_image(arguments.check / f"layer_{name}.png", on_checkerboard(layer))
    gap = np.ones((CHECK_GAP, picture.shape[1], 3), np.float32)
    save_image(arguments.check / "check.png", np.concatenate([picture, gap, stacked(list(layers.values()))]))
    print(f"Saved {', '.join(layers)} at {width}x{height} (lifted {arguments.lift} px) in {arguments.out}")


if __name__ == "__main__":
    main()
