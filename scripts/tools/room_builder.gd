extends SceneTree
## Builds the gray-box places of the demo from the level grids in docs/maps/rooms/.
##
## Each grid character becomes a tile (solid ground, slope, thin platform, thorns...) or a
## marker (player start, enemies, pickups...). Run it from the project folder whenever the
## grids change:
## [codeblock]
## godot --headless --path . --import
## godot --headless --path . --script res://scripts/tools/room_builder.gd
## [/codeblock]
## It writes the gray-box tileset, one scene per place in scenes/rooms/, and
## scenes/rooms/demo_world.tscn with every place fitted together.
## Running it again regenerates all of those files, so hand edits to them are lost:
## change the grids instead. It exits with code 1 if anything fails.

const WORLD_FILE: String = "res://docs/maps/rooms/world.json"
const GRIDS_DIR: String = "res://docs/maps/rooms/"
const SCENES_DIR: String = "res://scenes/rooms/"
const TILESET_PATH: String = "res://assets/tiles/graybox_tileset.tres"
const CONCEPTS_DIR: String = "res://assets/concepts/"
## Painted layers rendered by blender/build_places.py, one folder per place, with a layers.json.
const ART_DIR: String = "res://assets/art/"
const ART_MANIFEST: String = "layers.json"
const BORROWED_LAYERS: PackedStringArray = ["forest"]   ## The far forest (and village) another room can lend.
const EXTRA_KINDS: PackedStringArray = ["props", "lights", "beams", "emitters"]   ## Extras placed in a layer.
const ROOM_ART_SCRIPT: String = "res://scripts/components/room_art.gd"
const ART_BACK_Z: int = -30  ## Art layers behind Rey are drawn from here up, back to front.
const ART_FRONT_Z: int = 30  ## Art layers in front of Rey (grass, framing) from here up.
## Glow images are drawn this much brighter than white, so a WorldEnvironment glow blooms them.
const GLOW_BOOST: float = 1.8
const WORLD_SCENE_PATH: String = "res://scenes/rooms/demo_world.tscn"
## Where each room is and which rooms it opens onto, for scenes/main.gd to join them seamlessly.
const LAYOUT_PATH: String = "res://scenes/rooms/world_layout.json"
## Adds a room's moving extras (plants, lights, smoke, water, animals) from its layers.json.
const LIFE_BUILDER: GDScript = preload("res://scripts/tools/room_life_builder.gd")
## Moves the layers of rooms cut from a painting, and adds their ledges.
const PAINTED_BUILDER: GDScript = preload("res://scripts/tools/painted_layer_builder.gd")

## Pixels per design tile in the game. The grids use 16-unit tiles, built x3 for 1080p.
const TILE_SIZE: int = 48
const HALF_TILE: float = TILE_SIZE / 2.0
const PLATFORM_THICKNESS: float = TILE_SIZE / 4.0
const SOURCE_ID: int = 0
const WORLD_PHYSICS_LAYER: int = 0
const HAZARD_PHYSICS_LAYER: int = 1
const PLATFORM_PHYSICS_LAYER: int = 2
## Collision layer bits. Layer 1: level geometry. Layer 2: thorns. Layer 3: the player. Layer 4: thin
## platforms, which Rey can drop through.
const WORLD_COLLISION_BIT: int = 1
const HAZARD_COLLISION_BIT: int = 2
const PLAYER_COLLISION_BIT: int = 4
const PLATFORM_COLLISION_BIT: int = 8
const TERRAIN_OVER_CONCEPT: Color = Color(1.0, 1.0, 1.0, 0.4)
const CONCEPT_Z_INDEX: int = -10
const EDGE_DARKEN: float = 0.25
const EXIT_SIDES: PackedStringArray = ["west", "east", "top", "bottom"]

## Grid character -> [atlas column, kind].
const TILES: Dictionary = {
	"#": [0, "solid"], "=": [1, "one_way"], "^": [2, "hazard"], "D": [3, "trapdoor"],
	"X": [4, "secret_wall"], "f": [5, "fire_wall"], "~": [6, "water"],
	"/": [7, "slope"], "\\": [8, "slope"], "a": [9, "slope"], "b": [10, "slope"],
	"c": [11, "slope"], "d": [12, "slope"],
}
## Gray-box colour of each tile kind.
const KIND_COLORS: Dictionary = {
	"solid": "#8a8f98", "slope": "#8a8f98", "one_way": "#c8a070", "hazard": "#e04a5a",
	"trapdoor": "#ffd27a", "secret_wall": "#6a6f78", "fire_wall": "#ff7a1a", "water": "#5fb6e8",
}
## Grid character -> marker node name.
const MARKERS: Dictionary = {
	"R": "PlayerStart", "S": "SavePoint", "N": "Villager", "F": "Farmer", "E": "WalkerBug",
	"V": "FlyerBug", "B": "BugNest", "W": "WallJumpPickup", "U": "Upgrade", "M": "MapPiece",
	"L": "LoreTablet", "O": "Lookout", "P": "WallJumpGate", "s": "WalkerSoldier",
	"g": "RangedSoldier", "K": "Kobo", "H": "HeartDoor", "T": "TrainingDummy",
}
## Markers and tiles of the attack on the village. The demo starts during the attack, so they are shown.
const ATTACK_ONLY: String = "sgKf"
## Markers placed in mid-air (the others stand on the ground).
const AIRBORNE: String = "VO"
## Markers that appear once per place, so they are not numbered.
const UNIQUE: String = "RSBWMOPKFH"

