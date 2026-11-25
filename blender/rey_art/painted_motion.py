"""What moves in a painted room, and how much.

A motion map is a small image over a layer: red is how far the wind sways each spot (slow, wide),
green how much its leaves rustle (quick, small) and blue how far Rey pushes it aside. Still things
(trunks, walls, rocks) are 0. assets/shaders/painted_wind.gdshader and the Blender scene
(painted_scene.py) both read it, with the wind in wind() below.
"""
from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np

from .painted_room import Outline, Zone
from .raster import Array, blur, dilate, polygon_mask, polygons_mask

EDGE = 7.0            # How softly the motion fades out at a zone's edge, px.
SOLID_EDGE = 5.0      # And into the still things.
LOOP_SECONDS = 12.0   # Every motion repeats within this time, so the Blender loop has no seam.
SWAY_PX = 10.0        # Farthest the wind sways a spot, in game px.
RUSTLE_PX = 2.4


FRONT_SWAY = 0.35     # The corner's leaves move all over, with no map.
FRONT_RUSTLE = 0.5


def motion_map(shape: tuple[int, int], zones: Sequence[Zone], still: Sequence[Outline], step: int = 2) -> Array:
    """The motion map (red sway, green rustle, blue push) of a layer of this size, 1/step as big."""
    rows = (np.arange(shape[0]) + 0.5).astype(np.float32)
    channels = np.zeros((*shape, 3), np.float32)
    for zone in zones:
        inside = blur(polygon_mask(shape, zone.outline).astype(np.float32), EDGE)
        reach = np.ones(shape[0], np.float32)
        if zone.anchor_y is not None:
            share = (rows - zone.anchor_y) / (zone.free_y - zone.anchor_y)
            reach = np.clip(share, 0.0, 1.0) ** zone.power
        amount = np.stack([zone.sway * reach, np.full_like(reach, zone.rustle), zone.push * reach], axis=-1)
        channels = np.maximum(channels, inside[..., None] * amount[:, None, :])
    if still:
        solid = polygons_mask(shape, still)
        free = 1.0 - blur(dilate(solid, 2).astype(np.float32), SOLID_EDGE)
        channels = channels * (free * free)[..., None]
    return blur(channels, 1.5)[step // 2::step, step // 2::step]


def wind(x: float, y: float, seconds: float, sway: float, rustle: float) -> tuple[float, float]:
    """How far (game px) a spot at x, y (game px) is blown at a time. The shaders use the same sums."""
    turn = math.tau * seconds / LOOP_SECONDS
    slow = 0.62 * math.sin(turn * 2.0 + x * 0.0045 - y * 0.004) + 0.38 * math.sin(turn * 5.0 + x * 0.011 - y * 0.009)
    lift = 0.22 * math.cos(turn * 2.0 + x * 0.006)
    flutter_x = math.sin(turn * 9.0 + x * 0.055 + y * 0.035)
    flutter_y = math.cos(turn * 8.0 + x * 0.04 - y * 0.06)
    return (sway * SWAY_PX * slow + rustle * RUSTLE_PX * flutter_x,
            sway * SWAY_PX * lift + rustle * RUSTLE_PX * flutter_y)
