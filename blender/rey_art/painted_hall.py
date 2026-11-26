"""Where things are in the painting of the Main House Hall (blender/paintings/main_house_hall.png).

Every position is in the painting's own pixels (x right, y down). ROOM, at the end, gathers it all
(painted_room.py says what each part means). It is indoors: the only background is the night seen
through its four windows, and its lanterns hang in front of its walls.
"""
from __future__ import annotations

from collections.abc import Sequence

from .painted_room import Light, Outline, PaintedRoom, Piece, Zone, box

SIZE = (1774, 887)
PATH_Y = 705.0
LIP_Y = 722            # The floor's front edge: from here down, the foundations are drawn in front of Rey.
LANDING_Y = 642.0      # The landing inside the door...
STAIRS_X = 1450.0      # ...and where the stairs down to the vault begin.

# --- Telling the background (the night through the windows) from the room itself -------------------

WINDOWS: Sequence[Outline] = (box(500, 130, 590, 295), box(1037, 430, 1110, 580), box(1530, 125, 1635, 285),
                              box(1350, 425, 1432, 580))
BACKGROUND_SEEDS: Outline = ((545, 200), (1075, 500), (1580, 200), (1390, 500), (545, 260), (1075, 550),
                             (1580, 260), (1390, 550))
ROOM_SEEDS: Outline = ((300, 750), (100, 500), (800, 150), (1220, 300), (1650, 400), (905, 330), (480, 560),
                       (900, 620), (1230, 630), (1600, 700), (1750, 500), (300, 250))
# The skyline seen through the windows: pine tops low in each.
SKY_ABOVE: Outline = ((0, 0), (1774, 0), (1774, 240), (1200, 240), (1200, 480), (1000, 480), (1000, 240), (0, 240))
FOREST_BELOW: Outline = ((0, 260), (1000, 260), (1000, 500), (1200, 500), (1200, 260), (1774, 260), (1774, 887),
                         (0, 887))
SHORE_FRONT: Outline = ((0, LIP_Y), (STAIRS_X - 10, LIP_Y), (STAIRS_X - 10, 887), (0, 887))

# --- Pieces that move on their own ----------------------------------------------------------------

LANTERN_DOOR: Outline = ((206, 414), (220, 414), (222, 440), (230, 448), (230, 495), (220, 502), (198, 502),
                         (190, 495), (190, 448), (200, 440))
LANTERN_SHELVES: Outline = ((552, 343), (562, 343), (562, 404), (576, 412), (576, 452), (568, 460), (546, 460),
                            (538, 452), (538, 412), (552, 404))
LANTERN_STAIRS: Outline = ((1472, 445), (1484, 445), (1484, 462), (1497, 470), (1497, 515), (1488, 522),
                           (1468, 522), (1459, 515), (1459, 470), (1472, 462))
PIECES: Sequence[Piece] = (
    Piece("lantern_door", (LANTERN_DOOR,), (213, 416), {"motion": "pendulum", "degrees": 2.0, "seconds": 4.0}),
    Piece("lantern_shelves", (LANTERN_SHELVES,), (557, 345), {"motion": "pendulum", "degrees": 2.0, "seconds": 3.0}),
    Piece("lantern_stairs", (LANTERN_STAIRS,), (1478, 447), {"motion": "pendulum", "degrees": 2.0, "seconds": 4.0}),
)
# The fire, the candles and the lanterns.
WINDOW_LIGHTS: Sequence[Light] = (
    (1232, 625, 120, 0.24), (905, 300, 100, 0.16), (210, 465, 46, 0.18), (557, 432, 42, 0.16), (1478, 492, 42, 0.16),
    (1712, 772, 30, 0.14))
EMBERS = ((1185, 585, 1285, 660),)

# --- Where Rey walks -------------------------------------------------------------------------------

LEDGES: Sequence[Outline] = (
    ((0, LANDING_Y), (205, LANDING_Y), (275, PATH_Y)),                    # The landing and its steps.
    ((232, 600), (300, 600)), ((402, 617), (510, 617)),                    # Crates,
    ((288, 565), (495, 565)), ((288, 523), (495, 523)), ((288, 481), (440, 481)),   # the shelves,
    ((685, 547), (745, 547)), ((535, 495), (675, 495)), ((585, 459), (650, 459)),   # a barrel, the cupboard, a chest.
    ((688, 598), (1063, 598)),                                            # The table.
    ((205, 310), (1740, 311)),                                            # The gallery.
    ((1345, 627), (1390, 627)), ((1390, 612), (1465, 612)), ((1160, 470), (1345, 470)),   # Barrel, table, mantel.
    ((1495, 692), (1740, 528)),                                           # The stairs up...
    ((STAIRS_X, 700), (1639, 858)),                                       # ...and down to the vault.
)

# --- What moves --------------------------------------------------------------------------------------

ROOM_ZONES: Sequence[Zone] = (
    Zone(box(1180, 580, 1290, 665), 0.15, 0.9),                           # The fire's flames,
    Zone(box(795, 262, 1012, 302), 0.1, 0.8),                             # the candles' flames,
    Zone(box(770, 383, 1032, 494), 0.35, 0.05, 0.0, 386, 492),            # the sausages and herbs.
    Zone(box(426, 310, 474, 457), 0.25, 0.05, 0.2, 312, 457), Zone(box(698, 310, 747, 457), 0.25, 0.05, 0.2, 312, 457),
    Zone(box(1080, 310, 1127, 442), 0.25, 0.05, 0.2, 312, 442),
    Zone(box(1458, 310, 1507, 457), 0.25, 0.05, 0.2, 312, 457),           # The banners.
)

ROOM = PaintedRoom(
    key="main_house_hall", size=SIZE, path_y=PATH_Y, ground_row=18, background_bottom=590, path_bottom=590,
    background_seeds=BACKGROUND_SEEDS, room_seeds=ROOM_SEEDS, shore_front=SHORE_FRONT, sky_above=SKY_ABOVE,
    forest_below=FOREST_BELOW, ledges=LEDGES, air=(150, 120, 1700, 690), crown=(0, 0, 1, 1),
    mist_band=(0, 0, 1, 1), background_holes=WINDOWS,
    room_solid=(LANTERN_DOOR, LANTERN_SHELVES, LANTERN_STAIRS),
    pieces=PIECES, room_zones=ROOM_ZONES, window_lights=WINDOW_LIGHTS, embers=EMBERS,
    flock_y=None, indoors=True)
