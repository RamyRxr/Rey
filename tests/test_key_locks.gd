extends "res://tests/game_test.gd"
## Kobo's key and its three locks: the Village Square's trapdoor down to the storage cellar, the Main
## House Hall's trapdoor down to the vault, and the vault's secret door. Without the key each stays
## shut and says so; with it each opens, and an opened trapdoor stays open.

const SQUARE: String = "village_square"
const CELLAR: String = "hidden_room"
const HALL: String = "main_house_hall"
const VAULT: String = "vault"
const SECRET: String = "secret_room"
const ON_SQUARE_TRAPDOOR: Vector2 = Vector2(38.5 * 48.0, 872.0)
const ON_HALL_PASSAGE: Vector2 = Vector2(2064.0, 900.0)   ## On the passage's floor, over the hall's trapdoor.
const PASSAGE_FLOOR: float = 1030.0                        ## The passage's floor is above this (px).
const BY_SECRET_DOOR: Vector2 = Vector2(150.0, 760.0)


func run() -> void:
	await _square_trapdoor()
	await _hall_trapdoor()
	await _secret_door()
	go(SQUARE, Vector2(200.0, 800.0))
	await frames(20)
	check(_trapdoor(SQUARE).is_open, "back in the square, its trapdoor is still open")


func _square_trapdoor() -> void:
	game.set("has_kobo_key", false)
	go(SQUARE, ON_SQUARE_TRAPDOOR)
	await frames(40)
	check(_trapdoor(SQUARE) != null and rey.is_on_floor(), "the square has a trapdoor, and Rey stands on it while it is shut")
	await tap("down")
	await frames(18)
	check(not _trapdoor(SQUARE).is_open, "without Kobo's key it stays shut")
	check(_labels(SQUARE) > 0, "...and says it is locked")
	game.set("has_kobo_key", true)
	await tap("down")
	await frames(18)
	check(_trapdoor(SQUARE).is_open, "with the key it opens")
	check((game.get("opened_trapdoors") as PackedStringArray).has(SQUARE), "GameState remembers it")
	await frames(100)
	check(current() == CELLAR, "Rey drops into the storage cellar (%s)" % current())


func _hall_trapdoor() -> void:
	game.set("has_kobo_key", false)
	go(HALL, ON_HALL_PASSAGE)
	await frames(60)
	check(rey.is_on_floor() and spot(HALL).y < PASSAGE_FLOOR, "Rey stands on the hall's passage, over its trapdoor")
	await tap("down")   # Locked: he drops through the passage's floor onto the trapdoor.
	await frames(48)
	await tap("down")
	await frames(18)
	check(not _trapdoor(HALL).is_open and current() == HALL, "without the key it stays shut: he can't drop into the vault")
	game.set("has_kobo_key", true)
	put(HALL, ON_HALL_PASSAGE)
	await frames(60)
	await tap("down")
	await frames(118)
	check(current() == VAULT, "with the key, one press on the passage drops him into the vault (%s)" % current())


func _secret_door() -> void:
	game.set("has_kobo_key", false)
	go(VAULT, BY_SECRET_DOOR)
	await frames(30)
	await tap("up")
	await frames(48)
	check(current() == VAULT, "the secret door won't open without the key")
	check(main.get_children().any(func(node: Node) -> bool: return node is Label), "...and says it is locked")
	game.set("has_kobo_key", true)
	await tap("up")
	await frames(58)
	check(current() == SECRET, "with the key Rey goes through into the secret room (%s)" % current())


func _trapdoor(key: String) -> Trapdoor:
	return find_in(key, func(node: Node) -> bool: return node is Trapdoor) as Trapdoor


func _labels(key: String) -> int:
	return room(key).get_children().filter(func(node: Node) -> bool: return node is Label).size()
