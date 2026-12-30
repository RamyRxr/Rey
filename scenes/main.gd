extends Node2D
## The entry scene: the demo's rooms joined into one seamless world, with Rey (scenes/player/). The
## room he is in and its neighbours are loaded and placed where they are in the world, so he walks
## from one room into the next with no loading and no fade: the camera pans across, and the rooms'
## backgrounds crossfade as it does. Rooms further away are freed. Doors lead
## to rooms elsewhere in the world (a house's inside): pressing up or interact at one takes Rey
## through it, with a short fade (down at a trapdoor; up at a ladder's top, while he climbs it, and
## he may come out holding a ladder). Every scene that shows rooms needs their glow
## (RoomArt.make_glow()); a vignette darkens the screen's edges in the rooms that aren't cut from a
## painting. Rey comes back at the last save point he touched (or his start) when he dies; touching
## a save point heals him. The start screen, the pause menu and the end screen lie over all this
## (scenes/ui/game_screens.gd).
##
## scripts/tools/room_builder.gd writes the world's layout (LAYOUT) from docs/maps/rooms/world.json.

const LAYOUT: String = "res://scenes/rooms/world_layout.json"
const START_ROOM: String = "reys_home"
const PLAYER_SCENE: PackedScene = preload("res://scenes/player/player.tscn")
const HUD_SCENE: PackedScene = preload("res://scenes/ui/hud.tscn")
const KOBO_SCENE: PackedScene = preload("res://scenes/boss/kobo.tscn")
const KOBO_MARKER: String = "AttackOnly/Kobo"    ## Kobo waits here until he is beaten.
const LOCKED_ABOVE: float = 190.0     ## A locked door's line (Pickup.LOCKED_TEXTS) shows this far above Rey...
const LOCKED_PAUSE: int = 1200        ## ...and not again for this long (ms).
const SAVE_MARKER: String = "Markers/SavePoint"
const SAVE_REACH: float = 110.0       ## Rey this close to a save point rests at it (px).
const DEATH_FADE: float = 0.5         ## Seconds to fade out, and again in, when Rey comes back.
const GAME_STATE: NodePath = ^"/root/GameState"   ## Looked up, not named, so headless tools load this.
const VIGNETTE_SHADER: Shader = preload("res://assets/shaders/vignette.gdshader")
const START_MARKER: String = "Markers/PlayerStart"
const OVERLAY_LAYER: int = 10
const MUST_LOAD_REACH: float = 480.0  ## A neighbour this close (px) that isn't loaded yet is loaded at once.
const DOOR_PRESS: String = "up"       ## What takes Rey through a door, unless its "press" says otherwise...
const DOOR_INTERACT: String = "interact"   ## ...and this, at any door.
const DOOR_FADE: float = 0.18         ## Seconds to fade out, and again to fade in, going through a door.
const BACKGROUND_BAND: float = 600.0  ## Rooms side by side blend their backgrounds over this wide a band (px).

var _layout: Dictionary = {}   ## Room key -> {"scene": path, "rect": Rect2, "neighbours": Array}.
var _rooms: Dictionary = {}    ## Room key -> the room's node, for the rooms that are loaded.
var _loading: Dictionary = {}  ## Room key -> scene path, for the rooms loading in the background.
var _current: String = ""
var _player: Player
var _screens: GameScreens
var _vignette: ColorRect
var _door_fade: ColorRect
var _is_at_door: bool = false  ## True while Rey goes through a door.
var _arena: Vector2 = Vector2.ZERO   ## While a boss fight shuts Rey in: its walls (world px, x); else zero.
var _locked_shown_at: int = -LOCKED_PAUSE   ## When a locked door last said so (ms).


func _ready() -> void:
	add_child(RoomArt.make_glow())
	_add_overlay()
	_layout = _read_layout()
	if not _layout.has(START_ROOM):
		push_error("%s has no room %s: run scripts/tools/room_builder.gd" % [LAYOUT, START_ROOM])
		return
	_player = PLAYER_SCENE.instantiate() as Player
	add_child(_player)
	_player.died.connect(_on_player_died)
	var hud: CanvasLayer = HUD_SCENE.instantiate() as CanvasLayer
	add_child(hud)
	(hud.get_node("Bar") as Hud).watch(_player)
	var start: Node2D = _room(START_ROOM)
	if start != null:
		_player.global_position = _start_position(start)   # In place first: the camera starts on him.
	_enter(START_ROOM, false)
	_screens = GameScreens.make(_player, hud)
	add_child(_screens)   # The start screen opens over Rey's home.


