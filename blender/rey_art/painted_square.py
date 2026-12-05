"""Where things are in the painting of the Village Square (blender/paintings/village_square.png).

Every position is in the painting's own pixels (x right, y down). ROOM, at the end, gathers it all
(painted_room.py says what each part means).

Out of use since 2026-12-05: the Square is now cut from its night picture outside Blender
(docs/visual_plan.md, section 15), so painted_rooms.py no longer lists it.
"""
from __future__ import annotations

from collections.abc import Sequence

from . import painted_square_zones as zones
from .painted_room import Animal, Lamp, Light, Outline, PaintedRoom, Piece, Rect, Smoke, box

SIZE = (2017, 780)
PATH_Y = 656.0
LIP_Y = 666            # The path's front edge: from here down, the ground is drawn in front of Rey.

# --- Telling the background (sky and misty forest) from the room itself ---------------------------

BACKGROUND_SEEDS: Outline = ((500, 100), (80, 350), (150, 480), (640, 450), (850, 300), (830, 560), (1200, 60),
(1480, 300),
                             (1590, 380), (1800, 330), (1890, 580), (2000, 330), (900, 120))
BACKGROUND_HOLES: Sequence[Outline] = (box(84, 386, 106, 402), box(680, 380, 695, 392), box(960, 505, 985, 532))
# The watchtower's frame and the wreath.
OPEN_ZONES: Sequence[Outline] = (((1625, 215), (1735, 215), (1745, 560), (1605, 560)), box(1855, 455, 1945, 515),
                                 box(1960, 130, 2017, 240))
STRICT_ZONES: Sequence[Outline] = (((1180, 0), (1850, 0), (1975, 110), (1950, 205), (1880, 205), (1785, 150),
(1790, 78), (1180, 100)),)
SMOKE_HOUSE: Outline = ((440, 340), (438, 325), (447, 318), (440, 300), (424, 295), (416, 268), (420, 248),
(432, 222),
                        (440, 204), (460, 194), (472, 200), (468, 220), (455, 238), (452, 252), (446, 272),
                        (450, 284),
                        (466, 290), (476, 310), (468, 325), (466, 340))
SMOKE_HALL: Outline = ((1122, 190), (1106, 170), (1108, 152), (1122, 136), (1108, 122), (1110, 102), (1124, 88),
                       (1132, 72), (1152, 66), (1165, 72), (1162, 92), (1145, 98), (1150, 120), (1155, 130),
                       (1148, 146), (1136, 152), (1138, 165), (1146, 176), (1145, 190))
# Parts of the room the colour test would lose: the crystal, its mushrooms and pole, a pennant, shingles...
ROOM_SOLID: Sequence[Outline] = (
    ((695, 496), (711, 528), (712, 575), (718, 592), (740, 604), (648, 604), (672, 592), (677, 575), (678, 528)),
    ((655, 580), (661, 571), (671, 575), (674, 583), (668, 600), (658, 600)),
    ((714, 583), (721, 571), (731, 578), (736, 582), (739, 592), (730, 600), (714, 596)),
    ((731, 614), (737, 602), (745, 603), (747, 610), (756, 615), (758, 626), (748, 640), (733, 632)),
    ((664, 360), (677, 360), (678, 590), (664, 590)),
    ((791, 397), (815, 399), (815, 430), (810, 428), (803, 432), (797, 427), (792, 430)),
    ((1420, 303), (1434, 312), (1462, 330), (1448, 333), (1425, 318)),
)
# ...and the dark bushes by the arch and the hall.
ROOM_DARK: Sequence[Outline] = (((1900, 600), (1925, 540), (1950, 530), (1972, 545), (1972, 648), (1900, 648)),
                                box(858, 575, 940, 648))
# Lit windows of the far village, which aren't misty blue.
MISTY: Sequence[Outline] = (box(750, 436, 790, 468), box(800, 440, 838, 470), box(655, 330, 668, 345),
box(1742, 330, 1762, 347),
                            box(622, 408, 652, 436))
