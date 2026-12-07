extends "res://tests/game_test.gd"
## Kobo's key and its two locks: the Main House Hall's trapdoor down to the vault and the vault's
## secret door. Without the key each stays shut and says so; with it each opens, and an opened
## trapdoor stays open. The Village Square's trapdoor down to the storage cellar has no lock: it is
## open from the start, Rey walks over it, and down takes him in, key or none.

const SQUARE: String = "village_square"
const CELLAR: String = "hidden_room"
const HALL: String = "main_house_hall"
const VAULT: String = "vault"
const SECRET: String = "secret_room"
const ON_SQUARE_TRAPDOOR: Vector2 = Vector2(38.5 * 48.0, 872.0)
const SQUARE_FLOOR: float = 912.0                          ## The square's floor line: he walks over the trapdoor on it.
const DOWN_THE_LADDER: int = 90                            ## Frames down is held: onto the ladder, down into the cellar.
const NEAR: float = 1.5                                    ## px: feet this close to a line stand on it.
const ON_HALL_PASSAGE: Vector2 = Vector2(2064.0, 900.0)   ## On the passage's floor, over the hall's trapdoor.
const PASSAGE_FLOOR: float = 1030.0                        ## The passage's floor is above this (px).
const BY_SECRET_DOOR: Vector2 = Vector2(150.0, 760.0)


func run() -> void:
	await _square_trapdoor()
	await _hall_trapdoor()
	await _secret_door()
	go(HALL, ON_HALL_PASSAGE)
	await frames(20)
	check(_trapdoor(HALL) != null and _trapdoor(HALL).is_open, "back in the hall, its trapdoor is still open")


func _square_trapdoor() -> void:
	game.set("has_kobo_key", false)
	go(SQUARE, ON_SQUARE_TRAPDOOR)
	await frames(40)
	check(_trapdoor(SQUARE) == null and rey.is_on_floor() and absf(spot(SQUARE).y - SQUARE_FLOOR) < NEAR,
			"the square's trapdoor has no lock: it is open, and Rey stands over it on the floor line")
	Input.action_press("down")
	await frames(DOWN_THE_LADDER)
	Input.action_release("down")
	check(current() == CELLAR, "without Kobo's key, down takes him in, down the ladder into the storage cellar (%s)" % current())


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
