"""Cuts a character's poses out of an AI pose sheet into animation frames for Godot.

A pose sheet is a grid of poses of one character on a plain background (prompts/characters/).
Each pose is cut out with soft edges, cleared of any wall or ladder drawn in with it, resized to its
size in the game, and placed on a canvas shared by all the character's frames, so that the point it
stands on is at the same spot in every frame: the middle of its torso, at its feet. In the air,
where its feet are free, its torso sets where it is.

Needs numpy and OpenImageIO (Blender's Python). Images are float32 arrays with values 0 to 1;
nothing here changes its arguments.
"""
from __future__ import annotations

from collections.abc import Collection, Sequence
from dataclasses import dataclass

import numpy as np

from .raster import Array, dilate, erode, region_labels, resized, touching, without_small_regions

BACKGROUND_TOLERANCE = 0.06   # A pixel this close to the sheet's edge colour is background...
EDGE_REACH = 2                # ...and the character's edge, this many px from it, is blended into it.
EDGE_CONTRAST = 0.35          # How far from the background a pixel must be to be wholly the character.
SMALLEST_PART = 40            # Smaller loose bits are specks, px.
SMALLEST_HOLE = 30            # Background seen through a gap in the figure, at least this big (px):
                              # smaller patches of its colour are highlights.
SKIN_RED = 0.04               # Pale skin is as light as the background, but redder than blue by this much more
                              # (on average): never a gap.
PROP_SATURATION = 0.03        # Props (walls, ladders) are a flat mid grey: less saturated than this (the
                              # character's own greys, like the wraps on Rey's arms, are a little warm)...
PROP_LIGHT = (0.2, 0.66)      # ...and this light (the character's darks and lights are outside it)...
PROP_SPAN = 0.5               # ...in long bars: grey for this share of the pose's height down a column (or
                              # of its width along a row). The character's own greys are never that long.
PROP_HIDDEN = 0.25            # A rail he climbs in front of is grey down at least this share of the pose,
                              # and from its top to its bottom (PROP_SPAN at least) no background breaks it.
PROP_RUNG = 0.35              # Between two rails, a row grey across this share of the gap is a rung's.
PROP_SMALLEST = 0.05          # A prop's piece is at least this share of its biggest: smaller grey bits in
                              # its columns are the character's (a fleck of his wraps over a rail).
PROP_JOIN = 1                 # Grey touching a prop's through a line this thin (px) is the character's.
PROPS_DRAWN_AT = 300          # The next three are for poses this tall (px, with the prop); they scale.
PROP_LINE = 3                 # A prop's outlines are this thin, px: thinner than the character's parts.
                              # Next to the prop, a px thicker: its rungs go too.
SMALLEST_BODY_PART = 120      # Without the prop, a piece of the character this big (px) stays.
TRAPPED_REACH = 24            # Background this close to a prop (px), trapped between it and the
TRAPPED_TOLERANCE = 0.08      # character, goes too: pixels this close to the background's colour,
SHADOW_LIGHT = 0.3            # and the prop's shadow: a cool grey-blue this light, at most this
SHADOW_SATURATION = 0.4       # saturated (the character's own lights are warm, its blues strong).
TORSO_TOLERANCE = 0.09        # A pixel this close to the torso's colour is the torso.
MARK_SHARE = 0.06             # In a pose with marks, parts smaller than this share of its biggest go.
GLOW_LIGHT = 0.75             # A glow drawn round a pose (his heal's) is lighter than this, and bluer
GLOW_COOL = 0.02              # than red by this much: the character's own lights are warm.
GLOW_REACH = 14               # It fades out up to this far (px) past the pose's cut...
GLOW_FLOOR = 0.03             # ...where it is no further from the background's colour than its noise.
GLOW_STRENGTH = 0.35          # This far from the background's colour, it shows fully.
CHAIN_WIDTH = 0.1             # A chain he climbs runs down through the pose, alone in its top and bottom
                              # rows: each at most this share of the pose's height wide...
