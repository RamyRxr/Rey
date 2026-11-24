extends Node2D
## Map explorer: fly a camera through the demo map at exactly the player's view size.
##
## A development tool, not part of the game. Open scenes/tools/map_explorer.tscn and press F6.
## Places with painted layers (assets/art/) show them, with glow. Only the place the camera is in
## shows its backgrounds, so neighbouring places' skies don't overlap.
## Controls use the game's input actions:
## - move_left / move_right / up / down: move the camera (hold roll to go faster)
## - interact / heal: jump to the next / previous place
## - jump: switch between the player's view and the whole map
## - attack: show or hide the gray collision tiles
## - secondary: show or hide the text and Rey's ghost
## - mouse wheel: zoom
## - pause: quit

const MOVE_SPEED: float = 780.0  ## Pixels per second at the player's zoom.
const FAST_MULTIPLIER: float = 3.0
const PLAYER_VIEW_ZOOM: float = 1.0
const ZOOM_STEP: float = 1.15
const MIN_ZOOM: float = 0.05
const MAX_ZOOM: float = 3.0
const SMOOTHING_SPEED: float = 8.0
const BACKGROUND: Color = Color("#05070b")
const GHOST_SIZE: Vector2 = Vector2(96.0, 144.0)  ## Rey's hitbox, to judge scale.
const GHOST_COLOR: Color = Color(1.0, 1.0, 1.0, 0.55)
const GHOST_Z_INDEX: int = 100
const TITLE_FONT_SIZE: int = 32
const HELP_FONT_SIZE: int = 22
const TEXT_OUTLINE: int = 8
const HUD_MARGIN: float = 18.0
## Camera2D's own default limits: effectively none.
const NO_LIMITS: Rect2i = Rect2i(-10000000, -10000000, 20000000, 20000000)
const HELP_TEXT: String = "WASD/arrows move  Shift faster  E/Q next/previous place  Space whole map  J collision tiles  K hide this  wheel zoom  Esc quit"

var _rooms: Array[Node2D] = []
var _room_index: int = 0
var _world_rect: Rect2 = Rect2()
var _overview_zoom: float = PLAYER_VIEW_ZOOM
var _player_zoom: float = PLAYER_VIEW_ZOOM
var _return_position: Vector2 = Vector2.ZERO
var _is_overview: bool = false
var _is_terrain_shown: bool = false  ## The art reads better without the gray tiles.
var _limited_room: Node2D = null
var _camera: Camera2D
var _ghost: Polygon2D
var _title: Label
var _hud: CanvasLayer
var _is_clean: bool = false  ## Only the map: no text and no ghost.

@onready var _world: Node2D = $DemoWorld


func _ready() -> void:
	RenderingServer.set_default_clear_color(BACKGROUND)
	_collect_rooms()
	if _rooms.is_empty():
		push_error("The map explorer found no places in DemoWorld. Rebuild them with room_builder.gd.")
		return
	_world_rect = _compute_world_rect()
	_disable_world_camera()
	_camera = _create_camera()
	_ghost = _create_ghost()
	_title = _create_hud()
	_overview_zoom = _fit_zoom()
	_apply_terrain_visibility()
	add_child(RoomArt.make_glow())
	_jump_to_room(0)


func _process(delta: float) -> void:
	if _camera == null:
		return
	_move_camera(delta)
	_update_room_limits()
	_ghost.position = _camera.position
	_update_title()


func _unhandled_input(event: InputEvent) -> void:
	if _camera == null:
		return
	if event.is_action_pressed("interact"):
		_jump_to_room(_room_index + 1)
	elif event.is_action_pressed("heal"):
		_jump_to_room(_room_index - 1)
	elif event.is_action_pressed("jump"):
		_toggle_overview()
	elif event.is_action_pressed("attack"):
		_is_terrain_shown = not _is_terrain_shown
		_apply_terrain_visibility()
	elif event.is_action_pressed("secondary"):
		_is_clean = not _is_clean
		_hud.visible = not _is_clean
		_update_ghost()
	elif event.is_action_pressed("pause"):
		get_tree().quit()
	elif event is InputEventMouseButton:
		_zoom_with_wheel(event as InputEventMouseButton)


# --- Setup -----------------------------------------------------------------

func _collect_rooms() -> void:
	for child: Node in _world.get_children():
		if child is Node2D and child.has_meta("room_key") and child.has_meta("size_tiles") \
				and child.has_meta("camera_limits"):
			_rooms.append(child as Node2D)


## A place's area in world pixels, from the camera limits the room builder stores.
func _room_rect(room: Node2D) -> Rect2:
	var limits: Rect2i = room.get_meta("camera_limits")
	return Rect2(room.position, Vector2(limits.size))


## Pixels per design tile in a place (the room builder's tile size).
func _tile_size(room: Node2D) -> float:
	var size_tiles: Vector2i = room.get_meta("size_tiles")
	return _room_rect(room).size.x / float(size_tiles.x)


## The place that contains a point, or null between places.
func _room_at(point: Vector2) -> Node2D:
	for room: Node2D in _rooms:
		if _room_rect(room).has_point(point):
			return room
	return null


func _compute_world_rect() -> Rect2:
	var bounds: Rect2 = _room_rect(_rooms[0])
	for room: Node2D in _rooms:
		bounds = bounds.merge(_room_rect(room))
	return bounds


func _disable_world_camera() -> void:
	var overview: Camera2D = _world.get_node_or_null("OverviewCamera") as Camera2D
	if overview != null:
		overview.enabled = false


func _create_camera() -> Camera2D:
	var camera: Camera2D = Camera2D.new()
	camera.name = "ExplorerCamera"
	camera.position_smoothing_enabled = true
	camera.position_smoothing_speed = SMOOTHING_SPEED
	add_child(camera)
	camera.make_current()
	return camera


