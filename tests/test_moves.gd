extends "res://tests/game_test.gd"
## Rey's moves in Village Lane: the dash on the ground and in the air (once a jump), the combo on a
## practice dummy (put there by the test) filling the Blue Dagger's charge, healing, and the pogo
## off the dummy.

const LANE: String = "village_lane"
const START: Vector2 = Vector2(300.0, 900.0)
const GROUND_DASH: float = 200.0   ## A dash goes at least this far (px)...
const ONE_AIR_DASH: float = 450.0  ## ...and in one jump never as far as two would.
const POGO_HEIGHT: float = 200.0   ## He falls onto the dummy from this high (feet over its foot, px).
const DUMMY_SCENE: PackedScene = preload("res://scenes/enemies/training_dummy.tscn")
const DUMMY_AT: Vector2 = Vector2(1272.0, 912.0)   ## On the lane's ground, clear of the villagers.


func run() -> void:
	go(LANE, START)
	await frames(20)
	await _ground_dash()
	await _air_dash()
	var dummy: Node2D = DUMMY_SCENE.instantiate() as Node2D
	dummy.position = DUMMY_AT
	room(LANE).add_child(dummy)
	await _combo(dummy)
	await _heal()
	await _pogo(dummy)


func _ground_dash() -> void:
	put(LANE, START)
	await frames(20)
	var from: float = rey.global_position.x
	await tap("roll")
	await frames(28)
	check(rey.global_position.x - from > GROUND_DASH, "a dash on the ground moves him %d px" % (rey.global_position.x - from))


func _air_dash() -> void:
	put(LANE, START)
	await frames(10)
	Input.action_press("jump")
	await frames(10)
	var from: float = rey.global_position.x
	await tap("roll")
	await frames(16)
	await tap("roll")   # A second dash in the same jump is refused.
	Input.action_release("jump")
	await frames(12)
	var moved: float = rey.global_position.x - from
	check(moved > GROUND_DASH and moved < ONE_AIR_DASH, "one air dash per jump (moved %d px)" % moved)


func _combo(dummy: Node2D) -> void:
	place(dummy.global_position + Vector2(-150.0, 0.0))
	rey.face(1.0)
	await frames(10)
	var before: int = rey.charge
	for _strike: int in 3:
		await tap("attack")
		await frames(13)
	await frames(30)
	check(rey.charge - before >= 3 * rey.charge_per_hit, "3 strikes on the dummy fill the charge (%d -> %d)" % [before, rey.charge])


func _heal() -> void:
	rey.health.take_damage(2)
	rey.set("charge", 2 * rey.heal_cost)
	var health: int = rey.health.health
	Input.action_press("heal")
	await frames(85)
	Input.action_release("heal")
	check(rey.health.health == health + 1 and rey.charge == rey.heal_cost,
			"holding heal 1.4 s heals 1 mask for 1 heal's charge (health %d, charge %d)" % [rey.health.health, rey.charge])


func _pogo(dummy: Node2D) -> void:
	place(dummy.global_position + Vector2(0.0, -POGO_HEIGHT))   # Under the ledge above the dummy.
	await frames(4)
	Input.action_press("down")
	await tap("attack")
	await frames(2)
	Input.action_release("down")
	var fastest_up: float = 0.0
	for _frame: int in 25:
		fastest_up = minf(fastest_up, rey.velocity.y)
		await frames(1)
	check(fastest_up < -rey.pogo_velocity * 0.5, "a down strike on the dummy bounces him up (%d px/s)" % fastest_up)
