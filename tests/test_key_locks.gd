extends "res://tests/game_test.gd"
## Kobo's key, the secret room key and their locks. The Main House Hall's trapdoor down to the vault
## takes Kobo's key, and has a second, silver lock that wants the secret room key too (the vault has
## no way back up but its secret door, which that key opens). Without its key each lock stays shut and
## says which key it wants; with it, it opens, an opened trapdoor stays open, and the key that opened
## it leaves the HUD. The Village Square's trapdoor down to the storage cellar has no lock: down takes
## Rey through it, keys or none.

const SQUARE: String = "village_square"
const CELLAR: String = "hidden_room"
const HALL: String = "main_house_hall"
const VAULT: String = "vault"
const SECRET: String = "secret_room"
const ON_SQUARE_TRAPDOOR: Vector2 = Vector2(38.5 * 48.0, 872.0)
const SQUARE_FLOOR: float = 912.0     ## The square's floor line: he walks over the trapdoor on it.
const THROUGH: int = 40               ## Frames for a door's fade, out and in.
const NEAR: float = 1.5               ## px: feet this close to a line stand on it.
const ON_HALL_PASSAGE: Vector2 = Vector2(2064.0, 900.0)   ## On the passage's floor, over the hall's trapdoor.
const PASSAGE_FLOOR: float = 1030.0   ## The passage's floor is above this (px).
const BY_SECRET_DOOR: Vector2 = Vector2(150.0, 760.0)
const HINT_WAIT: int = 80             ## Frames before a locked trapdoor can say so again (Trapdoor.HINT_PAUSE).
const KOBO_KEY: String = "has_kobo_key"
const SECRET_KEY: String = "has_secret_key"


func run() -> void:
	await _square_trapdoor()
	await _hall_trapdoor()
	await _secret_door()
	go(HALL, ON_HALL_PASSAGE)
	await frames(20)
	check(_trapdoor(HALL) != null and _trapdoor(HALL).is_open, "back in the hall, its trapdoor is still open")


func _square_trapdoor() -> void:
	go(SQUARE, ON_SQUARE_TRAPDOOR)
	await frames(40)
	check(_trapdoor(SQUARE) == null and rey.is_on_floor() and absf(spot(SQUARE).y - SQUARE_FLOOR) < NEAR,
			"the square's trapdoor has no lock: it is open, and Rey stands over it on the floor line")
	await tap("down")
	await frames(THROUGH)
	check(current() == CELLAR and state() == &"Climb",
			"with no key, down takes him through it, onto the storage cellar's ladder (%s, %s)" % [current(), state()])


func _hall_trapdoor() -> void:
	go(HALL, ON_HALL_PASSAGE)
	await frames(60)
	check(rey.is_on_floor() and spot(HALL).y < PASSAGE_FLOOR, "Rey stands on the hall's passage, over its trapdoor")
	await tap("down")   # Locked: he drops through the passage's floor onto the trapdoor.
	await frames(48)
	await tap("down")
	await frames(18)
	check(not _trapdoor(HALL).is_open and current() == HALL and _says(room(HALL), str(Pickup.LOCKED_TEXTS[KOBO_KEY])),
			"without Kobo's key it stays shut and says Kobo carries it: he can't drop into the vault")
	check(_is_whole_in_view(room(HALL), str(Pickup.LOCKED_TEXTS[KOBO_KEY])),
			"...and by the hall's right wall that line is whole in the view")
	game.call("find_item", KOBO_KEY)
	await frames(HINT_WAIT)
	await tap("down")
	await frames(18)
	check(not _trapdoor(HALL).is_open and current() == HALL and _says(room(HALL), Trapdoor.SILVER_TEXT),
			"with Kobo's key alone it stays shut too: its second, silver lock wants the secret room key")
	check(_is_whole_in_view(room(HALL), Trapdoor.SILVER_TEXT), "...and that longer line is whole in the view too")
	game.call("find_item", SECRET_KEY)
	put(HALL, ON_HALL_PASSAGE)
	await frames(60)
	await tap("down")
	await frames(118)
	check(current() == VAULT, "with both keys, one press on the passage drops him into the vault (%s)" % current())
	var held: PackedStringArray = game.call("items_held")
	check(held == PackedStringArray([SECRET_KEY]), "Kobo's key has opened its lock: it leaves the HUD (%s)" % held)


func _secret_door() -> void:
	game.set(SECRET_KEY, false)   # As if he were here without it (the hall's trapdoor sees he isn't).
	go(VAULT, BY_SECRET_DOOR)
	await frames(30)
	await tap("up")
	await frames(48)
	check(current() == VAULT and _says(main, str(Pickup.LOCKED_TEXTS[SECRET_KEY])),
			"the secret door won't open without the secret room key, and says where it waits (%s)" % current())
	check(_is_whole_in_view(main, str(Pickup.LOCKED_TEXTS[SECRET_KEY])),
			"...and by the vault's left wall that line is whole in the view")
	game.set(SECRET_KEY, true)
	await tap("up")
	await frames(58)
	check(current() == SECRET, "with it Rey goes through into the secret room (%s)" % current())
	var held: PackedStringArray = game.call("items_held")
	check(held.is_empty(), "...and that key has opened its lock too: it leaves the HUD (%s)" % held)


## Whether a line with this text (FloatingText) shows among node's children.
func _says(node: Node, text: String) -> bool:
	return node.get_children().any(func(child: Node) -> bool: return child is Label and (child as Label).text == text)


## Whether the line with this text (FloatingText) among node's children is whole in the view.
func _is_whole_in_view(node: Node, text: String) -> bool:
	for child: Node in node.get_children():
		var line: Label = child as Label
		if line != null and line.text == text:
			var shown: Rect2 = line.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, line.size)
			return line.get_viewport_rect().encloses(shown)
	return false


func _trapdoor(key: String) -> Trapdoor:
	return find_in(key, func(node: Node) -> bool: return node is Trapdoor) as Trapdoor
