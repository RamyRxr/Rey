extends "res://tests/game_test.gd"
## Walking across each border between rooms side by side (world_layout.json's "sides"), both ways:
## Rey goes into the next room, and the camera doesn't jump. He walks straight through, except where
## a step stands by the border (STEPS): there he jumps onto it like a player, and starts on its top
## instead of inside it. And nothing stands over the floor there: falling past the border from high
## up, he crosses in the air (a wall in each room's edge stood there, and stopped his jumps).

const START_IN: float = 160.0     ## Rey starts this far (px) from the border...
const START_HEIGHT: float = 10.0   ## ...just above the floor line (the openings between rooms are at floor level).
const WALK: int = 70              ## Frames he walks: far enough to cross.
const SETTLE: int = 60
const SMOOTH: float = 80.0        ## The camera never moves more than this in a frame while he walks (px).
const STEPS: Dictionary = {"reys_home": "village_lane"}   ## Borders (left room: right room) with a step to jump.
const EDGE_IN: float = 1.0        ## px: his right side's last pixel is this far in from his edge.
const HIGH: float = 500.0         ## Falling past a border, he starts this far (px) over the floor line...
const BY_BORDER: float = 100.0    ## ...and this far from the border...
const OVER_FLOOR: float = 300.0   ## ...and crosses it at least this far over the floor line, in the air.
const FALL: int = 40              ## Frames he may take to cross.

var _view: Vector2          ## Where the camera looked the frame before...
var _biggest_step: float    ## ...and the most it has moved in one frame on this walk (px).


func run() -> void:
	game.set("is_kobo_defeated", true)   # Kobo's arena would hold Rey in the Main House.
	var layout: Dictionary = main.get("_layout")
	for left: String in layout:
		for right: String in layout[left].get("sides", []):
			var left_rect: Rect2 = layout[left]["rect"]
			var right_rect: Rect2 = layout[right]["rect"]
			if right_rect.position.x < left_rect.end.x - 1.0:
				continue   # Each border once, from its left room.
			var floor_y: float = minf(left_rect.end.y, right_rect.end.y) - left_rect.position.y - 192.0
			var can_jump: bool = str(STEPS.get(left, "")) == right
			await _cross(left, right, Vector2(left_rect.size.x - START_IN, floor_y - START_HEIGHT), "move_right", can_jump)
			await _cross(right, left, Vector2(START_IN, floor_y + left_rect.position.y - right_rect.position.y - START_HEIGHT),
					"move_left", can_jump)
			var right_floor: float = floor_y + left_rect.position.y - right_rect.position.y
			await _cross_in_air(left, right, Vector2(left_rect.size.x - BY_BORDER, floor_y - HIGH), "move_right", floor_y)
			await _cross_in_air(right, left, Vector2(BY_BORDER, right_floor - HIGH), "move_left", right_floor)


func _cross(from: String, to: String, at: Vector2, action: String, can_jump: bool) -> void:
	go(from, at)
	put(from, _above_ground(from, at))
	await frames(SETTLE)
	_view = rey.camera.get_screen_center_position()
	_biggest_step = 0.0
	await hold(action, _follow, WALK, can_jump)
	check(current() == to, "walking from %s, Rey crosses into %s (%s)" % [from, to, current()])
	check(_biggest_step < SMOOTH, "...and the camera follows smoothly (biggest step %d px)" % _biggest_step)


## Falling past the border from high over the floor (floor_y, px from the room's top), he crosses
## into the next room in the air.
func _cross_in_air(from: String, to: String, at: Vector2, action: String, floor_y: float) -> void:
	go(from, at)
	var floor_line: float = room(from).global_position.y + floor_y
	var height: float = -1.0   # How far over the floor line he crosses (px); -1: he doesn't.
	Input.action_press(action)
	for _frame: int in FALL:
		await frames(1)
		if current() == to:
			height = floor_line - rey.global_position.y
			break
	Input.action_release(action)
	check(height >= OVER_FLOOR, "falling from %s, he crosses into %s in the air, %d px over the floor" % [from, to, height])


## Called every frame of the walk: notes how far the camera moved since the frame before. Never
## done, so he walks the whole way.
func _follow() -> bool:
	var now: Vector2 = rey.camera.get_screen_center_position()
	_biggest_step = maxf(_biggest_step, now.distance_to(_view))
	_view = now
	return false


## A start point (px from the room's top-left) lifted out of the ground a tile at a time: where a
## step stands by the border, he starts on its top instead of inside it.
func _above_ground(key: String, at: Vector2) -> Vector2:
	var terrain: TileMapLayer = room(key).get_node("Terrain") as TileMapLayer
	var point: Vector2 = at
	while _is_in_ground(terrain, room(key).global_position + point):
		point.y -= TILE
	return point


## True if a terrain tile fills the cell at Rey's feet (world px), under his left side, middle or
## right side.
func _is_in_ground(terrain: TileMapLayer, feet: Vector2) -> bool:
	for x: float in [feet.x - REY_HALF_WIDTH, feet.x, feet.x + REY_HALF_WIDTH - EDGE_IN]:
		if terrain.get_cell_source_id(terrain.local_to_map(terrain.to_local(Vector2(x, feet.y)))) != -1:
			return true
	return false