ROOM_SEEDS: Outline = ((60, 480), (30, 600), (117, 440), (270, 520), (450, 480), (667, 450), (695, 545), (720, 412),
                       (936, 427), (1260, 400), (1380, 110), (1690, 120), (1660, 520), (1700, 300), (1815, 560),
                       (1980, 560), (1900, 480), (1842, 510), (1956, 508), (1900, 60), (1300, 720), (1250, 40),
                       (950, 580),
                       (850, 405), (1900, 620), (1480, 10))
LOOSE_ZONES: Sequence[Outline] = (
    box(690, 370, 1030, 436), box(1180, 0, 1840, 80), box(1780, 80, 2017, 250), box(700, 570, 780, 655),
    box(860, 570, 1040, 660), box(1600, 120, 1780, 170), box(1700, 250, 1760, 470),
)
DONT_COPY: Sequence[Outline] = (
    ((600, 150), (960, 150), (960, 480), (600, 480)), box(60, 380, 180, 500), box(690, 360, 760, 460),
    box(890, 370, 985, 480), box(600, 440, 800, 660), box(1800, 450, 2010, 560), box(1800, 290, 1890, 360),
    box(1040, 200, 1120, 250),
)

# --- Layers in front, and the skyline ---------------------------------------------------------------

FRONT_LEAVES: Outline = ((0, 0), (320, 0), (310, 50), (270, 75), (200, 78), (120, 105), (70, 160), (0, 160))
SHORE_FRONT: Outline = box(0, LIP_Y, 2017, 780)
SKY_ABOVE: Outline = (
    (0, 0), (2017, 0), (2017, 235), (2000, 235), (1985, 198), (1978, 198), (1965, 250), (1951, 245), (1945, 245),
    (1930, 255), (1912, 236), (1906, 236), (1895, 250), (1875, 242), (1869, 242), (1860, 255), (1852, 243),
    (1846, 243),
    (1838, 258), (1829, 243), (1823, 243), (1810, 260), (1786, 242), (1780, 242), (1770, 258), (1755, 252),
    (1749, 252),
    (1740, 262), (1660, 262), (1632, 242), (1626, 242), (1615, 258), (1598, 202), (1592, 202), (1578, 252),
    (1564, 247),
    (1550, 240), (1538, 250), (1521, 197), (1513, 197), (1500, 250), (1485, 246), (1475, 252), (1456, 219),
    (1450, 219),
    (1435, 252), (1420, 234), (1414, 234), (1404, 252), (1395, 235), (1389, 235), (1375, 250), (1180, 217),
    (1174, 217),
    (1100, 250), (1082, 213), (1076, 213), (1060, 262), (1037, 280), (1025, 285), (1012, 257), (1004, 257),
    (990, 285),
    (977, 267), (971, 267), (958, 285), (947, 266), (941, 266), (930, 263), (924, 263), (910, 265), (893, 260),
    (878, 233), (871, 233), (858, 262), (831, 230), (825, 230), (812, 265), (795, 255), (789, 255), (776, 275),
    (770, 275), (750, 272), (742, 240), (746, 222), (728, 204), (714, 197), (700, 204), (685, 222), (690, 240),
    (680, 290), (651, 275), (645, 275), (635, 288), (610, 287), (570, 300), (540, 290), (513, 276), (506, 276),
    (490, 300), (473, 287), (455, 292), (437, 292), (420, 310), (400, 300), (379, 271), (373, 271), (360, 290),
    (345, 300), (333, 251), (327, 251), (315, 290), (307, 273), (300, 273), (290, 270), (278, 222), (271, 222),
    (255, 275), (235, 285), (190, 250), (183, 250), (165, 280), (138, 237), (130, 237), (115, 270), (97, 208),
    (90, 208), (75, 250), (48, 186), (40, 186), (20, 230), (0, 225))