## Quitting, or starting over: the rooms still loading are finished first, as a load cut short is an
## error, and one nobody takes stays in memory.
func _exit_tree() -> void:
	for path: String in _loading.values():
		ResourceLoader.load_threaded_get(path)
	_loading = {}


func _process(_delta: float) -> void:
	if _current.is_empty():
		return
	_finish_loading()
	var here: Vector2 = _player.global_position + Player.MIDDLE   # His middle says which room he is in.
	var door: Marker2D = _door_at(here) if not _is_at_door and _player.can_use_doors() else null
	if door != null and _is_door_pressed(door):
		if _is_locked(door):
			if Time.get_ticks_msec() - _locked_shown_at >= LOCKED_PAUSE:
				_locked_shown_at = Time.get_ticks_msec()
				FloatingText.pop(self, _player.global_position - Vector2(0.0, LOCKED_ABOVE),
						str(Pickup.LOCKED_TEXTS.get(str(door.get_meta("lock")), Pickup.LOCKED)))
		else:
			_go_through(door)
			return
	_load_close_neighbours(here)
	_check_save_point()
	var key: String = _room_at(here)
	if not key.is_empty() and key != _current:
		_enter(key, true)
	_fit_camera_to_sides()
	_blend_backgrounds()


## Makes key the current room: its neighbours start loading, rooms further away are freed, and the
## camera and backgrounds move over to it (gliding, or at once for the first room).
func _enter(key: String, is_glide: bool) -> void:
	var room: Node2D = _room(key)
	if room == null:  # Rey stays in the room he was in.
		return
	_current = key
	var neighbours: Array = _layout[key]["neighbours"]
	for other: String in neighbours:
		_request(other)
	for other: String in _rooms.keys():
		if other != key and not neighbours.has(other):
			(_rooms[other] as Node2D).queue_free()
			_rooms.erase(other)
	_player.set_camera_limits(Rect2i(_camera_limits(key)), is_glide)
	_vignette.visible = not bool(room.get_meta("is_painted", false))  # A painting frames itself.


## The camera may pan from the current room into the rooms beside it (its "sides"): its limits are
## all of them, as wide as they reach and as high as the current room.
func _camera_limits(key: String) -> Rect2:
	var limits: Rect2 = _layout[key]["rect"]
	for side: String in _layout[key].get("sides", []):
		if _layout.has(side):
			var other: Rect2 = _layout[side]["rect"]
			limits = Rect2(Vector2(minf(limits.position.x, other.position.x), limits.position.y),
					Vector2(maxf(limits.end.x, other.end.x) - minf(limits.position.x, other.position.x), limits.size.y))
	return limits


## While a room beside the current one is in view, the camera stays within both rooms' heights (when
## they leave room for a whole view), so it never shows below or above the shorter one.
func _fit_camera_to_sides() -> void:
	var limits: Rect2 = _camera_limits(_current)
	if _arena != Vector2.ZERO:   # Shut in for a fight: the camera stays inside the arena.
		_player.set_camera_limits(Rect2i(Rect2(_arena.x, limits.position.y, _arena.y - _arena.x, limits.size.y)), true)
		return
	var view: Rect2 = _player.camera.view_rect()
	for side: String in _layout[_current].get("sides", []):
		var other: Rect2 = _layout[side]["rect"]
		if other.position.x >= view.end.x or other.end.x <= view.position.x:
			continue
		var top: float = maxf(limits.position.y, other.position.y)
		var bottom: float = minf(limits.end.y, other.end.y)
		if bottom - top >= view.size.y:
			limits = Rect2(limits.position.x, top, limits.size.x, bottom - top)
	_player.set_camera_limits(Rect2i(limits), true)


## The backgrounds of the rooms in view (or within a band of it) show; the others are hidden. Rooms
## side by side are drawn left to right, each one's backgrounds starting at its own left edge with a
## soft band (RoomArt.set_background_bands), so they blend where the rooms meet.
func _blend_backgrounds() -> void:
	var view: Rect2 = _player.camera.view_rect().grow_individual(BACKGROUND_BAND, 0.0, BACKGROUND_BAND, 0.0)
	for key: String in _rooms_left_to_right():
		var art: RoomArt = (_rooms[key] as Node2D).get_node_or_null("Art") as RoomArt
		if art != null:
			art.set_background_alpha(1.0 if (_layout[key]["rect"] as Rect2).intersects(view) else 0.0)


func _rooms_left_to_right() -> Array[String]:
	var keys: Array[String] = []
	for key: String in _rooms.keys():
		keys.append(key)
	keys.sort_custom(func(a: String, b: String) -> bool:
		return (_layout[a]["rect"] as Rect2).position.x < (_layout[b]["rect"] as Rect2).position.x)
	return keys


