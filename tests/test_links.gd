extends "res://tests/game_test.gd"
## The ways between the rooms under the village: the vault's secret door both ways (with Kobo's key),
## the secret room's way up the well into the Main House (he comes out on the well's rim), and the
## storage cellar's ladder up out of the square's open trapdoor (no key needed), onto its floor.

const VAULT: String = "vault"
const SECRET: String = "secret_room"
const CELLAR: String = "hidden_room"
const BY_SECRET_DOOR: Vector2 = Vector2(150.0, 760.0)
const BY_THE_WELL: Vector2 = Vector2(300.0, 810.0)
const LADDER_FOOT: Vector2 = Vector2(689.0, 860.0)
const CLIMBED: float = 100.0   ## Climbing for half a second takes him at least this high (px).
const CLIMB_OUT: int = 150     ## Frames more to the ladder's top, up in the square.
const LAND: int = 60           ## Frames to land after jumping off it.
const SQUARE: String = "village_square"
const SQUARE_FLOOR: float = 912.0     ## The square's floor line.
const HOUSE: String = "main_house"
const WELL_RIM: float = 16.2 * TILE   ## The top of the Main House's well, its stone rim (px from the room's top)...
const WELL_LEFT: float = 33.2 * TILE  ## ...from here...
const WELL_RIGHT: float = 39.1 * TILE ## ...to here (px from the room's left).
const NEAR: float = 2.0               ## px: feet this close to the rim stand on it.


func run() -> void:
	game.set("is_kobo_defeated", true)   # As in the game: his key is what opens the way down.
	game.set("has_kobo_key", true)
	go(VAULT, BY_SECRET_DOOR)
	await frames(18)
	await tap("up")
	await frames(28)
	check(current() == SECRET and rey.is_on_floor(), "with the key, through the secret door into the secret room (%s)" % current())
	await tap("interact")
	await frames(28)
	check(current() == VAULT, "and back through it into the vault (%s)" % current())
	go(SECRET, BY_THE_WELL)
	await frames(18)
	await tap("up")
	await frames(38)
	var feet: Vector2 = spot(HOUSE) if current() == HOUSE else Vector2.ZERO
	check(current() == HOUSE and rey.is_on_floor() and absf(feet.y - WELL_RIM) < NEAR and feet.x > WELL_LEFT
			and feet.x < WELL_RIGHT, "up the well, out onto its rim in the Main House's courtyard (%s at %s)" % [current(), feet.round()])
	await _ladder()


func _ladder() -> void:
	game.set("has_kobo_key", false)
	go(CELLAR, LADDER_FOOT)
	await frames(18)
	Input.action_press("up")
	await frames(30)
	check(state() == &"Climb" and spot(CELLAR).y < LADDER_FOOT.y - CLIMBED, "up at the cellar's ladder climbs it (%s, y %d)"
			% [state(), spot(CELLAR).y])
	await frames(CLIMB_OUT)
	Input.action_release("up")
	check(current() == SQUARE and state() == &"Climb",
			"without the key, up it into the square, out of its open trapdoor (%s, %s)" % [current(), state()])
	await tap("jump")
	await frames(LAND)
	check(state() != &"Climb" and current() == SQUARE and rey.is_on_floor() and absf(spot(SQUARE).y - SQUARE_FLOOR) < NEAR,
			"jumping off the ladder's top, he lands on the square's floor (%s, %s)" % [current(), state()])
