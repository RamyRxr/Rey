"""Where things are in the painting of Rey's Home (blender/paintings/reys_home.png).

Every position is in the painting's own pixels (x right, y down). ROOM, at the end,
gathers it all for the tools that cut, move and export paintings (painted_room.py says what each
part means).
"""
from __future__ import annotations

from collections.abc import Sequence

from . import painted_home_zones as zones
from .painted_room import Animal, Beam, Lamp, Light, Outline, PaintedRoom, Piece, Point, River, Smoke, Sun

ROOM_KEY = "reys_home"
PAINTING_SIZE = (2012, 781)

# --- Telling the background (sky and misty forest) from the room itself ---------------------------

BACKGROUND_SEEDS: Outline = ((500, 100), (1900, 200), (300, 500), (1100, 450), (1700, 500))
# Closed-in spots where the background shows through (between fence rails, under the jetty...).
BACKGROUND_HOLES: Sequence[Outline] = (
    ((0, 370), (40, 370), (62, 400), (45, 470), (0, 500)),
    ((100, 335), (190, 335), (230, 360), (120, 400)),
    ((960, 380), (1005, 385), (1005, 405), (968, 432)),
    ((975, 545), (1262, 545), (1250, 590), (975, 590)),
    ((370, 586), (590, 590), (570, 620), (370, 627)),
    ((1160, 355), (1215, 360), (1215, 495), (1160, 495)),
    ((1974, 480), (2012, 470), (2012, 605), (1974, 605)),
    ((1322, 140), (1352, 140), (1352, 190), (1322, 190)),
    ((1500, 120), (1640, 120), (1640, 160), (1500, 160)),
    ((975, 490), (1170, 490), (1170, 560), (975, 560)),
)
# The big tree's teal leaf edges are nearly the sky's colour: the test is stricter there.
STRICT_ZONES: Sequence[Outline] = (((640, 0), (1000, 0), (1000, 200), (880, 200), (700, 130)),)
SUN_ZONE: Outline = ((447, 245), (640, 210), (640, 400), (447, 400))
SUN_EDGE: Outline = ((424, 235), (448, 235), (448, 350), (424, 350))
LAMP_LIGHT: Point = (1010, 445)
LAMP_LIGHT_REACH = 72
LAMP_GLOW: Outline = ((960, 395), (1010, 395), (1040, 405), (1058, 430), (1058, 460), (1040, 480), (1010, 488),
                      (975, 478), (960, 460))
LANTERN: Outline = ((1008, 404), (1014, 404), (1016, 416), (1029, 430), (1029, 435), (1025, 440), (1026, 463),
                    (1016, 468), (1004, 468), (996, 463), (996, 440), (992, 435), (992, 430), (1005, 416))
LAMP_POLE: Outline = ((940, 600), (967, 600), (967, 500), (965.5, 450), (969, 431), (974, 429), (986, 404),
                      (985, 401), (991, 395), (1003, 389), (1003, 405), (1012, 406), (1023, 400), (1024, 380),
                      (1000, 370), (940, 370))
SMOKE: Outline = ((715, 254), (700, 238), (668, 222), (664, 190), (680, 168), (668, 150), (670, 130), (690, 108),
                  (700, 92), (740, 78), (748, 96), (726, 112), (722, 132), (738, 150), (738, 170), (712, 190),
                  (712, 205), (735, 228), (734, 246))
# Parts of the room the colour test would lose.
ROOM_SOLID: Sequence[Outline] = (
    ((357, 578), (365, 578), (365, 570), (382, 570), (382, 578), (404, 578), (404, 572), (421, 572), (421, 578),
     (471, 578), (471, 571), (486, 571), (486, 578), (590, 579), (590, 600), (365, 598), (357, 587)),
    ((399, 296), (426, 296), (430, 350), (430, 390), (399, 390)), ((100, 322), (225, 322), (225, 348), (100, 348)),
    ((0, 366), (62, 366), (62, 386), (0, 386)),
    ((733, 26), (794, 26), (794, 78), (738, 78)),
    ((982, 397), (988, 399), (986, 418), (975, 433), (968, 432), (979, 416)),
    ((1692, 566), (1712, 566), (1724, 585), (1722, 606), (1692, 606)),
    ((365, 570), (382.5, 570), (382.5, 649), (365, 649)), ((404, 570), (421.5, 570), (421.5, 652), (404, 652)),
)
# Where only the dark pixels are the room's (a leaf in the smoke).
ROOM_DARK: Sequence[Outline] = (((700, 62), (742, 62), (742, 92), (700, 92)),)
# The village, the sun and the lantern's light are never copied into hidden places.
DONT_COPY: Sequence[Outline] = (
    ((1480, 215), (1960, 190), (1960, 460), (1570, 460), (1480, 330)), ((425, 235), (640, 205), (640, 345), (425, 345)),
    ((940, 370), (1080, 370), (1080, 515), (940, 515)), ((0, 0), (640, 0), (640, 90), (0, 250)),
)
# One point in each piece of the room itself; whatever is joined to one belongs to the room.
ROOM_SEEDS: Outline = ((60, 500), (800, 400), (1400, 400), (1700, 740), (1980, 60), (250, 630), (1010, 445),
                       (1790, 550), (400, 610), (1190, 496), (100, 200), (1300, 50), (960, 500), (1550, 160),
                       (1000, 320))
