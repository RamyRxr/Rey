extends "res://tests/game_test.gd"
## Rey dies during Kobo's fight: the fight ends there, and starts over, whole, when he comes back.

const HOUSE: String = "main_house"
const CLOSE: Vector2 = Vector2(1050.0, 900.0)
const AT_THE_GATE: Vector2 = Vector2(400.0, 900.0)
const COMING_BACK: int = 120   ## Frames for Rey to fade and come back at the save point.

var kobo: Kobo


func run() -> void:
	go(HOUSE, CLOSE)
	await frames(30)
	kobo = _kobo()
	check(kobo != null and kobo.phase == Kobo.Phase.ONE, "the fight starts")
	if kobo == null:
		return
	kobo.health.take_damage(20)
	rey.died.connect(_on_rey_died)
	rey.came_back.connect(_on_rey_came_back)   # After Kobo's own handler, so his has run.
	rey.health.take_damage(rey.health.health)
	rey.call("_get_hurt", 1.0)       # As a blow would: hurt, then dying.
	await frames(COMING_BACK)
	go(HOUSE, AT_THE_GATE)
	await frames(10)
	kobo = _kobo()
	check(kobo != null and kobo.phase == Kobo.Phase.WAITING and kobo.health.is_full(), "back in the courtyard, Kobo waits, whole")
	put(HOUSE, CLOSE)
	await frames(30)
	check(kobo != null and kobo.phase == Kobo.Phase.ONE, "he wakes again when Rey comes close")


func _on_rey_died() -> void:
	check(kobo.phase == Kobo.Phase.TWO, "as Rey dies, the screen still clear, Kobo doesn't snap back to his place")


func _on_rey_came_back() -> void:
	check(kobo.phase == Kobo.Phase.WAITING, "Rey's death ends the fight")
	check(kobo.health.health == kobo.health.max_health, "Kobo is whole again (%d)" % kobo.health.health)
	check(main.get("_arena") == Vector2.ZERO, "the arena is open again")
	check(get_nodes_in_group(&"kobo_attacks").is_empty(), "no hooks or shockwaves are left")


func _kobo() -> Kobo:
	return find_in(HOUSE, func(node: Node) -> bool: return node is Kobo) as Kobo if room(HOUSE) != null else null