CHAIN_EDGE = 3                # ...with its soft edge this many px past their columns.
CHAIN_SATURATION = 0.2        # In the chain's columns his own colours (skin, boots, cloak) are more
CHAIN_LIGHT = 0.15            # saturated than this and lighter than this: the chain's greys and his
                              # outlines are neither.
CHAIN_PART = 3                # A row with this many px of him in it (at least) is his.
STILL_DARK = 0.2              # Lining up a steady pose: its hair and outlines (darker than this) and its
CLOAK_BLUE = 0.12             # cloak (bluer than red by this much, and less green than this, unlike his
CLOAK_GREEN = 0.5             # dagger's blade) move, so they are left out; the rest of him is still...
STEADY_REACH = (12, 4)        # ...and is moved at most this far (x, y px, at its size in the game) to line up.


@dataclass(frozen=True)
class Pose:
    """One pose of the sheet. In the air (not grounded) its torso, not its feet, sets where it is."""

    name: str
    is_grounded: bool = True
    has_props: bool = False     # A wall or ladder is drawn with it, to take out.
    is_mirrored: bool = False   # Drawn facing left: turned round to face right like the others.
    has_marks: bool = False     # Loose marks (a "!", a swirl, dust puffs) are drawn beside it, to take out.
    is_alone: bool = False      # A thing drawn on its own (a bolt): kept off the shared canvas, cropped.
    has_glow: bool = False      # A glow is drawn round it, fading into the background: it fades out
                                # in the cut too, instead of ending at its edge.
    size: float = 1.0           # Drawn at this share of its sheet's size (an AI sheet draws some rows
                                # smaller): scaled up by as much more, to match the others.
    has_chain: bool = False     # A chain he climbs runs down through it: taken out above and below him.
    is_from_behind: bool = False  # Seen from behind on its ladder or chain (has_props or has_chain):
                                  # placed across by their middle (his cloak hides his torso), and down by
                                  # his own whole middle.
    is_steady: bool = False     # Only its cloak and hair move (an idle drawn over many pictures): the
                                # first steady pose stays put, and each after it is moved to line the
                                # rest of it up with that first one.


@dataclass(frozen=True)
class Sheet:
    """A pose sheet: a grid of rows x columns poses, given in reading order."""

    file: str
    rows: int
    columns: int
    poses: tuple[Pose, ...]
    standing: str = ""          # A pose drawn at this sheet's size (on any of the character's sheets),
                                # whose height is the character's, if the character's standing pose isn't.
    finds_cells: bool = False   # Its rows and columns aren't evenly spaced: they are split at the gaps.
    painted: tuple[tuple[int, int], ...] = ()   # Spots in its figures as grey as the background (a sleeve, a
                                # shine on armour), which would be cut as gaps: a point (x, y px) in each.
    smallest_hole: int = SMALLEST_HOLE   # Background seen through a gap this big (px) or bigger is cut.

    def __post_init__(self) -> None:
        if len(self.poses) != self.rows * self.columns:
            raise ValueError(f"{self.file}: {len(self.poses)} poses for {self.rows} x {self.columns} cells")


@dataclass(frozen=True)
class CutPose:
    """A pose cut out: straight-alpha RGBA, and where it stands in it (x, y px)."""

    name: str
    image: Array
    anchor: tuple[float, float]


@dataclass(frozen=True)
class Frames:
    """All of a character's frames on one shared canvas, the point it stands on at feet (x, y px)."""

    images: tuple[tuple[str, Array], ...]
    feet: tuple[int, int]

    @property
    def size(self) -> tuple[int, int]:
        height, width = self.images[0][1].shape[:2]
        return width, height


# --- Cutting -------------------------------------------------------------------------------------

def background_colour(sheet: Array) -> Array:
    edge = np.concatenate([sheet[0], sheet[-1], sheet[:, 0], sheet[:, -1]])
    return np.median(edge[:, :3], axis=0).astype(np.float32)


