"""Unit tests for the painted rooms: the cut's blending, the motion maps and the exported layout."""
from __future__ import annotations

import json
import sys
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rey_art import cutting, painted_export, painted_home, painted_motion as motion, raster  # noqa: E402
from rey_art.grid import load_room  # noqa: E402
from rey_art.layout import RoomView  # noqa: E402
from rey_art.painted_export import FOREST_SCROLL, Placement, scaled_up  # noqa: E402
from rey_art.painted_room import PaintedRoom, box  # noqa: E402
from rey_art.painted_rooms import ROOMS  # noqa: E402
from rey_art.raster import polygon_mask, polygons_mask  # noqa: E402
import build_painted_room  # noqa: E402

PROJECT = Path(__file__).resolve().parents[2]
ART_DIR = PROJECT / "assets" / "art"
HOME = painted_home.ROOM   # The dusk painting's cut, a sample room (no longer built).
VIEW = RoomView(60.0, 23.0)


def view_of(room: PaintedRoom) -> RoomView:
    grid = load_room(PROJECT / "docs" / "maps" / "rooms", room.key)
    return RoomView(float(grid.width), float(grid.height))


# Where a painting ends above the room's bottom, its dark earth is mirrored this far (px) to fill it.
MIRRORED_PX = {"village_square": 16, "elderwood_edge": 30, "main_house": 10, "main_house_hall": 16, "vault": 33,
               "secret_room": 16, "hidden_room": 35}
KNOWN_MOTIONS = {"spin", "pendulum", "bob", "flicker"}


class CutTests(unittest.TestCase):
    def test_a_cut_piece_drawn_back_shows_the_painting(self) -> None:
        rng = np.random.default_rng(2)
        painting = rng.random((20, 20, 3)).astype(np.float32) * 0.4 + 0.3
        behind = painting + 0.05
        mask = np.zeros((20, 20), bool)
        mask[5:15, 5:15] = True
        shown = cutting._over(behind, cutting._piece(painting, behind, mask))
        np.testing.assert_allclose(shown[7:13, 7:13], painting[7:13, 7:13], atol=0.02)

    def test_a_piece_is_clear_away_from_its_mask(self) -> None:
        image = np.full((20, 20, 3), 0.5, np.float32)
        mask = np.zeros((20, 20), bool)
        mask[8:12, 8:12] = True
        self.assertEqual(float(cutting._piece(image, image, mask)[0, 0, 3]), 0.0)


class OpenZoneTests(unittest.TestCase):
    def test_wide_gaps_show_the_background_and_thin_rims_do_not(self) -> None:
        painting = np.empty((40, 60, 3), np.float32)
        painting[:] = (0.15, 0.35, 0.5)             # Mist...
        painting[5:35, 10:55] = (0.05, 0.04, 0.04)  # ...and dark woodwork in it,
        painting[10:20, 15:25] = (0.15, 0.35, 0.5)  # with a gap
        painting[10:30, 40:42] = (0.15, 0.35, 0.5)  # and a thin rim.
        room = replace(HOME, background_seeds=((2, 2),), background_holes=(), strict_zones=(), room_solid=(),
                       room_dark=(), river=None, background_bottom=40, path_bottom=40, open_zones=(box(10, 5, 55, 35),))
        light = cutting.luminance(painting)
        found = cutting._find_background(painting, light, np.zeros(light.shape, bool), room)
        self.assertTrue(found[15, 20])
        self.assertFalse(found[20, 41])
        self.assertFalse(found[25, 30])


class MotionTests(unittest.TestCase):
    def test_wind_repeats_after_the_loop(self) -> None:
        first = motion.wind(300.0, 200.0, 1.3, 1.0, 1.0)
        again = motion.wind(300.0, 200.0, 1.3 + motion.LOOP_SECONDS, 1.0, 1.0)
        np.testing.assert_allclose(first, again, atol=1e-6)

    def test_wind_leaves_still_things_still(self) -> None:
        self.assertEqual(motion.wind(300.0, 200.0, 4.0, 0.0, 0.0), (0.0, 0.0))

    def test_the_hut_and_the_trunk_stand_still_and_the_fronds_move(self) -> None:
        image = motion.motion_map(HOME.shape, HOME.room_zones, HOME.room_still, step=1)
        self.assertLess(float(image[500, 800].max()), 0.01)
        self.assertLess(float(image[450, 1420].max()), 0.01)
        self.assertGreater(float(image[500, 350, 0]), 0.5)

    def test_maps_stay_between_0_and_1(self) -> None:
        for room in ROOMS.values():
            image = motion.motion_map(room.shape, room.room_zones, room.room_still)
            self.assertGreaterEqual(float(image.min()), 0.0)
            self.assertLessEqual(float(image.max()), 1.0)

    def test_what_stands_still_has_no_motion(self) -> None:
        for room in ROOMS.values():
            image = motion.motion_map(room.shape, room.room_zones, room.room_still, step=1)
            for outline in room.room_still:
                deep = np.zeros(room.shape, bool)
                middle_x, middle_y = np.mean(np.array(outline), axis=0)
                deep[int(np.clip(middle_y, 0, room.shape[0] - 1)), int(np.clip(middle_x, 0, room.shape[1] - 1))] = True
                if (deep & polygon_mask(room.shape, outline)).any():
                    self.assertLess(float(image[deep].max()), 0.35, (room.key, outline))


