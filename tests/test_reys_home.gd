extends "res://tests/game_test.gd"
## Rey's Home, painted at night: Rey starts in front of his door with his feet on the middle of the
## painted path (its pictures are drawn where they are: none is lifted), every platform on the
## painting (barrels, the swing's seat, the oak's branches) holds him, the dock ends in a wall at
## the lake, and holding right he walks out onto Village Lane's floor, then back onto his own path.

const HOME: String = "reys_home"
const LANE: String = "village_lane"
const MANIFEST: String = "res://assets/art/reys_home/layers.json"
const TILE: float = 48.0            ## px per tile (the ledges are listed in tiles).
const DOOR_LEFT: float = 865.0      ## Where his door is painted (px from the room's left)...
const DOOR_RIGHT: float = 927.0     ## ...to here.
const FLOOR_LINE: float = 816.0     ## The middle of the painted path (px from the room's top).
const LANE_FLOOR: float = 912.0     ## Village Lane's floor line.
const DOCK_END: float = 336.0       ## The wall at the end of the dock (px from the room's left)...
const HALF_WIDTH: float = 48.0      ## ...which stops Rey's middle this far from it...
const WALL_MARGIN: float = 4.0      ## ...give or take this much (px).
const LAYERS: Dictionary = {&"Sky": 0.86, &"Forest": 0.92, &"Gameplay": 1.0}   ## Layer: its scroll.
const SETTLE: int = 30              ## Frames to land.
const DOCK_WALK: int = 120          ## Frames walking left: enough to reach the dock's end from his door.
const DROP: float = 40.0            ## Rey is put this far (px) over a platform, and falls onto it.
const WALK: int = 60 * 6            ## Frames he may take to walk out of a room (it takes about 3 s).
const NEAR: float = 1.5             ## px: feet this close to a line stand on it.
const LEDGE_REACH: float = 24.0     ## px: on a sloping branch his feet rest up to this far above its middle.


func run() -> void:
	await frames(SETTLE)
	var start: Vector2 = spot(HOME)
	check(current() == HOME and rey.is_on_floor() and absf(start.y - FLOOR_LINE) < NEAR
			and start.x > DOOR_LEFT and start.x < DOOR_RIGHT,
			"Rey starts in front of his door, on the middle of the path (%s)" % start.round())
	_check_layers()
	await _check_ledges()
	put(HOME, Vector2(DOOR_LEFT, FLOOR_LINE - DROP))
	await _hold("move_left", func() -> bool: return false, DOCK_WALK)
	var stop: Vector2 = spot(HOME)
	check(rey.is_on_floor() and absf(stop.x - (DOCK_END + HALF_WIDTH)) < WALL_MARGIN
			and absf(stop.y - FLOOR_LINE) < NEAR,
			"the dock ends in a wall at the lake (he stops at %s)" % stop.round())
	await _hold("move_right", func() -> bool: return current() == LANE, WALK)
	await frames(SETTLE)
	check(current() == LANE and rey.is_on_floor() and absf(spot(LANE).y - LANE_FLOOR) < NEAR,
			"holding right, he walks out east onto Village Lane's floor")
	await _hold("move_left", func() -> bool: return current() == HOME, WALK)
	await frames(SETTLE)
	check(current() == HOME and rey.is_on_floor() and absf(spot(HOME).y - FLOOR_LINE) < NEAR,
			"...and back west onto his own path")


## Its three layers scroll as painted, and the one with the path is drawn where it is (not lifted).
func _check_layers() -> void:
	var is_right: bool = true
	for layer_name: StringName in LAYERS:
		var layer: Parallax2D = room(HOME).get_node_or_null(NodePath("Art/" + String(layer_name))) as Parallax2D
		is_right = is_right and layer != null and is_equal_approx(layer.scroll_scale.x, float(LAYERS[layer_name]))
	check(is_right, "its night painting is in three layers: sky, far forest and the room")
	var gameplay: Parallax2D = room(HOME).get_node("Art/Gameplay") as Parallax2D
	check(is_zero_approx(gameplay.global_position.y - room(HOME).global_position.y),
			"...and the room's layer isn't lifted: its path is on the floor line as painted")


## Every ledge in the room's layers.json holds him, dropped onto its middle.
func _check_ledges() -> void:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(MANIFEST))
	var ledges: Array = (parsed as Dictionary).get("ledges", []) if parsed is Dictionary else []
	var held: int = 0
	for ledge: Array in ledges:
		var middle: Vector2 = _middle(ledge)
		put(HOME, middle - Vector2(0.0, DROP))
		await frames(SETTLE)
		var feet: Vector2 = spot(HOME)
		if rey.is_on_floor() and feet.y < middle.y + NEAR and feet.y > middle.y - LEDGE_REACH:
			held += 1
		else:
			print("  the ledge at %s didn't hold him: he is at %s" % [middle.round(), feet.round()])
	check(not ledges.is_empty() and held == ledges.size(),
			"every platform on the painting holds him (%d of %d)" % [held, ledges.size()])


## The middle (px) of a ledge's middle stretch: a ledge is a list of [x, y] points in tiles.
func _middle(ledge: Array) -> Vector2:
	var index: int = floori((ledge.size() - 2) / 2.0)
	var from: Vector2 = Vector2(float(ledge[index][0]), float(ledge[index][1]))
	var to: Vector2 = Vector2(float(ledge[index + 1][0]), float(ledge[index + 1][1]))
	return (from + to) / 2.0 * TILE


## Holds an action until is_done says so, or for at most limit frames, then lets it go.
func _hold(action: String, is_done: Callable, limit: int) -> void:
	Input.action_press(action)
	for _frame: int in limit:
		await frames(1)
		if is_done.call():
			break
	Input.action_release(action)