def background_mask(sheet: Array, has_holes: bool = True, painted: Sequence[tuple[int, int]] = (),
                    smallest_hole: int = SMALLEST_HOLE) -> Array:
    """The sheet's plain background: pixels of its edge colour (not a light shirt), joined to its edge or
    (has_holes) seen through a gap in a figure (between an arm and the body, inside a ring) of at least
    smallest_hole px, but not the figure's painted spots (see gaps). Without holes, a pale part a figure
    encloses (a gem's cream) stays the figure's."""
    difference = sheet[..., :3] - background_colour(sheet)
    near = np.abs(difference).max(axis=2) < BACKGROUND_TOLERANCE
    border = np.zeros_like(near)
    border[0] = border[-1] = True
    border[:, 0] = border[:, -1] = True
    outside = touching(near, border)
    if not has_holes:
        return outside
    return outside | gaps(near & ~outside, difference[..., 0] - difference[..., 2], painted, smallest_hole)


def gaps(spots: Array, redness: Array, painted: Sequence[tuple[int, int]], smallest: int) -> Array:
    """Which of the spots of the background's colour inside the figures are gaps it shows through: those
    of at least smallest px, but not pale skin (SKIN_RED) nor the painted ones (a point in each, x, y px).
    Raises ValueError for a painted point where no gap would be cut: the sheet has changed."""
    labels = region_labels(spots)
    sizes = np.bincount(labels.ravel())
    red = np.bincount(labels.ravel(), weights=redness.ravel()) / np.maximum(sizes, 1)
    is_gap = (sizes >= smallest) & (red < SKIN_RED)
    is_gap[0] = False
    for x, y in painted:
        if not is_gap[labels[y, x]]:
            raise ValueError(f"no gap would be cut at its painted spot ({x}, {y})")
        is_gap[labels[y, x]] = False
    return is_gap[labels]


