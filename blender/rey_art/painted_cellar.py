"""Where things are in the painting of the Storage Cellar (blender/paintings/hidden_room.png), under
the Village Square's hall.

Every position is in the painting's own pixels (x right, y down). ROOM, at the end, gathers it all
(painted_room.py says what each part means). It is indoors with no window. Its ladder goes up from
the floor through the trapdoor in the square's hall; Rey climbs it (the Climb state).

Out of use since 2026-12-06: the Storage Cellar is now cut from its night picture outside Blender
(docs/visual_plan.md, section 15), so painted_rooms.py no longer lists it.
"""
from __future__ import annotations

from collections.abc import Sequence

from .painted_room import Light, Outline, PaintedRoom, Piece, Rect, Zone, box

SIZE = (1649, 954)
PATH_Y = 735.0
LIP_Y = 755            # The floor's front edge: from here down, the foundations are drawn in front of Rey.
SHAFT_TOP = -89.0      # The ladder goes on up the shaft to the underside of the square's trapdoor, this far above
                       # the painting (world tile y 75); it reaches higher once the trapdoor opens.

ROOM_SEEDS: Outline = ((300, 840), (30, 400), (200, 500), (600, 500), (760, 400), (1000, 300), (1300, 450),
                       (1630, 500), (800, 60), (450, 680), (1200, 680))
SKY_ABOVE: Outline = ((0, 0), (1, 0), (1, 1), (0, 1))
FOREST_BELOW: Outline = ((0, 953), (1649, 953), (1649, 954), (0, 954))
SHORE_FRONT: Outline = ((0, LIP_Y), (1649, LIP_Y), (1649, 954), (0, 954))

# --- Pieces that move on their own ----------------------------------------------------------------


def _lantern(x: float, top: float, body: float, bottom: float, half: float) -> Outline:
    """A hanging lantern: its chain from top, then its body, half as wide as twice half."""
    return ((x - 6, top), (x + 6, top), (x + 6, body), (x + half, body + 8), (x + half, bottom - 7),
            (x + half - 8, bottom), (x - half + 8, bottom), (x - half, bottom - 7), (x - half, body + 8), (x - 6, body))


LANTERN_SHELF: Outline = _lantern(355, 150, 248, 320, 28)
LANTERN_POST: Outline = _lantern(834, 150, 288, 358, 27)
PIECES: Sequence[Piece] = (
    Piece("lantern_shelf", (LANTERN_SHELF,), (355, 152), {"motion": "pendulum", "degrees": 2.0, "seconds": 4.0}),
    Piece("lantern_post", (LANTERN_POST,), (834, 152), {"motion": "pendulum", "degrees": 2.0, "seconds": 3.0}),
)
WINDOW_LIGHTS: Sequence[Light] = ((355, 290, 80, 0.22), (834, 325, 80, 0.22), (1283, 590, 70, 0.22),
                                  (590, 110, 70, 0.2))

# --- Where Rey walks -------------------------------------------------------------------------------

LEDGES: Sequence[Outline] = (
    ((55, 565), (372, 565)), ((55, 430), (372, 430)), ((80, 355), (385, 355)),   # The shelves,
    ((375, 590), (475, 590)),                                             # a sack,
    ((870, 525), (1015, 525)), ((1017, 590), (1117, 590)), ((1102, 537), (1167, 537)),   # barrels and crates
    ((1165, 485), (1237, 485)), ((1195, 625), (1467, 625)), ((1477, 592), (1597, 592)),
    ((895, 372), (1610, 372)),                                            # up to the loft.
)
LADDERS: Sequence[Rect] = ((548, SHAFT_TOP, 636, PATH_Y),)

# --- What moves --------------------------------------------------------------------------------------

ROOM_ZONES: Sequence[Zone] = (
    Zone(box(395, 350, 440, 505), 0.35, 0.1, 0.2, 352, 503), Zone(box(437, 310, 535, 460), 0.3, 0.05, 0.2, 312, 458),
    Zone(box(1388, 420, 1562, 545), 0.3, 0.05, 0.2, 424, 543),           # Onions, hams, the fish.
    Zone(box(1262, 545, 1305, 610), 0.1, 0.8),                            # The table lantern's flame.
)

ROOM = PaintedRoom(
    key="hidden_room", size=SIZE, path_y=PATH_Y, ground_row=17, background_bottom=0, path_bottom=0,
    background_seeds=(), room_seeds=ROOM_SEEDS, shore_front=SHORE_FRONT, sky_above=SKY_ABOVE,
    forest_below=FOREST_BELOW, ledges=LEDGES, air=(80, 200, 1600, 730), crown=(0, 0, 1, 1),
    mist_band=(0, 0, 1, 1), room_solid=(LANTERN_SHELF, LANTERN_POST), pieces=PIECES, room_zones=ROOM_ZONES,
    window_lights=WINDOW_LIGHTS, ladders=LADDERS, flock_y=None, indoors=True)
