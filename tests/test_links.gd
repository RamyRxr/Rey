extends "res://tests/game_test.gd"
## The ways between the rooms under the village: the vault's secret door both ways (with Kobo's key),
## the secret room's way up the well into the Main House (he comes out on the well's rim), and the
## storage cellar's ladder.

const VAULT: String = "vault"
const SECRET: String = "secret_room"
const CELLAR: String = "hidden_room"
const BY_SECRET_DOOR: Vector2 = Vector2(150.0, 760.0)
const BY_THE_WELL: Vector2 = Vector2(300.0, 810.0)
const LADDER_FOOT: Vector2 = Vector2(689.0, 860.0)
const CLIMBED: float = 100.0   ## Climbing for half a second takes him at least this high (px).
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
	await frames(60)
	Input.action_release("up")
	check(current() == CELLAR and state() == &"Climb", "at its top, the shut trapdoor keeps him in the cellar (%s)" % current())
	await tap("jump")
	await frames(28)
	check(state() != &"Climb", "jumping off the ladder lets go of it (%s)" % state())
