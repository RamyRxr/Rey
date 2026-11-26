extends Node2D
## The entry scene: the demo's rooms joined into one seamless world, with the box player standing
## in for Rey. The room he is in and its neighbours are loaded and placed where they are in the
## world, so he walks from one room into the next with no loading and no fade. Rooms further away
## are freed. Doors lead to rooms elsewhere in the world (a house's inside): pressing up or interact
## at one takes Rey through it, with a short fade. Every scene that shows rooms needs their glow
## (RoomArt.make_glow()); a vignette darkens the screen's edges in the rooms that aren't cut from a
## painting.
##
## scripts/tools/room_builder.gd writes the world's layout (LAYOUT) from docs/maps/rooms/world.json.

const LAYOUT: String = "res://scenes/rooms/world_layout.json"
const START_ROOM: String = "reys_home"
const PLAYER_SCENE: PackedScene = preload("res://scenes/player/box_player.tscn")
const VIGNETTE_SHADER: Shader = preload("res://assets/shaders/vignette.gdshader")
const START_MARKER: String = "Markers/PlayerStart"
const OVERLAY_LAYER: int = 10
const BACKGROUND_FADE: float = 0.6   ## Seconds for a room's backgrounds to fade in or out.
const BODY_MIDDLE: Vector2 = Vector2(0.0, -72.0)  ## From Rey's feet: the point that says which room he is in.
const MUST_LOAD_REACH: float = 480.0  ## A neighbour this close (px) that isn't loaded yet is loaded at once.
const DOOR_ACTIONS: PackedStringArray = ["up", "interact"]
const DOOR_FADE: float = 0.18         ## Seconds to fade out, and again to fade in, going through a door.

var _layout: Dictionary = {}   ## Room key -> {"scene": path, "rect": Rect2, "neighbours": Array}.
var _rooms: Dictionary = {}    ## Room key -> the room's node, for the rooms that are loaded.
var _loading: Dictionary = {}  ## Room key -> scene path, for the rooms loading in the background.
var _current: String = ""
var _player: CharacterBody2D
var _vignette: ColorRect
var _door_fade: ColorRect
var _is_at_door: bool = false  ## True while Rey goes through a door.


func _ready() -> void:
	add_child(RoomArt.make_glow())
	_add_overlay()
	_layout = _read_layout()
	if not _layout.has(START_ROOM):
		push_error("%s has no room %s: run scripts/tools/room_builder.gd" % [LAYOUT, START_ROOM])
		return
	_player = PLAYER_SCENE.instantiate() as CharacterBody2D
	add_child(_player)
	_enter(START_ROOM, false)
	_player.global_position = _start_position(_rooms[START_ROOM])


func _process(_delta: float) -> void:
	if _current.is_empty():
		return
	_finish_loading()
	var here: Vector2 = _player.global_position + BODY_MIDDLE
	if not _is_at_door and _is_door_pressed():
		var door: Marker2D = _door_at(here)
		if door != null:
			_go_through(door)
			return
	_load_close_neighbours(here)
	var key: String = _room_at(here)
	if not key.is_empty() and key != _current:
		_enter(key, true)


## Makes key the current room: its neighbours start loading, rooms further away are freed, and the
## camera and backgrounds move over to it (gliding, or at once for the first room).
func _enter(key: String, is_glide: bool) -> void:
	var room: Node2D = _room(key)
	if room == null:  # Rey stays in the room he was in.
		return
	var before: String = _current
	_current = key
	var neighbours: Array = _layout[key]["neighbours"]
	for other: String in neighbours:
		_request(other)
	for other: String in _rooms.keys():
		if other != key and not neighbours.has(other):
			(_rooms[other] as Node2D).queue_free()
			_rooms.erase(other)
	_player.call("set_camera_limits", Rect2i(_layout[key]["rect"]), is_glide)
	_fade_art(before, false, is_glide)
	_fade_art(key, true, is_glide)
	_vignette.visible = not bool(room.get_meta("is_painted", false))  # A painting frames itself.


func _fade_art(key: String, is_shown: bool, is_glide: bool) -> void:
	var art: RoomArt = (_rooms[key] as Node2D).get_node_or_null("Art") as RoomArt if _rooms.has(key) else null
	if art == null:
		return
	if is_glide:
		art.fade_backgrounds(is_shown, BACKGROUND_FADE)
	else:
		art.set_backgrounds_visible(is_shown)


## The room's node, loaded now if it isn't yet.
func _room(key: String) -> Node2D:
	if _rooms.has(key):
		return _rooms[key]
	var path: String = str(_layout[key]["scene"])
	var scene: PackedScene
	if _loading.has(key):
		scene = ResourceLoader.load_threaded_get(path) as PackedScene
		_loading.erase(key)
	else:
		scene = load(path) as PackedScene
	return _place(key, scene)


