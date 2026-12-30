extends "res://tests/game_test.gd"
## Climbing the storage cellar's ladder, which is only in the cellar now: holding up, he stops still at
## its top, under the square's trapdoor, and jump there lets go even with up held; a fresh press of up
## at its top takes him out of the trapdoor (a door, with a fade), standing on the square's floor
## beside it. The trapdoor is a closed wooden hatch on solid ground: no hole under it, and no way out
## at the square's bottom. Standing on it, up does nothing (no ladder comes up out of it), and down
## takes him through it, holding the ladder's top, from where he climbs down to the cellar's
## floor. Through the trapdoor either way, he is in the right state from his first frame there:
## standing on the square's floor, or holding the ladder even with down held. By the ladder he
## dashes rather than climbs.

const CELLAR: String = "hidden_room"
const SQUARE: String = "village_square"
const LADDER_FOOT: Vector2 = Vector2(689.0, 860.0)
const BESIDE_LADDER: Vector2 = Vector2(500.0, 860.0)
const LADDER_TOP: Vector2 = Vector2(700.3, 228.0)   ## His feet holding the ladder's top, in the cellar.
const ON_TRAPDOOR: Vector2 = Vector2(1848.0, 912.0)
const BESIDE_TRAPDOOR: Vector2 = Vector2(2016.0, 912.0)   ## Where he comes out, on the square's floor.
const SQUARE_FLOOR: float = 912.0   ## The square's floor line, across its trapdoor's hatch.
const HATCH_CELLS: Rect2i = Rect2i(37, 19, 4, 4)   ## The square's grid cells under the hatch: ground...
const GROUND: String = "solid"   ## ...of this kind (a "#" in its grid, room_builder.gd).
const CELLAR_FLOOR: float = 864.0
const STILL: float = 2.0     ## At the top he moves less than this (px) over a second.
const CLIMB_UP: int = 130    ## Frames to climb from the foot to the top (about 640 px, at 380 px/s).
const CLIMB_DOWN: int = 130  ## ...and back down.
const THROUGH: int = 40      ## Frames for a door's fade, out and in.
const AFTER: int = 20        ## Frames to watch him after a door's fade.
const TOP_NEAR: float = 7.0  ## px: his feet this close to where they are at the top (a frame's climb).
const NEAR: float = 1.5      ## px: feet this close to a line stand on it.


func run() -> void:
	await _up_and_still()
	await _out_at_the_top()
	_the_hatch_is_solid()
	await _down_through_the_trapdoor()
	await _held_down_through()
	await _dash_beats_climbing()


## Holding up, he climbs to the ladder's top and holds still there, in the cellar; jump lets go.
func _up_and_still() -> void:
	go(CELLAR, LADDER_FOOT)
	await frames(8)
	Input.action_press("up")
	await frames(CLIMB_UP)
	var highest: float = INF
	var lowest: float = -INF
	for _frame: int in 60:
		await frames(1)
		highest = minf(highest, rey.global_position.y)
		lowest = maxf(lowest, rey.global_position.y)
	check(state() == &"Climb" and lowest - highest < STILL, "holding up at the ladder's top, he stays still (%s, moved %d px)"
			% [state(), lowest - highest])
	check(current() == CELLAR and spot(CELLAR).distance_to(LADDER_TOP) < TOP_NEAR,
			"its top is in the cellar, under the trapdoor: holding up doesn't take him out (%s at %s)"
			% [current(), spot(CELLAR).round()])
	await tap("jump")
	await frames(3)
	Input.action_release("up")
	check(state() != &"Climb" and current() == CELLAR, "jump with up held lets go of the ladder (%s)" % state())
	await frames(60)


