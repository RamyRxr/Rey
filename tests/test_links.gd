extends "res://tests/game_test.gd"
## The ways between the rooms under the village: the vault's secret door both ways (with the secret
## room key); the secret room's way out, up the well's chain hand over hand and, at its top (only
## there), a press of up out onto the rim of the Main House's well, standing from his first frame;
## and the storage cellar's ladder, at whose top a press of up takes him out of the square's
## trapdoor, a closed hatch (no key needed), onto its floor.

const VAULT: String = "vault"
const SECRET: String = "secret_room"
const CELLAR: String = "hidden_room"
const BY_SECRET_DOOR: Vector2 = Vector2(150.0, 760.0)
const BY_THE_WELL: Vector2 = Vector2(300.0, 810.0)   ## Under the well's chain.
const LADDER_FOOT: Vector2 = Vector2(689.0, 860.0)
const CLIMBED: float = 100.0   ## Climbing for half a second takes him at least this high (px).
const TO_THE_TOP: int = 130    ## Frames more to the top of the chain or the ladder.
const THROUGH: int = 40        ## Frames for a door's fade, out and in.
const LAND: int = 30           ## Frames to land after coming out.
const SQUARE: String = "village_square"
const SQUARE_FLOOR: float = 912.0     ## The square's floor line.
const HOUSE: String = "main_house"
const WELL_RIM: float = 16.2 * TILE   ## The top of the Main House's well, its stone rim (px from the room's top)...
const WELL_LEFT: float = 33.2 * TILE  ## ...from here...
const WELL_RIGHT: float = 39.1 * TILE ## ...to here (px from the room's left).
const NEAR: float = 2.0               ## px: feet this close to a line stand on it.

var sprite: AnimatedSprite2D


func run() -> void:
	sprite = (rey.look.get("_body") as SpriteMotion).sprite
	game.set("is_kobo_defeated", true)
	game.set("has_secret_key", true)
	go(VAULT, BY_SECRET_DOOR)
	await frames(18)
	await tap("up")
	await frames(28)
	check(current() == SECRET and rey.is_on_floor(),
			"with the secret room key, through the secret door into the secret room (%s)" % current())
	await tap("interact")
	await frames(28)
	check(current() == VAULT, "and back through it into the vault (%s)" % current())
	await _chain()
	await _ladder()


## Up the well's chain, and up again at its top: out onto the Main House well's rim.
func _chain() -> void:
	go(SECRET, BY_THE_WELL)
	await frames(18)
	Input.action_press("up")
	await frames(30)
	check(state() == &"Climb" and sprite.animation == &"climb_chain" and spot(SECRET).y < BY_THE_WELL.y - CLIMBED,
			"up under the well's chain climbs it, hand over hand (%s, %s, y %d)" % [state(), sprite.animation, spot(SECRET).y])
	var way_out: Rect2 = _door_rect(SECRET, HOUSE)
	for _frame: int in TO_THE_TOP:
		if way_out.has_point(rey.global_position + Player.MIDDLE):
			break
		await frames(1)
	Input.action_release("up")
	var is_short: bool = way_out.has_point(rey.global_position + Player.MIDDLE) and not rey.is_at_climb_top()
	await tap("up")
	await frames(THROUGH)
	check(is_short and current() == SECRET and state() == &"Climb",
			"by the way out but short of the chain's top, up doesn't take him out (%s, %s)" % [current(), state()])
	Input.action_press("up")
	await frames(TO_THE_TOP)
	Input.action_release("up")
	check(current() == SECRET and state() == &"Climb",
			"holding up, he stops at its top, still in the secret room (%s, %s)" % [current(), state()])
	await tap("up")
	var seen: Array[StringName] = await states_in(HOUSE, THROUGH + LAND)
	var feet: Vector2 = spot(HOUSE) if current() == HOUSE else Vector2.ZERO
	check(current() == HOUSE and rey.is_on_floor() and absf(feet.y - WELL_RIM) < NEAR and feet.x > WELL_LEFT
			and feet.x < WELL_RIGHT, "at its top, up takes him out onto the rim of the Main House's well (%s at %s)"
			% [current(), feet.round()])
	check(seen == [&"Idle"], "...standing there from his first frame (%s)" % [seen])


## The door of room key that leads to target (world px).
func _door_rect(key: String, target: String) -> Rect2:
	var doors: Node = room(key).get_node_or_null("Doors")
	for door: Node in doors.get_children() if doors != null else []:
		if str(door.get_meta("target", "")) == target:
			var bounds: Rect2 = door.get_meta("rect")
			return Rect2(bounds.position + room(key).global_position, bounds.size)
	return Rect2()


## Up the cellar's ladder, and up again at its top: out of the square's trapdoor.
func _ladder() -> void:
	game.set("has_kobo_key", false)
	go(CELLAR, LADDER_FOOT)
	await frames(18)
	Input.action_press("up")
	await frames(30)
	check(state() == &"Climb" and sprite.animation == &"climb" and spot(CELLAR).y < LADDER_FOOT.y - CLIMBED,
			"up at the cellar's ladder climbs it (%s, %s, y %d)" % [state(), sprite.animation, spot(CELLAR).y])
	await frames(TO_THE_TOP)
	Input.action_release("up")
	await tap("up")
	await frames(THROUGH)
	check(current() == SQUARE and rey.is_on_floor() and absf(spot(SQUARE).y - SQUARE_FLOOR) < NEAR,
			"without a key, up at its top takes him out of the square's trapdoor, onto its floor (%s, %s)"
			% [current(), state()])
