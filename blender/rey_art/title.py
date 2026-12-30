"""The game's title, drawn from outlines: REY in ivory letters with cut facets, like the HUD's gems,
whose Y is the Blue Dagger pointing down, over BLADE OF CHAOS in thin letters. And a small dagger
lying on its side, which marks the picked choice in the menus.

The solid pieces are SVG-like paths. Every side of an outline is a facet that rises towards the middle
of the piece, lit from the top left, so a stroke gets a ridge along it like a blade. The big letters'
units are 1 / 100 of their height (y down: 0 at their tops, 100 at their feet). The thin letters are
lines of one width.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from .raster import Array, Point, blur

Colour = tuple[float, float, float]

CURVE_STEPS = 32                   # Straight pieces per curve: enough for its facets to shade smoothly.
FINER = 2                          # Drawn this much finer, then blended down, so the ridges are smooth.
LIGHT: Point = (-0.55, -0.835)     # Where the light comes from: the top left.
OUTLINE = 3.4                      # The dark line round the solid pieces (units)...
THIN_OUTLINE = 1.7                 # ...and round the thin letters...
THIN_OUTLINE_DEPTH = 0.85          # ...which is this dark.
JOINT = 0.6                        # Where a piece lies on another, its dark line is this share of OUTLINE.
REACH = 6.0                        # Nothing further than this from an outline is drawn with it (units).
MARGIN = 14.0                      # Room round the title for its shadow and glow (units).
SHADOW_SPREAD = 5.0                # How soft the shadow behind the title is (units)...
SHADOW_DEPTH = 0.75                # ...and how dark.
GLOW_SPREAD = 5.5                  # How far the blade's glow reaches (units)...
GLOW_STRENGTH = 0.85               # ...and how strong it is at the blade.
NIGHT: Colour = (0.66, 0.76, 0.95)     # The ivory letters' feet take on this much of the night's blue.
DARK: Colour = (0.016, 0.027, 0.055)
GLOW: Colour = (0.2, 0.75, 1.0)


@dataclass(frozen=True)
class Shades:
    """A material's colours: a facet turned from the light, one facing us, and one turned to the light."""

    shadow: Colour
    face: Colour
    light: Colour


@dataclass(frozen=True)
class Shape:
    """One solid piece: its outline (a line inside another is a hole), where it goes and what it is made of."""

    path: str
    at: Point
    shades: Shades


IVORY = Shades((0.40, 0.35, 0.29), (0.85, 0.78, 0.64), (1.0, 0.97, 0.89))
SPIRIT = Shades((0.03, 0.30, 0.62), (0.16, 0.70, 0.95), (0.80, 0.98, 1.0))
IRON = Shades((0.05, 0.07, 0.11), (0.15, 0.18, 0.25), (0.42, 0.48, 0.60))

R = ("M 0 0 L 38 0 C 62 0 73 11 73 28 C 73 42 64 51 50 55 C 60 66 70 88 92 102 L 74 102 C 58 95 46 78 35 57 "
     "L 28 57 L 28 90 C 28 96 32 99 39 100 L 0 100 C 7 99 10 96 10 90 L 10 10 C 10 4 7 1 0 0 Z "
     "M 28 7 L 28 50 L 36 50 C 48 49 54 41 54 28 C 54 15 48 7 36 7 Z")
E = ("M 0 0 L 60 0 L 63 25 L 60 25 C 56 12 49 7 37 7 L 28 7 L 28 45 L 36 45 C 44 45 47 42 49 34 L 52 34 "
     "L 52 63 L 49 63 C 47 55 44 52 36 52 L 28 52 L 28 93 L 39 93 C 53 93 61 86 66 72 L 69 72 L 64 100 "
     "L 0 100 C 7 99 10 96 10 90 L 10 10 C 10 4 7 1 0 0 Z")
ARMS = ("M -2 0 L 30 0 C 25 3 24 8 27 14 L 46 47 L 65 14 C 68 8 67 3 62 0 L 94 0 C 86 2 81 8 76 17 L 56 55 "
        "L 56 63 L 36 63 L 36 55 L 16 17 C 11 8 6 2 -2 0 Z")
BLADE = "M 36 70 L 56 70 L 55 78 C 61 100 57 128 46 154 C 35 128 31 100 37 78 Z"
GUARD = "M 25 60 C 32 65 60 65 67 60 C 69 66 65 72 57 73 L 35 73 C 27 72 23 66 25 60 Z"
TITLE = (Shape(R, (0.0, 0.0), IVORY), Shape(E, (101.0, 0.0), IVORY), Shape(BLADE, (175.0, 0.0), SPIRIT),
         Shape(ARMS, (175.0, 0.0), IVORY), Shape(GUARD, (175.0, 0.0), IRON))

