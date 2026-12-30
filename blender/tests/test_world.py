"""Unit tests for the demo's map (docs/maps/rooms): every room is in it once, the rooms don't overlap,
and the exits and doors between them line up."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rey_art.grid import load_room  # noqa: E402

PROJECT = Path(__file__).resolve().parents[2]
ART_DIR = PROJECT / "assets" / "art"
SCENES = PROJECT / "scenes" / "rooms"
OVERVIEW = "demo_world"   # The world overview scene: every room side by side, not a room itself.


class WayTests(unittest.TestCase):
    """Every room is in world.json once, and the ways between rooms land Rey clear of the way back."""

    def test_every_room_is_in_the_world_once(self) -> None:
        world = json.loads((PROJECT / "docs" / "maps" / "rooms" / "world.json").read_text(encoding="utf-8"))
        keys = [room["key"] for room in world["rooms"]]
        scenes = sorted(scene.stem for scene in SCENES.glob("*.tscn") if scene.stem != OVERVIEW)
        self.assertTrue(scenes)
        for key in scenes:
            self.assertEqual(keys.count(key), 1, key)

    def test_exits_arrive_outside_the_way_back(self) -> None:
        """Rey must not arrive touching the exit he came through, or he would go straight back
        (in every room)."""
        world = json.loads((PROJECT / "docs" / "maps" / "rooms" / "world.json").read_text(encoding="utf-8"))
        rooms = {room["key"]: room for room in world["rooms"]}
        half_rey, tile = 16.0, float(world["tile_size"])
        for key in rooms:
            for way in rooms[key]["exits"]:
                x = way["target_position"][0]
                width = rooms[way["target"]]["width"] * tile
                self.assertGreaterEqual(x - half_rey, tile, (key, way["target"]))
                self.assertLessEqual(x + half_rey, width - tile, (key, way["target"]))


class WorldTests(unittest.TestCase):
    """docs/maps/rooms: where every room is, painted or not."""

    def setUp(self) -> None:
        self.folder = PROJECT / "docs" / "maps" / "rooms"
        self.rooms = {room["key"]: room for room in
                      json.loads((self.folder / "world.json").read_text(encoding="utf-8"))["rooms"]}

    def test_rooms_do_not_overlap(self) -> None:
        rooms = list(self.rooms.values())
        for index, one in enumerate(rooms):
            for other in rooms[index + 1:]:
                apart = any(a[axis] + a[size] <= b[axis] for a, b in ((one, other), (other, one))
                            for axis, size in (("world_x", "width"), ("world_y", "height")))
                self.assertTrue(apart, (one["key"], other["key"]))

    def test_grid_headers_say_where_the_room_is(self) -> None:
        for room in self.rooms.values():
            text = (self.folder / room["file"]).read_text(encoding="utf-8")
            self.assertIn(f"world position: x {room['world_x']}, y {room['world_y']} (tiles)", text, room["key"])

    def test_the_cellar_ladder_ends_under_the_square_with_its_way_out_at_its_top(self) -> None:
        manifest = json.loads((ART_DIR / "hidden_room" / "layers.json").read_text(encoding="utf-8"))
        left, top, width, _ = manifest["ladders"][0]
        cellar = self.rooms["hidden_room"]
        floor = self.rooms["village_square"]["world_y"] + 19   # The square's floor line, over the trapdoor.
        self.assertGreater(cellar["world_y"] + top, floor)    # No ladder comes up out of the trapdoor.
        # His climb holds his middle a quarter of a tile under the ladder's top: a press of up there
        # goes through the door that takes him out of the square's trapdoor.
        middle = (left + width / 2.0, top + 0.25)
        ways_out = [door for door in cellar.get("doors", []) if door["target"] == "village_square"]
        self.assertEqual(len(ways_out), 1)
        column, row, door_width, door_height = ways_out[0]["rect"]
        self.assertTrue(column <= middle[0] <= column + door_width, (middle, ways_out[0]["rect"]))
        self.assertTrue(row <= middle[1] <= row + door_height, (middle, ways_out[0]["rect"]))
        self.assertTrue(ways_out[0].get("from_ladder", False))

    def test_doors_lead_into_a_room_that_has_a_door_back(self) -> None:
        for room in self.rooms.values():
            for door in room.get("doors", []):
                column, row, width, height = door["rect"]
                self.assertTrue(0 <= column and column + width <= room["width"], room["key"])
                self.assertTrue(0 <= row and row + height <= room["height"], room["key"])
                target = self.rooms[door["target"]]
                x, y = (value / 16.0 for value in door["target_position"])
                self.assertTrue(0 < x < target["width"] and 0 < y < target["height"], (room["key"], door["target"]))
                if door.get("one_way", False):   # A way out that doesn't lead back (the well).
                    continue
                backs = [other["target"] for other in target.get("doors", [])]
                self.assertIn(room["key"], backs, (room["key"], door["target"]))

    def test_side_exits_arrive_on_the_ground(self) -> None:
        for room in self.rooms.values():
            for way in room["exits"]:
                if way["side"] not in ("west", "east"):
                    continue
                grid = load_room(self.folder, way["target"])
                column, row = (int(value) // 16 for value in way["target_position"])
                self.assertIn(grid.rows[row][column], "#/\\abcd=", (room["key"], way["target"]))
                self.assertNotEqual(grid.rows[row - 1][column], "#", (room["key"], way["target"]))
