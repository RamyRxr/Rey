extends "res://tests/game_test.gd"
## Climbing the storage cellar's ladder: he stops still at its top, jumps off it even with up held,
## doesn't climb from the square above while its trapdoor is shut, and dashes rather than climbs.

const CELLAR: String = "hidden_room"
const SQUARE: String = "village_square"
const LADDER_FOOT: Vector2 = Vector2(689.0, 860.0)
const BESIDE_LADDER: Vector2 = Vector2(500.0, 860.0)
const ON_TRAPDOOR: Vector2 = Vector2(1848.0, 912.0)
const STILL: float = 2.0   ## At the top he moves less than this (px) over a second.
const CLIMB_UP: int = 160  ## Frames to climb from the foot to the top (about 860 px, at 380 px/s).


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
	await tap("jump")
	await frames(3)
	check(state() != &"Climb", "jump with up held lets go of the ladder (%s)" % state())
	await frames(18)
	Input.action_release("up")
	await _not_through_the_trapdoor()
	await _dash_beats_climbing()


func _not_through_the_trapdoor() -> void:
	game.set("has_kobo_key", false)
	go(SQUARE, ON_TRAPDOOR)
	await frames(18)
	Input.action_press("up")
	await frames(40)
	Input.action_release("up")
	check(state() == &"Idle", "up on the square's shut trapdoor doesn't climb down to the ladder (%s)" % state())


func _dash_beats_climbing() -> void:
	go(CELLAR, BESIDE_LADDER)
	rey.face(1.0)
	await frames(13)
	Input.action_press("up")
	await tap("roll")
	check(state() == &"Dash", "dash with up held by the ladder dashes (%s)" % state())
	Input.action_release("up")