# Loose bits that belong to the room too (flower heads, reeds, hanging moss).
LOOSE_ZONES: Sequence[Outline] = (
    ((1000, 485), (1165, 485), (1165, 550), (1000, 550)), ((525, 520), (580, 520), (580, 580), (525, 580)),
    ((120, 520), (200, 520), (200, 620), (120, 620)), ((990, 400), (1030, 400), (1030, 470), (990, 470)),
    ((1500, 180), (1800, 120), (1830, 250), (1500, 260)),
)

# --- The river -----------------------------------------------------------------------------------

SHORE_Y = 627          # Where the far bank meets the water.
PATH_BOTTOM_Y = 610    # Right of the river everything below this is ground.
RIVER_RIGHT = 655
WATER: Outline = ((182, 657), (330, 657), (337, 640), (338, 627), (470, 627), (470, 636), (449, 646), (478, 651),
                  (508, 660), (535, 665), (563, 670), (580, 677), (615, 680), (660, 684), (662, 720), (640, 725),
                  (600, 745), (560, 755), (480, 770), (270, 765), (240, 740), (200, 705), (195, 690))
JETTY_POSTS: Sequence[Outline] = (
    ((365, 570), (382.5, 570), (382.5, 649), (365, 649)), ((404, 570), (421.5, 570), (421.5, 652), (404, 652)),
    ((472, 600), (489, 600), (489, 651), (472, 651)),
)
NEAR_WEEDS: Outline = ((180, 690), (260, 690), (300, 700), (345, 695), (345, 735), (660, 700), (660, 790), (180, 790))

# --- Layers in front ------------------------------------------------------------------------------

FRONT_LEAVES: Outline = ((0, 0), (415, 0), (415, 140), (280, 140), (250, 95), (160, 84), (126, 86), (112, 112),
                         (88, 146), (0, 148))
WILLOW_BEHIND_LEAVES: Outline = ((0, 122), (20, 119), (45, 121), (62, 116), (85, 110), (100, 103), (118, 108),
                                 (130, 95), (200, 95), (415, 140), (0, 148))

# --- The skyline: sky above, forest below --------------------------------------------------------

# Above this line it is all sky.
SKY_ABOVE: Outline = (
    (0, 0), (2012, 0), (2012, 265), (1960, 268), (1925, 255), (1915, 238), (1905, 255), (1890, 240), (1846, 190),
    (1800, 232), (1750, 255), (1720, 282), (1700, 262), (1714, 235), (1712, 222), (1690, 232), (1672, 246),
    (1650, 222), (1632, 222), (1628, 236), (1645, 262), (1640, 290), (1625, 295), (1602, 272), (1580, 285),
    (1553, 268), (1535, 255), (1505, 205), (1470, 205), (1330, 205), (1270, 206), (1240, 225), (1147, 225),
    (1030, 250), (1007, 262), (985, 295), (963, 290), (950, 295), (937, 266), (925, 295), (907, 290), (890, 300),
    (877, 246), (862, 270), (848, 268), (780, 268), (720, 262), (690, 252), (676, 222), (663, 246), (648, 250),
    (636, 255), (622, 202), (608, 240), (590, 285), (577, 280), (565, 300), (548, 275), (535, 310), (505, 318),
    (480, 315), (468, 290), (455, 320), (440, 330), (380, 330), (0, 330))
