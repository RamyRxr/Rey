extends "res://tests/game_test.gd"
## Rey's two throwing daggers (secondary): each flies out the way he faces, slows, and comes back to
## his hand on its own; with both out, secondary calls them back early. A dagger hits an enemy once
## going out and once coming back, fills no charge (only the Blue Dagger's own strikes do), and
## breaks a crossbow bolt. A shield turns one back, once. Coming back to life, or through a door, he
## has them both in hand again, and he can't throw while a door's fade hides him.

const LANE: String = "village_lane"
const START: Vector2 = Vector2(1500.0, 900.0)
const FAR: float = 300.0                ## A dagger flies out at least this far (px)...
const BACK_FRAMES: int = 120            ## ...and is back in his hand within this many frames.
const DUMMY_SCENE: PackedScene = preload("res://scenes/enemies/training_dummy.tscn")
const DUMMY_AHEAD: float = 200.0
const BOLT_AHEAD: float = 500.0
const HOUSE: String = "main_house"
const HALL: String = "main_house_hall"
const AT_THE_DOOR: Vector2 = Vector2(2832.0, 860.0)   ## In front of the painted door.
const DOOR_FRAMES: int = 56       ## Frames for a door's fade out and back in.


func run() -> void:
	go(LANE, START)
	await frames(20)
	await _out_and_back()
	await _call_back()
	await _hits_without_charge()
	await _breaks_a_bolt()
	await _shield_turns_it_once()
	await _gathered_on_respawn()
	await _through_a_door()


func _out_and_back() -> void:
	rey.face(1.0)
	await frames(2)
	var from: float = rey.global_position.x
	await tap("secondary")
	var dagger: Node2D = _flying()
	check(dagger != null and rey.daggers.in_hand() == 1, "secondary throws a dagger (%d left in his hand)" % rey.daggers.in_hand())
	var farthest: float = 0.0
	var back_after: int = -1
	for frame: int in BACK_FRAMES:
		await frames(1)
		if is_instance_valid(dagger):
			farthest = maxf(farthest, dagger.global_position.x - from)
		elif back_after < 0:
			back_after = frame
	check(farthest >= FAR, "...the way he faces, %d px out" % farthest)
	check(back_after >= 0 and rey.daggers.in_hand() == 2, "...and it comes back to his hand (after %d frames)" % back_after)


func _call_back() -> void:
	await tap("secondary")
	await frames(2)
	await tap("secondary")
	await frames(4)
	check(rey.daggers.in_hand() == 0, "he can throw both, and no more")
	await tap("secondary")   # Both out: calls them back.
	var back_after: int = -1
	for frame: int in BACK_FRAMES:
		await frames(1)
		if rey.daggers.in_hand() == 2:
			back_after = frame
			break
	check(back_after >= 0 and back_after < 30, "with both out, secondary calls them back (back after %d frames)" % back_after)


func _hits_without_charge() -> void:
	var dummy: Node2D = DUMMY_SCENE.instantiate() as Node2D
	room(LANE).add_child(dummy)
	dummy.global_position = rey.global_position + Vector2(DUMMY_AHEAD, 0.0)
	var hits: Array[int] = [0]
	(dummy.get_node("Hurtbox") as HurtboxComponent).hurt.connect(func(_from: HitboxComponent) -> void: hits[0] += 1)
	await frames(2)
	var charge: int = rey.charge
	await tap("secondary")
	for _frame: int in BACK_FRAMES:
		await frames(1)
	check(hits[0] == 2, "a dagger hits an enemy once going out and once coming back (%d hits)" % hits[0])
	check(rey.charge == charge, "...and fills no charge (%d -> %d)" % [charge, rey.charge])
	dummy.queue_free()


func _breaks_a_bolt() -> void:
	var bolt: CrossbowBolt = CrossbowBolt.new()
	bolt.heading = Vector2.LEFT
	main.add_child(bolt)
	bolt.global_position = rey.global_position + Vector2(BOLT_AHEAD, -84.0)
	await tap("secondary")
	for _frame: int in 30:
		await frames(1)
	check(not is_instance_valid(bolt) and rey.health.health == rey.health.max_health,
			"a dagger breaks a crossbow bolt before it reaches him")


func _shield_turns_it_once() -> void:
	await _both_in_hand()
	var dummy: Node2D = DUMMY_SCENE.instantiate() as Node2D
	room(LANE).add_child(dummy)
	dummy.global_position = rey.global_position + Vector2(DUMMY_AHEAD, 0.0)
	var hurtbox: HurtboxComponent = dummy.get_node("Hurtbox") as HurtboxComponent
	hurtbox.guard = func(_from: HitboxComponent) -> bool: return true   # A shield that blocks everything.
	var blocks: Array[int] = [0]
	hurtbox.blocked.connect(func(_from: HitboxComponent) -> void: blocks[0] += 1)
	await frames(2)
	await tap("secondary")
	await _both_in_hand()
	check(blocks[0] == 1 and rey.daggers.in_hand() == 2,
			"a shield turns a dagger back, blocking it once, not again as it leaves (%d blocks)" % blocks[0])
	dummy.queue_free()


func _gathered_on_respawn() -> void:
	await _both_in_hand()
	await tap("secondary")
	await frames(2)
	rey.respawn(rey.global_position)
	await frames(1)
	check(rey.daggers.in_hand() == 2 and _flying() == null, "coming back to life, he has both daggers in hand")


func _through_a_door() -> void:
	go(HOUSE, AT_THE_DOOR)
	await frames(40)
	rey.face(1.0)
	await tap("secondary")   # A dagger out...
	await tap("up")          # ...as he takes the door.
	for _frame: int in DOOR_FRAMES:   # Until he is in the hall, the fade not lifted yet.
		if current() == HALL:
			break
		await frames(1)
	check(current() == HALL and rey.daggers.in_hand() == 2 and _flying() == null,
			"through a door, his daggers come with him (%s, %d in hand)" % [current(), rey.daggers.in_hand()])
	var is_held: bool = not rey.is_physics_processing()
	await tap("secondary")
	check(is_held and rey.daggers.in_hand() == 2,
			"...and he can't throw while the fade hides him (%d in hand)" % rey.daggers.in_hand())
	await frames(DOOR_FRAMES)


## Waits until both daggers are back in his hand (or BACK_FRAMES go by).
func _both_in_hand() -> void:
	for _frame: int in BACK_FRAMES:
		if rey.daggers.in_hand() == DaggerThrower.COUNT:
			return
		await frames(1)


## The dagger in flight, if one is.
func _flying() -> Node2D:
	for child: Node in rey.get_parent().get_children():
		if child is ThrownDagger:
			return child
	return null