MILL_TOP: Outline = ((694, 245), (698, 236), (687, 224), (700, 206), (714, 198), (728, 206), (744, 224), (738, 236))
TREE_TIP = 14          # How far below the skyline the colours still decide.
_SKYLINE: Outline = SKY_ABOVE[:1:-1]   # Left to right.
FOREST_BELOW: Outline = (
    *((x, y + TREE_TIP) for x, y in _SKYLINE if x < 680), (680, 300), (690, 296), *MILL_TOP, (740, 290), (760, 290),
    *((x, y + TREE_TIP) for x, y in _SKYLINE if x > 760), (2017, 780), (0, 780))

# --- Pieces that move on their own ----------------------------------------------------------------

SAIL_HUB = (714.0, 217.0)
SAILS: Sequence[Outline] = (
    ((656, 171), (667, 159), (702, 194), (701, 199), (713, 213), (709, 217), (697, 206), (690, 202)),
    ((760, 158), (771.5, 170), (739, 205), (731, 201), (718, 214), (715, 210), (727, 197)),
    ((656.5, 266), (669, 277), (698, 246), (699, 235), (712, 222), (709, 219), (695, 232), (689, 234)),
    ((740, 232), (768.5, 261), (759, 273), (737, 248), (729, 234), (716, 222), (719, 218), (731, 228)),
)
LAMP_CORE = 0.75


def _lantern(x: float, top: float, body: float, bottom: float, half: float) -> Outline:
    """A hanging lantern: its chain from top, then its body, half as wide as twice half."""
    roof = body + (bottom - body) * 0.33
    return ((x - 3, top), (x + 3, top), (x + 3, body), (x + half, roof - 3), (x + half, roof + 3),
    (x + half * 0.8, roof + 4),
            (x + half * 0.8, bottom - 5), (x + half * 0.85, bottom - 2), (x + 3, bottom + 1), (x - 3, bottom + 1),
            (x - half * 0.85, bottom - 2), (x - half * 0.8, bottom - 5), (x - half * 0.8, roof + 4),
            (x - half, roof + 3), (x - half, roof - 3), (x - 3, body))


LAMPS: Sequence[Lamp] = (
    Lamp("post", (117, 443), 84, ((69, 440), (76, 424), (86, 402), (100, 398), (114, 402), (140, 402), (158, 420),
    (162, 450), (150, 478),
                                  (118, 488), (88, 475)), _lantern(117, 400, 413, 463, 18), (117, 400),
                                  solid=(((63, 430), (71, 430), (86, 400), (78, 396)),), core=LAMP_CORE),
    Lamp("rope_left", (720, 413), 62, ((679, 412), (684, 402), (700, 388), (712, 386), (730, 390), (748, 398),
    (752, 420),
                                       (740, 444), (718, 450), (688, 442)), _lantern(720, 382, 392, 427, 11.5),
         (720, 383), solid=(((674, 412), (680, 412), (706, 376), (700, 372)), ((700, 370), (752, 384), (752, 394),
         (700, 380))),
         core=LAMP_CORE),
    Lamp("rope_right", (936, 428), 62, ((912, 428), (918, 412), (930, 405), (944, 405), (956, 415), (960, 432),
                                        (950, 448), (934, 452), (918, 446)), _lantern(936, 397, 411, 439, 10.5),
         (936, 398), core=LAMP_CORE),
    Lamp("arch_left", (1842, 511), 60, ((1826, 500), (1832, 486), (1852, 484), (1866, 500), (1870, 520), (1860, 540),
                                        (1842, 545), (1828, 535)), _lantern(1842, 477, 490, 526, 12), (1842, 478),
         core=LAMP_CORE),
    Lamp("arch_right", (1956, 509), 60, ((1930, 515), (1936, 500), (1946, 486), (1964, 484), (1970, 500), (1970, 530),
                                         (1958, 543), (1940, 538)), _lantern(1956, 477, 489, 525, 12), (1956, 478),
         core=LAMP_CORE),
    Lamp("crystal", (695, 548), 112, (),
         ((695, 496), (711, 528), (712, 575), (706, 590), (684, 590), (677, 575), (678, 528)), None,
         core=0.85, strength=0.2, radius=85, color=(0.35, 0.95, 1.0), channel=1, tint="#57E6FF", flicker=0.35),
)