LYING_BLADE = "M 19 5 L 24 6 C 40 2 54 5 68 11 C 54 17 40 20 24 16 L 19 17 Z"
LYING_GRIP = "M 1 8 L 14 8 L 14 14 L 1 14 C -2 13 -2 9 1 8 Z"
LYING_GUARD = "M 12 0 C 16 -1 20 2 20 6 L 20 16 C 20 20 16 23 12 22 C 16 16 16 6 12 0 Z"
MARKER = (Shape(LYING_BLADE, (0.0, 0.0), SPIRIT), Shape(LYING_GRIP, (0.0, 0.0), IRON),
          Shape(LYING_GUARD, (0.0, 0.0), IRON))
MARKER_MARGIN = 5.0

WORDS = "BLADE OF CHAOS"
WORDS_AT: Point = (1.0, 119.0)     # Their top left...
WORDS_HEIGHT = 15.0
WORDS_WIDTH = 193.0                # ...and how wide they are: they stop short of the dagger's blade.
WORDS_LINE = 1.9                   # How thick their lines are (units).
WORDS_COLOUR: Colour = (0.86, 0.90, 0.97)
SPACE = 0.55                       # A space's width, in the letters' heights.
# Each thin letter: its width, and its lines, in its height.
LETTERS: dict[str, tuple[float, str]] = {
    "A": (0.86, "M 0 1 L 0.43 0 L 0.86 1 M 0.15 0.66 L 0.71 0.66"),
    "B": (0.62, "M 0 0 L 0 1 L 0.32 1 C 0.72 1 0.72 0.48 0.32 0.48 L 0 0.48 "
                "M 0 0 L 0.28 0 C 0.62 0 0.62 0.48 0.28 0.48"),
    "C": (0.82, "M 0.82 0.17 C 0.70 0.04 0.60 0 0.48 0 C 0.16 0 0 0.24 0 0.5 "
                "C 0 0.76 0.16 1 0.48 1 C 0.60 1 0.70 0.96 0.82 0.83"),
    "D": (0.76, "M 0 0 L 0 1 L 0.26 1 C 0.60 1 0.76 0.78 0.76 0.5 C 0.76 0.22 0.60 0 0.26 0 Z"),
    "E": (0.54, "M 0.54 0 L 0 0 L 0 1 L 0.54 1 M 0 0.48 L 0.44 0.48"),
    "F": (0.52, "M 0.52 0 L 0 0 L 0 1 M 0 0.48 L 0.42 0.48"),
    "H": (0.72, "M 0 0 L 0 1 M 0.72 0 L 0.72 1 M 0 0.48 L 0.72 0.48"),
    "L": (0.50, "M 0 0 L 0 1 L 0.50 1"),
    "O": (0.96, "M 0.48 0 C 0.16 0 0 0.24 0 0.5 C 0 0.76 0.16 1 0.48 1 "
                "C 0.80 1 0.96 0.76 0.96 0.5 C 0.96 0.24 0.80 0 0.48 0 Z"),
    "S": (0.56, "M 0.52 0.14 C 0.44 0.04 0.36 0 0.27 0 C 0.10 0 0.02 0.12 0.02 0.24 "
                "C 0.02 0.54 0.56 0.42 0.56 0.74 C 0.56 0.90 0.44 1 0.28 1 C 0.16 1 0.07 0.95 0 0.84"),
}


# --- The pictures --------------------------------------------------------------------------------

def draw_title(scale: float) -> Array:
    """The title as an RGBA picture (straight alpha), scale pixels to a unit, with its shadow and the blade's glow."""
    x, y = _grid(TITLE, MARGIN, scale)
    solid = _halved(_draw_solids(TITLE, x, y, scale * FINER))
    words = np.min([distance_to_lines(x, y, letter)[0] for letter in word_lines()], axis=0) - WORDS_LINE / 2.0
    thin = _over(_empty(x.shape), DARK, _cover(THIN_OUTLINE - words, scale * FINER) * THIN_OUTLINE_DEPTH)
    thin = _halved(_over(thin, WORDS_COLOUR, _cover(-words, scale * FINER)))
    blade = _halved(_draw_solids((TITLE[2],), x, y, scale * FINER))[..., 3]

    shadow = blur(np.maximum(solid[..., 3], thin[..., 3]).astype(np.float32), SHADOW_SPREAD * scale) * SHADOW_DEPTH
    glow = np.minimum(blur(blade.astype(np.float32), GLOW_SPREAD * scale), GLOW_STRENGTH)
    picture = _over(_over(_empty(shadow.shape), (0.0, 0.0, 0.0), shadow), GLOW, glow)
    return _straight(_laid_on(solid, _laid_on(thin, picture)))


