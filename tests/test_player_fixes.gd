extends "res://tests/game_test.gd"
## Bugs found in Rey's moves, each checked so it stays fixed: a hit during a dash, dashing off a wall,
## the air dash coming back on landing mid-strike, and a fatal hit at the save point.

const SQUARE: String = "village_square"
const SECRET: String = "secret_room"
const SQUARE_FLOOR: Vector2 = Vector2(1500.0, 912.0)
const BY_THE_WALL: Vector2 = Vector2(1800.0, 300.0)   ## In the air, by the Secret Room's east wall.
const OPEN_GROUND: Vector2 = Vector2(1000.0, 864.0)   ## On the Secret Room's floor, the room clear above it.
const HIT_FROM: Vector2 = Vector2(80.0, -72.0)        ## A hit comes from this far right of his feet.
const DASH_OFF_WALL: float = -150.0                   ## Dashing off a wall takes him at least this far (px).


func run() -> void:
	await _hit_while_dashing()
	await _dash_off_wall()
	await _air_dash_back_on_landing()
	await _fatal_hit_at_save_point()


func _hit_while_dashing() -> void:
	go(SQUARE, SQUARE_FLOOR)
	rey.face(1.0)
	await frames(20)
	var shield: float = rey.dash_shield_time
	rey.dash_shield_time = 0.0   # A dash dodges blows (test_dash_dodge); this is one that lands, as thorns do.
	await tap("roll")
	_hit_from_the_right()
	await frames(2)
	rey.dash_shield_time = shield
	check(rey.velocity.x < 0.0, "hit from the right while dashing right, he is pushed left (%d px/s)" % rey.velocity.x)


func _dash_off_wall() -> void:
	game.set("has_wall_jump", true)
	rey.health.refill()
	await frames(40)
	go(SECRET, BY_THE_WALL)
	Input.action_press("move_right")
	await frames(38)
	var was_sliding: bool = state() == &"WallSlide"
	var from: float = rey.global_position.x
	await tap("roll")
	Input.action_release("move_right")
	await frames(13)
	var moved: float = rey.global_position.x - from
	check(was_sliding and moved < DASH_OFF_WALL, "a dash off a wall slide goes away from the wall (%d px)" % moved)


func _air_dash_back_on_landing() -> void:
	put(SECRET, OPEN_GROUND)
	await frames(30)
	Input.action_press("jump")
	await frames(8)
	await tap("roll")
	Input.action_release("jump")
	await frames(18)
	await tap("attack")
	await frames(58)
	check(rey.is_on_floor() and bool(rey.get("_has_air_dash")),
			"landing in the middle of a strike gives his air dash back (floor %s, %s)" % [rey.is_on_floor(), state()])


func _fatal_hit_at_save_point() -> void:
	main.call("_enter", SQUARE, false)
	place((room(SQUARE).get_node("Markers/SavePoint") as Node2D).global_position)
	await frames(18)
	rey.health.take_damage(rey.health.health - 1)
	_hit_from_the_right()
	await frames(40)
	check(state() == &"Death", "a fatal hit at the save point still kills him (%s)" % state())


func _hit_from_the_right() -> void:
	var hit: HitboxComponent = HitboxComponent.new()
	main.add_child(hit)
	hit.global_position = rey.global_position + HIT_FROM
	rey.hurtbox.receive_hit(hit)
	hit.queue_free()
