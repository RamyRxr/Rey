"""What moves in the painting of Rey's Home, and how much.

A motion map is a small image over a layer: red is how far the wind sways each spot (slow, wide),
green how much its leaves rustle (quick, small) and blue how far Rey pushes it aside. Still things
(trunks, walls, rocks) are 0. assets/shaders/painted_wind.gdshader and the Blender scene
(painted_scene.py) both read it, with the wind in wind() below.
"""
from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from .painted_home import Outline
from .raster import Array, blur, dilate, polygon_mask, polygons_mask

EDGE = 7.0            # How softly the motion fades out at a zone's edge, px.
SOLID_EDGE = 5.0      # And into the still things.
LOOP_SECONDS = 12.0   # Every motion repeats within this time, so the Blender loop has no seam.
SWAY_PX = 10.0        # Farthest the wind sways a spot, in game px.
RUSTLE_PX = 2.4


@dataclass(frozen=True)
class Zone:
    """Part of a layer that moves. Its sway grows from 0 at anchor_y to full at free_y."""

    outline: Outline
    sway: float = 0.0
    rustle: float = 0.0
    push: float = 0.0
    anchor_y: float | None = None   # None: the same all over.
    free_y: float = 0.0
    power: float = 1.0


def box(left: float, top: float, right: float, bottom: float) -> Outline:
    return ((left, top), (right, top), (right, bottom), (left, bottom))


