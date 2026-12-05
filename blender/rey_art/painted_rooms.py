"""Every room cut from a painting (blender/paintings/<key>.png), by its key.

Rey's Home, Village Lane and the Village Square are no longer among them: their night pictures are
cut outside Blender (docs/visual_plan.md, section 15). painted_home.py, Rey's Home's dusk cut, stays as
the tests' sample room; painted_lane.py and painted_square.py, the Lane's and the Square's, are out of use.
"""
from __future__ import annotations

from collections.abc import Mapping

from . import painted_cellar, painted_edge, painted_farm, painted_hall, painted_house, painted_secret, painted_vault
from .painted_room import PaintedRoom

ROOMS: Mapping[str, PaintedRoom] = {
    room.key: room for room in (
        painted_farm.ROOM,
        painted_edge.ROOM, painted_house.ROOM, painted_hall.ROOM, painted_vault.ROOM,
        painted_secret.ROOM, painted_cellar.ROOM)}
