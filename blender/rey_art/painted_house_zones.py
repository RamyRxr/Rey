"""What moves in the painting of the Main House, and what stands still (painted_room.Zone)."""
from __future__ import annotations

from collections.abc import Sequence

from .painted_room import Outline, Zone, box

ROOM_ZONES: Sequence[Zone] = (
    # The great tree's crown, its hanging vines and the plants on the gate's pillars.
    Zone(box(-20, -20, 410, 270), 0.3, 1.0), Zone(box(90, 120, 240, 345), 0.6, 0.6, 0.0, 130, 340),
    Zone(box(55, 250, 85, 460), 0.4, 0.3, 0.0, 255, 455), Zone(box(145, 438, 200, 476), 0.3, 0.6, 0.2, 476, 442),
    # The bushes behind the fence and the low wall, and the cattails by the gate.
    Zone(box(190, 515, 1520, 600), 0.15, 0.6, 0.3, 600, 525),
    Zone(box(205, 535, 295, 640), 0.7, 0.2, 0.6, 636, 540, 1.3),
    # The banners on their poles and on the house, and the vines under its balcony.
    Zone(box(536, 378, 585, 527), 0.6, 0.1, 0.4, 382, 527), Zone(box(1108, 378, 1158, 529), 0.6, 0.1, 0.4, 382, 529),
    Zone(box(1738, 253, 1787, 422), 0.45, 0.05, 0.3, 256, 422), Zone(box(1950, 253, 1997, 422),
                                                                      0.45, 0.05, 0.3, 256, 422),
    Zone(box(1492, 418, 1526, 502), 0.6, 0.1, 0.0, 420, 500),
    # The tufts along the path, the ground's leafy lip, and the dark leaves in its corners.
    Zone(box(-20, 660, 2104, 700), 0.15, 0.45, 0.5, 664, 698),
    Zone(box(1950, 640, 2104, 800), 0.5, 0.1, 0.0, 800, 650), Zone(box(-20, 640, 80, 760), 0.5, 0.1, 0.0, 760, 648),
)
# Nothing inside these moves, whatever zone it is in.
ROOM_STILL: Sequence[Outline] = (
    # The great trunk, the gate's pillars and fence, the banner poles.
    ((0, 40), (70, 40), (110, 160), (125, 300), (140, 480), (200, 600), (220, 650), (0, 650)),
    box(140, 470, 206, 645), box(294, 478, 358, 645), box(350, 572, 478, 640), box(553, 340, 565, 615),
    box(1126, 340, 1138, 612), box(520, 362, 600, 386), box(1090, 362, 1172, 386),
    # The low wall, the cart, the scaffold, the well, the stone blocks and the shield.
    box(480, 574, 1460, 645), box(580, 525, 770, 645), box(742, 438, 966, 645), box(1240, 444, 1446, 645),
    box(495, 605, 562, 672), box(1105, 605, 1175, 672), box(955, 630, 1025, 672),
    # The house, but for its banners and the vines under its balcony.
    box(1525, 0, 1738, 650), box(1455, 0, 1525, 418), box(1455, 502, 1525, 650), box(1787, 0, 1950, 650),
    box(1997, 0, 2104, 650), box(1738, 0, 1787, 253), box(1950, 0, 1997, 253), box(1738, 422, 1787, 650),
    box(1950, 422, 1997, 650),
)
FOREST_ZONES: Sequence[Zone] = (Zone(box(-20, 180, 2104, 620), 0.28, 0.0, 0.0, 480, 240),)
FOREST_STILL: Sequence[Outline] = (box(140, 300, 470, 410), box(640, 280, 890, 380))
