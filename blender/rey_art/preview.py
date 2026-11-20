"""A quick preview: stacks a room's rendered layers as Godot would, for one camera position.

It is only for judging the look while working in Blender; the real result is the capture
from Godot. Like Godot with HDR 2D, it blends in linear colour, adds each glow image right
after its own layer (so nearer layers hide it), and blooms what ends up brighter than white.
"""
from __future__ import annotations

from pathlib import Path

import bpy
import numpy as np

CHANNELS = 4
BLOOM_RADIUS = 16       # Box-blur radius in px; three passes approximate a Gaussian.
BLOOM_PASSES = 3
GLOW_BOOST = 1.8        # Matches GLOW_BOOST in scripts/tools/room_builder.gd.
BLOOM_THRESHOLD = 1.0   # Matches GLOW_THRESHOLD in scripts/components/room_art.gd.
BLOOM_STRENGTH = 0.9
_SRGB_KNEE = 0.04045
_LINEAR_KNEE = 0.0031308


def write_preview(out_dir: Path, manifest: dict[str, object], camera: tuple[float, float], path: Path) -> Path:
    """One screen of a room, with the camera's top-left at camera (room tiles)."""
    pixels_per_tile = int(manifest["pixels_per_tile"])
    screen = manifest["screen_tiles"]
    width, height = round(screen[0] * pixels_per_tile), round(screen[1] * pixels_per_tile)
    canvas = np.zeros((height, width, 3), dtype=np.float32)
    for layer in manifest["layers"]:
        scroll, scale = float(layer["scroll"]), round(float(layer.get("scale", 1.0)))
        left, top = round(camera[0] * scroll * pixels_per_tile), round(camera[1] * scroll * pixels_per_tile)
        pixels = _crop(_load_strips(out_dir, layer["color"]), left, top, width, height, scale)
        if layer["additive"]:
            canvas += pixels[..., :3]
        else:
            alpha = pixels[..., 3:4]
            canvas = canvas * (1.0 - alpha) + pixels[..., :3] * alpha
        if "glow" in layer:
            canvas += _crop(_load_strips(out_dir, layer["glow"]), left, top, width, height, scale)[..., :3] \
                * GLOW_BOOST
    canvas += _blur(np.maximum(canvas - BLOOM_THRESHOLD, 0.0)) * BLOOM_STRENGTH
    _save(_to_srgb(np.clip(canvas, 0.0, 1.0)), path)
    return path


def _crop(image: np.ndarray, left: int, top: int, width: int, height: int, scale: int) -> np.ndarray:
    """A screen-sized piece of an image drawn scale times its size, padded where the image ends."""
    if scale > 1:
        image = image[top // scale:(top + height) // scale + 1, left // scale:(left + width) // scale + 1]
        image = np.repeat(np.repeat(image, scale, axis=0), scale, axis=1)
        top, left = top % scale, left % scale
    piece = np.zeros((height, width, CHANNELS), dtype=np.float32)
    part = image[top:top + height, left:left + width]
    piece[:part.shape[0], :part.shape[1]] = part
    return piece


def _load_strips(out_dir: Path, strips: list[dict[str, object]]) -> np.ndarray:
    """A layer image put back together from its strips (left to right)."""
    ordered = sorted(strips, key=lambda strip: int(strip["x"]))
    return np.concatenate([_load(out_dir / str(strip["file"])) for strip in ordered], axis=1)


def _to_linear(srgb: np.ndarray) -> np.ndarray:
    return np.where(srgb <= _SRGB_KNEE, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)


def _to_srgb(linear: np.ndarray) -> np.ndarray:
    return np.where(linear <= _LINEAR_KNEE, linear * 12.92, 1.055 * np.power(linear, 1.0 / 2.4) - 0.055)


def _load(path: Path) -> np.ndarray:
    """An image as rows from the top: linear RGB and straight alpha, in 0..1."""
    image = bpy.data.images.load(str(path), check_existing=False)
    try:
        width, height = image.size
        flat = np.empty(width * height * CHANNELS, dtype=np.float32)
        image.pixels.foreach_get(flat)
    finally:
        bpy.data.images.remove(image)
    pixels = flat.reshape(height, width, CHANNELS)[::-1]
    return np.concatenate([_to_linear(pixels[..., :3]), pixels[..., 3:]], axis=2)


def _blur(image: np.ndarray) -> np.ndarray:
    result = image
    for _ in range(BLOOM_PASSES):
        result = _box(_box(result, axis=0), axis=1)
    return result


def _box(image: np.ndarray, axis: int) -> np.ndarray:
    size = 2 * BLOOM_RADIUS + 1
    padded = np.pad(image, [(BLOOM_RADIUS + 1, BLOOM_RADIUS) if a == axis else (0, 0) for a in range(3)],
                    mode="edge")
    summed = np.cumsum(padded, axis=axis, dtype=np.float64)
    ahead = np.take(summed, range(size, summed.shape[axis]), axis=axis)
    behind = np.take(summed, range(0, summed.shape[axis] - size), axis=axis)
    return ((ahead - behind) / size).astype(np.float32)


def _save(rgb: np.ndarray, path: Path) -> None:
    height, width = rgb.shape[:2]
    rgba = np.concatenate([rgb, np.ones((height, width, 1), dtype=np.float32)], axis=2)[::-1]
    image = bpy.data.images.new("Preview", width, height, alpha=False)
    try:
        image.pixels.foreach_set(rgba.ravel())
        image.filepath_raw = str(path)
        image.file_format = "PNG"
        image.save()
    finally:
        bpy.data.images.remove(image)