class PlacementTests(unittest.TestCase):
    def test_the_path_meets_the_grid_s_ground(self) -> None:
        for room in ROOMS.values():
            grid = load_room(PROJECT / "docs" / "maps" / "rooms", room.key)
            place = Placement.for_room(room, view_of(room))
            self.assertAlmostEqual(place.tiles(1000.0, room.path_y)[1], room.ground_row, delta=0.02)
            column = 3 if room.key == "elderwood_edge" else grid.width // 2  # Its path steps down from the left.
            # Ground there, open above it (where a soldier or a save point may stand).
            self.assertEqual((grid.rows[room.ground_row][column], grid.is_ground(column, room.ground_row - 1)),
                             ("#", False), room.key)

    def test_the_painting_covers_the_room(self) -> None:
        for room in ROOMS.values():
            view = view_of(room)
            place = Placement.for_room(room, view)
            shown = room.size[1] * place.scale - place.top
            self.assertGreaterEqual(place.top, 0.0, room.key)
            self.assertGreaterEqual(shown, view.height * 48.0 - MIRRORED_PX.get(room.key, 1), room.key)

    def test_a_layer_lines_up_when_the_camera_is_in_mid_room(self) -> None:
        place = Placement.for_room(HOME, VIEW)
        camera = VIEW.travel()[0] / 2.0
        layer_x = place.tiles(1500.0, 300.0, FOREST_SCROLL)[0]
        self.assertAlmostEqual(layer_x + camera * (1.0 - FOREST_SCROLL), place.tiles(1500.0, 300.0)[0], places=6)

    def test_a_scaled_layer_is_as_big_as_the_room(self) -> None:
        image = np.ones((*HOME.shape, 4), np.float32)
        self.assertEqual(scaled_up(image, Placement.for_room(HOME, VIEW)).shape, (23 * 48, 60 * 48, 4))

    def test_ledges_are_inside_the_room_and_run_left_to_right(self) -> None:
        for room in ROOMS.values():
            view = view_of(room)
            place = Placement.for_room(room, view)
            for ledge in room.ledges:
                xs = [place.tiles(x, y)[0] for x, y in ledge]
                self.assertEqual(xs, sorted(xs))
                self.assertGreaterEqual(min(xs), 0.0)
                self.assertLessEqual(max(xs), view.width)
                for _, y in ledge:
                    self.assertTrue(0.0 < place.tiles(0.0, y)[1] < view.height, room.key)


class IndoorCutTests(unittest.TestCase):
    def test_the_wall_behind_a_piece_is_painted_in_from_the_wall_round_it(self) -> None:
        wall = np.full((80, 80, 3), 0.3, np.float32)
        plate = wall.copy()
        plate[30:50, 30:50] = 0.9   # The piece, in front of the wall.
        piece = np.zeros((80, 80), bool)
        piece[30:50, 30:50] = True
        filled = cutting._wall_behind(plate, np.ones((80, 80), bool), [piece])
        np.testing.assert_allclose(filled[30:50, 30:50], 0.3, atol=0.02)
        np.testing.assert_array_equal(filled[:20], plate[:20])

    def test_a_room_indoors_without_a_window_keeps_the_painting_behind_it(self) -> None:
        nothing = np.zeros((8, 8), bool)
        masks = cutting.Masks(np.ones((8, 8), bool), nothing, nothing, nothing, nothing, nothing)
        painting = np.random.default_rng(1).random((8, 8, 3)).astype(np.float32)
        np.testing.assert_array_equal(cutting._night_plate(painting, masks), painting)

    def test_the_hall_put_back_together_shows_the_painting(self) -> None:
        hall = ROOMS["main_house_hall"]
        painting = raster.load_image(PROJECT / "blender" / "paintings" / "main_house_hall.png")
        layers = cutting.cut(painting, cutting.find_masks(painting, hall), hall)
        names = [name for name, _ in layers.stack]
        self.assertLess(names.index("room"), names.index("lantern_door"))  # The lanterns hang in front.
        self.assertLess(float(np.abs(cutting.recomposed(layers) - painting).mean()), 0.005)


