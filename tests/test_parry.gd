extends "res://tests/game_test.gd"
## Rey's parry (and clash), as in Hollow Knight: for a moment a barrier of the Blue Dagger's light
## blocks an attack that can be parried. A parried crossbow bolt flies back the way it came, and a
## parry fills the charge like a hit. A parry that blocks nothing leaves him open a moment. What can't
## be parried (a shockwave) still hurts. His strike meeting an enemy's swing clashes: both are thrown
## back, the enemy's blow cut short.

const LANE: String = "village_lane"
const START: Vector2 = Vector2(1500.0, 900.0)
const BOLT_FROM: float = 400.0     ## A bolt is shot at him from this far (px)...
const PARRY_WHEN: float = 120.0    ## ...and he parries when it is this near.
const CHEST: float = -84.0
const ATTACKER: String = "extends Node2D\nvar times_parried: int = 0\nfunc parried(_by: Node2D) -> void:\n\ttimes_parried += 1\n"
const SWING_AHEAD: float = 110.0


func run() -> void:
	go(LANE, START)
	await frames(20)
	rey.face(1.0)
	await _parry_a_bolt()
	await _miss()
	await _unparryable()
	await _clash()


func _parry_a_bolt() -> void:
	var health: int = rey.health.health
	var charge: int = rey.charge
	var bolt: CrossbowBolt = CrossbowBolt.new()
	bolt.heading = Vector2.LEFT
	main.add_child(bolt)
	bolt.global_position = rey.global_position + Vector2(BOLT_FROM, CHEST)
	while is_instance_valid(bolt) and bolt.global_position.x - rey.global_position.x > PARRY_WHEN:
		await frames(1)
	await tap("parry")
	await frames(20)
	check(rey.health.health == health, "a parry blocks a crossbow bolt (health %d -> %d)" % [health, rey.health.health])
	check(rey.charge == charge + rey.charge_per_hit, "...fills the charge like a hit (%d -> %d)" % [charge, rey.charge])
	check(is_instance_valid(bolt) and bolt.heading == Vector2.RIGHT and bolt.global_position.x > rey.global_position.x + PARRY_WHEN,
			"...and sends the bolt back the way it came")
	if is_instance_valid(bolt):
		bolt.queue_free()
	await frames(40)


func _miss() -> void:
	await tap("parry")   # Nothing to block.
	await frames(16)
	await tap("parry")
	await frames(1)
	var is_open: bool = state() != &"Parry"
	await frames(40)
	await tap("parry")
	await frames(1)
	check(is_open and state() == &"Parry", "a parry that blocks nothing leaves him unable to parry for a moment")
	await frames(30)


func _unparryable() -> void:
	var health: int = rey.health.health
	var wave: HitboxComponent = HitboxComponent.hurting_rey(Vector2(60.0, 60.0))   # Not something that can be parried.
	main.add_child(wave)
	wave.global_position = rey.global_position + Vector2(200.0, -30.0)
	await tap("parry")
	for _frame: int in 6:
		wave.global_position = rey.global_position + Vector2(0.0, -30.0)
		await frames(1)
	check(rey.health.health < health, "what can't be parried (a shockwave) still hurts (health %d -> %d)" % [health, rey.health.health])
	wave.queue_free()
	await frames(100)   # Past his time unhurtable.


func _clash() -> void:
	place(rey.global_position)
	rey.face(1.0)
	await frames(10)
	var script: GDScript = GDScript.new()
	script.source_code = ATTACKER
	script.reload()
	var attacker: Node2D = Node2D.new()
	attacker.set_script(script)
	main.add_child(attacker)
	attacker.global_position = rey.global_position + Vector2(SWING_AHEAD, CHEST)
	var swing: HitboxComponent = HitboxComponent.hurting_rey(Vector2(90.0, 60.0))
	swing.is_weapon = true
	attacker.add_child(swing)
	await frames(2)
	var health: int = rey.health.health
	await tap("attack")
	var pushed: float = 0.0
	for _frame: int in 12:
		await frames(1)
		pushed = minf(pushed, rey.velocity.x)
	check(int(attacker.get("times_parried")) == 1 and pushed < -rey.strike_recoil,
			"his strike meeting an enemy's swing clashes: both thrown back (pushed %d px/s)" % pushed)
	check(rey.health.health == health, "...and the swing doesn't hurt him")
	attacker.queue_free()
