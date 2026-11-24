"""Paints in the parts of a layer hidden behind other layers, from patches of its visible parts.

Multi-scale patch filling (after Wexler et al. and Barnes et al.'s PatchMatch): each hidden pixel's
neighbourhood looks for the most similar visible one, from the coarsest scale to the finest, and
hidden pixels take the average of what the neighbourhoods covering them found. A height penalty
keeps patches near their own height, so treetops are filled from treetops and sky from sky.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .raster import Array, dilate, distance_to, erode, resized

PATCH_RADIUS = 3
COARSEST = 40            # Stop halving when the shorter side is about this many pixels.
COARSE_PASSES = 8
FINE_PASSES = 3
SEARCH_STEPS = 5
NEIGHBOURS = ((0, 1), (0, -1), (1, 0), (-1, 0))


@dataclass(frozen=True)
class FillOptions:
    height_weight: float = 6.0   # Penalty for taking a patch from another height (of the image).
    reach: int = 200             # Hidden pixels further than this from a visible one stay coarse.
    seed: int = 7


def fill_hidden(image: Array, known: Array, options: FillOptions = FillOptions(),
                usable: Array | None = None) -> Array:
    """The image with the pixels that are not known painted in. Any number of channels.

    Patches are only taken from where usable is True (anywhere known, if it is None).
    """
    if not known.any():
        raise ValueError("There is nothing to fill from: no pixel is known")
    if known.all():
        return image.copy()
    rng = np.random.default_rng(options.seed)
    levels = [(image * known[..., None], known)]
    usable_levels = [known if usable is None else known & usable]
    while min(levels[-1][1].shape) > COARSEST * 2:
        levels.append(_halved(*levels[-1]))
        usable_levels.append(_halved_mask(usable_levels[-1]))
    filled: Array | None = None
    matches: tuple[Array, Array] | None = None
    for depth in range(len(levels) - 1, -1, -1):
        level_image, level_known = levels[depth]
        height, width = level_known.shape
        start = smooth_fill(level_image, level_known) if filled is None \
            else np.where(level_known[..., None], level_image, resized(filled, width, height, "triangle"))
        filled, matches = _fill_level(start, level_known, usable_levels[depth], matches, depth, rng,
                                      options)
    assert filled is not None
    return np.where(known[..., None], image, filled)


def _halved(image: Array, known: Array) -> tuple[Array, Array]:
    height, width = (size // 2 * 2 for size in known.shape)
    weight = known[:height, :width].astype(np.float32)
    total = weight[0::2, 0::2] + weight[1::2, 0::2] + weight[0::2, 1::2] + weight[1::2, 1::2]
    held = image[:height, :width] * weight[..., None]
    summed = held[0::2, 0::2] + held[1::2, 0::2] + held[0::2, 1::2] + held[1::2, 1::2]
    return summed / np.maximum(total, 1.0)[..., None], total >= 2.0


def smooth_fill(image: Array, known: Array) -> Array:
    """Hidden pixels from a pyramid of averages of the known ones."""
    if known.all() or min(known.shape) < 2:
        return image if known.any() else np.zeros_like(image)
    small, small_known = _halved(image, known)
    any_known = small_known if small_known.any() else np.ones_like(small_known)
    below = smooth_fill(small, any_known)
    height, width = known.shape
    return np.where(known[..., None], image, resized(below, width, height, "triangle"))


def _halved_mask(mask: Array) -> Array:
    height, width = (size // 2 * 2 for size in mask.shape)
    held = mask[:height, :width]
    return held[0::2, 0::2] & held[1::2, 0::2] & held[0::2, 1::2] & held[1::2, 1::2]


def _fill_level(image: Array, known: Array, usable: Array, coarse: tuple[Array, Array] | None, depth: int,
                rng: np.random.Generator, options: FillOptions) -> tuple[Array, tuple[Array, Array]]:
    sources = _valid_sources(usable)
    if not sources.any():
        sources = _valid_sources(known)
    source_rows, source_columns = np.nonzero(sources)
    near = distance_to(known, max(2, options.reach >> depth) + 1) <= max(2, options.reach >> depth)
    targets = dilate(~known, PATCH_RADIUS) & near
    rows, columns = np.nonzero(targets)
    index_of = np.full(known.shape, -1, np.int64)
    index_of[rows, columns] = np.arange(rows.size)
    found_rows, found_columns = _first_matches(rows, columns, sources, source_rows, source_columns, coarse, rng)
    current = image
    passes = COARSE_PASSES if depth else FINE_PASSES
    for _ in range(passes):
        search = _Search(current, sources, rows, columns, options.height_weight)
        cost = search.cost(found_rows, found_columns)
        found_rows, found_columns, cost = _improve(search, index_of, found_rows, found_columns, cost, rng)
        current = _vote(current, known, rows, columns, found_rows, found_columns)
    row_map = np.zeros(known.shape, np.int64)
    column_map = np.zeros(known.shape, np.int64)
    row_map[rows, columns], column_map[rows, columns] = found_rows, found_columns
    return current, (row_map, column_map)


def _valid_sources(known: Array) -> Array:
    """Pixels whose whole patch is known and inside the image."""
    inside = np.zeros_like(known)
    edge = PATCH_RADIUS
    inside[edge:known.shape[0] - edge, edge:known.shape[1] - edge] = True
    valid = erode(known, PATCH_RADIUS + 1) & inside
    if valid.any():
        return valid
    valid = known & inside
    return valid if valid.any() else known


def _first_matches(rows: Array, columns: Array, sources: Array, source_rows: Array, source_columns: Array,
                   coarse: tuple[Array, Array] | None, rng: np.random.Generator) -> tuple[Array, Array]:
    picks = rng.integers(0, source_rows.size, rows.size)
    if coarse is None:
        return source_rows[picks], source_columns[picks]
    height, width = sources.shape
    coarse_rows, coarse_columns = coarse
    half_rows = np.minimum(rows // 2, coarse_rows.shape[0] - 1)
    half_columns = np.minimum(columns // 2, coarse_rows.shape[1] - 1)
    guess_rows = np.clip(coarse_rows[half_rows, half_columns] * 2 + rows % 2, 0, height - 1)
    guess_columns = np.clip(coarse_columns[half_rows, half_columns] * 2 + columns % 2, 0, width - 1)
    usable = sources[guess_rows, guess_columns]
    return np.where(usable, guess_rows, source_rows[picks]), np.where(usable, guess_columns, source_columns[picks])


class _Search:
    """Measures how well source patches match the target patches of one image."""

    def __init__(self, image: Array, sources: Array, rows: Array, columns: Array, height_weight: float) -> None:
        self.sources = sources
        self.rows, self.columns = rows, columns
        self.height_weight = height_weight
        pad = PATCH_RADIUS
        self._padded = np.pad(image, ((pad, pad), (pad, pad), (0, 0)), mode="edge")
        self._width = self._padded.shape[1]
        self._flat = self._padded.reshape(-1, image.shape[2])
        self._offsets = [dy * self._width + dx for dy in range(0, 2 * pad + 1) for dx in range(0, 2 * pad + 1)]
        base = rows * self._width + columns
        self._target = [self._flat[base + offset] for offset in self._offsets]

    def cost(self, found_rows: Array, found_columns: Array, which: Array | None = None) -> Array:
        base = found_rows * self._width + found_columns
        total = np.zeros(base.size, np.float32)
        for offset, target in zip(self._offsets, self._target):
            difference = self._flat[base + offset] - (target if which is None else target[which])
            total += np.einsum("ij,ij->i", difference, difference)
        rows = self.rows if which is None else self.rows[which]
        rise = (found_rows - rows) / self.sources.shape[0]
        return total + self.height_weight * (rise * rise).astype(np.float32) * len(self._offsets) * 0.1


def _improve(search: _Search, index_of: Array, found_rows: Array, found_columns: Array, cost: Array,
             rng: np.random.Generator) -> tuple[Array, Array, Array]:
    height, width = search.sources.shape
    for jump in (4, 2, 1):
        for dy, dx in NEIGHBOURS:
            from_rows = np.clip(search.rows - dy * jump, 0, height - 1)
            from_columns = np.clip(search.columns - dx * jump, 0, width - 1)
            neighbour = index_of[from_rows, from_columns]
            has_one = neighbour >= 0
            guess_rows = np.where(has_one, found_rows[neighbour] + dy * jump, found_rows)
            guess_columns = np.where(has_one, found_columns[neighbour] + dx * jump, found_columns)
            found_rows, found_columns, cost = _take_better(search, guess_rows, guess_columns, found_rows,
                                                           found_columns, cost)
    reach = max(height, width)
    for step in range(SEARCH_STEPS):
        spread = max(1.0, reach * 0.35 ** (step + 1))
        guess_rows = found_rows + (rng.uniform(-spread, spread, found_rows.size) * 0.4).astype(np.int64)
        guess_columns = found_columns + rng.uniform(-spread, spread, found_rows.size).astype(np.int64)
        found_rows, found_columns, cost = _take_better(search, guess_rows, guess_columns, found_rows,
                                                       found_columns, cost)
    return found_rows, found_columns, cost


def _take_better(search: _Search, guess_rows: Array, guess_columns: Array, found_rows: Array, found_columns: Array,
                 cost: Array) -> tuple[Array, Array, Array]:
    height, width = search.sources.shape
    inside = (guess_rows >= 0) & (guess_rows < height) & (guess_columns >= 0) & (guess_columns < width)
    changed = (guess_rows != found_rows) | (guess_columns != found_columns)
    usable = inside & changed
    usable[usable] = search.sources[guess_rows[usable], guess_columns[usable]]
    which = np.nonzero(usable)[0]
    if which.size == 0:
        return found_rows, found_columns, cost
    guess_cost = search.cost(guess_rows[which], guess_columns[which], which)
    better = guess_cost < cost[which]
    winners = which[better]
    new_rows, new_columns, new_cost = found_rows.copy(), found_columns.copy(), cost.copy()
    new_rows[winners], new_columns[winners] = guess_rows[winners], guess_columns[winners]
    new_cost[winners] = guess_cost[better]
    return new_rows, new_columns, new_cost


def _vote(image: Array, known: Array, rows: Array, columns: Array, found_rows: Array, found_columns: Array) -> Array:
    """Each hidden pixel becomes the average of what the patches over it found for it."""
    height, width, channels = image.shape
    total = np.zeros((height * width, channels), np.float32)
    count = np.zeros(height * width, np.float32)
    flat = image.reshape(-1, channels)
    for dy in range(-PATCH_RADIUS, PATCH_RADIUS + 1):
        for dx in range(-PATCH_RADIUS, PATCH_RADIUS + 1):
            to_rows, to_columns = rows + dy, columns + dx
            inside = (to_rows >= 0) & (to_rows < height) & (to_columns >= 0) & (to_columns < width)
            to = (to_rows * width + to_columns)[inside]
            hidden = ~known.ravel()[to]
            source = ((found_rows + dy) * width + found_columns + dx)[inside][hidden]
            weight = 1.0 / (1.0 + dy * dy + dx * dx)
            # A target appears once per offset, so plain indexed addition is safe.
            total[to[hidden]] += flat[source] * weight
            count[to[hidden]] += weight
    voted = np.where(count[:, None] > 0.0, total / np.maximum(count, 1e-6)[:, None], flat)
    return voted.reshape(image.shape)
