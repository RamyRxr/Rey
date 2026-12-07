extends "res://tests/game_test.gd"
## The things Rey picks up (Pickup) and the HUD's row of them, top right (HudItems). The secret room
## key floats on the Village Lane's lookout, by its tablet; touching it, Rey takes it (its name rises),
## and its plate pops into the row; a room he comes back to doesn't have it again. The map piece and
## the first Heart key float over the secret room's altar, and join the row in the order he takes
## them. A key that has opened its lock leaves the row, fading; Kobo's key is a Pickup too.

const LANE: String = "village_lane"
const SECRET: String = "secret_room"
const HOUSE: String = "main_house"
const LOOKOUT_FLOOR: float = 8.01 * TILE      ## The lookout's floor (px from the Lane's top)...
const LOOKOUT_SPAN: Vector2 = Vector2(32.25, 38.61) * TILE   ## ...from here to here (px from its left).
const KEY_HEIGHT: Vector2 = Vector2(50.0, 110.0)   ## The key floats this high over the lookout's floor (px).
const AWAY: Vector2 = Vector2(1500.0, 860.0)  ## Somewhere in the Main House's courtyard, far from the Lane.
const DROP: float = 4.0                       ## Rey is put this far (px) over a floor, and falls onto it.
const TAKE: int = 20                          ## Frames to take a thing he is put on.
const POPPING: int = 4                        ## Frames into a plate's pop: the row has laid itself out by now.
const FPS: float = 60.0                       ## The tests' frame rate (--fixed-fps).
const SECRET_KEY: String = "has_secret_key"
const MAP_PIECE: String = "has_map_piece"
const HEART_KEY: String = "has_heart_key"

var items: HudItems


func run() -> void:
	items = main.get_node("HUD/Items") as HudItems
	await _secret_key()
	await _altar()
	await _used_key()
	var kobo_key: KoboKey = KoboKey.new()
	check(kobo_key.item == Pickup.Item.KOBO_KEY, "Kobo's key is a Pickup too, with its own picture")
	kobo_key.free()


func _secret_key() -> void:
	go(LANE, Vector2(1000.0, 800.0))
	await frames(10)
	var key: Pickup = _pickup(LANE, Pickup.Item.SECRET_KEY)
	var height: float = LOOKOUT_FLOOR - key.position.y if key != null else 0.0
	check(key != null and key.position.x > LOOKOUT_SPAN.x and key.position.x < LOOKOUT_SPAN.y
			and height > KEY_HEIGHT.x and height < KEY_HEIGHT.y,
			"the secret room key floats on the Lane's lookout (%s)" % (key.position if key != null else Vector2.ZERO))
	check(items.shown_items().is_empty(), "the HUD's row is empty before Rey finds anything")
	put(LANE, Vector2(key.position.x if key != null else 0.0, LOOKOUT_FLOOR - DROP))
	await _until_found(SECRET_KEY)
	await frames(POPPING)
	check(bool(game.get(SECRET_KEY)) and not is_instance_valid(key), "standing by it on the lookout, Rey takes it")
	check(_says(room(LANE), Pickup.NAMES[Pickup.Item.SECRET_KEY]), "...and its name rises where it was")
	check(items.shown_items() == PackedStringArray([SECRET_KEY]), "its plate shows at the top right (%s)" % items.shown_items())
	var plate: Control = items.get_node_or_null("Row/SecretKey/" + HudItems.PLATE) as Control
	check(plate != null and plate.scale.x > 1.0, "...popping in big (%.2f)..." % (plate.scale.x if plate != null else 0.0))
	if plate == null:
		return
	await frames(ceili(HudItems.POP_SECONDS * FPS) + 2)
	var view: Vector2 = items.get_viewport_rect().size
	check(is_equal_approx(plate.scale.x, 1.0) and absf(plate.get_global_rect().end.x - (view.x - HudItems.MARGIN.x)) < 1.0
			and absf(plate.get_global_rect().position.y - HudItems.MARGIN.y) < 1.0,
			"...and settling in the top right corner (%s)" % plate.get_global_rect())
	go(HOUSE, AWAY)
	await frames(5)
	check(not rooms().has(LANE), "far from the Lane, its room is let go")
	go(LANE, Vector2(1000.0, 800.0))
	await frames(5)
	check(_pickup(LANE, Pickup.Item.SECRET_KEY) == null, "back in the Lane, the key he took isn't there again")


func _altar() -> void:
	go(SECRET, Vector2(1000.0, 800.0))
	await frames(10)
	var map: Pickup = _pickup(SECRET, Pickup.Item.MAP_PIECE)
	var heart: Pickup = _pickup(SECRET, Pickup.Item.HEART_KEY)
	check(map != null and heart != null, "the map piece and the first Heart key float in the secret room")
	if map == null or heart == null:
		return
	put(SECRET, map.position + Vector2(0.0, -Player.MIDDLE.y))
	await frames(TAKE)
	put(SECRET, heart.position + Vector2(0.0, -Player.MIDDLE.y))
	await frames(TAKE)
	check(bool(game.get(MAP_PIECE)) and bool(game.get(HEART_KEY)), "Rey takes them both")
	check(items.shown_items() == PackedStringArray([SECRET_KEY, MAP_PIECE, HEART_KEY]),
			"the row shows them in the order he found them (%s)" % items.shown_items())


func _used_key() -> void:
	game.call("use_key", SECRET_KEY)
	check(items.shown_items() == PackedStringArray([MAP_PIECE, HEART_KEY]),
			"a key that has opened its lock leaves the row (%s)" % items.shown_items())
	await frames(ceili(HudItems.FADE_SECONDS * FPS) + 2)
	check(items.get_node("Row").get_child_count() == 2, "...once it has faded out")


## Waits until Rey has found this (GameState flag), for at most TAKE frames.
func _until_found(flag: String) -> void:
	for _frame: int in TAKE:
		if bool(game.get(flag)):
			return
		await frames(1)


func _pickup(key: String, item: Pickup.Item) -> Pickup:
	return find_in(key, func(node: Node) -> bool: return node is Pickup and (node as Pickup).item == item) as Pickup


## Whether a line with this text (FloatingText) shows among node's children.
func _says(node: Node, text: String) -> bool:
	return node.get_children().any(func(child: Node) -> bool: return child is Label and (child as Label).text == text)