class SharedSpriteTests(unittest.TestCase):
    """What blender/build_painted_room.py copies from Rey's Home into every other painted room."""

    def test_the_shared_sprites_are_listed_and_kept_in_their_room(self) -> None:
        folder = ART_DIR / build_painted_room.SHARED_ROOM
        sprites = json.loads((folder / "layers.json").read_text(encoding="utf-8"))["sprites"]
        for name in build_painted_room.SHARED_SPRITES:
            self.assertIn(name, sprites)
            self.assertTrue((folder / str(sprites[name]["file"])).exists(), name)


class ManifestTests(unittest.TestCase):
    """What scripts/tools/room_builder.gd relies on."""

    def setUp(self) -> None:
        self.manifests = {key: json.loads((ART_DIR / key / "layers.json").read_text(encoding="utf-8")) for key in ROOMS}

    def test_every_image_exists(self) -> None:
        for key, manifest in self.manifests.items():
            files = [strip["file"] for layer in manifest["layers"] for strip in layer["color"]]
            files += [sprite["file"] for sprite in manifest["sprites"].values()]
            files += [layer["motion"]["map"] for layer in manifest["layers"] if layer.get("motion", {}).get("map")]
            for file in files:
                self.assertTrue((ART_DIR / key / file).exists(), (key, file))

    def test_props_use_known_sprites_layers_and_motions(self) -> None:
        for manifest in self.manifests.values():
            layers = {layer["name"] for layer in manifest["layers"]}
            for prop in manifest["props"]:
                self.assertIn(prop["sprite"], manifest["sprites"])
                self.assertIn(prop["layer"], layers)
                self.assertIn(prop["motion"], KNOWN_MOTIONS)

    def test_swings_fit_the_loop(self) -> None:
        for manifest in self.manifests.values():
            for prop in manifest["props"]:
                if "seconds" in prop:
                    rocks = 2.0 if prop["motion"] == "bob" else 1.0  # A boat rocks once in two rises.
                    self.assertEqual(motion.LOOP_SECONDS % (prop["seconds"] * rocks), 0.0, prop["sprite"])

    def test_the_crystal_glows_cyan_and_does_not_swing(self) -> None:
        manifest = self.manifests["village_square"]
        names = [prop["sprite"] for prop in manifest["props"]]
        self.assertIn("lamplight_crystal", names)
        self.assertNotIn("lantern_crystal", names)
        self.assertIn("#57E6FF", [light["color"] for light in manifest["lights"]])

    def test_a_room_without_smoke_hangs_its_pieces_by_the_river(self) -> None:
        layers = {prop["sprite"]: prop["layer"] for prop in self.manifests["farmlands"]["props"]}
        self.assertEqual({layers["hook"], layers["bell"], layers["lantern_tree"],
                          layers["lamplight_tree"]}, {"river"})

    def test_a_room_with_neither_smoke_nor_river_hangs_its_pieces_behind_itself(self) -> None:
        self.assertEqual(painted_export._pieces_layer(replace(HOME, smokes=(), river=None)), ("gameplay", True))
        props = self.manifests["elderwood_edge"]["props"]
        self.assertTrue(all(prop["behind"] and prop["layer"] == "gameplay" for prop in props))
        # Each is moved behind the last: the lantern has to come before its light.
        self.assertEqual([prop["sprite"] for prop in props], ["lantern", "lamplight"])

    def test_indoors_the_pieces_hang_in_front_of_the_room(self) -> None:
        self.assertEqual(painted_export._pieces_layer(replace(HOME, indoors=True)), ("gameplay", False))
        props = self.manifests["main_house_hall"]["props"]
        self.assertTrue(props and all(prop["layer"] == "gameplay" and not prop.get("behind") for prop in props))

    def test_indoors_there_is_no_forest_mist_leaves_fireflies_or_birds_only_dust(self) -> None:
        hall = self.manifests["main_house_hall"]
        self.assertTrue(hall["indoors"])
        self.assertNotIn("forest", [layer["name"] for layer in hall["layers"]])
        self.assertEqual(hall["flocks"], [])
        kinds = {emitter["kind"] for emitter in hall["emitters"]}
        self.assertFalse(kinds & {"mist", "leaves"})
        colors = {emitter.get("color") for emitter in hall["emitters"]}
        self.assertIn(painted_export.DUST, colors)
        self.assertNotIn("#CFEFA0", colors)  # The fireflies' colour.

    def test_waterfalls_scroll_with_the_forest_and_slide_inside_themselves(self) -> None:
        layers = {layer["name"]: layer for layer in self.manifests["elderwood_edge"]["layers"]}
        for name in ("fall", "fall_1"):
            move = layers[name]["motion"]
            self.assertEqual((move["kind"], layers[name]["scroll"]), ("fall", FOREST_SCROLL))
            self.assertLess(move["top"], move["bottom"])
        edge = ROOMS["elderwood_edge"]
        place = Placement.for_room(edge, view_of(edge))
        top = place.point(0.0, edge.falls[0].top_y)[1] + place.shift(FOREST_SCROLL)[1]
        self.assertAlmostEqual(layers["fall"]["motion"]["top"], top, places=1)

    def test_waterfalls_start_over_within_the_loop(self) -> None:
        shader = (PROJECT / "assets" / "shaders" / "painted_fall.gdshader").read_text(encoding="utf-8")
        seconds = float(shader.split("SLIDE_SECONDS = ")[1].split(";")[0])
        slide = float(shader.split("slide_px = ")[1].split(";")[0])
        self.assertEqual(motion.LOOP_SECONDS % seconds, 0.0)
        scene = (PROJECT / "blender" / "rey_art" / "painted_scene.py").read_text(encoding="utf-8")
        self.assertIn(f"FALL_SECONDS = {seconds}\n", scene)  # The Blender scene pours as fast...
        self.assertIn(f"FALL_PX = {slide}\n", scene)          # ...and as far as Godot.

    def test_the_hall_s_fire_throws_embers(self) -> None:
        colors = [emitter.get("color") for emitter in self.manifests["village_square"]["emitters"]]
        self.assertIn("#FF9A3C", colors)

    def test_every_room_is_in_the_world_once(self) -> None:
        world = json.loads((PROJECT / "docs" / "maps" / "rooms" / "world.json").read_text(encoding="utf-8"))
        keys = [room["key"] for room in world["rooms"]]
        for key in ROOMS:
            self.assertEqual(keys.count(key), 1)

    def test_exits_arrive_outside_the_way_back(self) -> None:
        """Rey must not arrive touching the exit he came through, or he would go straight back."""
        world = json.loads((PROJECT / "docs" / "maps" / "rooms" / "world.json").read_text(encoding="utf-8"))
        rooms = {room["key"]: room for room in world["rooms"]}
        half_rey, tile = 16.0, float(world["tile_size"])
        for key in ROOMS:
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

    def test_the_cellar_ladder_ends_under_the_square_s_trapdoor(self) -> None:
        cellar = ROOMS["hidden_room"]
        place = Placement.for_room(cellar, view_of(cellar))
        top = self.rooms["hidden_room"]["world_y"] + place.tiles(0.0, cellar.ladders[0][1])[1]
        trapdoor_bottom = self.rooms["village_square"]["world_y"] + 20   # Its D tiles are row 19.
        self.assertAlmostEqual(top, trapdoor_bottom, delta=0.1)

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


class OutlineTests(unittest.TestCase):
    def test_every_outline_covers_some_of_the_painting(self) -> None:
        for room in ROOMS.values():
            outlines = [*room.room_solid, *(smoke.outline for smoke in room.smokes), *(lamp.lantern for lamp in room.lamps)]
            outlines += [outline for piece in room.pieces for outline in piece.outlines]
            outlines += [*(fall.outline for fall in room.falls), *room.sky_only]
            for outline in outlines:
                self.assertTrue(polygon_mask(room.shape, outline).any(), (room.key, outline))

    def test_seeds_are_inside_the_painting(self) -> None:
        for room in ROOMS.values():
            width, height = room.size
            for x, y in (*room.background_seeds, *room.room_seeds):
                self.assertTrue(0 <= x < width and 0 <= y < height, (room.key, x, y))

    def test_a_lantern_s_flame_is_not_in_its_glow_s_solid_parts(self) -> None:
        for room in ROOMS.values():
            for lamp in room.lamps:
                self.assertFalse(polygons_mask(room.shape, lamp.solid)[int(lamp.light[1]), int(lamp.light[0])], lamp.name)


if __name__ == "__main__":
    unittest.main()
