extends "res://tests/game_test.gd"
## The save point, thorns, dying and coming back, and the wall slide and wall jump.

const SQUARE: String = "village_square"
const EDGE: String = "elderwood_edge"
const SAFE_GROUND: Vector2 = Vector2(1150.0, 1150.0)   ## In the Elderwood Edge, on the ground by its thorn pit...
const THORNS: Vector2 = Vector2(1440.0, 1300.0)        ## ...and in the pit, above the thorns.
const BY_THE_WALL: Vector2 = Vector2(2728.0, 408.0)    ## In the air, by the Elderwood Edge's right wall.
const COMING_BACK: int = 160                           ## Frames to fade, come back and fade in.


func run() -> void:
	main.call("_enter", SQUARE, false)
	var save: Node2D = room(SQUARE).get_node("Markers/SavePoint") as Node2D
	place(save.global_position)
	await frames(10)
	check(str(game.get("respawn_room")) == SQUARE, "touching the save point makes it where he comes back")
	await _thorns()
	await _dying()
	await _wall_jump()


func _thorns() -> void:
	go(EDGE, SAFE_GROUND)
	await frames(35)
	var health: int = rey.health.health
	put(EDGE, THORNS)
	await frames(60)
	check(rey.health.health == health - 1, "thorns take a mask (%d -> %d)" % [health, rey.health.health])
	check(current() == EDGE and spot(EDGE).distance_to(SAFE_GROUND) < 200.0,
			"...and put him back on the ground he stood on (%s, at %s)" % [current(), spot(EDGE).round()])


func _dying() -> void:
	await frames(int(rey.invincible_time * 60.0))   # Until he can be hurt again.
	rey.health.take_damage(rey.health.health - 1)
	put(EDGE, THORNS)
	await frames(60)
	check(state() == &"Death", "thorns with 1 mask left kill him (%s)" % state())
	await frames(COMING_BACK)
	check(current() == SQUARE and rey.health.is_full(), "he comes back at the save point, healed (%s, health %d)"
			% [current(), rey.health.health])


func _wall_jump() -> void:
	game.set("has_wall_jump", true)
	go(EDGE, BY_THE_WALL)
	Input.action_press("move_right")
	var has_slid: bool = false
	var slide_speed: float = 0.0
	for _frame: int in 45:
		await frames(1)
		if state() == &"WallSlide":
			has_slid = true
			slide_speed = rey.velocity.y
	Input.action_release("move_right")
	check(has_slid and is_equal_approx(slide_speed, rey.wall_slide_speed),
			"pressing into a wall in the air, he slides down it at %d px/s" % slide_speed)
	await tap("jump", 4)
	await frames(6)
	check(rey.velocity.x < 0.0 and state() == &"Jump", "jump kicks him off it, away and up (%s, %s)" % [rey.velocity.round(), state()])