def cell_masks(figures: Array, rows: int, columns: int, finds_cells: bool = False) -> list[Array]:
    """Each cell's pose: the parts (without specks) whose middle is in that cell, in reading order.
    The cells are an even grid, or (finds_cells) split at the widest empty gaps: first between the
    rows, then between the poses of each row."""
    labels = region_labels(figures)
    count = int(labels.max()) + 1
    flat = labels.ravel()
    sizes = np.bincount(flat, minlength=count)
    ys, xs = np.indices(figures.shape)
    middle_y = np.bincount(flat, weights=ys.ravel(), minlength=count) / np.maximum(sizes, 1)
    middle_x = np.bincount(flat, weights=xs.ravel(), minlength=count) / np.maximum(sizes, 1)
    kept = sizes >= SMALLEST_PART
    kept[0] = False
    if finds_cells:
        cell = _found_cells(kept[labels], middle_y, middle_x, rows, columns)
    else:
        row = np.clip(middle_y * rows // figures.shape[0], 0, rows - 1)
        column = np.clip(middle_x * columns // figures.shape[1], 0, columns - 1)
        cell = (row * columns + column).astype(np.int64)
    return [kept[labels] & (cell[labels] == index) for index in range(rows * columns)]


def gap_middles(occupied: Array, count: int) -> Array:
    """Where to split a line of poses into count parts: the middles of its count - 1 widest empty
    gaps. Raises ValueError if it has fewer gaps (poses that touch)."""
    filled = np.flatnonzero(occupied)
    if count <= 1 or filled.size == 0:
        return np.zeros(0, np.float64)
    inside = occupied[filled[0]:filled[-1] + 1]
    changes = np.flatnonzero(np.diff(inside.astype(np.int8)))
    starts = changes[inside[changes]] + 1
    ends = changes[~inside[changes]] + 1
    widths = ends - starts
    if widths.size < count - 1:
        raise ValueError(f"{count} rows or columns of poses, but only {widths.size + 1} apart: some touch")
    widest = np.sort(np.argsort(-widths, kind="stable")[:count - 1])
    return filled[0] + (starts[widest] + ends[widest]) / 2.0


def _found_cells(solid: Array, middle_y: Array, middle_x: Array, rows: int, columns: int) -> Array:
    """Each part's cell, its row and its column split at the widest empty gaps."""
    row_edges = gap_middles(solid.any(axis=1), rows)
    row = np.searchsorted(row_edges, middle_y)
    column = np.zeros_like(row)
    bounds = [0, *(int(edge) for edge in row_edges), solid.shape[0]]
    for index in range(rows):
        column_edges = gap_middles(solid[bounds[index]:bounds[index + 1]].any(axis=0), columns)
        in_row = row == index
        column[in_row] = np.searchsorted(column_edges, middle_x[in_row])
    return (row * columns + column).astype(np.int64)


def without_props(image: Array, mask: Array, background: Array) -> Array:
    """The mask without the grey wall or ladder drawn with the character, its thin outlines and rungs,
    or the background (of colour background) trapped between it and the character."""
    rgb = image[..., :3]
    high = rgb.max(axis=2)
    saturation = (high - rgb.min(axis=2)) / np.maximum(high, 1e-6)
    grey = prop_grey(image, mask)
    prop = long_bars(grey, mask)
    if not prop.any():
        raise ValueError("no wall or ladder found: nothing grey runs down or across it")
    rows = np.flatnonzero(mask.any(axis=1))
    scale = (rows[-1] - rows[0] + 1) / PROPS_DRAWN_AT
    line = max(1, round(PROP_LINE * scale))
    near = dilate(prop, max(1, round(TRAPPED_REACH * scale)))
    like_background = np.abs(rgb - background).max(axis=2) < TRAPPED_TOLERANCE
    shadow = (rgb[..., 2] > rgb[..., 0]) & (saturation < SHADOW_SATURATION) & (high > SHADOW_LIGHT)
    loose = mask & ~prop & (like_background | shadow)
    rest = mask & ~prop & ~(touching(loose, dilate(prop, line + 1)) & near)
    # Thin lines go: the prop's outlines, and next to it its rungs. The character's body stays, even
    # where the prop cut it in pieces.
    labels = region_labels((erode(rest, line) & ~near) | (erode(rest, line + 1) & near))
    sizes = np.bincount(labels.ravel())
    kept = sizes >= max(1, round(SMALLEST_BODY_PART * scale * scale))
    kept[0] = False
    if not kept.any():
        return rest
    return dilate(kept[labels], line + 1) & rest


def prop_grey(image: Array, mask: Array) -> Array:
    """The mask's flat mid-grey pixels: a prop's (and maybe a few of the character's own)."""
    rgb = image[..., :3]
    high = rgb.max(axis=2)
    saturation = (high - rgb.min(axis=2)) / np.maximum(high, 1e-6)
    return mask & (saturation < PROP_SATURATION) & (high > PROP_LIGHT[0]) & (high < PROP_LIGHT[1])


def ladder_middle(image: Array, mask: Array) -> float:
    """Halfway between the outer rails of the ladder drawn with a pose (x px)."""
    rows = np.flatnonzero(mask.any(axis=1))
    columns = np.flatnonzero(rail_columns(prop_grey(image, mask), mask, rows[-1] - rows[0] + 1))
    if columns.size == 0:
        raise ValueError("no ladder found: no grey rail runs down it")
    return (columns[0] + columns[-1] + 1) / 2.0


def without_chain(image: Array, mask: Array) -> tuple[Array, float]:
    """The mask without the chain he climbs where it shows above and below him, and the chain's middle
    across (x px). The chain runs down through the pose, alone in its narrow top and bottom rows; in
    between it is left as his, where he holds it or it shows between his legs."""
    present = mask.any(axis=1)
    rows = np.flatnonzero(present)
    left = mask.argmax(axis=1)
    right = mask.shape[1] - 1 - mask[:, ::-1].argmax(axis=1)
    narrow = present & (right - left + 1 <= CHAIN_WIDTH * (rows[-1] - rows[0] + 1))
    ends = np.concatenate([_leading(narrow, rows), _leading(narrow, rows[::-1])])
    if ends.size == 0:
        raise ValueError("no chain found: nothing narrow runs out of its top or bottom")
    first, last = int(np.percentile(left[ends], 10)), int(np.percentile(right[ends], 90))
    band = np.zeros(mask.shape[1], bool)
    band[max(0, first - CHAIN_EDGE):last + CHAIN_EDGE + 1] = True
    rgb = image[..., :3]
    high = rgb.max(axis=2)
    saturation = (high - rgb.min(axis=2)) / np.maximum(high, 1e-6)
    his = mask & (~band[None, :] | ((saturation > CHAIN_SATURATION) & (high > CHAIN_LIGHT)))
    his_rows = np.flatnonzero(his.sum(axis=1) >= CHAIN_PART)
    if his_rows.size == 0:
        raise ValueError("no one on the chain: only the chain is drawn")
    down = np.arange(mask.shape[0])[:, None]
    chain = band[None, :] & ((down < his_rows[0]) | (down > his_rows[-1]))
    return mask & ~chain, (first + last + 1) / 2.0


def _leading(flags: Array, order: Array) -> Array:
    """The first entries of order whose flags are set, up to the first that isn't."""
    unset = np.flatnonzero(~flags[order])
    return order[:unset[0] if unset.size else order.size]


def long_bars(grey: Array, mask: Array) -> Array:
    """The grey parts lying mostly in long grey columns or rows of the mask (PROP_SPAN): a wall, or a
    ladder's rails, even where its bolts or the character cut them up or he hides some of them, with
    the rungs between two rails."""
    rows = np.flatnonzero(mask.any(axis=1))
    columns = np.flatnonzero(mask.any(axis=0))
    down = rail_columns(grey, mask, rows[-1] - rows[0] + 1)
    across = grey.sum(axis=1) >= PROP_SPAN * (columns[-1] - columns[0] + 1)
    labels = region_labels(erode(grey, PROP_JOIN))
    sizes = np.bincount(labels.ravel())
    bars = down[None, :] | across[:, None] | rungs(grey, down)
    inside = np.bincount(labels[bars], minlength=sizes.size)
    is_bar = 2 * inside >= sizes
    is_bar[0] = False
    if is_bar.any():
        is_bar &= sizes >= PROP_SMALLEST * sizes[is_bar].max()
    return dilate(is_bar[labels], PROP_JOIN) & grey


def rail_columns(grey: Array, mask: Array, height: int) -> Array:
    """The columns a long grey bar runs down: grey for PROP_SPAN of the pose's height, or for PROP_HIDDEN
    of it where the character hides the rest (from its top to its bottom, no background breaks it)."""
    count = grey.sum(axis=0)
    down = np.arange(grey.shape[0])[:, None]
    top = np.where(grey, down, grey.shape[0]).min(axis=0)
    bottom = np.where(grey, down, -1).max(axis=0)
    unbroken = ((down >= top) & (down <= bottom) & ~mask).sum(axis=0) == 0
    hidden = (count >= PROP_HIDDEN * height) & (bottom - top + 1 >= PROP_SPAN * height) & unbroken
    return (count >= PROP_SPAN * height) | hidden


def rungs(grey: Array, down: Array) -> Array:
    """Where a ladder's rungs are: in each gap between two rails' columns, the rows grey across
    PROP_RUNG of it at least (a hand on a rung hides some of it)."""
    where = np.zeros(grey.shape, bool)
    columns = np.flatnonzero(down)
    rails = np.split(columns, np.flatnonzero(np.diff(columns) > 1) + 1)
    for before, after in zip(rails, rails[1:]):
        start, end = before[-1] + 1, after[0]
        rows = grey[:, start:end].sum(axis=1) >= PROP_RUNG * (end - start)
        where[rows, start:end] = True
    return where


def with_glow(image: Array, mask: Array, rgba: Array, colour: Array, others: Array) -> tuple[Array, Array]:
    """The pose's cut (rgba, of the mask) with the glow drawn round it showing by its strength, not
    ending at the mask's edge, and what then shows. The glow is the light, cool pixels joined to those
    just past the mask (not the other poses', others), and any small loose bit in it (a sparkle). Each
    shows as far as it is from the background's colour (colour) past its noise, unblended from it."""
    rgb = image[..., :3]
    region = dilate(mask, GLOW_REACH) & ~dilate(others, GLOW_REACH // 2)
    cool_light = region & (rgb.max(axis=2) > GLOW_LIGHT) & (rgb[..., 2] - rgb[..., 0] > GLOW_COOL)
    glow = touching(cool_light, cool_light & dilate(mask, 1) & ~mask)
    body = mask & ~glow
    labels = region_labels(body)
    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    glow |= (sizes < MARK_SHARE * sizes.max())[labels] & body
    distance = np.abs(rgb - colour).max(axis=2)
    alpha = np.clip((distance - GLOW_FLOOR) / (GLOW_STRENGTH - GLOW_FLOOR), 0.0, 1.0)
    unblended = np.clip(colour + (rgb - colour) / np.maximum(alpha, 1e-3)[..., None], 0.0, 1.0)
    glowing = np.dstack([unblended, alpha]).astype(np.float32)
    return np.where(glow[..., None], glowing, rgba), (mask & ~glow) | (glow & (alpha > 0.0))


def without_marks(mask: Array) -> Array:
    """The mask with only its big parts: the figure, and anything about as big that broke off it."""
    labels = region_labels(mask)
    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    return (sizes >= MARK_SHARE * sizes.max())[labels] & mask


def soft_cut(image: Array, mask: Array, background: Array, colour: Array) -> Array:
    """Straight-alpha RGBA of the masked pixels, with the edge blended into the background taken out."""
    rgb = image[..., :3]
    distance = np.abs(rgb - colour).max(axis=2)
    near_edge = mask & dilate(background, EDGE_REACH)
    alpha = np.where(near_edge, np.clip(distance / EDGE_CONTRAST, 0.0, 1.0), mask.astype(np.float32))
    safe = np.maximum(alpha, 1e-3)[..., None]
    unblended = np.clip((rgb - (1.0 - alpha[..., None]) * colour) / safe, 0.0, 1.0)
    pixels = np.where(near_edge[..., None], unblended, rgb)
    return np.dstack([pixels, alpha]).astype(np.float32)


def torso_middle(image: Array, mask: Array, torso: Sequence[float]) -> tuple[float, float]:
    """The middle of the pixels of the torso's colour (or of the whole pose, if none show)."""
    close = mask & (np.abs(image[..., :3] - np.asarray(torso, np.float32)).max(axis=2) < TORSO_TOLERANCE)
    ys, xs = np.nonzero(close if close.sum() >= SMALLEST_PART else mask)
    return float(xs.mean()), float(ys.mean())


def cut_sheet(sheet: Array, layout: Sheet, torso: Sequence[float]) -> list[tuple[Pose, Array, Array]]:
    """Each pose of the sheet as (pose, its RGBA cut, its torso middle and lowest point), cropped."""
    colour = background_colour(sheet)
    try:
        background = background_mask(sheet, painted=layout.painted, smallest_hole=layout.smallest_hole)
        masks = cell_masks(~background, layout.rows, layout.columns, layout.finds_cells)
    except ValueError as error:
        raise ValueError(f"{layout.file}: {error}") from error
    cut: list[tuple[Pose, Array, Array]] = []
    for pose, mask in zip(layout.poses, masks):
        try:
            cut.append((pose, *cut_pose(sheet, pose, mask, background, colour, torso)))
        except ValueError as error:
            raise ValueError(f"{layout.file}: {pose.name}: {error}") from error
    return cut


def cut_pose(sheet: Array, pose: Pose, mask: Array, background: Array, colour: Array,
             torso: Sequence[float]) -> tuple[Array, Array]:
    """The pose (its cell's mask) as its RGBA cut, cropped, and its torso middle and lowest point in it.
    Its lowest point is its mask's, even where a glow fades out further."""
    if not mask.any():
        raise ValueError("no pose found")
    across = None
    if pose.has_props:
        across = ladder_middle(sheet, mask) if pose.is_from_behind else None
        mask = without_props(sheet, mask, colour)
    if pose.has_chain:
        mask, across = without_chain(sheet, mask)
    if pose.has_marks:
        mask = without_marks(mask)
    rgba = soft_cut(sheet, mask, background & ~mask, colour)
    rgba[..., 3] *= mask
    seen = mask
    if pose.has_glow:
        others = without_small_regions(~background & ~mask, SMALLEST_PART)   # Not the glow's own specks.
        rgba, seen = with_glow(sheet, mask, rgba, colour, others)
    rows = np.flatnonzero(seen.any(axis=1))
    columns = np.flatnonzero(seen.any(axis=0))
    top, bottom, left, right = rows[0], rows[-1] + 1, columns[0], columns[-1] + 1
    rgba = rgba[top:bottom, left:right]
    middle_x, middle_y = torso_middle(sheet[top:bottom, left:right], mask[top:bottom, left:right], torso)
    if pose.is_from_behind:
        if across is None:
            raise ValueError("seen from behind, but with no ladder or chain to place it by")
        middle_x = across - left
        middle_y = float(np.nonzero(mask[top:bottom, left:right])[0].mean())
    lowest = np.flatnonzero(mask.any(axis=1))[-1] + 1 - top
    if pose.is_mirrored:
        rgba = rgba[:, ::-1].copy()
        middle_x = rgba.shape[1] - 1 - middle_x
    return rgba, np.array([middle_x, middle_y, float(lowest)], np.float32)


# --- Frames --------------------------------------------------------------------------------------

def anchors(cut: Sequence[tuple[Pose, Array, Array]], torso_height: float) -> list[tuple[float, float]]:
    """Where each pose stands: its torso's middle across; its feet, or (in the air) its torso's middle
    plus torso_height, the height of the torso's middle above the feet when standing (at its size)."""
    return [(float(point[0]),
             float(point[2]) if pose.is_grounded else float(point[1]) + torso_height * pose.size)
            for pose, _image, point in cut]


def in_game(sheets: Sequence[tuple[Sheet, Sequence[tuple[Pose, Array, Array]]]], standing: str,
            height: float, used: Collection[str]
            ) -> tuple[list[tuple[str, Array, tuple[float, float]]], list[tuple[str, Array]]]:
    """The poses in use at their size in the game, with where each stands, and the things drawn alone.

    Each sheet is scaled so that its standing pose (by default the character's standing one, for a
    sheet drawn at the same size) is height px tall; a pose drawn smaller is scaled up as much more.
    Steady poses (an idle drawn over many pictures) are moved to line up with the first of them.
    Raises ValueError for a standing pose that isn't drawn, or two poses with the same name."""
    points: dict[str, Array] = {}
    for _sheet, cut in sheets:
        for pose, _image, point in cut:
            if pose.name in points:
                raise ValueError(f"Two poses are called {pose.name}")
            points[pose.name] = point
    placed: list[tuple[str, Array, tuple[float, float]]] = []
    alone: list[tuple[str, Array]] = []
    steady: tuple[Array, tuple[float, float]] | None = None   # The first steady pose, and where it stands.
    for sheet, cut in sheets:
        reference = points.get(sheet.standing or standing)
        if reference is None:
            raise ValueError(f"{sheet.file}: its standing pose {sheet.standing or standing} isn't drawn")
        scale = height / float(reference[2])
        torso_height = float(reference[2] - reference[1])
        for (pose, image, _point), (x, y) in zip(cut, anchors(cut, torso_height)):
            pose_scale = scale / pose.size
            if pose.is_alone:
                alone.append((pose.name, scaled(image, pose_scale)))
            elif pose.name in used:
                resized_pose = scaled(image, pose_scale)
                at = (x * pose_scale, y * pose_scale)
                if pose.is_steady and steady is None:
                    steady = (resized_pose, at)
                elif pose.is_steady:
                    shift_x, shift_y = steady_shift(resized_pose, at, *steady)
                    at = (at[0] - shift_x, at[1] - shift_y)
                placed.append((pose.name, resized_pose, at))
    return placed, alone


def still_parts(image: Array) -> Array:
    """Where an idle pose stands still: all of it but its hair and outlines (dark) and its cloak (blue)."""
    rgb = image[..., :3]
    cloak = (rgb[..., 2] - rgb[..., 0] > CLOAK_BLUE) & (rgb[..., 1] < CLOAK_GREEN)
    return (image[..., 3] > 0.5) & ~cloak & (rgb.max(axis=2) > STILL_DARK)


def steady_shift(image: Array, at: tuple[float, float], reference: Array,
                 reference_at: tuple[float, float]) -> tuple[int, int]:
    """How far (x, y px, within STEADY_REACH) to move image, placed by where it stands (at), so that
    its still parts best cover the reference's, placed by its: the least colour difference over them."""
    reach_x, reach_y = STEADY_REACH
    corner = (int(np.ceil(max(at[0], reference_at[0]))) + reach_x,
              int(np.ceil(max(at[1], reference_at[1]))) + reach_y)
    size = (corner[1] + reach_y + int(np.ceil(max(image.shape[0] - at[1], reference.shape[0] - reference_at[1]))),
            corner[0] + reach_x + int(np.ceil(max(image.shape[1] - at[0], reference.shape[1] - reference_at[0]))))
    moving = _still_on(image, at, corner, size)
    fixed = _still_on(reference, reference_at, corner, size)
    best = (np.inf, 0, 0)
    for shift_y in range(-reach_y, reach_y + 1):
        for shift_x in range(-reach_x, reach_x + 1):
            shifted = np.roll(moving, (shift_y, shift_x), axis=(0, 1))
            either = (shifted[..., 3] > 0.0) | (fixed[..., 3] > 0.0)
            difference = np.abs(shifted[..., :3] - fixed[..., :3]).sum(axis=2)[either].mean()
            best = min(best, (float(difference), shift_x, shift_y))
    return best[1], best[2]


def _still_on(image: Array, at: tuple[float, float], corner: tuple[int, int], size: tuple[int, int]) -> Array:
    """The image's still parts (RGB, and 1 where still) on a canvas of size, where it stands at corner."""
    still = still_parts(image)
    canvas = np.zeros(size + (4,), np.float32)
    x, y = int(round(corner[0] - at[0])), int(round(corner[1] - at[1]))
    canvas[y:y + image.shape[0], x:x + image.shape[1], :3] = image[..., :3] * still[..., None]
    canvas[y:y + image.shape[0], x:x + image.shape[1], 3] = still
    return canvas


def scaled(image: Array, scale: float) -> Array:
    """A straight-alpha RGBA image at scale (resized premultiplied, so its edges stay clean)."""
    height, width = image.shape[:2]
    size = (max(1, round(width * scale)), max(1, round(height * scale)))
    premultiplied = np.dstack([image[..., :3] * image[..., 3:], image[..., 3]])
    small = resized(premultiplied, *size)
    alpha = small[..., 3:]
    colour = np.where(alpha > 1e-4, small[..., :3] / np.maximum(alpha, 1e-4), 0.0)
    return np.dstack([np.clip(colour, 0.0, 1.0), alpha]).astype(np.float32)


def on_canvas(named: Sequence[tuple[str, Array, tuple[float, float]]], margin: int) -> Frames:
    """The images on one canvas with their anchors at the same point, across its middle (so flipping
    a frame keeps it in place)."""
    half_width = max(max(anchor[0], image.shape[1] - anchor[0]) for _name, image, anchor in named)
    above = max(anchor[1] for _name, _image, anchor in named)
    below = max(image.shape[0] - anchor[1] for _name, image, anchor in named)
    width = 2 * (int(np.ceil(half_width)) + margin)
    feet = (width // 2, int(np.ceil(above)) + margin)
    height = feet[1] + int(np.ceil(below)) + margin
    images: list[tuple[str, Array]] = []
    for name, image, anchor in named:
        canvas = np.zeros((height, width, 4), np.float32)
        x = int(round(feet[0] - anchor[0]))
        y = int(round(feet[1] - anchor[1]))
        canvas[y:y + image.shape[0], x:x + image.shape[1]] = image
        images.append((name, canvas))
    return Frames(tuple(images), feet)