## How much bigger the game is than world.json's pixels (its tiles are 16 px).
var _design_scale: float = 1.0
var _rooms_by_key: Dictionary = {}   ## Room key -> its world.json entry.


func _initialize() -> void:
	var world: Dictionary = _read_json(WORLD_FILE)
	if world.is_empty():
		quit(1)
		return
	var design_tile: float = float(world.get("tile_size", 0.0))
	if design_tile <= 0.0:
		push_error("%s needs a positive tile_size" % WORLD_FILE)
		quit(1)
		return
	_design_scale = float(TILE_SIZE) / design_tile
	var rooms: Array = world["rooms"]
	for room: Dictionary in rooms:
		_rooms_by_key[str(room["key"])] = room
	if not _all_art_valid(rooms):
		quit(1)
		return
	var tile_set: TileSet = _build_tileset()
	var error: Error = ResourceSaver.save(tile_set, TILESET_PATH, ResourceSaver.FLAG_CHANGE_PATH)
	if error != OK:
		push_error("Could not save the tileset to %s (error %d)" % [TILESET_PATH, error])
		quit(1)
		return
	DirAccess.make_dir_recursive_absolute(SCENES_DIR)
	for room: Dictionary in rooms:
		if not _build_and_save_room(room, tile_set):
			quit(1)
			return
	if not _build_world(rooms) or not _save_layout(rooms):
		quit(1)
		return
	quit()


func _read_json(path: String) -> Dictionary:
	var text: String = FileAccess.get_file_as_string(path)
	if text.is_empty():
		push_error("Could not read %s" % path)
		return {}
	var parsed: Variant = JSON.parse_string(text)
	if parsed is Dictionary:
		return parsed
	push_error("%s is not a JSON object" % path)
	return {}


## Reads a grid, skipping ';' comment lines. Returns an empty array if its size is wrong.
func _read_grid(path: String, width: int, height: int) -> PackedStringArray:
	var rows: PackedStringArray = PackedStringArray()
	for line: String in FileAccess.get_file_as_string(path).replace("\r", "").split("\n"):
		if not line.is_empty() and not line.begins_with(";"):
			rows.append(line)
	if rows.size() != height:
		push_error("%s has %d rows, expected %d" % [path, rows.size(), height])
		return PackedStringArray()
	for row: String in rows:
		if row.length() != width:
			push_error("%s has a row of %d tiles, expected %d" % [path, row.length(), width])
			return PackedStringArray()
	return rows


# --- Tileset ---------------------------------------------------------------

func _build_tileset() -> TileSet:
	var tile_set: TileSet = TileSet.new()
	tile_set.tile_size = Vector2i(TILE_SIZE, TILE_SIZE)
	for bit: int in [WORLD_COLLISION_BIT, HAZARD_COLLISION_BIT, PLATFORM_COLLISION_BIT]:
		tile_set.add_physics_layer()
		var index: int = tile_set.get_physics_layers_count() - 1
		tile_set.set_physics_layer_collision_layer(index, bit)
		tile_set.set_physics_layer_collision_mask(index, 0)
	tile_set.add_custom_data_layer()
	tile_set.set_custom_data_layer_name(0, "kind")
	tile_set.set_custom_data_layer_type(0, TYPE_STRING)
	var source: TileSetAtlasSource = TileSetAtlasSource.new()
	source.texture = _build_atlas()
	source.texture_region_size = Vector2i(TILE_SIZE, TILE_SIZE)
	tile_set.add_source(source, SOURCE_ID)
	for character: String in TILES:
		_add_tile(source, character)
	return tile_set


func _add_tile(source: TileSetAtlasSource, character: String) -> void:
	var coords: Vector2i = _atlas_coords(character)
	source.create_tile(coords)
	var data: TileData = source.get_tile_data(coords, 0)
	data.set_custom_data("kind", _kind(character))
	var polygon: PackedVector2Array = _tile_polygon(character)
	if polygon.is_empty():
		return
	var layer: int = WORLD_PHYSICS_LAYER
	if character == "^":
		layer = HAZARD_PHYSICS_LAYER
	elif character == "=":
		layer = PLATFORM_PHYSICS_LAYER
	data.add_collision_polygon(layer)
	data.set_collision_polygon_points(layer, 0, polygon)
	if character == "=":
		data.set_collision_polygon_one_way(layer, 0, true)


