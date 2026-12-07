extends "res://tests/game_test.gd"
## The camera never shows past a room's walls, where there is only empty grey: not as it looks ahead
## of Rey running at a wall, nor as it looks down (or up) while he stands holding down (or up), nor
## as it shakes on a hard hit. Checked at both walls of the rooms under the ground (as wide as the
## screen, or nearly) and at both ends of the map. (Up is held only in rooms without doors: there it
## would take him through one.)

## Each room checked: where he stands first (px from its top-left, on its floor line).
const STARTS: Dictionary = {
	"hidden_room": Vector2(1000.0, 864.0),
	"secret_room": Vector2(1000.0, 864.0),
	"vault": Vector2(1100.0, 816.0),
	"main_house_hall": Vector2(700.0, 816.0),
	"reys_home": Vector2(1000.0, 912.0),
	"main_house": Vector2(2950.0, 912.0),
}
const BOTH_WALLS: Array[String] = ["move_left", "move_right"]
const WALLS: Dictionary = {"reys_home": ["move_left"], "main_house": ["move_right"]}   ## Rooms with a neighbour: only the map's end is a wall.
const DROP: float = 40.0      ## Rey is put this far (px) over where he stands, and falls onto it.
const SETTLE: int = 40        ## Frames to land.
const RUN: int = 150          ## Frames he runs at a wall: he gets there, and the camera leans all the way.
const LOOK: int = 90          ## Frames he holds down (or up) standing: the camera looks all the way.
const SHAKE: int = 30         ## Frames watched after a hard hit's shake.
const NEAR: float = 0.5       ## px: the view may be this far past a wall (rounding).

var _key: String = ""         ## The room he is in...
var _worst: float = 0.0       ## ...and the most the view has been past its walls (px).


func run() -> void:
	game.set("is_kobo_defeated", true)   # Kobo's arena would hold the camera in the Main House.
	for key: String in STARTS:
		var walls: Array = WALLS.get(key, BOTH_WALLS)
		for action: String in walls:
			await _at_wall(key, action)


## He runs at one of the room's walls; there he looks down (and up), then is shaken hard. All along,
## the view stays inside the room.
func _at_wall(key: String, action: String) -> void:
	go(key, (STARTS[key] as Vector2) - Vector2(0.0, DROP))
	await frames(SETTLE)
	_key = key
	_worst = 0.0
	await hold(action, _watch, RUN)
	var looks: Array[String] = ["down"]
	if room(key).get_node_or_null("Doors") == null or room(key).get_node("Doors").get_child_count() == 0:
		looks.append("up")
	for look: String in looks:
		await hold(look, _watch, LOOK)
	rey.camera.shake(1.0)
	for _frame: int in SHAKE:
		await frames(1)
		_watch()
	var side: String = "west" if action == "move_left" else "east"
	check(current() == key and _worst <= NEAR,
			"at the %s's %s wall, the camera shows nothing past the room (at most %.1f px past)" % [key, side, _worst])


## Called every frame: notes how far the view is past the room's walls. Never done, so each hold
## lasts its whole time.
func _watch() -> bool:
	var bounds: Rect2 = (main.get("_layout") as Dictionary)[_key]["rect"]
	var view: Rect2 = rey.camera.view_rect()
	var walls: Array = WALLS.get(_key, BOTH_WALLS)
	var past: float = maxf(bounds.position.y - view.position.y, view.end.y - bounds.end.y)
	if walls.has("move_left"):
		past = maxf(past, bounds.position.x - view.position.x)
	if walls.has("move_right"):
		past = maxf(past, view.end.x - bounds.end.x)
	_worst = maxf(_worst, past)
	return false
