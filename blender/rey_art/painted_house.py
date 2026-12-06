"""Where things are in the painting of the Main House (blender/paintings/main_house.png).

Every position is in the painting's own pixels (x right, y down). ROOM, at the end, gathers it all
(painted_room.py says what each part means).

Out of use since 2026-12-06: the Main House is now cut from its night picture outside Blender
(docs/visual_plan.md, section 15), so painted_rooms.py no longer lists it.
"""
from __future__ import annotations

from collections.abc import Sequence

from . import painted_house_zones as zones
from .painted_room import Animal, Lamp, Light, Outline, PaintedRoom, Piece, Smoke, box

SIZE = (2172, 724)
PATH_Y = 604.0
LIP_Y = 618            # The path's front edge: from here down, the ground is drawn in front of Rey.
STEP_Y = 580.0         # The step in front of the house's door.

# --- Telling the background (sky and misty forest) from the room itself ---------------------------

BACKGROUND_SEEDS: Outline = ((700, 60), (1000, 100), (300, 120), (1300, 60), (1700, 15), (700, 400), (400, 380),
                             (1000, 420), (1200, 350), (1960, 350), (1990, 450), (200, 400), (600, 450),
                             (950, 330), (1150, 300), (1950, 500), (1990, 540))
# Open woodwork and leaves: their gaps show the mist, their thin rims don't.
OPEN_ZONES: Sequence[Outline] = (box(718, 400, 925, 580), box(1080, 460, 1245, 535), box(0, 90, 230, 300),
                                 box(1780, 0, 2172, 420), box(168, 495, 212, 585))
SMOKES: Sequence[Smoke] = (
    Smoke(((180, 296), (172, 270), (176, 240), (190, 215), (206, 208), (218, 222), (206, 250), (200, 296)),
          (190, 294), 208),
    Smoke(((378, 294), (374, 262), (384, 232), (404, 214), (424, 212), (432, 228), (414, 250), (398, 294)),
          (386, 292), 212),
    Smoke(((598, 276), (586, 240), (592, 200), (608, 168), (630, 150), (656, 152), (650, 176), (628, 210),
           (620, 276)), (607, 274), 150),
    Smoke(((876, 290), (870, 256), (880, 226), (900, 204), (922, 200), (926, 218), (904, 248), (894, 290)),
          (885, 288), 200),
)
ROOM_SEEDS: Outline = ((40, 400), (140, 520), (285, 520), (360, 560), (485, 450), (485, 420), (512, 590),
                       (620, 530), (800, 550), (740, 500), (900, 500), (1010, 450), (1010, 420), (1042, 590),
                       (860, 597), (1165, 550), (1160, 440), (1500, 500), (1437, 160), (1556, 140), (1592, 40),
                       (1000, 605), (1000, 690), (1290, 560), (2120, 450), (2000, 60), (1850, 450), (1900, 540))

# --- Layers in front, and the skyline ---------------------------------------------------------------

SHORE_FRONT: Outline = ((0, LIP_Y), (2172, LIP_Y), (2172, 724), (0, 724))    # The ground's leafy lip.
TREE_TIP = 20          # How far below the skyline the colours still decide.
SKYLINE: Outline = (   # Left to right: the treetops against the sky, then over the house.
    (0, 230), (150, 240), (200, 258), (272, 255), (330, 255), (355, 222), (380, 255), (500, 256), (552, 258),
    (600, 270), (672, 285), (700, 262), (820, 262), (912, 255), (962, 250), (1010, 236), (1056, 268),
    (1104, 260), (1128, 242), (1176, 252), (1224, 230), (1290, 186), (1330, 215), (1392, 180), (1510, 115),
    (1560, 150), (1700, 160), (1830, 195), (1902, 178), (1950, 230), (2172, 240))
SKY_ABOVE: Outline = ((0, 0), (2172, 0), *reversed(SKYLINE))
FOREST_BELOW: Outline = (*((x, y + TREE_TIP) for x, y in SKYLINE), (2172, 724), (0, 724))

# --- Pieces that move on their own ----------------------------------------------------------------

LANTERN_LEFT: Outline = ((1272, 421), (1280, 421), (1280, 451), (1288, 456), (1288, 484), (1282, 489),
                         (1270, 489), (1263, 484), (1263, 456), (1272, 451))
LANTERN_RIGHT: Outline = ((1872, 424), (1880, 424), (1880, 457), (1889, 462), (1889, 480), (1883, 484),
                          (1871, 484), (1865, 480), (1865, 462), (1872, 457))