## Collision shape of a tile, centred on the tile. Water has none.
func _tile_polygon(character: String) -> PackedVector2Array:
	var h: float = HALF_TILE
	match character:
		"=":
			return PackedVector2Array([Vector2(-h, -h), Vector2(h, -h), Vector2(h, PLATFORM_THICKNESS - h), Vector2(-h, PLATFORM_THICKNESS - h)])
		"^":
			return PackedVector2Array([Vector2(-h, 0), Vector2(h, 0), Vector2(h, h), Vector2(-h, h)])
		"/":
			return PackedVector2Array([Vector2(-h, h), Vector2(h, -h), Vector2(h, h)])
		"\\":
			return PackedVector2Array([Vector2(-h, -h), Vector2(h, h), Vector2(-h, h)])
		"a":
			return PackedVector2Array([Vector2(-h, h), Vector2(h, 0), Vector2(h, h)])
		"b":
			return PackedVector2Array([Vector2(-h, 0), Vector2(h, -h), Vector2(h, h), Vector2(-h, h)])
		"c":
			return PackedVector2Array([Vector2(-h, -h), Vector2(h, 0), Vector2(h, h), Vector2(-h, h)])
		"d":
			return PackedVector2Array([Vector2(-h, 0), Vector2(h, h), Vector2(-h, h)])
		"~":
			return PackedVector2Array()
	return PackedVector2Array([Vector2(-h, -h), Vector2(h, -h), Vector2(h, h), Vector2(-h, h)])


func _build_atlas() -> ImageTexture:
	var image: Image = Image.create_empty(TILE_SIZE * TILES.size(), TILE_SIZE, false, Image.FORMAT_RGBA8)
	for character: String in TILES:
		var color: Color = Color(str(KIND_COLORS[_kind(character)]))
		_paint_tile(image, _atlas_coords(character).x, _tile_polygon(character), color)
	return ImageTexture.create_from_image(image)


func _paint_tile(image: Image, column: int, polygon: PackedVector2Array, color: Color) -> void:
	for y: int in TILE_SIZE:
		for x: int in TILE_SIZE:
			var point: Vector2 = Vector2(x + 0.5 - HALF_TILE, y + 0.5 - HALF_TILE)
			var inside: bool = point.y > 0.0 if polygon.is_empty() else Geometry2D.is_point_in_polygon(point, polygon)
			if not inside:
				continue
			var on_edge: bool = x == 0 or y == 0 or x == TILE_SIZE - 1 or y == TILE_SIZE - 1
			image.set_pixel(column * TILE_SIZE + x, y, color.darkened(EDGE_DARKEN) if on_edge else color)


func _atlas_coords(character: String) -> Vector2i:
	var column: int = TILES[character][0]
	return Vector2i(column, 0)


func _kind(character: String) -> String:
	return str(TILES[character][1])


# --- Places ----------------------------------------------------------------

func _build_and_save_room(room: Dictionary, tile_set: TileSet) -> bool:
	if not _exits_valid(room):
		return false
	var rows: PackedStringArray = _read_grid(GRIDS_DIR + str(room["file"]), int(room["width"]), int(room["height"]))
	if rows.is_empty():
		return false
	var room_root: Node2D = _build_room(room, rows, tile_set)
	if room_root == null:
		return false
	var terrain: TileMapLayer = room_root.get_node("Terrain")
	print("Built %s: %d tiles" % [room["name"], terrain.get_used_cells().size()])
	var saved: bool = _save_scene(room_root, _scene_path(str(room["key"])))
	room_root.free()
	return saved


func _exits_valid(room: Dictionary) -> bool:
	var room_exits: Array = room["exits"]
	for exit: Dictionary in room_exits:
		if not EXIT_SIDES.has(str(exit["side"])):
			push_error("Unknown exit side '%s' in %s" % [exit["side"], room["key"]])
			return false
	return true


