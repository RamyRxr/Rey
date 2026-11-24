"""Image tools for cutting a painting into layers: masks, blurs, regions, resizing and files.

Needs numpy and OpenImageIO, both of which come with Blender's Python. Images are float32 arrays
(height, width, channels) with values 0 to 1, masks are bool arrays (height, width) and mattes are
float32 arrays (height, width). Nothing here changes its arguments.
"""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import numpy as np
import OpenImageIO as oiio

Array = np.ndarray
Point = tuple[float, float]
LUMA = np.array([0.299, 0.587, 0.114], np.float32)
WEBP_QUALITY = 96
_MAX_REGION_PASSES = 4000


# --- Files ---------------------------------------------------------------------------------------

def load_image(path: Path, channels: int = 3) -> Array:
    """The image's first channels, 0 to 1."""
    if not path.is_file():
        raise FileNotFoundError(f"There is no image {path}")
    buffer = oiio.ImageBuf(str(path))
    if not buffer.read():
        raise OSError(f"Could not read the image {path}: {buffer.geterror()}")
    pixels = buffer.get_pixels(oiio.FLOAT)
    if pixels.shape[2] < channels:
        raise ValueError(f"{path} has {pixels.shape[2]} channels, expected at least {channels}")
    return pixels[..., :channels].astype(np.float32)


def save_image(path: Path, image: Array) -> None:
    """Writes a grey, RGB or RGBA image (straight alpha), in the format of the file's extension."""
    pixels = image[..., None] if image.ndim == 2 else image
    height, width, channels = pixels.shape
    spec = oiio.ImageSpec(width, height, channels, oiio.UINT8)
    spec.attribute("compression", f"webp:{WEBP_QUALITY}" if path.suffix == ".webp" else "zip")
    if channels == 4:
        spec.attribute("oiio:UnassociatedAlpha", 1)
    path.parent.mkdir(parents=True, exist_ok=True)
    buffer = oiio.ImageBuf(spec)
    buffer.set_pixels(oiio.ROI(), np.ascontiguousarray(np.clip(pixels, 0.0, 1.0).astype(np.float32)))
    if not buffer.write(str(path)):
        raise OSError(f"Could not write {path}: {buffer.geterror()}")


# --- Masks and mattes ----------------------------------------------------------------------------

def luminance(image: Array) -> Array:
    return image[..., :3] @ LUMA


def to_linear(image: Array) -> Array:
    """sRGB colours as amounts of light, which is how Godot (HDR 2D) and Blender blend layers."""
    return np.where(image <= 0.04045, image / 12.92, ((image + 0.055) / 1.055) ** 2.4).astype(np.float32)


def to_srgb(image: Array) -> Array:
    """Amounts of light as sRGB colours."""
    held = np.maximum(image, 0.0)
    return np.where(held <= 0.0031308, held * 12.92, 1.055 * held ** (1.0 / 2.4) - 0.055).astype(np.float32)


def smoothstep(low: float, high: float, values: Array) -> Array:
    share = np.clip((values - low) / (high - low), 0.0, 1.0)
    return share * share * (3.0 - 2.0 * share)


def polygon_mask(shape: tuple[int, int], points: Sequence[Point]) -> Array:
    """True inside the polygon (pixel centres, even-odd rule)."""
    if len(points) < 3:
        raise ValueError("A polygon needs at least 3 points")
    height, width = shape
    mask = np.zeros(shape, bool)
    xs = np.array([x for x, _ in points], float)
    ys = np.array([y for _, y in points], float)
    top, bottom = max(0, int(ys.min()) - 1), min(height, int(ys.max()) + 2)
    for row in range(top, bottom):
        y = row + 0.5
        next_xs, next_ys = np.roll(xs, -1), np.roll(ys, -1)
        crossing = (ys <= y) != (next_ys <= y)
        if not crossing.any():
            continue
        slope = (y - ys[crossing]) / (next_ys[crossing] - ys[crossing])
        hits = np.sort(xs[crossing] + slope * (next_xs[crossing] - xs[crossing]))
        for left, right in zip(hits[0::2], hits[1::2]):
            first, last = int(np.ceil(left - 0.5)), int(np.floor(right - 0.5))
            mask[row, max(0, first):max(0, min(width, last + 1))] = True
    return mask


def polygons_mask(shape: tuple[int, int], polygons: Sequence[Sequence[Point]]) -> Array:
    """True inside any of the polygons."""
    mask = np.zeros(shape, bool)
    for points in polygons:
        mask = mask | polygon_mask(shape, points)
    return mask


def blur(image: Array, sigma: float) -> Array:
    """A Gaussian blur with the edge pixels repeated outward."""
    if sigma <= 0.0:
        return image.copy()
    radius = max(1, int(np.ceil(sigma * 3.0)))
    offsets = np.arange(-radius, radius + 1)
    kernel = np.exp(-0.5 * (offsets / sigma) ** 2)
    kernel = (kernel / kernel.sum()).astype(np.float32)
    result = image.astype(np.float32)
    for axis in (0, 1):
        pad = [(0, 0)] * result.ndim
        pad[axis] = (radius, radius)
        padded = np.pad(result, pad, mode="edge")
        length = result.shape[axis]
        total = np.zeros_like(result)
        for index, weight in enumerate(kernel):
            total += weight * np.take(padded, range(index, index + length), axis=axis)
        result = total
    return result