def draw_marker(scale: float) -> Array:
    """The small dagger lying on its side, pointing right, as an RGBA picture (straight alpha)."""
    x, y = _grid(MARKER, MARKER_MARGIN, scale)
    return _straight(_halved(_draw_solids(MARKER, x, y, scale * FINER)))


def _draw_solids(shapes: Sequence[Shape], x: Array, y: Array, scale: float) -> Array:
    """The pieces, each with a dark line round it, over one another (alpha multiplied in)."""
    picture = _empty(x.shape)
    drawn = [(shape, *_facets(x - shape.at[0], y - shape.at[1], contours(shape.path))) for shape in shapes]
    for _shape, outside, _lit in drawn:
        picture = _over(picture, DARK, _cover(OUTLINE - outside, scale))
    for index, (shape, outside, lit) in enumerate(drawn):
        if index > 0:   # A thinner dark line where it lies on the piece before.
            picture = _over(picture, DARK, _cover(OUTLINE * JOINT - outside, scale))
        picture = _over(picture, _shaded(shape, y - shape.at[1], lit), _cover(-outside, scale))
    return picture


def _shaded(shape: Shape, y: Array, lit: Array) -> Array:
    shadow, face, light = (np.array(colour) for colour in (shape.shades.shadow, shape.shades.face, shape.shades.light))
    turned = lit[..., None]
    colour = np.where(turned < 0.0, face + (shadow - face) * -turned, face + (light - face) * turned)
    if shape.shades is not IVORY:
        return colour
    return colour * (1.0 + (np.array(NIGHT) - 1.0) * np.clip(y / 100.0, 0.0, 1.0)[..., None])


# --- Outlines ------------------------------------------------------------------------------------

def contours(path: str) -> list[Array]:
    """A path's lines (M, L, C and Z, all absolute) as arrays of points."""
    words = path.split()
    lines: list[list[Point]] = []
    index = 0
    while index < len(words):
        command = words[index]
        count = {"M": 2, "L": 2, "C": 6, "Z": 0}[command]
        numbers = [float(word) for word in words[index + 1:index + 1 + count]]
        index += 1 + count
        if command == "M":
            lines.append([(numbers[0], numbers[1])])
        elif command == "L":
            lines[-1].append((numbers[0], numbers[1]))
        elif command == "C":
            lines[-1].extend(_curve(lines[-1][-1], numbers))
        else:
            lines[-1].append(lines[-1][0])
    return [np.array(line) for line in lines]


def _curve(start: Point, numbers: Sequence[float]) -> list[Point]:
    """The points after start along a cubic curve (its two handles, then its end)."""
    p0, p1, p2, p3 = np.array([start, numbers[0:2], numbers[2:4], numbers[4:6]])
    t = np.linspace(0.0, 1.0, CURVE_STEPS + 1)[1:, None]
    points = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3
    return [(float(x), float(y)) for x, y in points]


def word_lines() -> list[list[Array]]:
    """The lines of each of the thin words' letters, spread evenly over WORDS_WIDTH."""
    widths = [SPACE if letter == " " else LETTERS[letter][0] for letter in WORDS]
    gap = (WORDS_WIDTH - sum(widths) * WORDS_HEIGHT) / (len(WORDS) - 1)
    lines: list[list[Array]] = []
    left = WORDS_AT[0]
    for letter, width in zip(WORDS, widths):
        if letter != " ":
            lines.append([line * WORDS_HEIGHT + (left, WORDS_AT[1]) for line in contours(LETTERS[letter][1])])
        left += width * WORDS_HEIGHT + gap
    return lines


def distance_to_lines(x: Array, y: Array, lines: Sequence[Array]) -> tuple[Array, Array, Array]:
    """How far each point of a grid is from the nearest of the lines, and which way (x, y) it lies from it.
    Points further than REACH from them all count as infinitely far: measuring only near the lines is fast."""
    nearest = np.full(x.shape, np.inf)
    away_x, away_y = np.zeros(x.shape), np.zeros(x.shape)
    box = _box_round(x, y, lines)
    nearest[box], away_x[box], away_y[box] = _measured(x[box], y[box], lines)
    return nearest, away_x, away_y