## The room's scene, or null if its painted layers exist but can't be used.
func _build_room(room: Dictionary, rows: PackedStringArray, tile_set: TileSet) -> Node2D:
	var room_root: Node2D = Node2D.new()
	room_root.name = str(room["key"]).to_pascal_case()
	_set_room_meta(room_root, room)
	var key: String = str(room["key"])
	var has_art: bool = FileAccess.file_exists(_art_folder(key) + ART_MANIFEST)
	var art: Node2D = _build_art(room) if has_art else null
	if has_art and art == null:
		room_root.free()
		return null
	var concept: Sprite2D = null if has_art else _concept_sprite(key)
	if art != null:
		room_root.add_child(art)
	elif concept != null:
		room_root.add_child(concept)
	var terrain: TileMapLayer = _new_layer("Terrain", tile_set)
	terrain.modulate = TERRAIN_OVER_CONCEPT if has_art or concept != null else Color(str(room["color"]))
	terrain.visible = not has_art  # The painted layers replace the gray tiles, which still collide.
	room_root.add_child(terrain)
	if has_art and not _add_painted_parts(room_root, key):
		room_root.free()
		return null
	var markers: Node2D = _new_group("Markers")
	room_root.add_child(markers)
	var attack: Node2D = _new_group("AttackOnly")
	var fire: TileMapLayer = _new_layer("FireWall", tile_set)
	fire.enabled = false
	attack.add_child(fire)
	room_root.add_child(attack)
	_fill_room(rows, terrain, fire, markers, attack)
	room_root.add_child(_build_exits(room))
	room_root.add_child(_build_doors(room))
	_set_owner_recursive(room_root, room_root)
	return room_root


## What only rooms cut from a painting have: their one-way platforms, the "is_painted" mark, and the
## "joins_as_painted" mark if their painting goes on in the next room's as painted (RoomArt.add_right_seam).
func _add_painted_parts(room_root: Node2D, key: String) -> bool:
	var manifest: Dictionary = _read_json(_art_folder(key) + ART_MANIFEST)
	if not bool(manifest.get("painted", false)):
		return true
	var ledges: StaticBody2D = PAINTED_BUILDER.ledges(manifest, _art_folder(key))
	if ledges == null:
		return false
	room_root.add_child(ledges)
	if not (manifest.get("ladders", []) as Array).is_empty():
		room_root.add_child(PAINTED_BUILDER.ladders(manifest))
	room_root.set_meta("is_painted", true)
	if bool(manifest.get("joins_as_painted", false)):
		room_root.set_meta("joins_as_painted", true)
	return true


func _set_room_meta(room_root: Node2D, room: Dictionary) -> void:
	var size: Vector2i = Vector2i(int(room["width"]), int(room["height"]))
	room_root.set_meta("room_key", str(room["key"]))
	room_root.set_meta("size_tiles", size)
	room_root.set_meta("world_tiles", Vector2i(int(room["world_x"]), int(room["world_y"])))
	room_root.set_meta("camera_limits", Rect2i(Vector2i.ZERO, size * TILE_SIZE))


func _concept_sprite(key: String) -> Sprite2D:
	var path: String = CONCEPTS_DIR + key + ".png"
	if not ResourceLoader.exists(path):
		return null
	var texture: Texture2D = load(path) as Texture2D
	if texture == null:
		push_error("Could not load the concept %s (import the project first)" % path)
		return null
	var sprite: Sprite2D = Sprite2D.new()
	sprite.name = "TempConceptReference"  # Pixel-art placeholder until the HD layers exist.
	sprite.texture = texture
	sprite.centered = false
	sprite.scale = Vector2.ONE * _design_scale
	sprite.z_index = CONCEPT_Z_INDEX
	return sprite


func _new_layer(layer_name: String, tile_set: TileSet) -> TileMapLayer:
	var layer: TileMapLayer = TileMapLayer.new()
	layer.name = layer_name
	layer.tile_set = tile_set
	return layer


func _new_group(group_name: String) -> Node2D:
	var group: Node2D = Node2D.new()
	group.name = group_name
	return group


func _fill_room(rows: PackedStringArray, terrain: TileMapLayer, fire: TileMapLayer, markers: Node2D, attack: Node2D) -> void:
	var counts: Dictionary = {}
	for y: int in rows.size():
		var row: String = rows[y]
		for x: int in row.length():
			var character: String = row[x]
			var cell: Vector2i = Vector2i(x, y)
			if character == "f":
				fire.set_cell(cell, SOURCE_ID, _atlas_coords(character))
			elif TILES.has(character):
				terrain.set_cell(cell, SOURCE_ID, _atlas_coords(character))
			elif MARKERS.has(character):
				var parent: Node2D = attack if ATTACK_ONLY.contains(character) else markers
				parent.add_child(_new_marker(character, cell, counts))


func _new_marker(character: String, cell: Vector2i, counts: Dictionary) -> Marker2D:
	var marker: Marker2D = Marker2D.new()
	var base_name: String = str(MARKERS[character])
	var count: int = int(counts.get(base_name, 0)) + 1
	counts[base_name] = count
	marker.name = base_name if UNIQUE.contains(character) else "%s%d" % [base_name, count]
	var foot_y: float = (cell.y + 0.5) if AIRBORNE.contains(character) else (cell.y + 1.0)
	marker.position = Vector2((cell.x + 0.5) * TILE_SIZE, foot_y * TILE_SIZE)
	return marker