BUCKET: Outline = ((1157, 470), (1163, 470), (1163, 489), (1175, 495), (1174, 518), (1169, 524), (1154, 524),
                   (1148, 518), (1147, 495), (1157, 489))
PIECES: Sequence[Piece] = (
    Piece("lantern_left", (LANTERN_LEFT,), (1276, 422), {"motion": "pendulum", "degrees": 3.0, "seconds": 4.0}),
    Piece("lantern_right", (LANTERN_RIGHT,), (1876, 425), {"motion": "pendulum", "degrees": 3.0, "seconds": 3.0}),
    Piece("bucket", (BUCKET,), (1160, 471), {"motion": "pendulum", "degrees": 2.0, "seconds": 3.0}, reach=1),
)
LAMPS: Sequence[Lamp] = (
    Lamp("gate_left", (160, 480), 66, ((172, 456), (196, 455), (210, 478), (204, 505), (180, 512), (172, 505)),
         box(148, 458, 173, 498), None, core=0.6, solid=(box(108, 420, 148, 595),)),
    Lamp("gate_right", (301, 485), 66, ((312, 462), (336, 461), (350, 484), (344, 510), (320, 517), (312, 510)),
         box(289, 465, 312, 501), None, core=0.6, solid=(box(256, 436, 289, 595),)),
)
# The lit windows and the door's lanterns.
WINDOW_LIGHTS: Sequence[Light] = (
    (1632, 228, 64, 0.2), (1400, 335, 30, 0.14), (1325, 345, 18, 0.1), (1398, 482, 30, 0.14), (1595, 325, 30, 0.14),
    (1705, 328, 30, 0.14), (1835, 485, 18, 0.1), (1545, 492, 40, 0.18), (1740, 492, 40, 0.18))
VILLAGE_LIGHTS: Sequence[Light] = (
    (182, 342, 12, 0.12), (270, 345, 12, 0.12), (207, 355, 10, 0.1), (405, 332, 10, 0.1), (570, 317, 12, 0.12),
    (610, 317, 12, 0.12), (662, 335, 10, 0.1), (846, 335, 12, 0.12), (870, 335, 10, 0.1), (895, 330, 12, 0.12))

# --- Where Rey walks, lights and animals -------------------------------------------------------------

LEDGES: Sequence[Outline] = (
    ((110, 424), (169, 424)), ((259, 440), (307, 440)),                   # The gate's pillars
    ((305, 530), (425, 530)),                                             # and fence.
    ((484, 562), (540, 562)), ((1014, 562), (1070, 562)),                  # The two stone blocks.
    ((555, 496), (600, 506), (705, 548)),                                 # The broken cart.
    ((425, 530), (1100, 530)),                                            # The courtyard's low wall.
    ((720, 402), (922, 402)),                                             # The scaffold.
    ((1082, 462), (1120, 415), (1200, 415), (1240, 462)),                 # The well's roof.
    ((1255, 541), (1330, 541)),                                           # Barrels by the house.
    ((1260, 412), (1892, 412)),                                           # The house's balcony.
    ((1550, PATH_Y), (1572, STEP_Y), (1712, STEP_Y), (1734, PATH_Y)),       # The step at its door.
)
ANIMALS: Sequence[Animal] = (
    ("bird", 140, 422), ("bird", 820, 400), ("bird", 1160, 412), ("bird", 1700, 408), ("bird", 485, 322),
    ("butterfly", 380, 500), ("butterfly", 640, 470), ("butterfly", 950, 500), ("butterfly", 1930, 520),
    ("butterfly", 220, 560))

ROOM = PaintedRoom(
    key="main_house", size=SIZE, path_y=PATH_Y, ground_row=19, background_bottom=592, path_bottom=590,
    background_seeds=BACKGROUND_SEEDS, open_zones=OPEN_ZONES, room_seeds=ROOM_SEEDS, shore_front=SHORE_FRONT,
    sky_above=SKY_ABOVE, forest_below=FOREST_BELOW, ledges=LEDGES, air=(0, 200, 2172, 590),
    crown=(1780, 0, 2172, 160), mist_band=(-100, 470, 2272, 590),
    room_solid=(LANTERN_LEFT, LANTERN_RIGHT, BUCKET), lamps=LAMPS, pieces=PIECES, smokes=SMOKES,
    room_zones=zones.ROOM_ZONES, room_still=zones.ROOM_STILL, forest_zones=zones.FOREST_ZONES,
    forest_still=zones.FOREST_STILL, window_lights=WINDOW_LIGHTS, village_lights=VILLAGE_LIGHTS, animals=ANIMALS)
