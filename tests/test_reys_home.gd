extends "res://tests/game_test.gd"
## Rey's Home, painted at night: Rey starts in front of his door with his feet on the middle of the
## painted path (the picture is drawn big enough that its top meets Village Lane's: the two rooms
## stand at the same height), every platform on the painting (barrels, the swing's seat, the oak's
## branches) holds him, the dock ends in a wall at the lake, and walking east (jumping onto the rock
## step at the start of Village Lane) he gets onto the Lane's floor, then back onto his own path.

const HOME: String = "reys_home"
const LANE: String = "village_lane"
const DOOR_LEFT: float = 970.0      ## Where his door is painted (px from the room's left)...
const DOOR_RIGHT: float = 1040.0    ## ...to here.
const FLOOR_LINE: float = 912.0     ## The middle of the painted path (px from the room's top).
const LANE_FLOOR: float = 912.0     ## Village Lane's floor line.
const PAST_THE_STEP: float = 300.0  ## Rey's middle this far into the Lane (px) is past its rock step.
const DOCK_END: float = 384.0       ## The wall at the end of the dock (px from the room's left): it stops
const WALL_MARGIN: float = 4.0      ## Rey's middle half his width from it, give or take this much (px).
const SETTLE: int = 30              ## Frames to land.
const DOCK_WALK: int = 120          ## Frames walking left: enough to reach the dock's end from his door.
const DROP: float = 40.0            ## Rey is put this far (px) over the path, and falls onto it.
const WALK: int = 60 * 6            ## Frames he may take to walk out of a room (it takes about 3 s).
const NEAR: float = 1.5             ## px: feet this close to a line stand on it.


func run() -> void:
	await frames(SETTLE)
	var start: Vector2 = spot(HOME)
	check(current() == HOME and rey.is_on_floor() and absf(start.y - FLOOR_LINE) < NEAR
			and start.x > DOOR_LEFT and start.x < DOOR_RIGHT,
			"Rey starts in front of his door, on the middle of the path (%s)" % start.round())
	check_night_layers(HOME)
	await check_ledges(HOME, "every platform on the painting holds him")
	put(HOME, Vector2(DOOR_LEFT, FLOOR_LINE - DROP))
	await hold("move_left", func() -> bool: return false, DOCK_WALK)
	var stop: Vector2 = spot(HOME)
	check(rey.is_on_floor() and absf(stop.x - (DOCK_END + REY_HALF_WIDTH)) < WALL_MARGIN
			and absf(stop.y - FLOOR_LINE) < NEAR,
			"the dock ends in a wall at the lake (he stops at %s)" % stop.round())
	await hold("move_right", func() -> bool: return current() == LANE and spot(LANE).x > PAST_THE_STEP,
			WALK, true)
	await frames(SETTLE)
	check(current() == LANE and rey.is_on_floor() and absf(spot(LANE).y - LANE_FLOOR) < NEAR,
			"walking east, over the rock step, he gets onto Village Lane's floor")
	await hold("move_left", func() -> bool: return current() == HOME and absf(spot(HOME).y - FLOOR_LINE) < NEAR,
			WALK, true)
	await frames(SETTLE)
	check(current() == HOME and rey.is_on_floor() and absf(spot(HOME).y - FLOOR_LINE) < NEAR,
			"...and back west onto his own path")

