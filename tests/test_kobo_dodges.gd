extends "res://tests/game_test.gd"
## Every one of Kobo's attacks can be dodged with a jump: for each, Rey stands in its way and jumps
## after every delay; enough delays must take no hit. Also: his roar can't be hurt and pushes Rey
## back, and striking him over and over up close makes him stomp (but never instead of a phase change).

const HOUSE: String = "main_house"
const JUMP_HELD: int = 30        ## Frames jump is held: a full jump.
const DELAYS: int = 60           ## Delays tried, in frames from the start of the move.
const FAIR_WINDOW: int = 6       ## At least this many delays must dodge it (a tenth of a second).
## Each move, and how far from Kobo Rey stands in its way.
const MOVES: Dictionary = {&"sweep": 200.0, &"charge": 700.0, &"hook": 450.0, &"stomp": 150.0}

var kobo: Kobo
var was_hit: bool = false


func run() -> void:
	go(HOUSE, Vector2(1050.0, 900.0))
	await frames(30)
	kobo = find_in(HOUSE, func(node: Node) -> bool: return node is Kobo) as Kobo
	rey.health.max_health = 999
	rey.health.refill()
	rey.hurtbox.hurt.connect(func(_from: HitboxComponent) -> void: was_hit = true)
	await _roar()
	await frames(110)
	for move: StringName in MOVES:
		var dodges: int = 0
		for delay: int in DELAYS:
			if await _jump_dodges(move, delay):
				dodges += 1
		check(dodges >= FAIR_WINDOW, "his %s can be jumped (%d of %d timings dodge it)" % [move, dodges, DELAYS])
	await _counter()


## The roar at a phase change: guarded, and pushing Rey back.
func _roar() -> void:
	await frames(90)   # The fight's first roar ends.
	_hold_kobo()
	place(kobo.global_position + Vector2(-150.0, 0.0))
	await frames(10)
	kobo.health.take_damage(kobo.health.health - kobo.phase_two_at)   # Phase two: he reels, then roars.
	await frames(30)
	var health: int = kobo.health.health
	kobo.hurtbox.receive_hit(rey.strike)
	check(kobo.health.health == health, "while he roars, Rey's strikes don't hurt him")
	await frames(20)
	check(absf(rey.global_position.x - kobo.global_position.x) > 250.0, "his roar pushes Rey back")


func _jump_dodges(move: StringName, delay: int) -> bool:
	_hold_kobo()
	kobo.global_position = kobo.get("_start")
	kobo.velocity = Vector2.ZERO
	place(kobo.global_position + Vector2(-float(MOVES[move]), 0.0))
	rey.set("_invincible_timer", 0.0)
	rey.hurtbox.is_invincible = false
	await frames(20)
	kobo.set("facing", -1.0)
	was_hit = false
	kobo.call("_run", kobo.call("_stomp") if move == &"stomp" else kobo.call("_move_steps", move))
	await frames(delay)
	Input.action_press("jump")
	for frame: int in 150:
		if frame == JUMP_HELD:
			Input.action_release("jump")
		await frames(1)
		if was_hit or (kobo.get("_step") == null and get_nodes_in_group(&"kobo_attacks").is_empty()):
			break
	release_all()
	_hold_kobo()
	call_group(&"kobo_attacks", &"queue_free")
	return not was_hit


## Four quick strikes up close: he stomps.
func _counter() -> void:
	_hold_kobo()
	kobo.set("_rest", 5.0)
	await frames(10)
	for _strike: int in kobo.COUNTER_HITS:
		kobo.hurtbox.receive_hit(rey.strike)
		await frames(5)
	var step: Object = kobo.get("_step") as Object
	check(step != null and step.get("animation") == &"leap_crouch", "four quick strikes up close make him stomp")
	_hold_kobo()
	kobo.set("_rest", 5.0)
	kobo.health.take_damage(kobo.health.health - (kobo.phase_three_at + 3))
	await frames(40)
	for _strike: int in kobo.COUNTER_HITS:   # The fourth quick hit is the one that ends phase two.
		kobo.hurtbox.receive_hit(rey.strike)
		await frames(5)
	step = kobo.get("_step") as Object
	check(kobo.phase == Kobo.Phase.THREE and step != null and step.get("animation") in [&"hurt", &"roar"],
			"a phase change isn't cut short by a stomp, even on the fourth quick hit")


## Stops whatever he is doing, and keeps him from starting a move of his own.
func _hold_kobo() -> void:
	kobo.set("_steps", [] as Array)
	kobo.set("_step", null)
	kobo.set("_rest", 99.0)
	(kobo.get("_attack") as HitboxComponent).set_on(false)   # As the end of a move would.
	kobo.hurtbox.is_invincible = false
	kobo.call("_set_body_height", 0.0)
