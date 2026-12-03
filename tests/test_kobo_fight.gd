extends "res://tests/game_test.gd"
## Kobo's fight in the Main House courtyard, from waking him to taking his key: the arena's walls, his
## blows, Rey's strikes, both phase changes, the hook, the leap and its shockwaves, his death and key.

const HOUSE: String = "main_house"
const FAR_AWAY: Vector2 = Vector2(500.0, 900.0)
const CLOSE: Vector2 = Vector2(1050.0, 900.0)
const BY_THE_LEFT_WALL: Vector2 = Vector2(260.0, 900.0)
const WALL_SLACK: float = 40.0   ## Rey stays at least this far inside the arena's wall (px).
const KOBO_SEED: int = 1

var kobo: Kobo
var rey_hits: int = 0


func run() -> void:
	go(HOUSE, FAR_AWAY)
	await frames(30)
	kobo = find_in(HOUSE, func(node: Node) -> bool: return node is Kobo) as Kobo
	check(kobo != null, "Kobo waits in the courtyard")
	if kobo == null:
		return
	(kobo.get("_rng") as RandomNumberGenerator).seed = KOBO_SEED   # The same fight every run.
	rey.health.damaged.connect(func(_amount: int) -> void: rey_hits += 1)
	check(kobo.phase == Kobo.Phase.WAITING, "he waits while Rey is far away")
	put(HOUSE, CLOSE)
	await frames(20)
	check(kobo.phase == Kobo.Phase.ONE, "he wakes when Rey comes close")
	check(main.get("_arena") != Vector2.ZERO, "the camera is shut in the arena")
	await _walls()
	await _blows()
	await _phases()
	await _death_and_key()


func _walls() -> void:
	put(HOUSE, BY_THE_LEFT_WALL)
	Input.action_press("move_left")
	await frames(50)
	Input.action_release("move_left")
	var wall: float = kobo.global_position.x + kobo.arena_from
	check(rey.global_position.x > wall + WALL_SLACK, "the arena's left wall holds Rey in")


func _blows() -> void:
	rey.health.max_health = 999   # He mustn't die while the test watches the blows.
	rey.health.refill()
	place(kobo.global_position + Vector2(-200.0, 0.0))
	rey_hits = 0
	await frames(240)
	check(rey_hits > 0, "standing by him, Rey gets hit (%d hits)" % rey_hits)
	_hold_kobo(10.0)
	for _frame: int in 120:   # Until Rey is back on his feet, able to strike.
		await frames(1)
		if state() == &"Idle":
			break
	var before: int = kobo.health.health
	place(kobo.global_position + Vector2(-150.0, 0.0))
	rey.face(1.0)
	await frames(2)
	await tap("attack")
	await frames(18)
	check(kobo.health.health < before, "Rey's strike hurts him (%d -> %d)" % [before, kobo.health.health])


func _phases() -> void:
	kobo.health.take_damage(kobo.health.health - kobo.phase_two_at)
	await frames(5)
	check(kobo.phase == Kobo.Phase.TWO, "phase two at %d health" % kobo.phase_two_at)
	await frames(115)
	_hold_kobo(0.0)
	place(kobo.global_position + Vector2(kobo.facing * 650.0, 0.0))
	rey_hits = 0
	kobo.call("_run", kobo.call("_move_steps", &"hook"))
	var has_hooked: bool = false
	for _frame: int in 90:
		await frames(1)
		has_hooked = has_hooked or _attacks(func(node: Node) -> bool: return node is KoboHook) > 0
	check(has_hooked, "he throws his hook")
	check(rey_hits > 0, "the hook catches Rey standing in its way")
	kobo.health.take_damage(kobo.health.health - kobo.phase_three_at)
	await frames(5)
	check(kobo.phase == Kobo.Phase.THREE, "phase three at %d health" % kobo.phase_three_at)
	await frames(115)
	_hold_kobo(0.0)
	place(kobo.global_position + Vector2(kobo.facing * 400.0, -300.0))
	var from: float = kobo.global_position.x
	kobo.call("_run", kobo.call("_move_steps", &"leap"))
	var waves: int = 0
	for _frame: int in 100:
		await frames(1)
		waves = maxi(waves, _attacks(func(node: Node) -> bool: return node is Shockwave))
	check(waves == 2, "his leap lands with two shockwaves")
	check(absf(kobo.global_position.x - from) > 100.0, "he leaps at Rey")


func _death_and_key() -> void:
	place(kobo.global_position + Vector2(-kobo.facing * 600.0, 0.0))
	kobo.health.take_damage(kobo.health.health)
	await frames(5)
	check(kobo.phase == Kobo.Phase.DEAD, "he dies at 0 health")
	await frames(115)
	var key: KoboKey = find_in(HOUSE, func(node: Node) -> bool: return node is KoboKey) as KoboKey
	check(key != null, "he drops his key")
	check(main.get("_arena") == Vector2.ZERO, "the arena opens")
	check(bool(game.get("is_kobo_defeated")), "GameState knows he is beaten")
	if key == null:
		return
	place(key.global_position + Vector2(0.0, 40.0))
	await frames(30)
	check(bool(game.get("has_kobo_key")), "Rey picks up the key")


## Stops whatever Kobo is doing, and has him rest for seconds before his next move.
func _hold_kobo(seconds: float) -> void:
	kobo.set("_steps", [] as Array)
	kobo.set("_step", null)
	kobo.set("_rest", seconds)
	(kobo.get("_attack") as HitboxComponent).set_on(false)   # As the end of a move would.
	kobo.hurtbox.is_invincible = false
	kobo.call("_set_body_height", 0.0)


func _attacks(test: Callable) -> int:
	var count: int = 0
	for node: Node in get_nodes_in_group(&"kobo_attacks"):
		if test.call(node):
			count += 1
	return count