# --- Where Rey walks, lights and animals -------------------------------------------------------------

LEDGES: Sequence[Outline] = (
    ((183, 478), (355, 480)),                                       # The stall's awning.
    ((318, 480), (362, 402), (430, 405)), ((472, 404), (560, 378), (625, 500)),   # The house's roof.
    ((403, 597), (447, 597)), ((450, 597), (490, 597)), ((593, 597), (633, 597)),  # Barrels.
    ((656, 602), (730, 602)),                                       # The crystal's base.
    ((990, 464), (1555, 464)),                                      # The hall's balcony.
    ((1060, 354), (1110, 350)),
    ((1590, 556), (1695, 556)), ((1672, 497), (1768, 500)), ((1600, 437), (1738, 437)),   # The watchtower's
    ((1646, 375), (1762, 375)), ((1615, 314), (1738, 314)), ((1612, 205), (1755, 205)),   # platforms.
    ((1826, 603), (1892, 603)),                                     # The hay.
    ((1792, 457), (2005, 452)),                                     # The arch.
    ((2, 558), (86, 558)),                                          # The garden wall.
)
WINDOW_LIGHTS: Sequence[Light] = (
    (450, 548, 40, 0.14), (547, 464, 26, 0.12), (1304, 296, 62, 0.16), (1246, 394, 34, 0.13), (1240, 580, 110, 0.13),
    (1282, 528, 26, 0.12), (1430, 568, 24, 0.12), (1120, 586, 22, 0.12), (1668, 155, 46, 0.2))
VILLAGE_LIGHTS: Sequence[Light] = (
    (714, 250, 12, 0.12), (720, 339, 18, 0.12), (692, 340, 12, 0.1), (899, 346, 16, 0.14), (769, 451, 16, 0.14),
    (819, 453, 16, 0.14), (640, 422, 16, 0.14), (829, 511, 10, 0.12), (1851, 334, 14, 0.14))
EMBERS: Sequence[Rect] = ((1215, 520, 1265, 600),)
ANIMALS: Sequence[Animal] = (
    ("bird", 60, 354), ("bird", 385, 403), ("bird", 1060, 462), ("bird", 1520, 421), ("bird", 1690, 204),
    ("bird", 1870, 455), ("bird", 1860, 602), ("butterfly", 660, 560), ("butterfly", 760, 600),
    ("butterfly", 110, 520),
    ("butterfly", 1010, 560), ("butterfly", 1720, 560), ("butterfly", 1480, 420))

ROOM = PaintedRoom(
    key="village_square", size=SIZE, path_y=PATH_Y, ground_row=19, background_bottom=650, path_bottom=648,
    background_seeds=BACKGROUND_SEEDS, room_seeds=ROOM_SEEDS, front_leaves=FRONT_LEAVES, shore_front=SHORE_FRONT,
    sky_above=SKY_ABOVE, forest_below=FOREST_BELOW, ledges=LEDGES, air=(0, 200, 2017, 650),
    crown=(1200, 20, 2000, 150),
    mist_band=(-100, 550, 2117, 660), background_holes=BACKGROUND_HOLES, strict_zones=STRICT_ZONES,
    room_solid=ROOM_SOLID, room_dark=ROOM_DARK, misty=MISTY,
    open_zones=OPEN_ZONES, dont_copy=DONT_COPY, loose_zones=LOOSE_ZONES, lamps=LAMPS, front_dark=0.2,
    sky_difference=0.18,
    smokes=(Smoke(SMOKE_HOUSE, (452, 338), 195), Smoke(SMOKE_HALL, (1132, 188), 66)),
    sails=Piece("sails", SAILS, SAIL_HUB, {"motion": "spin", "speed": 0.28}),
    room_zones=zones.ROOM_ZONES, room_still=zones.ROOM_STILL, forest_zones=zones.FOREST_ZONES,
    forest_still=zones.FOREST_STILL, window_lights=WINDOW_LIGHTS, village_lights=VILLAGE_LIGHTS, embers=EMBERS,
    animals=ANIMALS)