def dilate(mask: Array, radius: int) -> Array:
    """The mask grown by about radius pixels (alternating square and diamond steps)."""
    grown = mask.copy()
    for step in range(radius):
        source = grown
        grown = source.copy()
        grown[1:] |= source[:-1]
        grown[:-1] |= source[1:]
        grown[:, 1:] |= source[:, :-1]
        grown[:, :-1] |= source[:, 1:]
        if step % 2:
            grown[1:, 1:] |= source[:-1, :-1]
            grown[:-1, :-1] |= source[1:, 1:]
            grown[1:, :-1] |= source[:-1, 1:]
            grown[:-1, 1:] |= source[1:, :-1]
    return grown


def erode(mask: Array, radius: int) -> Array:
    return ~dilate(~mask, radius)


def region_labels(mask: Array) -> Array:
    """A number for each connected region of the mask (diagonals count); 0 outside the mask."""
    height, width = mask.shape
    labels = np.where(mask, np.arange(1, height * width + 1).reshape(height, width), 0)
    for _ in range(_MAX_REGION_PASSES):
        best = labels.copy()
        for axis in (0, 1):  # Runs along rows, then columns, take their largest label at once.
            best = _spread_along(best, mask, axis)
        shifted = np.zeros_like(best)
        for dy, dx in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            np.maximum(shifted, _shifted(best, dy, dx), out=shifted)
        best = np.where(mask, np.maximum(best, shifted), 0)
        if np.array_equal(best, labels):
            return labels
        labels = best
    raise RuntimeError("The regions did not settle")


def _spread_along(labels: Array, mask: Array, axis: int) -> Array:
    lines = labels if axis == 1 else labels.T
    open_cells = mask if axis == 1 else mask.T
    starts = open_cells & ~np.pad(open_cells, ((0, 0), (1, 0)))[:, :-1]
    runs = np.cumsum(starts.ravel())
    inside = open_cells.ravel()
    largest = np.zeros(int(runs[-1]) + 1, lines.dtype)
    np.maximum.at(largest, runs[inside], lines.ravel()[inside])
    spread = np.where(inside, largest[runs], 0).reshape(lines.shape)
    return spread if axis == 1 else spread.T


def _shifted(values: Array, dy: int, dx: int) -> Array:
    padded = np.pad(values, 1)
    height, width = values.shape
    return padded[1 - dy:1 - dy + height, 1 - dx:1 - dx + width]


def without_small_regions(mask: Array, smallest: int) -> Array:
    """The mask without its connected regions of fewer than smallest pixels."""
    labels = region_labels(mask)
    sizes = np.bincount(labels.ravel())
    keep = sizes >= smallest
    keep[0] = False
    return keep[labels]


def touching(mask: Array, seeds: Array) -> Array:
    """The mask's connected regions that contain a seed pixel."""
    labels = region_labels(mask)
    found = np.zeros(int(labels.max()) + 1, bool)
    found[labels[seeds & mask]] = True
    found[0] = False
    return found[labels]


def distance_to(mask: Array, limit: int) -> Array:
    """Roughly how many pixels each pixel is from the mask (at most limit)."""
    distance = np.full(mask.shape, limit, np.int32)
    reached = mask.copy()
    distance[mask] = 0
    for step in range(1, limit):
        grown = dilate(reached, 1)
        distance[grown & ~reached] = step
        reached = grown
    return distance


# --- Sizes ---------------------------------------------------------------------------------------

def resized(image: Array, width: int, height: int, filter_name: str = "lanczos3") -> Array:
    """The image at another size. Transparent images must be premultiplied."""
    pixels = image[..., None] if image.ndim == 2 else image
    source_height, source_width, channels = pixels.shape
    spec = oiio.ImageSpec(source_width, source_height, channels, oiio.FLOAT)
    buffer = oiio.ImageBuf(spec)
    buffer.set_pixels(oiio.ROI(), np.ascontiguousarray(pixels.astype(np.float32)))
    roi = oiio.ROI(0, width, 0, height, 0, 1, 0, channels)
    result = oiio.ImageBufAlgo.resize(buffer, filtername=filter_name, roi=roi)
    if result.has_error:
        raise ValueError(f"Could not resize the image: {result.geterror()}")
    out = np.clip(result.get_pixels(oiio.FLOAT), 0.0, 1.0).astype(np.float32)
    return out[..., 0] if image.ndim == 2 else out


def sharpened(image: Array, amount: float, sigma: float) -> Array:
    """An unsharp mask."""
    return np.clip(image + amount * (image - blur(image, sigma)), 0.0, 1.0)