func _place(key: String, scene: PackedScene) -> Node2D:
	if scene == null:
		push_error("Could not load the room %s" % _layout[key]["scene"])
		return null
	var room: Node2D = scene.instantiate() as Node2D
	room.position = (_layout[key]["rect"] as Rect2).position  # Before it enters the tree: its art places itself then.
	add_child(room)
	move_child(room, 0)  # Under the player.
	var art: RoomArt = room.get_node_or_null("Art") as RoomArt
	if art != null and key != _current:
		art.set_backgrounds_visible(false)
	_rooms[key] = room
	return room


## Starts loading a room in the background.
func _request(key: String) -> void:
	if _rooms.has(key) or _loading.has(key):
		return
	var path: String = str(_layout[key]["scene"])
	if ResourceLoader.load_threaded_request(path) == OK:
		_loading[key] = path
	else:
		_room(key)


func _finish_loading() -> void:
	var wanted: Array = _layout[_current]["neighbours"]
	for key: String in _loading.keys():
		var status: ResourceLoader.ThreadLoadStatus = ResourceLoader.load_threaded_get_status(_loading[key])
		if status != ResourceLoader.THREAD_LOAD_LOADED and status != ResourceLoader.THREAD_LOAD_FAILED:
			continue
		if key == _current or wanted.has(key):
			_room(key)
		else:  # Rey has moved on since it was asked for.
			ResourceLoader.load_threaded_get(_loading[key])
			_loading.erase(key)


## Rey must never reach a room that isn't there: a close neighbour still loading is finished now.
func _load_close_neighbours(here: Vector2) -> void:
	for key: String in _layout[_current]["neighbours"]:
		if not _rooms.has(key) and (_layout[key]["rect"] as Rect2).grow(MUST_LOAD_REACH).has_point(here):
			_room(key)


func _is_door_pressed() -> bool:
	for action: String in DOOR_ACTIONS:
		if Input.is_action_just_pressed(action):
			return true
	return false


## The door of the current room Rey stands at, if any.
func _door_at(point: Vector2) -> Marker2D:
	var room: Node2D = _rooms.get(_current) as Node2D
	var doors: Node = room.get_node_or_null("Doors") if room != null else null
	if doors == null:
		return null
	for door: Marker2D in doors.get_children():
		var bounds: Rect2 = door.get_meta("rect")
		if bounds.has_point(point - room.global_position) and _layout.has(str(door.get_meta("target"))):
			return door
	return null


## Fades out, moves Rey to where the door leads and that room's camera, and fades back in.
func _go_through(door: Marker2D) -> void:
	_is_at_door = true
	_player.set_physics_process(false)
	var target: String = str(door.get_meta("target"))
	var arrival: Vector2 = (_layout[target]["rect"] as Rect2).position + (door.get_meta("target_position") as Vector2)
	var fade: Tween = create_tween()
	fade.tween_property(_door_fade, "color:a", 1.0, DOOR_FADE)
	fade.tween_callback(func() -> void:
		_player.velocity = Vector2.ZERO
		_player.global_position = arrival
		_enter(target, false))
	fade.tween_property(_door_fade, "color:a", 0.0, DOOR_FADE)
	fade.tween_callback(func() -> void:
		_player.set_physics_process(true)
		_is_at_door = false)


func _room_at(point: Vector2) -> String:
	if (_layout[_current]["rect"] as Rect2).has_point(point):
		return _current
	for key: String in _layout[_current]["neighbours"]:
		if (_layout[key]["rect"] as Rect2).has_point(point):
			return key
	return ""


func _read_layout() -> Dictionary:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT))
	if not parsed is Dictionary:
		push_error("Could not read %s: run scripts/tools/room_builder.gd" % LAYOUT)
		return {}
	var layout: Dictionary = {}
	for key: String in parsed:
		var room: Dictionary = parsed[key]
		var rect: Array = room["rect"]
		layout[key] = {"scene": str(room["scene"]), "neighbours": room["neighbours"],
				"rect": Rect2(float(rect[0]), float(rect[1]), float(rect[2]), float(rect[3]))}
	return layout


func _start_position(room: Node2D) -> Vector2:
	var marker: Node2D = room.get_node_or_null(START_MARKER) as Node2D
	if marker == null:
		push_warning("%s has no %s; starting at its top-left" % [room.name, START_MARKER])
		return room.global_position
	return marker.global_position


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
	_door_fade = ColorRect.new()
	_door_fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_door_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_door_fade.color = Color(0.0, 0.0, 0.0, 0.0)
	overlay.add_child(_door_fade)
