extends "res://tests/game_test.gd"
## The Elderwood's bugs: how many live in the Farmlands East (three moss beetles and a lantern moth),
## the walker bug's lunge and its shell (side strikes bounce off; a strike from above flips it onto
## its back, harmless and open), and the lantern moth's dive.

const FIELD: String = "farmlands_east"
const HOME: String = "reys_home"
const FIELD_START: Vector2 = Vector2(300.0, 872.0)   ## Over the Farmlands East's path, at its west end.
const HOME_START: Vector2 = Vector2(300.0, 776.0)    ## Over Rey's Home's path, far away.
const SIDE: float = 380.0   ## Rey starts this far from the enemy, across.
const CLIMB: int = 40       ## Frames the moth climbs back up after a dive, before it is killed.

var rey_hits: int = 0


func has_enemies() -> bool:
	return true


func run() -> void:
	rey.health.max_health = 999
	rey.health.refill()
	rey.health.damaged.connect(func(_amount: int) -> void: rey_hits += 1)
	go(FIELD, FIELD_START)
	await frames(10)
	check(_all(WalkerBug).size() == 3 and _all(LanternMoth).size() == 1, "the Farmlands East has 3 bugs and a moth")
	await _lunge()
	await _shell()
	await _fresh()
	await _moth()


func _lunge() -> void:
	var bug: WalkerBug = _only(WalkerBug) as WalkerBug
	await _beside(bug)
	rey_hits = 0
	var states: Array[StringName] = []
	for _frame: int in 300:
		await frames(1)
		if not states.has(bug.state):
			states.append(bug.state)
		if rey_hits > 0 and states.has(&"stuck"):
			break
	check(states.has(&"notice") and states.has(&"windup") and states.has(&"lunge") and states.has(&"stuck"),
			"it sees Rey, scuttles, winds up, lunges and sticks (%s)" % [states])
	check(rey_hits > 0, "its bite (or touching it) hurts Rey")


func _shell() -> void:
	var bug: WalkerBug = _all(WalkerBug)[0] as WalkerBug
	_calm(bug)
	bug.face(-1.0)
	place(bug.global_position + Vector2(-130.0, 0.0))
	await frames(2)
	rey.strike.direction = Vector2.RIGHT
	bug.hurtbox.receive_hit(rey.strike)
	await frames(3)
	bug.hurtbox.receive_hit(rey.strike)
	await frames(3)
	check(bug.state == &"guard", "two quick strikes: it pulls into its shell")
	check(bug.hurtbox.blocks(rey.strike), "in its shell, a strike from the side bounces off")
	place(bug.global_position + Vector2(-130.0, -200.0))   # High beside it, slashing across...
	rey.velocity = Vector2.ZERO
	await frames(1)
	check(bug.hurtbox.blocks(rey.strike), "...even a side slash from up high")
	place(bug.global_position + Vector2(0.0, -200.0))   # Above it, striking down: a pogo.
	rey.velocity = Vector2.ZERO
	rey.strike.direction = Vector2.DOWN
	await frames(1)
	var health: int = bug.health.health
	bug.hurtbox.receive_hit(rey.strike)
	await frames(2)
	check(bug.state == &"flipped" and bug.health.health < health, "a strike from above flips it onto its back")
	check(not bug._is_touch_harmful(), "flipped, it is harmless to touch")
	health = bug.health.health
	bug.hurtbox.receive_hit(rey.strike)
	check(bug.health.health < health and bug.state == &"flipped", "...and open to strikes, still on its back")


func _moth() -> void:
	var moth: LanternMoth = _only(LanternMoth) as LanternMoth
	place(moth.global_position + Vector2(-SIDE, 250.0))
	rey_hits = 0
	var states: Array[StringName] = []
	for _frame: int in 600:
		await frames(1)
		if not states.has(moth.state):
			states.append(moth.state)
		if rey_hits > 0 and states.has(&"rise"):
			break
	check(states.has(&"notice") and states.has(&"approach") and states.has(&"windup") and states.has(&"dive"),
			"the moth sees Rey, flies over, winds up and dives (%s)" % [states])
	check(rey_hits > 0, "its dive hurts Rey")
	await frames(CLIMB)   # Up from the ground it dived to.
	moth.health.take_damage(moth.health.health)
	var height: float = moth.global_position.y
	await frames(60)
	check(moth.state == &"dead" and moth.global_position.y > height, "dead, it falls")


## Puts Rey across from the enemy, on the side with more room.
func _beside(enemy: Enemy) -> void:
	var middle: float = room(FIELD).global_position.x + float(room(FIELD).get_meta("size_tiles").x) * 24.0
	var side: float = -1.0 if enemy.global_position.x > middle else 1.0
	place(enemy.global_position + Vector2(side * SIDE, -20.0))
	await frames(2)


func _calm(enemy: Enemy) -> void:
	enemy.stop_attack()
	enemy.velocity = Vector2.ZERO
	enemy.set("_state_time", 0.0)
	enemy.set("state", &"patrol")


## The field unloaded and loaded again: all its enemies back where they started.
func _fresh() -> void:
	go(HOME, HOME_START)
	await frames(10)
	go(FIELD, FIELD_START)
	await frames(10)


func _all(kind: Script) -> Array[Enemy]:
	var found: Array[Enemy] = []
	for child: Node in room(FIELD).get_children():
		if child is Enemy and is_instance_of(child, kind) and (child as Enemy).state != &"dead":
			found.append(child as Enemy)
	return found


## The field's first enemy of that kind; every other enemy there is taken away.
func _only(kind: Script) -> Enemy:
	var kept: Enemy = _all(kind)[0]
	for child: Node in room(FIELD).get_children():
		if child is Enemy and child != kept:
			child.queue_free()
	return kept
