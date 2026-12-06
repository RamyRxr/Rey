"""Where things are in the painting of the Main House Hall (blender/paintings/main_house_hall.png).

Every position is in the painting's own pixels (x right, y down). ROOM, at the end, gathers it all
(painted_room.py says what each part means). It is indoors: the only background is the night seen
through its four windows, and its lanterns hang in front of its walls. At its right end, stairs go
down under the floor to a passage, where a trapdoor leads down to the vault.

Out of use since 2026-12-06: the Hall is now cut from its night picture outside Blender
(docs/visual_plan.md, section 15), so painted_rooms.py no longer lists it. Its cut stays as the
tests' sample room indoors.
"""
from __future__ import annotations

from collections.abc import Sequence

from .painted_room import Light, Outline, PaintedRoom, Piece, Zone, box

SIZE = (1774, 887)
PATH_Y = 668.0
LIP_Y = 676            # The floor's front edge: from here down, the foundations are drawn in front of Rey.
LANDING_Y = 603.0      # The landing inside the door...
STAIRS_X = 1167.0      # ...where the stairs down to the cellar passage begin...
PASSAGE_Y = 826.0      # ...and its floor, with the trapdoor down to the vault.

# --- Telling the background (the night through the windows) from the room itself -------------------

WINDOWS: Sequence[Outline] = (box(490, 110, 595, 280), box(1022, 400, 1102, 562), box(1525, 110, 1630, 275),
                              box(1358, 400, 1442, 550))
BACKGROUND_SEEDS: Outline = ((542, 190), (1062, 480), (1577, 190), (1400, 475), (542, 250), (1062, 530),
                             (1577, 250), (1400, 525))
ROOM_SEEDS: Outline = ((300, 750), (100, 500), (800, 150), (1220, 300), (1650, 400), (905, 330), (480, 560),
                       (900, 620), (1230, 630), (1600, 760), (1760, 500), (300, 250), (1600, 835))
# The skyline seen through the windows: pine tops low in each.
SKY_ABOVE: Outline = ((0, 0), (1774, 0), (1774, 240), (1200, 240), (1200, 480), (1000, 480), (1000, 240), (0, 240))
FOREST_BELOW: Outline = ((0, 260), (1000, 260), (1000, 500), (1200, 500), (1200, 260), (1774, 260), (1774, 887),
                         (0, 887))
SHORE_FRONT: Outline = ((0, LIP_Y), (STAIRS_X - 7, LIP_Y), (STAIRS_X - 7, 887), (0, 887))

# --- Pieces that move on their own ----------------------------------------------------------------

def _lantern(x: float, top: float, body: float, bottom: float, half: float) -> Outline:
    """A hanging lantern: its chain from top, then its body, half as wide as twice half."""
    return ((x - 6, top), (x + 6, top), (x + 6, body), (x + half, body + 8), (x + half, bottom - 7),
            (x + half - 8, bottom), (x - half + 8, bottom), (x - half, bottom - 7), (x - half, body + 8), (x - 6, body))


LANTERN_DOOR: Outline = _lantern(205, 380, 402, 470, 18)
LANTERN_SHELVES: Outline = _lantern(548, 322, 368, 434, 20)
LANTERN_WINDOW: Outline = _lantern(1488, 400, 428, 490, 19)
PIECES: Sequence[Piece] = (
    Piece("lantern_door", (LANTERN_DOOR,), (205, 382), {"motion": "pendulum", "degrees": 2.0, "seconds": 4.0}),
    Piece("lantern_shelves", (LANTERN_SHELVES,), (548, 324), {"motion": "pendulum", "degrees": 2.0, "seconds": 3.0}),
    Piece("lantern_window", (LANTERN_WINDOW,), (1488, 402), {"motion": "pendulum", "degrees": 2.0, "seconds": 4.0}),
)
# The fire, the candles and the lanterns.
WINDOW_LIGHTS: Sequence[Light] = (
    (1232, 625, 120, 0.24), (905, 300, 100, 0.16), (210, 465, 46, 0.18), (557, 432, 42, 0.16), (1478, 492, 42, 0.16),
    (1712, 772, 30, 0.14))
EMBERS = ((1185, 585, 1285, 660),)

# --- Where Rey walks -------------------------------------------------------------------------------

LEDGES: Sequence[Outline] = (
    ((0, LANDING_Y), (210, LANDING_Y), (262, PATH_Y)),                    # The landing and its steps.
    ((232, 565), (320, 565)), ((407, 577), (512, 577)),                    # Crates,
    ((285, 522), (492, 522)), ((285, 482), (490, 482)), ((285, 447), (435, 447)),   # the shelves,
    ((682, 522), (737, 522)), ((525, 461), (679, 461)), ((577, 427), (627, 427)),   # a barrel, the cupboard, a crate.
    ((681, 569), (1065, 569)),                                            # The table.
    ((205, 292), (1740, 292)),                                            # The gallery.
    ((1107, 432), (1350, 432)),                                           # The mantel,
    ((1340, 595), (1390, 595)), ((1382, 580), (1460, 580)), ((1457, 586), (1507, 586)),   # barrels and a table.
    ((STAIRS_X, 700), (1490, PASSAGE_Y)), ((1490, PASSAGE_Y), (1745, PASSAGE_Y)),   # The stairs and the passage.
)

# --- What moves --------------------------------------------------------------------------------------

ROOM_ZONES: Sequence[Zone] = (
    Zone(box(1185, 575, 1285, 640), 0.15, 0.9),                           # The fire's flames,
    Zone(box(795, 250, 1000, 300), 0.1, 0.8),                             # the candles' flames,
    Zone(box(770, 345, 1012, 460), 0.35, 0.05, 0.0, 348, 458),            # the sausages and herbs.
    Zone(box(422, 292, 470, 415), 0.25, 0.05, 0.2, 294, 415), Zone(box(690, 292, 735, 425), 0.25, 0.05, 0.2, 294, 425),
    Zone(box(1064, 292, 1112, 415), 0.25, 0.05, 0.2, 294, 415),
    Zone(box(1458, 292, 1506, 418), 0.25, 0.05, 0.2, 294, 418),           # The banners.
)

ROOM = PaintedRoom(
    key="main_house_hall", size=SIZE, path_y=PATH_Y, ground_row=17, background_bottom=590, path_bottom=590,
    background_seeds=BACKGROUND_SEEDS, room_seeds=ROOM_SEEDS, shore_front=SHORE_FRONT, sky_above=SKY_ABOVE,
    forest_below=FOREST_BELOW, ledges=LEDGES, air=(150, 120, 1700, 660), crown=(0, 0, 1, 1),
    mist_band=(0, 0, 1, 1), background_holes=WINDOWS,
    room_solid=(LANTERN_DOOR, LANTERN_SHELVES, LANTERN_WINDOW),
    pieces=PIECES, room_zones=ROOM_ZONES, window_lights=WINDOW_LIGHTS, embers=EMBERS,
    flock_y=None, indoors=True)
