extends Node2D
## Art test: the Blender layers of one Deep Elderwood screen, stacked over the real room.
##
## A development tool, not part of the game. Open scenes/tools/art_test.tscn and press F6.
## The layers and their layers.json come from blender/build_deep_elderwood_test.py. Each layer
## scrolls at the parallax speed it was rendered for, starting from the test screen.
## Controls use the game's input actions:
## - move_left / move_right / up / down: pan a little, to feel the parallax
## - attack: show or hide the collision tiles and Rey's size
## - pause: quit
## Set the environment variable REY_ART_TEST_COLLISION=1 to start with the collision shown.

const LAYER_FOLDER: String = "res://assets/art/deep_elderwood/test/"
const MANIFEST_FILE: String = "layers.json"
const SCREEN_VALUES: int = 4  ## layers.json "screen": left, top, width, height.
const MARGIN_VALUES: int = 2  ## layers.json "margin": x, y.
const POINT_VALUES: int = 2   ## A layer's "top_left" and "size".
const COLLISION_ENV: String = "REY_ART_TEST_COLLISION"
const PAN_SPEED: float = 420.0  ## Pixels per second.
const BACK_Z: int = -30  ## Layers behind Rey are drawn from here up, in layers.json order.
const FRONT_Z: int = 30  ## Layers in front of Rey are drawn from here up.
const BACKGROUND: Color = Color("#05070b")
## Rey's hitbox, standing on top of the mound, to judge the art's scale.
const GHOST_SIZE: Vector2 = Vector2(96.0, 144.0)
const GHOST_FEET: Vector2 = Vector2(1320.0, 1728.0)
const GHOST_COLOR: Color = Color(1.0, 1.0, 1.0, 0.55)

## Glow images are drawn this much brighter than white, so the glow (bloom) picks them up.
@export var glow_boost: float = 1.8
@export var glow_intensity: float = 1.1
@export var glow_threshold: float = 1.0

var _camera_home: Vector2 = Vector2.ZERO
var _pan_limit: Vector2 = Vector2.ZERO
var _is_collision_shown: bool = false
var _ghost: Polygon2D
var _additive_material: CanvasItemMaterial

@onready var _room: Node2D = $DeepElderwood
@onready var _camera: Camera2D = $Camera


func _ready() -> void:
	RenderingServer.set_default_clear_color(BACKGROUND)
	_hide_concept()
	_ghost = _create_ghost()
	_is_collision_shown = OS.get_environment(COLLISION_ENV) == "1"
	_apply_collision_visibility()
	var manifest: Dictionary = _read_manifest()
	if manifest.is_empty():
		return
	_additive_material = CanvasItemMaterial.new()
	_additive_material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_place_camera(manifest)
	_add_glow()
	_add_layers(manifest)


func _process(delta: float) -> void:
	var direction: Vector2 = Input.get_vector("move_left", "move_right", "up", "down")
	if direction == Vector2.ZERO:
		return
	var target: Vector2 = _camera.position + direction * PAN_SPEED * delta
	_camera.position = target.clamp(_camera_home - _pan_limit, _camera_home + _pan_limit)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("attack"):
		_is_collision_shown = not _is_collision_shown
		_apply_collision_visibility()
	elif event.is_action_pressed("pause"):
		get_tree().quit()


func _read_manifest() -> Dictionary:
	var path: String = LAYER_FOLDER + MANIFEST_FILE
	if not FileAccess.file_exists(path):
		push_error("No %s. Render the layers with blender/build_deep_elderwood_test.py." % path)
		return {}
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not _is_valid_manifest(data):
		push_error("%s is not a layers file from the Blender build." % path)
		return {}
	return data as Dictionary


func _is_valid_manifest(data: Variant) -> bool:
	if not data is Dictionary:
		return false
	var manifest: Dictionary = data as Dictionary
	return _is_number_list(manifest.get("screen"), SCREEN_VALUES) \
			and _is_number_list(manifest.get("margin"), MARGIN_VALUES) and manifest.get("layers") is Array


func _is_valid_entry(entry: Variant) -> bool:
	if not entry is Dictionary:
		return false
	var layer: Dictionary = entry as Dictionary
	return layer.has_all(["name", "scroll", "color"]) and _is_number_list(layer.get("top_left"), POINT_VALUES)


func _is_number_list(value: Variant, length: int) -> bool:
	if not value is Array or (value as Array).size() != length:
		return false
	for item: Variant in value as Array:
		if not (item is float or item is int):
			return false
	return true


func _hide_concept() -> void:
	var concept: CanvasItem = _room.get_node_or_null("TempConceptReference") as CanvasItem
	if concept != null:
		concept.visible = false