func _build_exits(room: Dictionary) -> Node2D:
	var exits: Node2D = _new_group("Exits")
	var room_exits: Array = room["exits"]
	for exit: Dictionary in room_exits:
		exits.add_child(_new_exit(room, exit))
	return exits


func _new_exit(room: Dictionary, exit: Dictionary) -> Area2D:
	var area: Area2D = Area2D.new()
	area.name = "ExitTo" + str(exit["target"]).to_pascal_case()
	area.collision_layer = 0
	area.collision_mask = PLAYER_COLLISION_BIT
	area.monitorable = false
	var target: Array = exit["target_position"]
	area.set_meta("target_scene", _scene_path(str(exit["target"])))
	area.set_meta("target_position", Vector2(float(target[0]), float(target[1])) * _design_scale)
	var bounds: Rect2 = _exit_rect(room, exit)
	var box: RectangleShape2D = RectangleShape2D.new()
	box.size = bounds.size
	var shape: CollisionShape2D = CollisionShape2D.new()
	shape.name = "Shape"
	shape.shape = box
	shape.position = bounds.get_center()
	area.add_child(shape)
	return area


## A room's doors (world.json's "doors"): Rey goes through one into another room, wherever that is.
## Each is a Marker2D with the door's rectangle and where it leads, for scenes/main.gd.
func _build_doors(room: Dictionary) -> Node2D:
	var doors: Node2D = _new_group("Doors")
	var room_doors: Array = room.get("doors", [])
	for door: Dictionary in room_doors:
		var cells: Array = door["rect"]
		var bounds: Rect2 = Rect2(Vector2(float(cells[0]), float(cells[1])) * TILE_SIZE,
				Vector2(float(cells[2]), float(cells[3])) * TILE_SIZE)
		var target: Array = door["target_position"]
		var marker: Marker2D = Marker2D.new()
		marker.name = "DoorTo" + str(door["target"]).to_pascal_case()
		marker.position = bounds.get_center()
		marker.set_meta("rect", bounds)
		marker.set_meta("target", str(door["target"]))
		marker.set_meta("target_position", Vector2(float(target[0]), float(target[1])) * _design_scale)
		if door.has("lock"):   # A GameState flag that must be on (scenes/main.gd).
			marker.set_meta("lock", str(door["lock"]))
		doors.add_child(marker)
	return doors


## The exit's opening on the edge of the place, one tile deep, in pixels.
## Sides are checked by _exits_valid() before the place is built.
func _exit_rect(room: Dictionary, exit: Dictionary) -> Rect2:
	var first: float = float(exit["from"]) * TILE_SIZE
	var span: float = (float(exit["to"]) - float(exit["from"]) + 1.0) * TILE_SIZE
	var far_x: float = (float(room["width"]) - 1.0) * TILE_SIZE
	var far_y: float = (float(room["height"]) - 1.0) * TILE_SIZE
	match str(exit["side"]):
		"west":
			return Rect2(0.0, first, TILE_SIZE, span)
		"east":
			return Rect2(far_x, first, TILE_SIZE, span)
		"top":
			return Rect2(first, 0.0, span, TILE_SIZE)
		"bottom":
			return Rect2(first, far_y, span, TILE_SIZE)
	push_error("Unknown exit side '%s' in %s" % [exit["side"], room["key"]])
	return Rect2()


# --- World overview --------------------------------------------------------

func _build_world(rooms: Array) -> bool:
	var world: Node2D = _new_group("DemoWorld")
	var extent: Vector2 = Vector2.ZERO
	for room: Dictionary in rooms:
		var scene: PackedScene = load(_scene_path(str(room["key"]))) as PackedScene
		if scene == null:
			push_error("Could not load %s for the world overview" % _scene_path(str(room["key"])))
			world.free()
			return false
		var instance: Node2D = scene.instantiate()
		instance.position = Vector2(float(room["world_x"]), float(room["world_y"])) * TILE_SIZE
		world.add_child(instance)
		instance.owner = world
		var corner: Vector2 = instance.position + Vector2(float(room["width"]), float(room["height"])) * TILE_SIZE
		extent = Vector2(maxf(extent.x, corner.x), maxf(extent.y, corner.y))
	var camera: Camera2D = _overview_camera(extent)
	world.add_child(camera)
	camera.owner = world
	var saved: bool = _save_scene(world, WORLD_SCENE_PATH)
	if saved:
		print("Built the world overview: %d places" % rooms.size())
	world.free()
	return saved