# Below this line it is all forest; in between, the painting's colours decide.
FOREST_BELOW: Outline = (
    (0, 350), (445, 345), (480, 345), (520, 343), (560, 325), (600, 312), (640, 285), (700, 278), (760, 290),
    (845, 303), (900, 308), (960, 312), (1000, 290), (1020, 270), (1100, 262), (1200, 240), (1240, 228), (1270, 217),
    (1330, 215), (1470, 215), (1500, 240), (1550, 290), (1600, 305), (1650, 312), (1657, 290), (1660, 262),
    (1672, 254), (1690, 262), (1694, 290), (1700, 302), (1730, 290), (1800, 285), (1815, 250), (1845, 205),
    (1876, 250), (1880, 275), (1920, 275), (1960, 285), (2012, 290), (2012, 781), (0, 781))
SUN_SKY: Outline = ((415, 235), (640, 210), (600, 320), (560, 345), (470, 345), (415, 330))
SUN_WINDOW_ZONE: Outline = ((415, 200), (690, 200), (690, 345), (415, 345))
SUNLIT_LEAVES: Sequence[Outline] = (((418, 235), (450, 235), (450, 345), (418, 345)),
                                    ((598, 205), (640, 205), (632, 345), (590, 345)))
SUN_TREES_Y = 305                  # Below this, bluish spots by the sun are far trees, not clouds.
SUN_DISC = (499.0, 329.0, 25.5)    # Its middle and radius.
SUN_WINDOW = (400, 200, 690, 420)   # Left, top, right, bottom: the sun's own sky is filled on its own.

# --- Pieces that move on their own ----------------------------------------------------------------

SAIL_HUB: Point = (1671.5, 265.5)
SAILS: Sequence[Outline] = (
    ((1631.5, 232), (1641, 223.5), (1666, 251), (1663, 254), (1673, 264), (1670, 267), (1660, 257), (1657.5, 259)),
    ((1708, 226.5), (1716, 235), (1690.5, 260), (1686, 257), (1674, 267), (1670, 264), (1683.5, 252)),
    ((1632.5, 302), (1641.5, 310.5), (1668, 281), (1672, 272), (1668, 268), (1657, 277)),
    ((1709.5, 301.5), (1702.5, 308.5), (1690, 293), (1674, 272), (1676, 267), (1691, 280)),
)
SWING_PIVOT: Point = (1191, 359)
SWING: Outline = ((1161, 362), (1173, 362), (1173, 480), (1210, 480), (1210, 376), (1222, 376), (1222, 486),
                  (1229, 488), (1229, 502), (1222, 511), (1210, 511), (1205, 503), (1176, 503), (1172, 511),
                  (1160, 511), (1156, 503), (1156, 488), (1161, 486))
LANTERN_PIVOT: Point = (1010.5, 404)
BOAT: Outline = ((194, 597), (200, 606), (240, 617), (300, 629), (322, 630), (325, 622), (336, 623), (338, 635),
                 (328, 658), (190, 658), (182, 640), (181, 605), (186, 596))

# --- Where Rey walks (he can drop onto these from above and jump up through them) ----------------

LEDGES: Sequence[Outline] = (
    ((357, 583), (575, 584), (640, 599), (700, 611.5)),                                     # The jetty and its bank.
    ((198, 610), (250, 622), (300, 633), (332, 634)),                                       # The boat.
    ((1154, 489), (1231, 489)),                                                             # The swing's seat.
    ((1068, 326), (1120, 330), (1162, 323), (1230, 326), (1268, 323), (1305, 331), (1345, 348)),  # The low branch.
    ((1400, 401), (1458, 401)), ((1430, 381), (1476, 381)),                                 # The tree's shelf fungi,
    ((1370, 327), (1394, 327)), ((1393, 207), (1436, 207)),                                 # a ladder to the top.
    ((1464, 176), (1490, 161), (1538, 148), (1570, 154), (1602, 159), (1640, 156), (1680, 145), (1735, 148),
     (1766, 151)),                                                                          # The high branch.
    ((1872, 376), (2012, 374)),                                                             # The rocky overhang.
)
PATH_Y = 610.5         # Where Rey's feet are on the path: the level grid's ground line.
GROUND_ROW = 18

# --- What is drawn in front of Rey ----------------------------------------------------------------

SHORE_FRONT: Outline = ((0, 619), (135, 623), (160, 637), (178, 655), (192, 668), (330, 694), (640, 694), (651, 690),
                        (651, 615), (2012, 615), (2012, 781), (0, 781))
WATERLINE_Y = 658      # Wading, the water covers Rey below this.
WADING = (176, 652)    # Left and right of the water Rey can wade in.
RIVER_BED_Y = 712

# --- Lights, animals and drifting things: position, radius (px) and strength ---------------------

