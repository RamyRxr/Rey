"""What moves in the painting of the Main House, and what stands still (painted_room.Zone)."""
from __future__ import annotations

from collections.abc import Sequence

from .painted_room import Outline, Zone, box

ROOM_ZONES: Sequence[Zone] = (
    # The two great trees' crowns and hanging vines.
    Zone(box(-20, -20, 240, 300), 0.3, 1.0), Zone(box(40, 130, 130, 300), 0.6, 0.6, 0.0, 135, 295),
    Zone(box(1780, -20, 2192, 160), 0.3, 1.0), Zone(box(1940, 100, 2110, 420), 0.6, 0.5, 0.0, 110, 415),
    # The bushes behind the fence and the low wall, by the house and under the right tree.
    Zone(box(200, 470, 1260, 560), 0.15, 0.6, 0.3, 560, 478),
    Zone(box(1850, 440, 2060, 595), 0.2, 0.6, 0.3, 595, 445),
    Zone(box(168, 490, 215, 585), 0.3, 0.2, 0.4, 585, 495),
    # The banners on their poles and on the house.
    Zone(box(460, 352, 512, 482), 0.6, 0.1, 0.4, 355, 482), Zone(box(985, 360, 1034, 497), 0.6, 0.1, 0.4, 363, 497),
    Zone(box(1460, 283, 1504, 427), 0.45, 0.05, 0.3, 286, 427),
    Zone(box(1763, 293, 1802, 427), 0.45, 0.05, 0.3, 296, 427),
    # The tufts along the path and the ground's leafy lip.
    Zone(box(-20, 614, 2192, 650), 0.15, 0.45, 0.5, 616, 648),
)
# Nothing inside these moves, whatever zone it is in.
ROOM_STILL: Sequence[Outline] = (
    # The great trunks, the gate's pillars and fence, the banner poles.
    ((0, 100), (80, 100), (100, 300), (110, 500), (190, 590), (0, 600)),
    ((1950, 140), (2060, 200), (2100, 300), (2090, 450), (2040, 560), (2050, 600), (2192, 600), (2192, 100),
     (2100, 100), (2000, 120)),
    box(108, 420, 170, 595), box(255, 436, 315, 595), box(305, 525, 428, 595), box(480, 320, 490, 535),
    box(1005, 330, 1015, 535), box(448, 340, 522, 356), box(973, 352, 1047, 366),
    # The low wall, the cart, the scaffold, the well, the stone blocks and the shield.
    box(420, 530, 1250, 600), box(540, 488, 720, 595), box(715, 398, 928, 600), box(1078, 408, 1247, 600),
    box(480, 557, 545, 622), box(1010, 557, 1075, 622), box(830, 582, 895, 612),
    # The house, but for its banners.
    box(1255, 0, 1460, 600), box(1504, 0, 1763, 600), box(1802, 0, 1900, 600), box(1460, 0, 1504, 283),
    box(1460, 427, 1504, 600), box(1763, 0, 1802, 293), box(1763, 427, 1802, 600),
)
FOREST_ZONES: Sequence[Zone] = (Zone(box(-20, 180, 2192, 580), 0.28, 0.0, 0.0, 450, 230),)
FOREST_STILL: Sequence[Outline] = (box(140, 280, 450, 370), box(540, 270, 700, 345), box(800, 270, 940, 345))