## Writes LAYOUT_PATH: each room's scene, its place in the world (pixels), its neighbours (the rooms
## its exits and doors lead to, kept loaded while Rey is in it), its sides (the rooms beside it,
## through its west and east exits, which the camera pans into) and, for a night picture, the
## "joins_as_painted" mark.
func _save_layout(rooms: Array) -> bool:
	var layout: Dictionary = {}
	for room: Dictionary in rooms:
		var key: String = str(room["key"])
		var corner: Vector2 = Vector2(float(room["world_x"]), float(room["world_y"])) * TILE_SIZE
		var size: Vector2 = Vector2(float(room["width"]), float(room["height"])) * TILE_SIZE
		layout[key] = {"scene": _scene_path(key), "rect": [corner.x, corner.y, size.x, size.y], "neighbours": [],
				"sides": []}
		if room.has("background_from"):   # It shows that room's far forest: the two don't blend it.
			layout[key]["background_from"] = str(room["background_from"])
		if _joins_as_painted(key):   # A night picture: beside an older painting, their backgrounds don't blend.
			layout[key]["joins_as_painted"] = true
	for room: Dictionary in rooms:
		for exit: Dictionary in room["exits"] + room.get("doors", []):
			for pair: Array in [[str(room["key"]), str(exit["target"])], [str(exit["target"]), str(room["key"])]]:
				var neighbours: Array = layout[pair[0]]["neighbours"]
				if not neighbours.has(pair[1]):
					neighbours.append(pair[1])
		for exit: Dictionary in room["exits"]:   # Rooms side by side: the camera pans from one to the next.
			if str(exit["side"]) in ["west", "east"]:
				for pair: Array in [[str(room["key"]), str(exit["target"])], [str(exit["target"]), str(room["key"])]]:
					var sides: Array = layout[pair[0]]["sides"]
					if not sides.has(pair[1]):
						sides.append(pair[1])
	var file: FileAccess = FileAccess.open(LAYOUT_PATH, FileAccess.WRITE)
	if file == null:
		push_error("Could not write %s (error %d)" % [LAYOUT_PATH, FileAccess.get_open_error()])
		return false
	file.store_string(JSON.stringify(layout, "\t") + "\n")
	return true


## True if the room's painting goes on in the next room's as painted ("joins_as_painted" in its
## layers.json: the night pictures).
func _joins_as_painted(key: String) -> bool:
	var path: String = _art_folder(key) + ART_MANIFEST
	return FileAccess.file_exists(path) and bool(_read_json(path).get("joins_as_painted", false))


## A camera that fits the whole world in the game's viewport.
func _overview_camera(extent: Vector2) -> Camera2D:
	var camera: Camera2D = Camera2D.new()
	camera.name = "OverviewCamera"
	camera.position = extent / 2.0
	var viewport: Vector2 = Vector2(
		float(ProjectSettings.get_setting("display/window/size/viewport_width")),
		float(ProjectSettings.get_setting("display/window/size/viewport_height")))
	var fit: float = minf(viewport.x / extent.x, viewport.y / extent.y)
	camera.zoom = Vector2(fit, fit)
	return camera


# --- Painted layers -------------------------------------------------------

func _art_folder(key: String) -> String:
	return ART_DIR + key + "/"


## Builds every room's painted layers once before anything is saved, so a broken or outdated
## layers.json stops the build before it can leave some rooms rebuilt and others not.
func _all_art_valid(rooms: Array) -> bool:
	var is_valid: bool = true
	for room: Dictionary in rooms:
		if not FileAccess.file_exists(_art_folder(str(room["key"])) + ART_MANIFEST):
			continue
		var art: Node2D = _build_art(room)
		if art == null:
			is_valid = false
		else:
			art.free()
	return is_valid


## An "Art" node (RoomArt) with one Parallax2D per layer in the place's layers.json; null on errors.
func _build_art(room: Dictionary) -> Node2D:
	var key: String = str(room["key"])
	var path: String = _art_folder(key) + ART_MANIFEST
	var manifest: Dictionary = _read_json(path)
	var layers: Variant = manifest.get("layers")
	if not layers is Array or (layers as Array).is_empty():
		push_error("%s has no layers" % path)
		return null
	if not _art_fits_room(manifest, room, path):
		return null
	var script: Script = load(ROOM_ART_SCRIPT) as Script
	if script == null:
		push_error("Could not load %s" % ROOM_ART_SCRIPT)
		return null
	var art: Node2D = Node2D.new()
	art.name = "Art"
	art.set_script(script)
	var additive: CanvasItemMaterial = CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	var counts: Dictionary = {true: 0, false: 0}
	var lender: Dictionary = _background_lender(room)
	for entry: Variant in layers:
		var layer: Parallax2D = _borrowed_layer(entry, room, lender, additive) if not lender.is_empty() \
				else _art_layer(entry, _art_folder(key), additive)
		if layer == null:
			art.free()
			return null
		var is_front: bool = bool((entry as Dictionary).get("front", false))
		layer.z_index = (ART_FRONT_Z if is_front else ART_BACK_Z) + int(counts[is_front])
		counts[is_front] = int(counts[is_front]) + 1
		art.add_child(layer)
	var own_extras: Dictionary = manifest if lender.is_empty() else _extras_of(manifest, BORROWED_LAYERS, false)
	if not LIFE_BUILDER.add_to(art, own_extras, _art_folder(key)):
		art.free()
		return null
	if not lender.is_empty() and not _add_lent_extras(art, room, lender):
		art.free()
		return null
	return art


