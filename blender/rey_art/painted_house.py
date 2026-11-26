"""Where things are in the painting of the Main House (blender/paintings/main_house.png).

Every position is in the painting's own pixels (x right, y down). ROOM, at the end, gathers it all
(painted_room.py says what each part means). The painting's right 67 px were added to it, to finish
the house: its left half mirrored about the door (blender/complete_house.py).
"""
from __future__ import annotations

from collections.abc import Sequence

from . import painted_house_zones as zones
from .painted_room import Animal, Lamp, Light, Outline, PaintedRoom, Piece, Smoke, box

SIZE = (2084, 780)
PATH_Y = 650.0
LIP_Y = 668            # The path's front edge: from here down, the ground is drawn in front of Rey.
STEP_Y = 616.0         # The top step, the door's sill: one tile above the path.

# --- Telling the background (sky and misty forest) from the room itself ---------------------------

BACKGROUND_SEEDS: Outline = ((700, 100), (1100, 120), (500, 160), (1000, 200), (1300, 60), (1700, 20), (1850, 10),
                             (1940, 60), (700, 450), (1000, 400), (1250, 350), (420, 430), (600, 500), (950, 500),
                             (1200, 450), (1380, 300), (250, 450), (450, 520), (220, 370), (400, 360), (760, 330),
                             (1430, 420), (1060, 300))
SMOKE_LEFT: Outline = ((384, 338), (376, 310), (382, 285), (398, 262), (410, 238), (428, 218), (446, 200),
                       (462, 196), (470, 206), (462, 224), (448, 240), (436, 258), (420, 280), (410, 300),
                       (412, 320), (404, 338))
SMOKE_RIGHT: Outline = ((786, 300), (774, 270), (778, 240), (790, 210), (806, 178), (826, 150), (844, 146),
                        (852, 160), (840, 182), (826, 206), (818, 232), (826, 258), (832, 284), (812, 300))
# Open woodwork and leaves: their gaps show the mist, their thin rims don't.
OPEN_ZONES: Sequence[Outline] = (box(745, 445, 962, 575), box(1255, 500, 1432, 582), box(0, 0, 400, 260),
                                 box(60, 100, 260, 340))
# Pale mist by a banner pole, and specks above the scaffold.
MISTY: Sequence[Outline] = (box(500, 362, 521, 392), box(800, 420, 900, 439))
ROOM_SEEDS: Outline = ((30, 400), (170, 600), (325, 600), (400, 600), (559, 450), (528, 640), (650, 580),
                       (900, 600), (770, 500), (930, 500), (1132, 450), (1140, 640), (990, 652), (1350, 600),
                       (1340, 470), (1700, 500), (1000, 655), (1000, 740), (1775, 60), (1580, 60), (1495, 220),
                       (1537, 200), (1600, 600), (1420, 610), (300, 30), (2060, 300), (2060, 560))

# --- Layers in front, and the skyline ---------------------------------------------------------------

# The ground's leafy lip and the dark leaves in the corners, and the house right of its door: Rey
# goes in behind it.
SHORE_FRONT: Outline = ((0, LIP_Y), (0, 655), (40, 652), (70, LIP_Y), (1950, LIP_Y), (1962, 648),
                        (1934, 646), (1934, 430), (2084, 430), (2084, 780), (0, 780))
TREE_TIP = 20          # How far below the skyline the colours still decide.
SKYLINE: Outline = (   # Left to right: the treetops against the sky, then over the house.
    (0, 250), (160, 285), (202, 296), (260, 305), (325, 268), (360, 296), (395, 318), (455, 318), (500, 298),
    (565, 281), (600, 298), (650, 298), (700, 283), (750, 253), (790, 268), (815, 260), (850, 273), (872, 260),
    (900, 266), (930, 260), (977, 246), (1000, 262), (1035, 238), (1070, 262), (1110, 198), (1135, 228),
    (1155, 206), (1200, 238), (1260, 190), (1300, 228), (1332, 141), (1380, 188), (1420, 93), (1450, 150),
    (1500, 150), (1960, 110), (1995, 20), (2038, 20), (2084, 60))
SKY_ABOVE: Outline = ((0, 0), (2084, 0), *reversed(SKYLINE))
FOREST_BELOW: Outline = (*((x, y + TREE_TIP) for x, y in SKYLINE), (2084, 780), (0, 780))

# --- Pieces that move on their own ----------------------------------------------------------------

HANGING_LANTERN: Outline = ((1471, 410), (1483, 410), (1484, 460), (1494, 466), (1494, 488), (1488, 492),
                            (1490, 498), (1466, 498), (1468, 492), (1462, 488), (1462, 466), (1471, 460))
