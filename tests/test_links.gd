extends "res://tests/game_test.gd"
## The ways between the rooms under the village: the vault's secret door both ways (with Kobo's key),
## the secret room's way up the well into the Main House, and the storage cellar's ladder.

const VAULT: String = "vault"
const SECRET: String = "secret_room"
const CELLAR: String = "hidden_room"
const BY_SECRET_DOOR: Vector2 = Vector2(150.0, 760.0)
const BY_THE_WELL: Vector2 = Vector2(300.0, 810.0)
const LADDER_FOOT: Vector2 = Vector2(689.0, 812.0)
const CLIMBED: float = 100.0   ## Climbing for half a second takes him at least this high (px).


func run() -> void:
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
	check(current() == "main_house" and rey.is_on_floor(), "up the well, out into the Main House's courtyard (%s)" % current())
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
