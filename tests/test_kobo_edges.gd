extends "res://tests/game_test.gd"
## Edge cases of Kobo's fight: only one room has him, Rey in the hall below doesn't wake him, the
## camera is let go if his room is unloaded mid-fight, his key pops up where he fell and waits there
## if Rey leaves it, and a beaten Kobo, and a taken key, stay gone.

const HOUSE: String = "main_house"
const HALL: String = "main_house_hall"
const VAULT: String = "vault"
const UNDER_THE_COURTYARD: Vector2 = Vector2(1150.0, 900.0)   ## In the hall, below where Kobo waits.
const CLOSE: Vector2 = Vector2(1050.0, 900.0)
const AT_THE_GATE: Vector2 = Vector2(300.0, 900.0)
const IN_THE_VAULT: Vector2 = Vector2(300.0, 900.0)
const KEY_HEIGHT: float = 200.0   ## The key pops up no higher than this above where he fell (px).
const KOBO_MARKER: NodePath = ^"AttackOnly/Kobo"


func run() -> void:
	var with_kobo: Array[String] = []
	var layout: Dictionary = main.get("_layout")
	for key: String in layout:
		var scene: Node = (load(str(layout[key]["scene"])) as PackedScene).instantiate()
		if scene.has_node(KOBO_MARKER):
			with_kobo.append(key)
		scene.free()
	check(with_kobo.size() == 1 and with_kobo[0] == HOUSE, "only the Main House has a Kobo (%s)" % [with_kobo])
	go(HALL, UNDER_THE_COURTYARD)
	await frames(40)
	var kobo: Kobo = _kobo()
	check(kobo != null and kobo.phase == Kobo.Phase.WAITING, "Rey in the hall below doesn't wake Kobo")
	go(HOUSE, CLOSE)
	await frames(30)
	check(_kobo().phase == Kobo.Phase.ONE, "the fight starts in the courtyard")
	go(VAULT, IN_THE_VAULT)
	await frames(10)
	check(not rooms().has(HOUSE), "(from the vault, the courtyard is unloaded)")
	check(main.get("_arena") == Vector2.ZERO, "the camera is let go when his room is freed")
	await _key_waits()


func _key_waits() -> void:
	go(HOUSE, AT_THE_GATE)
	await frames(10)
	var kobo: Kobo = _kobo()
	place(kobo.global_position + Vector2(-700.0, 0.0))
	kobo.call("_start_fight")
	kobo.health.take_damage(kobo.health.max_health)
	await frames(130)
	var key: KoboKey = _key()
	var floor_y: float = kobo.global_position.y
	check(key != null and key.global_position.y > floor_y - KEY_HEIGHT and key.global_position.y < floor_y,
			"the key pops up just above where he fell")
	check(key != null and absf(key.global_position.x - kobo.global_position.x) < 5.0, "...right where he fell")
	go(VAULT, IN_THE_VAULT)
	await frames(10)
	go(HOUSE, AT_THE_GATE)
	await frames(10)
	check(_kobo() == null, "a beaten Kobo doesn't come back")
	key = _key()
	check(key != null, "the key he dropped waits where he stood")
	if key == null:
		return
	place(key.global_position + Vector2(0.0, 60.0))
	await frames(60)
	check(bool(game.get("has_kobo_key")), "Rey picks it up")
	go(VAULT, IN_THE_VAULT)
	await frames(10)
	go(HOUSE, AT_THE_GATE)
	await frames(10)
	check(_key() == null, "once taken, the key is gone for good")


func _kobo() -> Kobo:
	return find_in(HOUSE, func(node: Node) -> bool: return node is Kobo) as Kobo


func _key() -> KoboKey:
	return find_in(HOUSE, func(node: Node) -> bool: return node is KoboKey) as KoboKey
