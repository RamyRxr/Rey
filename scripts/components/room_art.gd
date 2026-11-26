class_name RoomArt
extends Node2D
## A room's painted layers: one Parallax2D per layer, each with its image (and its glow image).
##
## scripts/tools/room_builder.gd adds this node to every room that has art in assets/art/<room>/,
## rendered by blender/build_places.py. Each layer's image starts at the room's top-left when
## the camera's view does, wherever the room is placed in the world (alone in the game, or
## among the other rooms in the map explorer's demo world).
##
## The glow images are drawn brighter than white so they bloom: every scene that shows rooms needs
## the WorldEnvironment from make_glow(), or they show as flat white.

const GLOW_INTENSITY: float = 1.1
const GLOW_THRESHOLD: float = 1.0  ## Only what is brighter than white blooms: the boosted glow images.

var _fade: Tween


func _ready() -> void:
	_place_layers()


## Fades the layers that don't move with the gameplay (sky, forest...) in or out over some seconds.
## The game shows only the backgrounds of the room Rey is in: its neighbours' would overlap them.
func fade_backgrounds(is_shown: bool, seconds: float) -> void:
	if _fade != null:
		_fade.kill()
	_fade = create_tween().set_parallel()
	for layer: Parallax2D in _layers():
		if layer.scroll_scale == Vector2.ONE:
			continue
		if is_shown:
			layer.visible = true
		_fade.tween_property(layer, "modulate:a", 1.0 if is_shown else 0.0, seconds)
	if not is_shown:
		_fade.chain().tween_callback(set_backgrounds_visible.bind(false))


## Shows or hides the layers that don't move with the gameplay (sky, far, mid...). The map explorer
## hides them in the rooms the camera isn't in, so neighbouring rooms' backgrounds don't overlap.
func set_backgrounds_visible(is_shown: bool) -> void:
	for layer: Parallax2D in _layers():
		if layer.scroll_scale != Vector2.ONE:
			layer.visible = is_shown
			layer.modulate.a = 1.0 if is_shown else 0.0


## A WorldEnvironment that makes the glow images bloom (2D glow needs one that shows the canvas,
## with HDR 2D on in the project). Add one to each scene that shows rooms.
static func make_glow() -> WorldEnvironment:
	var environment: Environment = Environment.new()
	environment.background_mode = Environment.BG_CANVAS
	environment.glow_enabled = true
	environment.glow_intensity = GLOW_INTENSITY
	environment.glow_hdr_threshold = GLOW_THRESHOLD
	environment.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	var world: WorldEnvironment = WorldEnvironment.new()
	world.name = "Glow"
	world.environment = environment
	return world


## A Parallax2D sits at scroll_offset + camera_top_left * (1 - scroll), relative to this node. This
## offset puts each image's corner on the room's corner when the camera's top-left is there.
func _place_layers() -> void:
	for layer: Parallax2D in _layers():
		layer.scroll_offset = -global_position * (Vector2.ONE - layer.scroll_scale)


func _layers() -> Array[Parallax2D]:
	var layers: Array[Parallax2D] = []
	for child: Node in get_children():
		if child is Parallax2D:
			layers.append(child as Parallax2D)
	return layers