## At the top, a fresh press of up takes him out of the square's trapdoor, beside it.
func _out_at_the_top() -> void:
	go(CELLAR, LADDER_FOOT)
	await frames(8)
	Input.action_press("up")
	await frames(CLIMB_UP)
	Input.action_release("up")
	await frames(2)
	await tap("up")
	var seen: Array[StringName] = await states_in(SQUARE, THROUGH + AFTER)
	check(current() == SQUARE and state() == &"Idle" and rey.is_on_floor()
			and spot(SQUARE).distance_to(BESIDE_TRAPDOOR) < TOP_NEAR,
			"at its top, up takes him out of the square's trapdoor, standing beside it (%s, %s at %s)"
			% [current(), state(), spot(SQUARE).round() if current() == SQUARE else Vector2.ZERO])
	check(seen == [&"Idle"], "...standing from his first frame there, never falling (%s)" % [seen])


## The square's trapdoor is a closed wooden hatch: the ground under it is solid (its grid has no hole
## there) and no way out at the square's bottom leads down to the cellar. Only its door does, with down.
func _the_hatch_is_solid() -> void:
	go(SQUARE, ON_TRAPDOOR)
	var terrain: TileMapLayer = room(SQUARE).get_node("Terrain") as TileMapLayer
	var holes: Array[Vector2i] = []
	for column: int in range(HATCH_CELLS.position.x, HATCH_CELLS.end.x):
		for row: int in range(HATCH_CELLS.position.y, HATCH_CELLS.end.y):
			var data: TileData = terrain.get_cell_tile_data(Vector2i(column, row))
			if data == null or str(data.get_custom_data("kind")) != GROUND:
				holes.append(Vector2i(column, row))
	check(holes.is_empty(), "the ground under the square's hatch is solid, with no hole in it (%s)" % [holes])
	var ways_down: Array[String] = []
	for way: Node in room(SQUARE).get_node("Exits").get_children():
		if str(way.get_meta("target_scene", "")).get_file().get_basename() == CELLAR:
			ways_down.append(str(way.name))
	check(ways_down.is_empty(), "...and no way out at the square's bottom drops him into the cellar (%s)" % [ways_down])


## The square's trapdoor needs no key: he stands on its hatch, on the floor line; up there does
## nothing, and down takes him through it, holding the ladder's top.
func _down_through_the_trapdoor() -> void:
	go(SQUARE, ON_TRAPDOOR)
	await frames(18)
	check(state() == &"Idle" and rey.is_on_floor() and absf(spot(SQUARE).y - SQUARE_FLOOR) < NEAR,
			"on the square's trapdoor's hatch he stands on its floor line (%s)" % state())
	await tap("up")
	await frames(THROUGH)
	check(current() == SQUARE and state() == &"Idle", "up there does nothing: no ladder comes up out of it (%s, %s)"
			% [current(), state()])
	await tap("down")
	await frames(THROUGH)
	check(current() == CELLAR and state() == &"Climb" and spot(CELLAR).distance_to(LADDER_TOP) < TOP_NEAR,
			"down there takes him through it, holding the cellar ladder's top (%s, %s at %s)"
			% [current(), state(), spot(CELLAR).round() if current() == CELLAR else Vector2.ZERO])
	Input.action_press("down")
	await frames(CLIMB_DOWN)
	Input.action_release("down")
	check(state() != &"Climb" and rey.is_on_floor() and absf(spot(CELLAR).y - CELLAR_FLOOR) < NEAR,
			"...and holding down, he climbs down it onto the cellar's floor (%s)" % state())


## Holding down through the trapdoor, he holds the ladder from his first frame in the cellar, and
## climbs on down it: the square's floor he stood on isn't under him there.
func _held_down_through() -> void:
	go(SQUARE, ON_TRAPDOOR)
	await frames(18)
	Input.action_press("down")
	var seen: Array[StringName] = await states_in(CELLAR, THROUGH + AFTER)
	Input.action_release("down")
	check(seen == [&"Climb"], "holding down through the trapdoor, he holds the ladder from his first frame (%s)"
			% [seen])
	await frames(CLIMB_DOWN)


func _dash_beats_climbing() -> void:
	go(CELLAR, BESIDE_LADDER)
	rey.face(1.0)
	await frames(13)
	Input.action_press("up")
	await tap("roll")
	check(state() == &"Dash", "dash with up held by the ladder dashes (%s)" % state())
	Input.action_release("up")