def _box_round(x: Array, y: Array, lines: Sequence[Array]) -> tuple[slice, slice]:
    """The rows and columns of a grid within REACH of the lines."""
    points = np.concatenate(lines)
    low, high = points.min(axis=0) - REACH, points.max(axis=0) + REACH
    rows = np.nonzero((y[:, 0] >= low[1]) & (y[:, 0] <= high[1]))[0]
    columns = np.nonzero((x[0] >= low[0]) & (x[0] <= high[0]))[0]
    if rows.size == 0 or columns.size == 0:
        return slice(0, 0), slice(0, 0)
    return slice(rows[0], rows[-1] + 1), slice(columns[0], columns[-1] + 1)


def _measured(x: Array, y: Array, lines: Sequence[Array]) -> tuple[Array, Array, Array]:
    nearest = np.full(x.shape, np.inf)
    away_x, away_y = np.zeros(x.shape), np.zeros(x.shape)
    for line in lines:
        for (x0, y0), (x1, y1) in zip(line[:-1], line[1:]):
            dx, dy = x1 - x0, y1 - y0
            length = dx * dx + dy * dy
            if length == 0.0:
                continue
            along = np.clip(((x - x0) * dx + (y - y0) * dy) / length, 0.0, 1.0)
            off_x, off_y = x - (x0 + along * dx), y - (y0 + along * dy)
            distance = np.hypot(off_x, off_y)
            is_closer = distance < nearest
            nearest = np.where(is_closer, distance, nearest)
            away_x, away_y = np.where(is_closer, off_x, away_x), np.where(is_closer, off_y, away_y)
    return nearest, away_x, away_y


def inside(x: Array, y: Array, lines: Sequence[Array]) -> Array:
    """Which points are inside the closed lines (a line inside another is a hole)."""
    result = np.zeros(x.shape, bool)
    for line in lines:
        for (x0, y0), (x1, y1) in zip(line[:-1], line[1:]):
            if y0 != y1:
                result ^= ((y0 > y) != (y1 > y)) & (x < x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    return result


def _facets(x: Array, y: Array, lines: Sequence[Array]) -> tuple[Array, Array]:
    """How far each point is outside the piece (below 0: inside it), and how lit its facet is (-1 to 1)."""
    distance, away_x, away_y = distance_to_lines(x, y, lines)
    lit = -(away_x * LIGHT[0] + away_y * LIGHT[1]) / np.maximum(distance, 1e-6)   # A facet looks out over its side.
    box = _box_round(x, y, lines)
    is_inside = np.zeros(x.shape, bool)
    is_inside[box] = inside(x[box], y[box], lines)
    return np.where(is_inside, -distance, distance), lit


# --- Pixels --------------------------------------------------------------------------------------

def _grid(shapes: Sequence[Shape], margin: float, scale: float) -> tuple[Array, Array]:
    """The middles of the picture's finer pixels, in units, for the pieces with a margin round them."""
    points = np.concatenate([line + shape.at for shape in shapes for line in contours(shape.path)])
    low, high = points.min(axis=0) - margin, points.max(axis=0) + margin
    width, height = (round(float(size) * scale) * FINER for size in high - low)
    rows, columns = np.mgrid[0:height, 0:width].astype(np.float64)
    return low[0] + (columns + 0.5) / (scale * FINER), low[1] + (rows + 0.5) / (scale * FINER)


def _empty(shape: tuple[int, ...]) -> Array:
    return np.zeros((*shape, 4))


def _cover(depth: Array, scale: float) -> Array:
    """1 well inside (depth, in units), 0 outside, and a pixel's soft step between."""
    return np.clip(depth * scale + 0.5, 0.0, 1.0)


def _over(below: Array, colour: Array | Colour, alpha: Array) -> Array:
    """The picture (alpha multiplied in) with a colour laid over it."""
    flat = np.broadcast_to(np.asarray(colour), (*alpha.shape, 3))
    return _laid_on(np.dstack([flat * alpha[..., None], alpha]), below)


def _laid_on(top: Array, below: Array) -> Array:
    return top + below * (1.0 - top[..., 3:])


def _halved(image: Array) -> Array:
    """The picture (alpha multiplied in) FINER times smaller, each pixel the mean of those it covers."""
    height, width = image.shape[0] // FINER, image.shape[1] // FINER
    return image.reshape(height, FINER, width, FINER, image.shape[2]).mean(axis=(1, 3))


def _straight(picture: Array) -> Array:
    alpha = picture[..., 3:]
    colour = np.where(alpha > 0.0, picture[..., :3] / np.maximum(alpha, 1e-6), 0.0)
    return np.dstack([colour, alpha]).astype(np.float32)