## Draws rooms in the order they lie from left to right (under Rey), so a room's backgrounds cover
## those of the room left of it.
func _sort_rooms() -> void:
	var index: int = 0
	for key: String in _rooms_left_to_right():
		move_child(_rooms[key] as Node2D, index)
		index += 1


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
	EnemySpawner.add_enemies(room, key, _killed_enemies())
	_add_kobo(room)
	_add_trapdoor(room, key)
	_add_pickups(room)
	var art: RoomArt = room.get_node_or_null("Art") as RoomArt
	if art != null and key != _current:
		art.set_background_alpha(0.0)
	_rooms[key] = room
	_sort_rooms()   # Under the player, left to right.
	var rect: Rect2 = _layout[key]["rect"]
	var sides: Dictionary = {"left": "", "right": ""}
	for side: String in _layout[key].get("sides", []):
		if not _layout.has(side):
			continue
		var other: Rect2 = _layout[side]["rect"]
		if other.end.x <= rect.position.x + 1.0:
			sides["left"] = side
		elif other.position.x >= rect.end.x - 1.0:
			sides["right"] = side
	if art != null:
		art.set_background_bands(BACKGROUND_BAND, sides["left"] != "", sides["right"] != "",
				_share_forest(key, sides["left"]), _share_forest(key, sides["right"]))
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


## Rey must never reach (or see) a room that isn't there: a neighbour still loading is finished now
## when he is close to it, or when the camera, which pans into the rooms beside, nearly shows it.
func _load_close_neighbours(here: Vector2) -> void:
	var near_view: Rect2 = _player.camera.view_rect().grow(MUST_LOAD_REACH)
	var sides: Array = _layout[_current].get("sides", [])
	for key: String in _layout[_current]["neighbours"]:
		var rect: Rect2 = _layout[key]["rect"]
		var is_near: bool = rect.grow(MUST_LOAD_REACH).has_point(here) or (sides.has(key) and rect.intersects(near_view))
		if is_near and not _rooms.has(key):
			_room(key)


## Its press (world.json's "press": up, or down at a trapdoor) or interact, just now, from his feet; at
## a ladder's top ("from_ladder"), only while Rey holds on at the top of the ladder or chain.
func _is_door_pressed(door: Marker2D) -> bool:
	var is_from_ladder: bool = bool(door.get_meta("from_ladder", false))
	if not (_player.is_at_climb_top() if is_from_ladder else _player.is_steady_for_door()):
		return false
	var press: String = str(door.get_meta("press", DOOR_PRESS))
	return Input.is_action_just_pressed(press) or Input.is_action_just_pressed(DOOR_INTERACT)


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


## Fades out, moves Rey to where the door leads (holding the ladder there, if it says "onto_ladder")
## and that room's camera, and fades back in; he feels for the floor there as he moves again.
func _go_through(door: Marker2D) -> void:
	_is_at_door = true
	_player.shield_for_door()
	_player.set_physics_process(false)
	var target: String = str(door.get_meta("target"))
	var arrival: Vector2 = (_layout[target]["rect"] as Rect2).position + (door.get_meta("target_position") as Vector2)
	var is_onto_ladder: bool = bool(door.get_meta("onto_ladder", false))
	var game: Node = get_node_or_null(GAME_STATE)
	if door.has_meta("lock") and game != null:
		game.call("use_key", str(door.get_meta("lock")))   # Its key has done its job: it leaves the HUD.
	var fade: Tween = create_tween()
	fade.tween_property(_door_fade, "color:a", 1.0, DOOR_FADE)
	fade.tween_callback(func() -> void:
		_player.arrive(arrival, is_onto_ladder)
		_enter(target, false))
	fade.tween_property(_door_fade, "color:a", 0.0, DOOR_FADE)
	fade.tween_callback(func() -> void:
		_player.feel_floor()
		_player.set_physics_process(true)
		_is_at_door = false)


## Whether two rooms show the same far forest (one's world.json "background_from" is the other).
func _share_forest(key: String, other: String) -> bool:
	if other == "" or not _layout.has(other):
		return false
	return str(_layout[key].get("background_from", "")) == other or str(_layout[other].get("background_from", "")) == key


## The enemies Rey has killed, which stay dead until he dies.
func _killed_enemies() -> PackedStringArray:
	var game: Node = get_node_or_null(GAME_STATE)
	return game.get("killed_enemies") if game != null else PackedStringArray()