## The manifest with only its extras (props, lights, beams, emitters) in those layers (in_layers),
## or only those in the other layers: a borrowed layer's extras are the lender's, not the room's own.
func _extras_of(manifest: Dictionary, layer_names: PackedStringArray, in_layers: bool) -> Dictionary:
	var kept: Dictionary = manifest.duplicate() if not in_layers else {"sprites": manifest.get("sprites", {})}
	for kind: String in EXTRA_KINDS:
		var entries: Array = []
		for entry: Variant in manifest.get(kind, []):
			var is_in: bool = entry is Dictionary and layer_names.has(str((entry as Dictionary).get("layer", "")).to_lower())
			if is_in == in_layers:
				entries.append(entry)
		kept[kind] = entries
	return kept


## The lender's extras in the borrowed layers (its windmill's sails, lit windows, beams, mist),
## added to them and moved as their pictures are.
func _add_lent_extras(art: Node2D, room: Dictionary, lender: Dictionary) -> bool:
	var before: Dictionary = {}   ## Layer name -> its children before (an extra "behind" goes first).
	for layer_name: String in BORROWED_LAYERS:
		var layer: Node = art.get_node_or_null(NodePath(layer_name.to_pascal_case()))
		before[layer_name] = layer.get_children() if layer != null else []
	var lent: Dictionary = _extras_of(lender["manifest"], BORROWED_LAYERS, true)
	if not LIFE_BUILDER.add_to(art, lent, str(lender["folder"])):
		return false
	var apart: Vector2 = _apart(room, lender["room"])
	for entry: Variant in (lender["manifest"] as Dictionary).get("layers", []):
		var layer_name: String = str((entry as Dictionary).get("name", ""))
		var layer: Node = art.get_node_or_null(NodePath(layer_name.to_pascal_case()))
		if not BORROWED_LAYERS.has(layer_name) or layer == null:
			continue
		var shift: Vector2 = apart * float((entry as Dictionary)["scroll"])
		for child: Node in layer.get_children():
			if not (before[layer_name] as Array).has(child):
				(child as Node2D).position += shift
	return true


## How far the lender's corner is from the room's (world px).
func _apart(room: Dictionary, other_room: Dictionary) -> Vector2:
	return Vector2(float(other_room["world_x"]) - float(room["world_x"]),
			float(other_room["world_y"]) - float(room["world_y"])) * TILE_SIZE


## The room whose far forest (with its village and tower) this one shows instead of its own: world.json's
## "background_from" (so its background doesn't change as Rey walks from one into the other; no room
## uses it since Rey's Home was painted anew). Empty if it has its own, or if that room has no painted art.
func _background_lender(room: Dictionary) -> Dictionary:
	var other_key: String = str(room.get("background_from", ""))
	if other_key.is_empty():
		return {}
	if not _rooms_by_key.has(other_key):
		push_error("%s's background_from names no room: %s" % [room["key"], other_key])
		return {}
	var manifest: Dictionary = _read_json(_art_folder(other_key) + ART_MANIFEST)
	return {"room": _rooms_by_key[other_key], "manifest": manifest, "folder": _art_folder(other_key)}


## A layer of the room; its background layers (BORROWED_LAYERS) are the lender's instead, moved so
## they line up exactly with where the lender's own (and its mirrored copies past its edges) are
## seen: both rooms then show the same picture where their views meet, so the crossfade between
## them can't be seen. A Parallax2D's picture point is seen at room * scroll + camera * (1 - scroll)
## + its place, so the lender's picture goes (lender - room) * scroll further on.
func _borrowed_layer(entry: Variant, room: Dictionary, lender: Dictionary, additive: CanvasItemMaterial) -> Parallax2D:
	var layer_name: String = str((entry as Dictionary).get("name", "")) if entry is Dictionary else ""
	var lent: Variant = null
	for other: Variant in (lender["manifest"] as Dictionary).get("layers", []):
		if other is Dictionary and str((other as Dictionary).get("name", "")) == layer_name:
			lent = other
	if not BORROWED_LAYERS.has(layer_name) or lent == null:
		return _art_layer(entry, _art_folder(str(room["key"])), additive)
	var apart: Vector2 = _apart(room, lender["room"])
	return _art_layer(lent, str(lender["folder"]), additive, apart * float((lent as Dictionary)["scroll"]))


