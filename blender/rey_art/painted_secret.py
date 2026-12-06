"""Where things are in the painting of the Secret Room (blender/paintings/secret_room.png), behind
the Vault's secret door.

Every position is in the painting's own pixels (x right, y down). ROOM, at the end, gathers it all
(painted_room.py says what each part means). It is indoors with no window. Rey comes in through the
secret door on the right; the map piece and the first Heart key float over the pedestal; the old
well on the left is his way out, up into the Main House's courtyard.

Out of use since 2026-12-06: the Secret Room is now cut from its night picture outside Blender
(docs/visual_plan.md, section 15), so painted_rooms.py no longer lists it.
"""
from __future__ import annotations

from collections.abc import Sequence

from .painted_room import Light, Outline, PaintedRoom, Piece, Zone, box

SIZE = (1659, 948)
PATH_Y = 712.0
LIP_Y = 732            # The floor's front edge: from here down, the foundations are drawn in front of Rey.

ROOM_SEEDS: Outline = ((300, 820), (60, 400), (250, 300), (600, 400), (860, 600), (1130, 400), (1400, 300),
                       (1560, 550), (1640, 400), (800, 60), (450, 650), (1250, 650))
SKY_ABOVE: Outline = ((0, 0), (1, 0), (1, 1), (0, 1))
FOREST_BELOW: Outline = ((0, 947), (1659, 947), (1659, 948), (0, 948))
SHORE_FRONT: Outline = ((0, LIP_Y), (1659, LIP_Y), (1659, 948), (0, 948))

# --- Pieces that move on their own ----------------------------------------------------------------

# The well's bucket on its long chain, the map piece and the crystal key.
BUCKET: Outline = ((228, 96), (240, 96), (240, 488), (262, 494), (266, 520), (258, 590), (208, 590), (200, 520),
                   (206, 494), (228, 488))
MAP_PIECE: Outline = ((790, 482), (826, 452), (872, 454), (870, 486), (836, 514), (794, 512))
KEY: Outline = ((884, 506), (920, 468), (930, 452), (950, 446), (956, 470), (938, 482), (900, 518), (886, 520))
PIECES: Sequence[Piece] = (
    Piece("bucket", (BUCKET,), (234, 98), {"motion": "pendulum", "degrees": 1.0, "seconds": 6.0}),
    Piece("map_piece", (MAP_PIECE,), (832, 484), {"motion": "bob", "lift": 7.0, "degrees": 3.0, "seconds": 3.0}),
    Piece("heart_key", (KEY,), (920, 484), {"motion": "bob", "lift": 7.0, "degrees": 4.0, "seconds": 6.0}),
)
WINDOW_LIGHTS: Sequence[Light] = ((690, 560, 70, 0.22), (1045, 560, 70, 0.22))   # The braziers.
COOL_LIGHTS: Sequence[Light] = ((868, 500, 150, 0.3), (240, 400, 130, 0.18), (1560, 540, 110, 0.2))

# --- Where Rey walks -------------------------------------------------------------------------------

LEDGES: Sequence[Outline] = (
    ((407, 562), (480, 562)), ((482, 497), (557, 497)), ((425, 597), (542, 597)),   # Crates and a chest,
    ((645, 574), (735, 574)), ((997, 576), (1090, 576)),                  # the braziers' rims,
    ((765, 540), (970, 540)),                                             # the pedestal,
    ((1185, 602), (1317, 602)), ((1287, 552), (1360, 552)), ((1365, 620), (1462, 620)),   # a chest, crates.
)

# --- What moves --------------------------------------------------------------------------------------

ROOM_ZONES: Sequence[Zone] = (
    Zone(box(640, 512, 740, 575), 0.15, 0.9), Zone(box(995, 512, 1095, 577), 0.15, 0.9),   # The braziers' fire,
    Zone(box(665, 228, 740, 412), 0.3, 0.05, 0.2, 232, 410), Zone(box(988, 228, 1063, 410), 0.3, 0.05, 0.2, 232, 408),
    Zone(box(35, 100, 112, 460), 0.45, 0.2, 0.0, 104, 455), Zone(box(318, 100, 392, 420), 0.45, 0.2, 0.0, 104, 415),
    Zone(box(412, 100, 482, 235), 0.45, 0.2, 0.0, 104, 232),              # banners and vines.
)

ROOM = PaintedRoom(
    key="secret_room", size=SIZE, path_y=PATH_Y, ground_row=17, background_bottom=0, path_bottom=0,
    background_seeds=(), room_seeds=ROOM_SEEDS, shore_front=SHORE_FRONT, sky_above=SKY_ABOVE,
    forest_below=FOREST_BELOW, ledges=LEDGES, air=(100, 200, 1600, 700), crown=(0, 0, 1, 1),
    mist_band=(0, 0, 1, 1), room_solid=(BUCKET, MAP_PIECE, KEY), pieces=PIECES, room_zones=ROOM_ZONES,
    window_lights=WINDOW_LIGHTS, cool_lights=COOL_LIGHTS, flock_y=None, indoors=True)
