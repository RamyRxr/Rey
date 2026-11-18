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
const WORLD_SCENE_PATH: String = "res://scenes/rooms/demo_world.tscn"

## Pixels per design tile in the game. The grids use 16-unit tiles, built x3 for 1080p.
const TILE_SIZE: int = 48
const HALF_TILE: float = TILE_SIZE / 2.0
const PLATFORM_THICKNESS: float = TILE_SIZE / 4.0
const SOURCE_ID: int = 0
const WORLD_PHYSICS_LAYER: int = 0
const HAZARD_PHYSICS_LAYER: int = 1
## Collision layer bits. Layer 1: level geometry. Layer 2: thorns. Layer 3: the player.
const WORLD_COLLISION_BIT: int = 1
const HAZARD_COLLISION_BIT: int = 2
const PLAYER_COLLISION_BIT: int = 4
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
	"g": "RangedSoldier", "K": "Kobo",
}
## Markers and tiles that only exist during the attack on the village.
const ATTACK_ONLY: String = "sgKf"
## Markers placed in mid-air (the others stand on the ground).
const AIRBORNE: String = "VO"
## Markers that appear once per place, so they are not numbered.
const UNIQUE: String = "RSBWUMOPKF"

## How much bigger the game is than world.json's pixels (its tiles are 16 px).
var _design_scale: float = 1.0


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
	var tile_set: TileSet = _build_tileset()
	var error: Error = ResourceSaver.save(tile_set, TILESET_PATH, ResourceSaver.FLAG_CHANGE_PATH)
	if error != OK:
		push_error("Could not save the tileset to %s (error %d)" % [TILESET_PATH, error])
		quit(1)
		return
	DirAccess.make_dir_recursive_absolute(SCENES_DIR)
	var rooms: Array = world["rooms"]
	for room: Dictionary in rooms:
		if not _build_and_save_room(room, tile_set):
			quit(1)
			return
	if not _build_world(rooms):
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
	for bit: int in [WORLD_COLLISION_BIT, HAZARD_COLLISION_BIT]:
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
	var layer: int = HAZARD_PHYSICS_LAYER if character == "^" else WORLD_PHYSICS_LAYER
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


func _build_room(room: Dictionary, rows: PackedStringArray, tile_set: TileSet) -> Node2D:
	var room_root: Node2D = Node2D.new()
	room_root.name = str(room["key"]).to_pascal_case()
	_set_room_meta(room_root, room)
	var concept: Sprite2D = _concept_sprite(str(room["key"]))
	if concept != null:
		room_root.add_child(concept)
	var terrain: TileMapLayer = _new_layer("Terrain", tile_set)
	terrain.modulate = TERRAIN_OVER_CONCEPT if concept != null else Color(str(room["color"]))
	room_root.add_child(terrain)
	var markers: Node2D = _new_group("Markers")
	room_root.add_child(markers)
	var attack: Node2D = _new_group("AttackOnly")
	attack.visible = false
	var fire: TileMapLayer = _new_layer("FireWall", tile_set)
	fire.enabled = false
	attack.add_child(fire)
	room_root.add_child(attack)
	_fill_room(rows, terrain, fire, markers, attack)
	room_root.add_child(_build_exits(room))
	_set_owner_recursive(room_root, room_root)
	return room_root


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
