"""Cuts a character's poses out of an AI pose sheet into animation frames for Godot.

A pose sheet is a grid of poses of one character on a plain background (docs/character_prompts.md).
Each pose is cut out with soft edges, cleared of any wall or ladder drawn in with it, shrunk to its
size in the game, and placed on a canvas shared by all the character's frames, so that the point it
stands on is at the same spot in every frame: the middle of its torso, at its feet. In the air,
where its feet are free, its torso sets where it is.

Needs numpy and OpenImageIO (Blender's Python). Images are float32 arrays with values 0 to 1;
nothing here changes its arguments.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from .raster import Array, dilate, erode, region_labels, resized, touching, without_small_regions

BACKGROUND_TOLERANCE = 0.06   # A pixel this close to the sheet's edge colour is background...
EDGE_REACH = 2                # ...and the character's edge, this many px from it, is blended into it.
EDGE_CONTRAST = 0.35          # How far from the background a pixel must be to be wholly the character.
SMALLEST_PART = 40            # Smaller loose bits are specks, px.
SMALLEST_HOLE = 30            # Background seen through a gap in the figure, at least this big (px):
                              # smaller patches of its colour are highlights.
PROP_SATURATION = 0.10        # Props (walls, ladders) are a flat mid grey: less saturated than this...
PROP_LIGHT = (0.28, 0.66)     # ...and this light (the character's darks and lights are outside it).
PROP_LINE = 3                 # A prop's outlines are this thin, px: thinner than the character's parts.
SMALLEST_BODY_PART = 120      # Without the prop, a piece of the character this big (px) stays.
TRAPPED_REACH = 24            # Background this close to a prop (px), trapped between it and the
TRAPPED_TOLERANCE = 0.08      # character, goes too: pixels this close to the background's colour,
SHADOW_LIGHT = 0.3            # and the prop's shadow: a cool grey-blue this light, at most this
SHADOW_SATURATION = 0.4       # saturated (the character's own lights are warm, its blues strong).
TORSO_TOLERANCE = 0.09        # A pixel this close to the torso's colour is the torso.
MARK_SHARE = 0.06             # In a pose with marks, parts smaller than this share of its biggest go.


@dataclass(frozen=True)
class Pose:
    """One pose of the sheet. In the air (not grounded) its torso, not its feet, sets where it is."""

    name: str
    is_grounded: bool = True
    has_props: bool = False     # A wall or ladder is drawn with it, to take out.
    is_mirrored: bool = False   # Drawn facing left: turned round to face right like the others.
    has_marks: bool = False     # Loose marks (a "!", a swirl, dust puffs) are drawn beside it, to take out.
    is_alone: bool = False      # A thing drawn on its own (a bolt): kept off the shared canvas, cropped.


@dataclass(frozen=True)
class Sheet:
    """A pose sheet: a grid of rows x columns poses, given in reading order."""

    file: str
    rows: int
    columns: int
    poses: tuple[Pose, ...]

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


def background_mask(sheet: Array) -> Array:
    """The sheet's plain background: pixels of its edge colour (not a light shirt), joined to its edge or
    seen through a gap in a figure (between an arm and the body, inside a ring)."""
    near = np.abs(sheet[..., :3] - background_colour(sheet)).max(axis=2) < BACKGROUND_TOLERANCE
    border = np.zeros_like(near)
    border[0] = border[-1] = True
    border[:, 0] = border[:, -1] = True
    return touching(near, border) | without_small_regions(near, SMALLEST_HOLE)


def cell_masks(figures: Array, rows: int, columns: int) -> list[Array]:
    """Each cell's pose: the parts (without specks) whose middle is in that cell, in reading order."""
    labels = region_labels(figures)
    count = int(labels.max()) + 1
    flat = labels.ravel()
    sizes = np.bincount(flat, minlength=count)
    ys, xs = np.indices(figures.shape)
    middle_y = np.bincount(flat, weights=ys.ravel(), minlength=count) / np.maximum(sizes, 1)
    middle_x = np.bincount(flat, weights=xs.ravel(), minlength=count) / np.maximum(sizes, 1)
    row = np.clip(middle_y * rows // figures.shape[0], 0, rows - 1)
    column = np.clip(middle_x * columns // figures.shape[1], 0, columns - 1)
    cell = (row * columns + column).astype(np.int64)
    kept = sizes >= SMALLEST_PART
    kept[0] = False
    return [kept[labels] & (cell[labels] == index) for index in range(rows * columns)]


def without_props(image: Array, mask: Array, background: Array) -> Array:
    """The mask without a grey wall or ladder drawn with the character, their thin outlines, or the
    background (of colour background) trapped between them and the character."""
    rgb = image[..., :3]
    high = rgb.max(axis=2)
    saturation = (high - rgb.min(axis=2)) / np.maximum(high, 1e-6)
    prop = (saturation < PROP_SATURATION) & (high > PROP_LIGHT[0]) & (high < PROP_LIGHT[1])
    like_background = np.abs(rgb - background).max(axis=2) < TRAPPED_TOLERANCE
    shadow = (rgb[..., 2] > rgb[..., 0]) & (saturation < SHADOW_SATURATION) & (high > SHADOW_LIGHT)
    rest = mask & ~prop & ~((like_background | shadow) & dilate(prop, TRAPPED_REACH))
    labels = region_labels(erode(rest, PROP_LINE))   # Thin lines go; the character's body stays,
    sizes = np.bincount(labels.ravel())              # even where the prop cut it in pieces.
    kept = sizes >= SMALLEST_BODY_PART
    kept[0] = False
    if not kept.any():
        return rest
    return dilate(kept[labels], PROP_LINE + 1) & rest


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
    background = background_mask(sheet)
    colour = background_colour(sheet)
    cut: list[tuple[Pose, Array, Array]] = []
    for pose, mask in zip(layout.poses, cell_masks(~background, layout.rows, layout.columns)):
        if not mask.any():
            raise ValueError(f"{layout.file}: no pose found for {pose.name}")
        if pose.has_props:
            mask = without_props(sheet, mask, colour)
        if pose.has_marks:
            mask = without_marks(mask)
        ys, xs = np.nonzero(mask)
        top, bottom, left, right = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgba = soft_cut(sheet, mask, background & ~mask, colour)[top:bottom, left:right]
        rgba[..., 3] *= mask[top:bottom, left:right]
        middle_x, middle_y = torso_middle(sheet[top:bottom, left:right], mask[top:bottom, left:right], torso)
        if pose.is_mirrored:
            rgba = rgba[:, ::-1].copy()
            middle_x = rgba.shape[1] - 1 - middle_x
        cut.append((pose, rgba, np.array([middle_x, middle_y, float(bottom - top)], np.float32)))
    return cut


# --- Frames --------------------------------------------------------------------------------------

def anchors(cut: Sequence[tuple[Pose, Array, Array]], torso_height: float) -> list[tuple[float, float]]:
    """Where each pose stands: its torso's middle across; its feet, or (in the air) its torso's middle
    plus torso_height, the height of the torso's middle above the feet when standing."""
    return [(float(point[0]), float(point[2]) if pose.is_grounded else float(point[1]) + torso_height)
            for pose, _image, point in cut]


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