## Whether layers.json was rendered for this room's grid size and tile size.
func _art_fits_room(manifest: Dictionary, room: Dictionary, path: String) -> bool:
	var size: Variant = manifest.get("room_tiles")
	var expected: Vector2i = Vector2i(int(room["width"]), int(room["height"]))
	if not size is Array or (size as Array).size() != 2 or Vector2i(int(size[0]), int(size[1])) != expected:
		push_error("%s was rendered for a room of %s tiles, but the grid is %s: render it again" % [path, size, expected])
		return false
	if int(manifest.get("pixels_per_tile", 0)) != TILE_SIZE:
		push_error("%s was rendered at %s px per tile, not %d: render it again" % [path, manifest.get("pixels_per_tile"),
				TILE_SIZE])
		return false
	return true


## One layer from its layers.json entry, its pictures moved by shift (a borrowed background).
func _art_layer(entry: Variant, folder: String, additive: CanvasItemMaterial, shift: Vector2 = Vector2.ZERO) -> Parallax2D:
	if not entry is Dictionary or not (entry as Dictionary).has_all(["name", "scroll", "color"]):
		push_error("A layer in %s%s is missing its name, scroll or color" % [folder, ART_MANIFEST])
		return null
	var layer_data: Dictionary = entry as Dictionary
	var layer: Parallax2D = Parallax2D.new()
	layer.name = str(layer_data["name"]).to_pascal_case()
	var scroll: float = float(layer_data["scroll"])
	layer.scroll_scale = Vector2(scroll, scroll)
	var is_additive: bool = bool(layer_data.get("additive", false))
	var scale: float = float(layer_data.get("scale", 1.0))  # Soft layers are rendered smaller.
	var is_built: bool = _add_strips(layer, layer_data["color"], folder, additive if is_additive else null, 1.0, scale)
	if is_built and layer_data.has("motion"):
		is_built = _add_motion(layer, layer_data, folder)
	if is_built and layer_data.has("glow"):
		is_built = _add_strips(layer, layer_data["glow"], folder, additive, GLOW_BOOST, scale)
	if not is_built:
		layer.free()
		return null
	for sprite: Node in layer.get_children():   # After its motion is set: it moves as the lender's does.
		(sprite as Sprite2D).position += shift
	return layer


## Gives each image of a layer the material that moves it (its "motion" in layers.json).
func _add_motion(layer: Parallax2D, layer_data: Dictionary, folder: String) -> bool:
	for child: Node in layer.get_children():
		var sprite: Sprite2D = child as Sprite2D
		var material: ShaderMaterial = PAINTED_BUILDER.material_for(layer_data["motion"], sprite.position, folder)
		if material == null:
			return false
		sprite.material = material
	return true


## One sprite per strip of a layer image (wide layers are saved in strips); false on errors.
func _add_strips(layer: Parallax2D, strips: Variant, folder: String, material: CanvasItemMaterial,
		brightness: float, scale: float) -> bool:
	if not strips is Array or (strips as Array).is_empty():
		push_error("The %s layer in %s%s has no image strips" % [layer.name, folder, ART_MANIFEST])
		return false
	for strip: Variant in strips:
		if not strip is Dictionary or not (strip as Dictionary).has_all(["file", "x"]):
			push_error("A strip of the %s layer in %s%s needs a file and an x" % [layer.name, folder, ART_MANIFEST])
			return false
		var sprite: Sprite2D = _art_sprite(folder + str(strip["file"]), material, brightness, scale)
		if sprite == null:
			return false
		sprite.position = Vector2(float(strip["x"]), float(strip.get("y", 0.0))) * scale
		layer.add_child(sprite)
	return true


func _art_sprite(path: String, material: CanvasItemMaterial, brightness: float, scale: float) -> Sprite2D:
	var texture: Texture2D = load(path) as Texture2D
	if texture == null:
		push_error("Could not load %s (import the project first)" % path)
		return null
	var sprite: Sprite2D = Sprite2D.new()
	sprite.name = path.get_file().get_basename().to_pascal_case()
	sprite.texture = texture
	sprite.centered = false
	sprite.scale = Vector2(scale, scale)
	sprite.self_modulate = Color(brightness, brightness, brightness)
	sprite.material = material
	return sprite


# --- Helpers ---------------------------------------------------------------

func _scene_path(key: String) -> String:
	return SCENES_DIR + key + ".tscn"


func _set_owner_recursive(node: Node, owner_node: Node) -> void:
	for child: Node in node.get_children():
		child.owner = owner_node
		_set_owner_recursive(child, owner_node)


func _save_scene(scene_root: Node, path: String) -> bool:
	var packed: PackedScene = PackedScene.new()
	var error: Error = packed.pack(scene_root)
	if error != OK:
		push_error("Could not pack %s (error %d)" % [path, error])
		return false
	error = ResourceSaver.save(packed, path)
	if error != OK:
		push_error("Could not save %s (error %d)" % [path, error])
		return false
	return true
