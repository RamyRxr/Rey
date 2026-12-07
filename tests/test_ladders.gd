extends "res://tests/game_test.gd"
## Climbing the storage cellar's ladder: he stops still at its top (up in the square, out of its open
## trapdoor, his feet on the square's floor line), and jumps off it even with up held, onto the square's
## floor; over the trapdoor he walks on the square's floor, and down there takes him onto the ladder and
## down into the cellar; and by the ladder he dashes rather than climbs.

const CELLAR: String = "hidden_room"
const SQUARE: String = "village_square"
const LADDER_FOOT: Vector2 = Vector2(689.0, 860.0)
const BESIDE_LADDER: Vector2 = Vector2(500.0, 860.0)
const ON_TRAPDOOR: Vector2 = Vector2(1848.0, 912.0)
const SQUARE_FLOOR: float = 912.0   ## The square's floor line, across its open trapdoor.
const STILL: float = 2.0     ## At the top he moves less than this (px) over a second.
const CLIMB_UP: int = 180    ## Frames to climb from the foot to the top (about 1050 px, at 380 px/s).
const TOP_NEAR: float = 4.0  ## px: at the top, his feet are this close to the square's floor line.
const LAND: int = 60         ## Frames to land after jumping off the ladder.
const ONTO_LADDER: int = 12  ## Frames down is held over the trapdoor before he is on the ladder...
const CLIMB_DOWN: int = 90   ## ...and then until he is in the cellar.
const NEAR: float = 1.5      ## px: feet this close to a line stand on it.


func run() -> void:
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
	check(current() == SQUARE and absf(spot(SQUARE).y - SQUARE_FLOOR) < TOP_NEAR,
			"its top is in the square, out of the open trapdoor: his feet are on the square's floor line (%s at %s)"
			% [current(), spot(SQUARE).round() if current() == SQUARE else Vector2.ZERO])
	await tap("jump")
	await frames(3)
	check(state() != &"Climb", "jump with up held lets go of the ladder (%s)" % state())
	await frames(LAND)
	Input.action_release("up")
	check(current() == SQUARE and rey.is_on_floor() and absf(spot(SQUARE).y - SQUARE_FLOOR) < NEAR,
			"...and he lands on the square's floor, even with a tap of jump (%s)" % state())
	await _down_through_the_trapdoor()
	await _dash_beats_climbing()


## The square's trapdoor is open from the start (no key): he stands on the floor line over it, and
## down there takes him onto the ladder, and on down into the storage cellar.
func _down_through_the_trapdoor() -> void:
	game.set("has_kobo_key", false)
	go(SQUARE, ON_TRAPDOOR)
	await frames(18)
	check(state() == &"Idle" and rey.is_on_floor() and absf(spot(SQUARE).y - SQUARE_FLOOR) < NEAR,
			"over the square's open trapdoor he stands on its floor line (%s)" % state())
	Input.action_press("up")
	await frames(ONTO_LADDER)
	Input.action_release("up")
	check(state() == &"Idle", "up there doesn't take hold of the ladder's top: there is nowhere to climb (%s)" % state())
	Input.action_press("down")
	await frames(ONTO_LADDER)
	check(state() == &"Climb", "down there takes him onto the ladder (%s)" % state())
	await frames(CLIMB_DOWN)
	Input.action_release("down")
	check(current() == CELLAR, "...and holding down, down it into the storage cellar (%s)" % current())


func _dash_beats_climbing() -> void:
	go(CELLAR, BESIDE_LADDER)
	rey.face(1.0)
	await frames(13)
	Input.action_press("up")
	await tap("roll")
	check(state() == &"Dash", "dash with up held by the ladder dashes (%s)" % state())
	Input.action_release("up")
