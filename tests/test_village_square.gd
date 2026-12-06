extends "res://tests/game_test.gd"
## The Village Square, painted at night: its painting is in three layers with its path on the floor
## line (none is lifted); every platform on it (the stall's barrels and awning, the cottage's chimney
## and roof ridge, the crystal's pedestal, the hall's tables and barrels, its balcony, roof, chimney
## and porch roof, and the watchtower's balcony) holds Rey; the save point is at the painted
## crystal; a double jump takes him from the hall's long table up onto its balcony; and he walks out
## both ways, onto Village Lane's floor and the Farmlands'. Nothing hangs in its sky at its west edge:
## the picture's branches there, from a tree off its edge that no room shows, hung from nothing at the
## join with the Lane, so they were taken out of the painting.

const SQUARE: String = "village_square"
const LANE: String = "village_lane"
const FARM: String = "farmlands"
const FLOOR_LINE: float = 912.0       ## The middle of the painted path (px from the room's top)...
const NEIGHBOUR_FLOOR: float = 912.0  ## ...and the Lane's and the Farmlands' floor line.
const START: float = 600.0            ## Where he stands on the path first (px from the room's left).
const SAVE_MARKER: String = "Markers/SavePoint"
const CRYSTAL_LEFT: float = 1072.0    ## The painted crystal, from here...
const CRYSTAL_RIGHT: float = 1124.0   ## ...to here (px from the room's left).
const LONG_TABLE: Vector2 = Vector2(1695.0, 820.3)   ## On the hall's long table, by the fire (px).
const BALCONY_FLOOR: float = 594.0    ## The hall's balcony above it (px from the room's top).
const JUMP_HOLD: int = 24             ## Frames jump is held: about to the top of the jump.
const LANDING: int = 120              ## Frames he may take to land.
const WEST_START: float = 300.0       ## Where he walks west out of the room from (px from its left)...
const EAST_START: float = 2200.0      ## ...and east.
const SETTLE: int = 30                ## Frames to land.
const DROP: float = 40.0              ## Rey is put this far (px) over where he stands, and falls onto it.
const WALK: int = 60 * 6              ## Frames he may take to walk out of the room.
const NEAR: float = 1.5               ## px: feet this close to a line stand on it.
const WEST_SKY: Rect2i = Rect2i(0, 0, 560, 380)   ## The sky at its top-left, where the branches hung (px)...
const CLEAR_SHARE: float = 0.01                  ## ...at most this share of it solid in the painting's front layer.


func run() -> void:
	go(SQUARE, Vector2(START, FLOOR_LINE - DROP))
	await frames(SETTLE)
	check(rey.is_on_floor() and absf(spot(SQUARE).y - FLOOR_LINE) < NEAR, "Rey stands on the middle of the Square's path")
	check_night_layers(SQUARE)
	_check_west_sky()
	await check_ledges(SQUARE, "every platform on the painting holds him")
	_check_save_point()
	await _onto_the_balcony()
	await _walk_out(WEST_START, "move_left", LANE, "walking west, he gets onto Village Lane's floor")
	await _walk_out(EAST_START, "move_right", FARM, "walking east, he gets onto the Farmlands' floor")


## The sky at its top-left is clear in the painting's front layer: no branches hang there.
func _check_west_sky() -> void:
	if painting(SQUARE) == null:
		check(false, "the Square has a painting in front, to look at its sky")
		return
	var share: float = solid_share(SQUARE, WEST_SKY)
	check(share <= CLEAR_SHARE, "no branches hang in its sky at its west edge, from a tree no room shows (solid %d%%)"
			% roundi(share * 100.0))


## The save point's marker stands on the path where the crystal is painted.
func _check_save_point() -> void:
	var save: Node2D = room(SQUARE).get_node_or_null(SAVE_MARKER) as Node2D
	var at: Vector2 = room(SQUARE).to_local(save.global_position) if save != null else Vector2.ZERO
	check(save != null and at.x > CRYSTAL_LEFT and at.x < CRYSTAL_RIGHT and absf(at.y - FLOOR_LINE) < NEAR,
			"the save point is at the painted crystal (%s)" % at.round())


## From the hall's long table, a jump and a second one at its top take him up onto the balcony.
func _onto_the_balcony() -> void:
	put(SQUARE, LONG_TABLE - Vector2(0.0, DROP))
	await frames(SETTLE)
	await tap("jump", JUMP_HOLD)
	await tap("jump", JUMP_HOLD)
	for _frame: int in LANDING:
		await frames(1)
		if rey.is_on_floor():
			break
	await frames(SETTLE)
	var feet: Vector2 = spot(SQUARE)
	check(rey.is_on_floor() and absf(feet.y - BALCONY_FLOOR) < NEAR,
			"a double jump from the hall's long table takes him up onto its balcony (%s)" % feet.round())


## Walks from a point on the path out of the room, into the room beside it, onto its floor.
func _walk_out(from_x: float, action: String, into: String, what: String) -> void:
	go(SQUARE, Vector2(from_x, FLOOR_LINE - DROP))
	await frames(SETTLE)
	await hold(action, func() -> bool: return current() == into, WALK, true)
	await frames(SETTLE)
	check(current() == into and rey.is_on_floor() and absf(spot(into).y - NEIGHBOUR_FLOOR) < NEAR, what)
