"""Every room cut from a painting (blender/paintings/<key>.png), by its key: none now.

The Elderwood Edge, the last, is gone from the map: every room's night picture is cut outside
Blender (docs/visual_plan.md, section 15). painted_home.py, Rey's Home's dusk cut, stays as the
tests' sample room, and painted_hall.py as their sample room indoors; painted_lane.py,
painted_square.py, painted_farm.py, painted_house.py, painted_vault.py, painted_secret.py and
painted_cellar.py are out of use.
"""
from __future__ import annotations

from collections.abc import Mapping

from .painted_room import PaintedRoom

ROOMS: Mapping[str, PaintedRoom] = {}
