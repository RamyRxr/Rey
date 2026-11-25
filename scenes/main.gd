extends Node2D
## The entry scene for now: Rey's Home with the box player standing in for Rey. Walking into a
## room's exit fades to the room it leads to. Every scene that shows rooms needs their glow
## (RoomArt.make_glow()); a vignette darkens the screen's edges
## in the rooms that aren't cut from a painting.

const START_ROOM: String = "res://scenes/rooms/reys_home.tscn"
const PLAYER_SCENE: PackedScene = preload("res://scenes/player/box_player.tscn")
const VIGNETTE_SHADER: Shader = preload("res://assets/shaders/vignette.gdshader")
const START_MARKER: String = "Markers/PlayerStart"
const OVERLAY_LAYER: int = 10
const FADE_TIME: float = 0.3
const DEFAULT_LIMITS: Rect2i = Rect2i(0, 0, 1920, 1080)

var _room: Node2D
var _player: CharacterBody2D
var _fade: ColorRect
var _fade_tween: Tween
var _vignette: ColorRect
var _is_switching: bool = false


func _ready() -> void:
	add_child(RoomArt.make_glow())
	_add_overlay()
	_player = PLAYER_SCENE.instantiate() as CharacterBody2D
	add_child(_player)
	_enter_room(START_ROOM, null)


## Swaps in the room at path, with Rey at arrival (room pixels) or at its start marker.
func _enter_room(path: String, arrival: Variant) -> void:
	var packed: PackedScene = load(path) as PackedScene
	if packed == null:
		push_error("Could not load the room %s" % path)
		return
	if _room != null:
		remove_child(_room)
		_room.queue_free()
	_room = packed.instantiate() as Node2D
	add_child(_room)
	move_child(_room, 0)
	_vignette.visible = not bool(_room.get_meta("is_painted", false))  # A painting frames itself.
	_player.global_position = arrival if arrival is Vector2 else _start_position()
	_player.velocity = Vector2.ZERO
	_player.call("set_in_water", false)  # The last room's water is gone, whether or not it said so.
	_player.call("set_camera_limits", _room.get_meta("camera_limits", DEFAULT_LIMITS))
	var exits: Node = _room.get_node_or_null("Exits")
	if exits == null:
		return
	for exit: Node in exits.get_children():
		var area: Area2D = exit as Area2D
		if area != null:
			area.body_entered.connect(_on_exit_entered.bind(area))


func _start_position() -> Vector2:
	var marker: Node2D = _room.get_node_or_null(START_MARKER) as Node2D
	if marker == null:
		push_warning("%s has no %s; starting at its top-left" % [_room.name, START_MARKER])
		return Vector2.ZERO
	return marker.global_position


func _on_exit_entered(body: Node2D, exit: Area2D) -> void:
	if body != _player or _is_switching:
		return
	_is_switching = true
	await _fade_to(1.0)
	_enter_room(str(exit.get_meta("target_scene")), exit.get_meta("target_position"))
	_is_switching = false  # Before the fade in, or an exit he runs straight back into would ignore him.
	_fade_to(0.0)


## Fades the black cover to an opacity, stopping any fade already under way. Returns when it ends.
func _fade_to(opacity: float) -> void:
	if _fade_tween != null:
		_fade_tween.kill()
	_fade_tween = create_tween()
	_fade_tween.tween_property(_fade, "color:a", opacity, FADE_TIME)
	await _fade_tween.finished


func _add_overlay() -> void:
	var overlay: CanvasLayer = CanvasLayer.new()
	overlay.layer = OVERLAY_LAYER
	add_child(overlay)
	_vignette = ColorRect.new()
	_vignette.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_vignette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var look: ShaderMaterial = ShaderMaterial.new()
	look.shader = VIGNETTE_SHADER
	_vignette.material = look
	overlay.add_child(_vignette)
	_fade = ColorRect.new()
	_fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fade.color = Color(0.0, 0.0, 0.0, 0.0)
	overlay.add_child(_fade)