ROOM_ZONES: Sequence[Zone] = (
    # The willow's curtain of fronds.
    Zone(((-20, 60), (330, 60), (480, 220), (480, 570), (-20, 570)), 1.0, 0.5, 0.8, 90, 540, 1.25),
    # The big tree's crown, its left tip and its twigs.
    Zone(((630, -20), (1830, -20), (1830, 125), (1700, 130), (1640, 190), (1590, 270), (1480, 250), (1300, 250),
          (1100, 290), (900, 260), (690, 160)), 0.3, 1.0),
    Zone(((950, 270), (1135, 270), (1135, 322), (1075, 345), (1075, 372), (950, 372)), 0.4, 0.9, 0.5),
    Zone(box(1715, 105, 1815, 190), 0.25, 0.6),
    # Moss and vines hanging from branches.
    Zone(box(1105, 352, 1130, 408), 0.6, 0.2, 0.5, 356, 400), Zone(box(1228, 372, 1245, 420), 0.5, 0.1, 0.5, 374, 415),
    Zone(box(1278, 392, 1310, 455), 0.6, 0.2, 0.5, 396, 448), Zone(box(1280, 215, 1308, 275), 0.6, 0.2, 0.0, 220, 270),
    Zone(box(1484, 226, 1512, 305), 0.6, 0.2, 0.0, 230, 300), Zone(box(1548, 172, 1580, 265), 0.5, 0.4, 0.0, 175, 255),
    Zone(box(1712, 162, 1738, 215), 0.6, 0.2, 0.0, 168, 208),
    # Ivy and small plants on and by the big tree.
    Zone(box(1385, 220, 1440, 545), 0.0, 0.35), Zone(box(1250, 498, 1305, 565), 0.5, 0.5, 0.6, 562, 505),
    Zone(box(1512, 415, 1585, 500), 0.5, 0.5, 0.4, 498, 420), Zone(box(1570, 478, 1730, 600), 0.25, 0.6, 0.4, 600, 480),
    Zone(box(1700, 565, 1780, 608), 0.5, 0.3, 0.6, 606, 570), Zone(box(1805, 570, 1885, 608), 0.5, 0.3, 0.6, 606, 570),
    # The rocky overhang's roots, vines and grass.
    Zone(((1835, 40), (1905, 60), (1905, 270), (1835, 270)), 0.5, 0.4, 0.0, 50, 170),
    Zone(box(1900, 140, 1935, 250), 0.6, 0.1, 0.0, 145, 240), Zone(box(1945, 170, 1980, 290), 0.6, 0.1, 0.0, 180, 280),
    Zone(box(1890, 420, 1905, 490), 0.5, 0.1, 0.0, 425, 485), Zone(box(1800, -20, 2030, 60), 0.35, 0.5),
    Zone(box(1860, 318, 1960, 395), 0.3, 0.4, 0.0, 400, 325),
    # The riverside: cattails, weeds and reeds.
    Zone(box(118, 512, 208, 640), 0.75, 0.2, 0.9, 632, 520, 1.3), Zone(box(75, 530, 130, 600), 0.2, 0.5, 0.5, 600, 535),
    Zone(box(522, 530, 582, 580), 0.6, 0.2, 0.9, 578, 535), Zone(box(195, 652, 275, 730), 0.5, 0.2, 0.6, 725, 655),
    Zone(box(295, 705, 345, 760), 0.4, 0.2, 0.4, 758, 710), Zone(box(400, 690, 665, 765), 0.45, 0.3, 0.6, 765, 695),
    # The garden, the bushes by the hut, and the tufts along the path.
    Zone(box(995, 480, 1170, 548), 0.65, 0.2, 0.8, 548, 488), Zone(box(1000, 558, 1180, 590), 0.0, 0.25, 0.2),
    Zone(box(575, 482, 645, 535), 0.15, 0.5), Zone(box(898, 485, 945, 550), 0.15, 0.5),
    Zone(box(690, 584, 1890, 609), 0.18, 0.2, 0.35, 609, 588),
    # The leafy lip of the ground, and the dark leaves in front of it.
    Zone(box(645, 618, 2030, 652), 0.15, 0.45, 0.5, 616, 648),
    Zone(box(1080, 690, 1570, 800), 0.6, 0.1, 0.0, 800, 690), Zone(box(1740, 640, 2030, 800), 0.6, 0.1, 0.0, 800, 640),
    Zone(box(-20, 640, 275, 800), 0.5, 0.1, 0.0, 800, 650),
)
# Nothing inside these moves, whatever zone it is in.
ROOM_STILL: Sequence[Outline] = (
    # The willow's trunk and arms.
    ((-20, 470), (30, 450), (58, 400), (52, 352), (30, 335), (48, 330), (72, 358), (95, 345), (110, 320), (118, 322),
     (108, 350), (95, 372), (108, 395), (140, 395), (180, 378), (200, 352), (245, 348), (250, 362), (215, 385),
     (195, 420), (150, 432), (120, 440), (95, 480), (80, 530), (95, 570), (140, 620), (-20, 620)),
    # The big tree's trunk, arms and branches.
    ((1345, 600), (1345, 345), (1330, 250), (1300, 210), (1240, 185), (1150, 150), (1152, 140), (1235, 165),
     (1245, 160), (1215, 105), (1235, 95), (1270, 150), (1345, 190), (1355, 70), (1455, 70), (1458, 175), (1500, 150),
     (1540, 140), (1600, 152), (1680, 138), (1775, 140), (1770, 160), (1690, 175), (1600, 200), (1520, 205),
     (1480, 235), (1475, 330), (1500, 450), (1580, 600)),
    ((1085, 322), (1160, 318), (1270, 318), (1350, 345), (1350, 430), (1300, 385), (1200, 362), (1100, 350)),
    ((1170, 600), (1250, 545), (1330, 480), (1500, 420), (1560, 500), (1660, 600)),
    # The rock, the hut and everything wooden.
    ((1965, 0), (2030, 0), (2030, 360), (1985, 345), (1985, 250), (1950, 150), (1915, 95), (1940, 60)),
    ((1890, 398), (2030, 398), (2030, 610), (1860, 610), (1915, 560), (1915, 470)),
    ((640, 590), (640, 470), (615, 470), (720, 330), (760, 170), (830, 180), (930, 450), (905, 480), (905, 600)),
    box(940, 368, 990, 600), box(985, 368, 1026, 412), box(355, 565, 520, 655), box(575, 520, 740, 600), box(965, 535, 996, 600),
    box(1770, 470, 1870, 606), box(645, 609, 2030, 616), box(330, 720, 405, 765), box(85, 625, 195, 720),
)
FOREST_ZONES: Sequence[Zone] = (
    Zone(((-20, 180), (2030, 180), (2030, 620), (-20, 620)), 0.28, 0.0, 0.0, 480, 230),
    Zone(box(1842, 203, 1856, 214), 0.5, 1.0),
)
FOREST_STILL: Sequence[Outline] = (
    box(1655, 250, 1695, 345), ((1570, 450), (1600, 370), (1700, 375), (1770, 320), (1800, 340), (1770, 430)),
    ((1805, 400), (1810, 240), (1845, 214), (1880, 240), (1882, 400)), box(1690, 310, 1890, 400),
)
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