## Puts Kobo where he waits in the room (its Kobo marker). Once he is beaten, his key lies there
## instead, until Rey picks it up.
func _add_kobo(room: Node2D) -> void:
	var marker: Node2D = room.get_node_or_null(KOBO_MARKER) as Node2D
	if marker == null:
		return
	var game: Node = get_node_or_null(GAME_STATE)
	var at: Vector2 = room.to_local(marker.global_position)
	if game != null and bool(game.get("is_kobo_defeated")):
		if not bool(game.get("has_kobo_key")):
			var key: KoboKey = KoboKey.new()
			key.position = at
			room.add_child(key)
		return
	var kobo: Kobo = KOBO_SCENE.instantiate() as Kobo
	kobo.position = at
	room.add_child(kobo)
	kobo.fight_started.connect(func(left: float, right: float) -> void: _arena = Vector2(left, right))
	kobo.fight_ended.connect(_end_arena)
	kobo.tree_exiting.connect(_end_arena)   # His room freed mid-fight: the camera is let go too.


## Puts a floating Pickup at each of the room's item markers (Pickup.MARKERS) whose item Rey hasn't
## taken yet.
func _add_pickups(room: Node2D) -> void:
	var markers: Node = room.get_node_or_null("Markers")
	if markers == null:
		return
	var game: Node = get_node_or_null(GAME_STATE)
	for marker: Node in markers.get_children():
		var item: Variant = Pickup.MARKERS.get(str(marker.name))
		if item != null and not Pickup.is_found(item, game):
			room.add_child(Pickup.make(item, room.to_local((marker as Node2D).global_position)))


func _end_arena() -> void:
	_arena = Vector2.ZERO


## Makes the room's trapdoor cells (its grid's D) a Trapdoor, open if Rey opened it before.
func _add_trapdoor(room: Node2D, key: String) -> void:
	var terrain: TileMapLayer = room.get_node_or_null("Terrain") as TileMapLayer
	var cells: Array[Vector2i] = Trapdoor.find_cells(terrain) if terrain != null else ([] as Array[Vector2i])
	if cells.is_empty():
		return
	var game: Node = get_node_or_null(GAME_STATE)
	var opened_rooms: PackedStringArray = game.get("opened_trapdoors") if game != null else PackedStringArray()
	var trapdoor: Trapdoor = Trapdoor.new()
	room.add_child(trapdoor)
	trapdoor.setup(terrain, cells, key, _player, opened_rooms.has(key))


## A door with a "lock" (a GameState flag, from world.json) that isn't on yet.
func _is_locked(door: Marker2D) -> bool:
	var lock: String = str(door.get_meta("lock", ""))
	var game: Node = get_node_or_null(GAME_STATE)
	return not lock.is_empty() and game != null and not bool(game.get(lock))


## Rey near the current room's save point rests at it: it heals him and he comes back there.
func _check_save_point() -> void:
	var room: Node2D = _rooms.get(_current) as Node2D
	var save: Node2D = room.get_node_or_null(SAVE_MARKER) as Node2D if room != null else null
	if save == null or not _player.can_use_doors():
		return
	if _player.global_position.distance_to(save.global_position) > SAVE_REACH:
		return
	var game: Node = get_node_or_null(GAME_STATE)
	if game == null:
		return
	if str(game.get("respawn_room")) != _current or not _player.health.is_full():
		game.call("set_respawn", _current, save.global_position)
		_player.health.refill()


## Fades out, brings Rey back at the last save point (or his start), with every enemy back where
## it started, and fades in.
func _on_player_died() -> void:
	var game: Node = get_node_or_null(GAME_STATE)
	var saved_room: String = str(game.get("respawn_room")) if game != null else ""
	var room: String = saved_room if _layout.has(saved_room) else START_ROOM
	var fade: Tween = create_tween()
	fade.tween_property(_door_fade, "color:a", 1.0, DEATH_FADE)
	fade.tween_callback(func() -> void:
		if game != null:
			game.set("killed_enemies", PackedStringArray())   # Every enemy comes back.
		_enter(room, false)
		for key: String in _rooms:
			EnemySpawner.respawn(_rooms[key], key, _killed_enemies())
		var at: Vector2 = game.get("respawn_position") if room == saved_room else _start_position(_rooms[room])
		_player.respawn(at))
	fade.tween_property(_door_fade, "color:a", 0.0, DEATH_FADE)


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
		layout[key] = {"scene": str(room["scene"]), "neighbours": room["neighbours"], "sides": room.get("sides", []),
				"rect": Rect2(float(rect[0]), float(rect[1]), float(rect[2]), float(rect[3])),
				"background_from": str(room.get("background_from", ""))}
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
