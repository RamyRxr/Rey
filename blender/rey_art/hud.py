"""The HUD's pieces: which pictures they are cut from, and how they are cut and lined up.

A group holds the states of one thing: the charge vessel empty, its light, and full; a health gem
full, cracking, breaking and empty; a throwing dagger glowing and gone. Or things of one kind: the keys
and the map piece Rey finds, as icons on their iron plates for the HUD's top right, and as they float in
the rooms (those go to assets/art/pickups/). Its pieces are cut out of
their picture's plain background, scaled together so the first is its height in the game times
DETAIL, and put on canvases of one size with their middles at the canvas's middle, so each state
lines up with the others when drawn in the same place. The vessel's light is sized to the empty
vessel's glass and set in it, so the HUD can fill the glass with it from the bottom.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .raster import Array, region_labels
from .sprite_sheet import background_colour, background_mask, cell_masks, on_canvas, scaled, soft_cut

DETAIL = 2.0       # The pieces are this many times their size in the game: sharp on screens bigger than 1080p.
MARGIN = 2         # Empty px round each canvas, so the pieces' edges aren't cut off when drawn smaller.
GLASS_DARK = 0.16  # A vessel's empty glass is darker than this in every channel (its frame is lighter).


@dataclass(frozen=True)
class Piece:
    name: str               # Its file in assets/art/ui/, without .png.
    cell: int               # Which of its picture's pieces it is, counting from the left.
    is_glass: bool = False  # Sized to its group's first piece's glass and set in it (the vessel's light).


@dataclass(frozen=True)
class Group:
    picture: str            # In assets/: the developer's pictures (not committed).
    cells: int              # How many pieces the picture has, side by side...
    height: float           # The first piece's height in the game (px).
    pieces: tuple[Piece, ...]
    rows: int = 1           # ...in this many rows (pieces count across each row, then down).
    folder: str = "ui"      # Where in assets/art/ its pieces go.


GROUPS: tuple[Group, ...] = (
    Group("01_charge_circle.png", 3, 112.0,
          (Piece("vessel_empty", 0), Piece("vessel_light", 1, is_glass=True), Piece("vessel_full", 2))),
    Group("02_health_daggers.png", 6, 52.0,
          (Piece("gem_full", 0), Piece("gem_cracking", 1), Piece("gem_breaking", 2), Piece("gem_empty", 3))),
    Group("02_health_daggers.png", 6, 44.0, (Piece("dagger_glowing", 4), Piece("dagger_gone", 5))),
    # The plates for the keys and the map piece Rey has found (the picture's fifth, empty, is unused).
    Group("collected_objects.png", 5, 60.0, (Piece("found_map_piece", 0), Piece("found_kobo_key", 1),
                                             Piece("found_secret_key", 2), Piece("found_heart_key", 3))),
    # The same four as they float in the rooms: Kobo's key, the secret room's key, the first Heart key
    # and the map piece, in 2 rows of 2.
    Group("Keys_design.png", 2, 84.0, (Piece("kobo_key", 0), Piece("secret_key", 1), Piece("heart_key", 2),
                                       Piece("map_piece", 3)), rows=2, folder="pickups"),
)


def cut_pieces(picture: Array, cells: int, rows: int = 1) -> list[tuple[Array, Array]]:
    """Each of the picture's pieces, left to right and row by row: its RGBA cut and its mask, both
    cropped to it. The pieces are solid: their pale parts (a gem's cream, a stud's shine) are as pale
    as the background."""
    background = background_mask(picture, has_holes=False)
    colour = background_colour(picture)
    pieces: list[tuple[Array, Array]] = []
    for index, mask in enumerate(cell_masks(~background, rows, cells, finds_cells=True)):
        if not mask.any():
            raise ValueError(f"piece {index} is missing")
        rgba = soft_cut(picture, mask, background & ~mask, colour)
        rgba[..., 3] *= mask
        rows = np.flatnonzero(mask.any(axis=1))
        columns = np.flatnonzero(mask.any(axis=0))
        crop = (slice(rows[0], rows[-1] + 1), slice(columns[0], columns[-1] + 1))
        pieces.append((rgba[crop], mask[crop]))
    return pieces


def glass_of(image: Array, mask: Array) -> tuple[float, float, float]:
    """The middle (x, y) and width of a vessel's empty glass: its biggest dark part."""
    dark = mask & (image[..., :3].max(axis=2) < GLASS_DARK)
    labels = region_labels(dark)
    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    if sizes.max() == 0:
        raise ValueError("the vessel has no dark glass")
    ys, xs = np.nonzero(labels == sizes.argmax())
    return (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2, float(xs.max() - xs.min() + 1)


def build_group(group: Group, picture: Array) -> tuple[tuple[str, Array], ...]:
    """The group's pieces (name, RGBA), each on a canvas of the same size, lined up."""
    cut = cut_pieces(picture, group.cells, group.rows)
    first, first_mask = cut[group.pieces[0].cell]
    scale = group.height * DETAIL / first.shape[0]
    named: list[tuple[str, Array, tuple[float, float]]] = []
    for piece in group.pieces:
        image, _mask = cut[piece.cell]
        if piece.is_glass:
            middle_x, middle_y, width = glass_of(first, first_mask)
            small = scaled(image, width * scale / image.shape[1])
            off = ((middle_x - first.shape[1] / 2) * scale, (middle_y - first.shape[0] / 2) * scale)
        else:
            small = scaled(image, scale)
            off = (0.0, 0.0)
        named.append((piece.name, small, (small.shape[1] / 2 - off[0], small.shape[0] / 2 - off[1])))
    return on_canvas(named, MARGIN).images