func _create_ghost() -> Polygon2D:
	var ghost: Polygon2D = Polygon2D.new()
	ghost.name = "ReyGhost"
	var half: Vector2 = GHOST_SIZE / 2.0
	ghost.polygon = PackedVector2Array([-half, Vector2(half.x, -half.y), half, Vector2(-half.x, half.y)])
	ghost.color = GHOST_COLOR
	ghost.z_index = GHOST_Z_INDEX
	add_child(ghost)
	return ghost


func _create_hud() -> Label:
	_hud = CanvasLayer.new()
	_hud.name = "Hud"
	add_child(_hud)
	var title: Label = _new_label(TITLE_FONT_SIZE)
	title.position = Vector2(HUD_MARGIN, HUD_MARGIN)
	_hud.add_child(title)
	var help: Label = _new_label(HELP_FONT_SIZE)
	help.text = HELP_TEXT
	help.anchor_top = 1.0
	help.anchor_bottom = 1.0
	help.offset_left = HUD_MARGIN
	help.offset_top = -HUD_MARGIN
	help.offset_bottom = -HUD_MARGIN
	help.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_hud.add_child(help)
	return title


func _new_label(font_size: int) -> Label:
	var label: Label = Label.new()
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_constant_override("outline_size", TEXT_OUTLINE)
	label.add_theme_color_override("font_outline_color", Color.BLACK)
	return label


func _fit_zoom() -> float:
	var view: Vector2 = get_viewport_rect().size
	return minf(view.x / _world_rect.size.x, view.y / _world_rect.size.y)


# --- Controls --------------------------------------------------------------

func _move_camera(delta: float) -> void:
	var direction: Vector2 = Input.get_vector("move_left", "move_right", "up", "down")
	if direction == Vector2.ZERO:
		return
	var boost: float = FAST_MULTIPLIER if Input.is_action_pressed("roll") else 1.0
	var step: Vector2 = direction * MOVE_SPEED * boost * delta / _camera.zoom.x
	var far_corner: Vector2 = _world_rect.end - Vector2.ONE
	_camera.position = (_camera.position + step).clamp(_world_rect.position, far_corner)


## Puts the camera on a place's player start, or else its centre.
func _jump_to_room(index: int) -> void:
	_room_index = posmod(index, _rooms.size())
	var room: Node2D = _rooms[_room_index]
	var spot: Vector2 = _room_rect(room).get_center()
	var start: Node2D = room.get_node_or_null("Markers/PlayerStart") as Node2D
	if start != null:
		spot = start.global_position
	if _is_overview:
		_toggle_overview()
	_camera.position = spot
	_camera.reset_smoothing()


func _toggle_overview() -> void:
	_is_overview = not _is_overview
	if _is_overview:
		_player_zoom = _camera.zoom.x
		_return_position = _camera.position
		_camera.zoom = Vector2(_overview_zoom, _overview_zoom)
		_camera.position = _world_rect.get_center()
		_set_limits(NO_LIMITS)
		_show_room_art(null)
	else:
		_camera.zoom = Vector2(_player_zoom, _player_zoom)
		_camera.position = _return_position
		_limited_room = null
	_camera.reset_smoothing()
	_update_ghost()


func _update_ghost() -> void:
	_ghost.visible = not _is_overview and not _is_clean


## Like the game camera, the view stops at the edges of the place the camera is in.
## Between places there are no limits, so the view follows the camera freely.
func _update_room_limits() -> void:
	if _is_overview:
		return
	var room: Node2D = _room_at(_camera.position)
	if room == _limited_room:
		return
	_limited_room = room
	_show_room_art(room)
	if room == null:
		_set_limits(NO_LIMITS)
	else:
		_set_limits(Rect2i(_room_rect(room)))
		_room_index = _rooms.find(room)


## Shows the backgrounds of one place (null: none) and hides the others'.
func _show_room_art(current: Node2D) -> void:
	for room: Node2D in _rooms:
		var art: RoomArt = room.get_node_or_null("Art") as RoomArt
		if art != null:
			art.set_backgrounds_visible(room == current)


func _set_limits(bounds: Rect2i) -> void:
	_camera.limit_left = bounds.position.x
	_camera.limit_top = bounds.position.y
	_camera.limit_right = bounds.end.x
	_camera.limit_bottom = bounds.end.y


func _apply_terrain_visibility() -> void:
	for room: Node2D in _rooms:
		var terrain: TileMapLayer = room.get_node_or_null("Terrain") as TileMapLayer
		if terrain != null:
			terrain.visible = _is_terrain_shown


func _zoom_with_wheel(event: InputEventMouseButton) -> void:
	if not event.pressed:
		return
	var factor: float = 1.0
	if event.button_index == MOUSE_BUTTON_WHEEL_UP:
		factor = ZOOM_STEP
	elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		factor = 1.0 / ZOOM_STEP
	var zoom: float = clampf(_camera.zoom.x * factor, MIN_ZOOM, MAX_ZOOM)
	_camera.zoom = Vector2(zoom, zoom)


# --- HUD -------------------------------------------------------------------

func _update_title() -> void:
	var view: String = "whole map" if _is_overview else "zoom %.2f" % _camera.zoom.x
	var room: Node2D = _room_at(_camera.position)
	if room == null:
		_title.text = "Between places   %s" % view
		return
	var tile: Vector2i = Vector2i(((_camera.position - room.position) / _tile_size(room)).floor())
	var place: String = str(room.get_meta("room_key")).capitalize()
	_title.text = "%s   tile %d, %d   %s" % [place, tile.x, tile.y, view]