BUCKET: Outline = ((1347, 511), (1353, 511), (1354, 530), (1364, 540), (1363, 565), (1358, 574), (1342, 574),
                   (1336, 565), (1334, 540), (1346, 530))
PIECES: Sequence[Piece] = (
    Piece("lantern", (HANGING_LANTERN,), (1477, 412), {"motion": "pendulum", "degrees": 3.0, "seconds": 4.0}),
    Piece("bucket", (BUCKET,), (1350, 513), {"motion": "pendulum", "degrees": 2.0, "seconds": 3.0}, reach=1),
)
LAMPS: Sequence[Lamp] = (
    Lamp("gate_left", (193, 520), 70,
         ((205, 492), (232, 490), (248, 515), (242, 545), (215, 552), (205, 545)),
         box(178, 494, 208, 541), None, core=0.6, solid=(box(140, 470, 178, 640),)),
    Lamp("gate_right", (344, 524), 70,
         ((356, 495), (385, 494), (398, 520), (392, 548), (366, 556), (356, 548)),
         box(330, 499, 358, 543), None, core=0.6, solid=(box(294, 478, 330, 640),)),
)
# The lit windows, the door and its lanterns.
WINDOW_LIGHTS: Sequence[Light] = (
    (1882, 186, 70, 0.2), (1532, 315, 30, 0.14), (1632, 290, 30, 0.14), (1815, 298, 32, 0.14), (1587, 462, 30, 0.14),
    (1660, 460, 34, 0.14), (1642, 185, 18, 0.12), (1882, 560, 90, 0.18), (1750, 548, 34, 0.18),
    (2008, 548, 34, 0.18))
VILLAGE_LIGHTS: Sequence[Light] = (
    (180, 397, 14, 0.12), (247, 385, 14, 0.12), (375, 372, 14, 0.12), (427, 380, 10, 0.1), (675, 352, 14, 0.12),
    (805, 347, 16, 0.14), (857, 352, 10, 0.1))

# --- Where Rey walks, lights and animals -------------------------------------------------------------

LEDGES: Sequence[Outline] = (
    ((143, 473), (203, 473)), ((296, 480), (355, 480)),                   # The gate's pillars
    ((352, 578), (475, 578)),                                             # and fence.
    ((500, 612), (558, 612)), ((1110, 612), (1170, 612)),                  # The two stone blocks.
    ((592, 546), (640, 552), (760, 600)),                                 # The broken cart.
    ((765, 573), (1290, 573)),                                            # The courtyard's low wall.
    ((745, 443), (962, 443)),                                             # The scaffold.
    ((1248, 500), (1300, 452), (1398, 452), (1440, 500)),                 # The well's roof.
    ((1525, 520), (1690, 520)), ((1462, 410), (1715, 410)),               # The house's balconies,
    ((1645, PATH_Y), (1705, STEP_Y), (2084, STEP_Y)),                     # and its steps to the door.
)
ANIMALS: Sequence[Animal] = (
    ("bird", 172, 470), ("bird", 860, 441), ("bird", 1350, 450), ("bird", 1600, 408), ("bird", 1132, 345),
    ("butterfly", 420, 560), ("butterfly", 700, 520), ("butterfly", 1050, 540), ("butterfly", 1480, 560),
    ("butterfly", 240, 600))

ROOM = PaintedRoom(
    key="main_house", size=SIZE, path_y=PATH_Y, ground_row=19, background_bottom=642, path_bottom=640,
    background_seeds=BACKGROUND_SEEDS, open_zones=OPEN_ZONES, room_seeds=ROOM_SEEDS, shore_front=SHORE_FRONT,
    sky_above=SKY_ABOVE, forest_below=FOREST_BELOW, ledges=LEDGES, air=(0, 200, 2084, 640),
    crown=(0, 0, 400, 260), mist_band=(-100, 520, 2184, 640), room_solid=(HANGING_LANTERN, BUCKET), misty=MISTY,
    lamps=LAMPS, pieces=PIECES, smokes=(Smoke(SMOKE_LEFT, (397, 334), 200), Smoke(SMOKE_RIGHT, (797, 296), 150)),
    room_zones=zones.ROOM_ZONES, room_still=zones.ROOM_STILL, forest_zones=zones.FOREST_ZONES,
    forest_still=zones.FOREST_STILL, window_lights=WINDOW_LIGHTS, village_lights=VILLAGE_LIGHTS, animals=ANIMALS)