func _create_ghost() -> Polygon2D:
	var ghost: Polygon2D = Polygon2D.new()
	ghost.name = "ReyGhost"
	ghost.polygon = PackedVector2Array([Vector2(-GHOST_SIZE.x / 2.0, -GHOST_SIZE.y),
			Vector2(GHOST_SIZE.x / 2.0, -GHOST_SIZE.y), Vector2(GHOST_SIZE.x / 2.0, 0.0),
			Vector2(-GHOST_SIZE.x / 2.0, 0.0)])
	ghost.position = GHOST_FEET
	ghost.color = GHOST_COLOR
	add_child(ghost)
	return ghost


func _apply_collision_visibility() -> void:
	var terrain: CanvasItem = _room.get_node_or_null("Terrain") as CanvasItem
	if terrain != null:
		terrain.visible = _is_collision_shown
	_ghost.visible = _is_collision_shown


## Starts on the test screen. Panning is limited to the margin the layers were rendered with
## (the art covers it), so the camera needs no room limits.
func _place_camera(manifest: Dictionary) -> void:
	var screen: Array = manifest["screen"]
	var margin: Array = manifest["margin"]
	_camera_home = Vector2(float(screen[0]), float(screen[1])) + Vector2(float(screen[2]), float(screen[3])) / 2.0
	_pan_limit = Vector2(float(margin[0]), float(margin[1]))
	_camera.position = _camera_home
	_camera.make_current()
	_camera.reset_smoothing()


## 2D glow needs a WorldEnvironment that shows the canvas, with HDR 2D on in the project.
func _add_glow() -> void:
	var environment: Environment = Environment.new()
	environment.background_mode = Environment.BG_CANVAS
	environment.glow_enabled = true
	environment.glow_intensity = glow_intensity
	environment.glow_hdr_threshold = glow_threshold
	environment.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	var world: WorldEnvironment = WorldEnvironment.new()
	world.name = "Glow"
	world.environment = environment
	add_child(world)


func _add_layers(manifest: Dictionary) -> void:
	var screen: Array = manifest["screen"]
	var test_top_left: Vector2 = Vector2(float(screen[0]), float(screen[1]))
	var back_count: int = 0
	var front_count: int = 0
	for entry: Variant in manifest["layers"]:
		if not _is_valid_entry(entry):
			push_warning("Skipping a malformed layer in %s: %s" % [MANIFEST_FILE, entry])
			continue
		var layer: Dictionary = entry as Dictionary
		var is_front: bool = bool(layer.get("front", false))
		var z: int = FRONT_Z + front_count if is_front else BACK_Z + back_count
		if is_front:
			front_count += 1
		else:
			back_count += 1
		add_child(_create_layer(layer, test_top_left, z))


func _create_layer(entry: Dictionary, test_top_left: Vector2, z: int) -> Parallax2D:
	var scroll: float = float(entry["scroll"])
	var corner: Array = entry["top_left"]
	var layer: Parallax2D = Parallax2D.new()
	layer.name = str(entry["name"]).to_pascal_case()
	layer.scroll_scale = Vector2(scroll, scroll)
	# A Parallax2D sits at scroll_offset + camera_top_left * (1 - scroll). This puts the image's
	# corner where Blender rendered it while the camera shows the test screen.
	layer.scroll_offset = Vector2(float(corner[0]), float(corner[1])) - test_top_left * (1.0 - scroll)
	layer.z_index = z
	var expected: Vector2 = _expected_size(entry)
	layer.add_child(_create_sprite(str(entry["color"]), bool(entry.get("additive", false)), 1.0, expected))
	if entry.has("glow"):
		layer.add_child(_create_sprite(str(entry["glow"]), true, glow_boost, expected))
	return layer


## The size layers.json gives the layer's images, or zero if it gives none.
func _expected_size(entry: Dictionary) -> Vector2:
	if not _is_number_list(entry.get("size"), POINT_VALUES):
		return Vector2.ZERO
	var size: Array = entry["size"]
	return Vector2(float(size[0]), float(size[1]))


func _create_sprite(file_name: String, is_additive: bool, brightness: float, expected: Vector2) -> Sprite2D:
	var sprite: Sprite2D = Sprite2D.new()
	sprite.name = file_name.get_basename().to_pascal_case()
	sprite.texture = load(LAYER_FOLDER + file_name) as Texture2D
	if sprite.texture == null:
		push_error("Could not load %s%s" % [LAYER_FOLDER, file_name])
	elif expected != Vector2.ZERO and sprite.texture.get_size() != expected:
		push_warning("%s is %s, but layers.json says %s: render the layers again." % [file_name,
				sprite.texture.get_size(), expected])
	sprite.centered = false
	sprite.self_modulate = Color(brightness, brightness, brightness)
	if is_additive:
		sprite.material = _additive_material
	return sprite
