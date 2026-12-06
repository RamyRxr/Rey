extends "res://tests/game_test.gd"
## The Secret Room at night, behind the vault's secret door: its painting is the room alone (it has
## no window), its floor on the floor line; Rey stands on the middle of its painted floor; every
## platform on it (the crates and the chest by the well, the braziers, the altar, the chest, the
## crates by the door) holds him; and its two doors lie over what is painted for them, their feet on
## the floor: the secret door back to the vault on the right, the old well up to the Main House on
## the left.

const SECRET: String = "secret_room"
const FLOOR_LINE: float = 864.0       ## The middle of the painted floor (px from the room's top).
const START: float = 1000.0           ## Where he stands on the floor first (px from the room's left).
const DOOR_MIDDLE: float = 1811.0     ## The middle of the painted door back to the vault...
const WELL_MIDDLE: float = 278.0      ## ...and of the painted well.
const DOOR: String = "Doors/DoorToVault"
const WELL: String = "Doors/DoorToMainHouse"
const SETTLE: int = 30                ## Frames to land.
const DROP: float = 40.0              ## Rey is put this far (px) over where he stands, and falls onto it.
const NEAR: float = 1.5               ## px: feet this close to a line stand on it.


func run() -> void:
	go(SECRET, Vector2(START, FLOOR_LINE - DROP))
	await frames(SETTLE)
	check(rey.is_on_floor() and absf(spot(SECRET).y - FLOOR_LINE) < NEAR, "Rey stands on the middle of the secret room's floor")
	check_indoor_layers(SECRET, false)
	await check_ledges(SECRET, "every platform on the painting holds him")
	_check_door(DOOR, DOOR_MIDDLE, "the door back to the vault lies over the painted one")
	_check_door(WELL, WELL_MIDDLE, "the way up to the Main House lies over the painted well")


## A door's area takes in the middle of what is painted for it, and stands on the floor.
func _check_door(path: String, middle: float, what: String) -> void:
	var door: Node = room(SECRET).get_node_or_null(path)
	var area: Rect2 = door.get_meta("rect", Rect2()) as Rect2 if door != null else Rect2()
	check(area.has_point(Vector2(middle, FLOOR_LINE - 1.0)) and is_equal_approx(area.end.y, FLOOR_LINE),
			"%s, its foot on the floor (%s)" % [what, area])
