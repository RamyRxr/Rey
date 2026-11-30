"""Every room cut from a painting (blender/paintings/<key>.png), by its key."""
from __future__ import annotations

from collections.abc import Mapping

from . import (painted_cellar, painted_edge, painted_farm, painted_hall, painted_home, painted_house, painted_lane,
               painted_secret, painted_square, painted_vault)
from .painted_room import PaintedRoom

ROOMS: Mapping[str, PaintedRoom] = {
    room.key: room for room in (
        painted_home.ROOM, painted_lane.ROOM, painted_square.ROOM, painted_farm.ROOM,
        painted_edge.ROOM, painted_house.ROOM, painted_hall.ROOM, painted_vault.ROOM,
        painted_secret.ROOM, painted_cellar.ROOM)}
