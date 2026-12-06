"""Where things are in the painting of the Vault (blender/paintings/vault.png), the cellar under the
Main House.

Every position is in the painting's own pixels (x right, y down). ROOM, at the end, gathers it all
(painted_room.py says what each part means). It is indoors and has no window: the whole painting is
the room. Rey drops in through the trapdoor at the top right, where the ladder has broken off, so
there is no way back up; the secret door on the left leads on.

Out of use since 2026-12-06: the Vault is now cut from its night picture outside Blender
(docs/visual_plan.md, section 15), so painted_rooms.py no longer lists it.
"""
from __future__ import annotations

from collections.abc import Sequence

from .painted_room import Light, Outline, PaintedRoom, Piece, Zone, box

SIZE = (1659, 948)
PATH_Y = 685.0
LIP_Y = 705            # The floor's front edge: from here down, the foundations are drawn in front of Rey.

ROOM_SEEDS: Outline = ((300, 800), (40, 400), (130, 500), (285, 450), (450, 500), (620, 600), (800, 300),
                       (900, 500), (1300, 250), (1320, 600), (1520, 610), (1630, 400), (800, 60), (500, 180))
# No sky or forest anywhere: these only have to be valid outlines.
SKY_ABOVE: Outline = ((0, 0), (1, 0), (1, 1), (0, 1))
FOREST_BELOW: Outline = ((0, 947), (1659, 947), (1659, 948), (0, 948))
SHORE_FRONT: Outline = ((0, LIP_Y), (1659, LIP_Y), (1659, 948), (0, 948))

# --- Pieces that move on their own ----------------------------------------------------------------


def _lantern(x: float, top: float, body: float, bottom: float, half: float) -> Outline:
    """A hanging lantern: its chain from top, then its body, half as wide as twice half."""
    return ((x - 6, top), (x + 6, top), (x + 6, body), (x + half, body + 8), (x + half, bottom - 7),
            (x + half - 8, bottom), (x - half + 8, bottom), (x - half, bottom - 7), (x - half, body + 8), (x - 6, body))


LANTERN_LEFT: Outline = _lantern(526, 142, 335, 414, 26)
LANTERN_RIGHT: Outline = _lantern(1506, 208, 370, 459, 28)
# What is left of the ladder, hanging from the trapdoor's edge.
LADDER: Outline = ((1274, 124), (1346, 124), (1372, 168), (1384, 280), (1381, 342), (1368, 346), (1312, 350),
                   (1309, 368), (1294, 368), (1288, 252), (1279, 170))
PIECES: Sequence[Piece] = (
    Piece("lantern_left", (LANTERN_LEFT,), (526, 144), {"motion": "pendulum", "degrees": 2.0, "seconds": 4.0}),
    Piece("lantern_right", (LANTERN_RIGHT,), (1506, 210), {"motion": "pendulum", "degrees": 2.0, "seconds": 3.0}),
    Piece("ladder", (LADDER,), (1310, 128), {"motion": "pendulum", "degrees": 1.2, "seconds": 6.0}),
)
WINDOW_LIGHTS: Sequence[Light] = ((526, 385, 80, 0.2), (1506, 425, 90, 0.22), (1315, 150, 110, 0.2))
COOL_LIGHTS: Sequence[Light] = ((128, 520, 120, 0.22),)   # The secret door's glow.

# --- Where Rey walks -------------------------------------------------------------------------------

LEDGES: Sequence[Outline] = (
    ((222, 537), (348, 537)), ((222, 417), (348, 417)),                   # The tall shelf,
    ((392, 578), (498, 578)), ((398, 464), (478, 464)), ((480, 507), (540, 507)),   # sacks and crates,
    ((512, 577), (740, 577)), ((537, 446), (717, 446)),                   # the table, the wall shelf,
    ((757, 560), (840, 560)), ((846, 592), (914, 592)),                   # a barrel and a crate,
    ((1452, 566), (1594, 566)),                                           # and the barrels by the far wall.
)

# --- What moves --------------------------------------------------------------------------------------

ROOM_ZONES: Sequence[Zone] = (
    Zone(box(815, 140, 1020, 315), 0.3, 0.05, 0.0, 145, 312),             # The chain across the beams,
    Zone(box(1090, 195, 1175, 270), 0.4, 0.2, 0.0, 198, 268),             # the roots through the ceiling,
    Zone(box(1440, 205, 1485, 300), 0.4, 0.2, 0.0, 208, 298),
    Zone(box(195, 170, 330, 250), 0.15, 0.4),                             # and the cobwebs.
)

ROOM = PaintedRoom(
    key="vault", size=SIZE, path_y=PATH_Y, ground_row=16, background_bottom=0, path_bottom=0,
    background_seeds=(), room_seeds=ROOM_SEEDS, shore_front=SHORE_FRONT, sky_above=SKY_ABOVE,
    forest_below=FOREST_BELOW, ledges=LEDGES, air=(100, 240, 1600, 670), crown=(0, 0, 1, 1),
    mist_band=(0, 0, 1, 1), room_solid=(LANTERN_LEFT, LANTERN_RIGHT, LADDER),
    pieces=PIECES, room_zones=ROOM_ZONES, window_lights=WINDOW_LIGHTS, cool_lights=COOL_LIGHTS,
    flock_y=None, indoors=True)
