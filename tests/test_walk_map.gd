extends "res://tests/game_test.gd"
## The whole way through the demo's map can be walked: holding right from Rey's start, jumping only
## when he is blocked, he goes through every room side by side (Rey's Home, Village Lane, Village
## Square, Farmlands, Farmlands East, Main House with Kobo beaten, Elderwood Edge) to the end, never
## falling out of the world nor getting stuck.

const ROUTE: PackedStringArray = ["reys_home", "village_lane", "village_square", "farmlands", "farmlands_east",
		"main_house", "elderwood_edge"]
const LONGEST: int = 60 * 90       ## Frames he may take (it takes about 2000).
const BLOCKED: int = 12            ## Frames without moving across before he jumps...
const JUMP_HELD: int = 28          ## ...holding jump this long.
const GIVE_UP: int = 300           ## Frames without moving: he is stuck.
const FALL_MARGIN: float = 100.0   ## Below a room's bottom by this much (px), he has fallen out.
const END_MARGIN: float = 200.0    ## This close to the last room's right edge, he is through.


func run() -> void:
	game.set("is_kobo_defeated", true)   # Else Kobo's arena shuts the way, as it should.
	var layout: Dictionary = main.get("_layout")
	var visited: PackedStringArray = []
	var still: int = 0
	var jump_left: int = 0
	var last_x: float = rey.global_position.x
	var problem: String = ""
	Input.action_press("move_right")
	for _frame: int in LONGEST:
		await frames(1)
		var key: String = current()
		if not visited.has(key):
			visited.append(key)
		var rect: Rect2 = layout[key]["rect"]
		if rey.global_position.y > rect.end.y + FALL_MARGIN:
			problem = "fell out of %s at %s" % [key, spot(key).round()]
			break
		jump_left -= 1
		if jump_left == 0:
			Input.action_release("jump")
		still = still + 1 if absf(rey.global_position.x - last_x) < 0.5 else 0
		last_x = rey.global_position.x
		if still == BLOCKED and rey.is_on_floor():
			Input.action_press("jump")
			jump_left = JUMP_HELD
		if still > GIVE_UP:
			problem = "stuck in %s at %s" % [key, spot(key).round()]
			break
		if key == ROUTE[-1] and spot(key).x > rect.size.x - END_MARGIN:
			break
	release_all()
	check(problem.is_empty(), "he never falls out of the world or gets stuck %s" % problem)
	check(visited == ROUTE, "he walks through every room to the end of the map (%s)" % ", ".join(visited))