HUT_LIGHTS: Sequence[Light] = ((811, 407, 58, 0.16), (692, 499, 40, 0.14))
VILLAGE_LIGHTS: Sequence[Light] = (
    (1611, 426, 16, 0.14), (1688, 430, 16, 0.14), (1788, 375, 18, 0.14), (1849, 373, 16, 0.14), (1831, 256, 12, 0.12),
    (1854, 254, 12, 0.12))
SUN_LIGHT: Light = (500, 325, 120, 0.05)
BEAMS: Sequence[Beam] = (  # x, y, angle (degrees), length and width (px).
    (205, -30, 50, 420, 70), (350, -40, 48, 420, 60), (120, 330, 52, 420, 70))
ANIMALS: Sequence[Animal] = (
    ("bird", 375, 571), ("bird", 1180, 538), ("bird", 1700, 146), ("bird", 735, 249), ("bird", 1795, 474),
    ("frog", 500, 584), ("frog", 98, 611), ("butterfly", 1030, 500), ("butterfly", 1110, 480),
    ("butterfly", 1065, 520), ("butterfly", 560, 530))
SMOKE_BOTTOM: Point = (722, 246)  # The chimney's mouth.
SMOKE_TOP_Y = 80
BOAT_ANCHOR: Point = (260, 655)   # It rocks about this point.
WATER_BOTTOM_Y = 755              # The river's near edge.
AIR = (0, 200, 2012, 605)         # Where fireflies drift.
CROWN = (900, 60, 1750, 280)      # Where leaves fall from.
MIST_BAND = (-100, 520, 2112, 625)
SWING_SECONDS = 4.0    # Each of these divides painted_motion.LOOP_SECONDS, so the Blender loop is seamless.
BOAT_SECONDS = 6.0

ROOM = PaintedRoom(
    key=ROOM_KEY, size=PAINTING_SIZE, path_y=PATH_Y, ground_row=GROUND_ROW, background_bottom=SHORE_Y,
    path_bottom=PATH_BOTTOM_Y, background_seeds=BACKGROUND_SEEDS, room_seeds=ROOM_SEEDS, front_leaves=FRONT_LEAVES,
    shore_front=SHORE_FRONT, sky_above=SKY_ABOVE, forest_below=FOREST_BELOW, ledges=LEDGES, air=AIR, crown=CROWN,
    mist_band=MIST_BAND, background_holes=BACKGROUND_HOLES, strict_zones=STRICT_ZONES, room_solid=ROOM_SOLID,
    room_dark=ROOM_DARK, dont_copy=DONT_COPY, loose_zones=LOOSE_ZONES, behind_leaves=WILLOW_BEHIND_LEAVES,
    behind_window=(0, 60, 330, 330),
    sun=Sun(zone=SUN_ZONE, sky=SUN_SKY, window=SUN_WINDOW, tree_zone=SUN_WINDOW_ZONE, trees_y=SUN_TREES_Y,
            light=SUN_LIGHT, edge=SUN_EDGE, lit_leaves=SUNLIT_LEAVES, disc=SUN_DISC),
    river=River(outline=WATER, shore_y=SHORE_Y, bottom_y=WATER_BOTTOM_Y, plate=(120, 720), right=RIVER_RIGHT,
                wading=WADING, waterline_y=WATERLINE_Y, bed_y=RIVER_BED_Y, posts=JETTY_POSTS, near_weeds=NEAR_WEEDS),
    lamps=(Lamp(name="", light=LAMP_LIGHT, reach=LAMP_LIGHT_REACH, glow=LAMP_GLOW, lantern=LANTERN, pivot=LANTERN_PIVOT,
                solid=(LAMP_POLE,)),),
    smokes=(Smoke(SMOKE, SMOKE_BOTTOM, SMOKE_TOP_Y),),
    sails=Piece("sails", SAILS, SAIL_HUB, {"motion": "spin", "speed": 0.28}),
    pieces=(Piece("boat", (BOAT,), BOAT_ANCHOR,
                  {"motion": "bob", "degrees": 0.7, "lift": 3.0, "seconds": BOAT_SECONDS}, reach=3),
            Piece("swing", (SWING,), SWING_PIVOT,
                  {"motion": "pendulum", "degrees": 2.2, "seconds": SWING_SECONDS, "shear": True})),
    room_zones=zones.ROOM_ZONES, room_still=zones.ROOM_STILL, forest_zones=zones.FOREST_ZONES,
    forest_still=zones.FOREST_STILL, window_lights=HUT_LIGHTS, village_lights=VILLAGE_LIGHTS, beams=BEAMS,
    animals=ANIMALS)
