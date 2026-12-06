extends "res://tests/game_test.gd"
## The Farmlands' west field, painted at night: its painting is in three layers with its path on the
## floor line (none is lifted); every platform on it (the vine arch's roof, the bush beside it, the
## scarecrow's arms and the two hay bales) holds Rey; a double jump takes him from the path onto the
## bush, and a jump from there onto the arch's roof; the farmer stands on the path by the hay bales;
## and he walks out both ways, onto the Village Square's floor and the Main House's.

const FARM: String = "farmlands"
const SQUARE: String = "village_square"
const FIELD: String = "farmlands_east"
const FLOOR_LINE: float = 912.0       ## The middle of the painted path (px from the room's top)...
const NEIGHBOUR_FLOOR: float = 912.0  ## ...and the Square's and the Farmlands East's floor line.
const START: float = 700.0            ## Where he stands on the path first (px from the room's left).
const UNDER_BUSH: float = 500.0       ## On the path under the bush's top (px from the room's left)...
const BUSH_TOP: float = 650.0         ## ...which is about this high (px from the room's top),
const BUSH_NEAR: float = 8.0          ## give or take this much (px).
const ARCH_RIGHT: float = 432.0       ## The arch's roof ends here (px from the room's left)...
const ARCH_TOP: float = 500.0         ## ...and stands higher than this (px from the room's top).
const FARMER_MARKER: String = "Markers/Farmer"
const BALES_LEFT: float = 1462.0      ## The low hay bales start here (px from the room's left).
const FARMER_NEAR: float = 150.0      ## The farmer stands this close to them, on the path.
const JUMP_HOLD: int = 24             ## Frames jump is held: about to the top of the jump.
const LANDING: int = 120              ## Frames he may take to land.
const WEST_START: float = 300.0       ## Where he walks west out of the room from (px from its left)...
const EAST_START: float = 1300.0      ## ...and east.
const SETTLE: int = 30                ## Frames to land.
const DROP: float = 40.0              ## Rey is put this far (px) over where he stands, and falls onto it.
const WALK: int = 60 * 6              ## Frames he may take to walk out of the room.
const NEAR: float = 1.5               ## px: feet this close to a line stand on it.


func run() -> void:
	go(FARM, Vector2(START, FLOOR_LINE - DROP))
	await frames(SETTLE)
	check(rey.is_on_floor() and absf(spot(FARM).y - FLOOR_LINE) < NEAR, "Rey stands on the middle of the Farmlands' path")
	check_night_layers(FARM)
	await check_ledges(FARM, "every platform on the painting holds him")
	await _onto_the_arch()
	_check_farmer()
	await _walk_out(WEST_START, "move_left", SQUARE, "walking west, he gets onto the Village Square's floor")
	await _walk_out(EAST_START, "move_right", FIELD, "walking east, he gets onto the Farmlands East's floor")


## A double jump from the path takes him onto the bush; a jump from there, steered left, onto the arch.
func _onto_the_arch() -> void:
	put(FARM, Vector2(UNDER_BUSH, FLOOR_LINE - DROP))
	await frames(SETTLE)
	await tap("jump", JUMP_HOLD)
	await tap("jump", JUMP_HOLD)
	await _land()
	var feet: Vector2 = spot(FARM)
	check(rey.is_on_floor() and absf(feet.y - BUSH_TOP) < BUSH_NEAR,
			"a double jump from the path takes him onto the bush beside the arch (%s)" % feet.round())
	Input.action_press("jump")
	Input.action_press("move_left")
	for _frame: int in JUMP_HOLD:
		await frames(1)
		if spot(FARM).x < ARCH_RIGHT:   # Over the arch's roof: he lets the stick go.
			Input.action_release("move_left")
	release_all()
	await _land()
	feet = spot(FARM)
	check(rey.is_on_floor() and feet.y < ARCH_TOP and feet.x < ARCH_RIGHT + REY_HALF_WIDTH,
			"...and a jump from the bush onto the arch's roof (%s)" % feet.round())


## Waits until he is on the floor again (or LANDING frames), then a little longer.
func _land() -> void:
	for _frame: int in LANDING:
		await frames(1)
		if rey.is_on_floor():
			break
	await frames(SETTLE)


## The farmer's marker stands on the path, just short of the hay bales.
func _check_farmer() -> void:
	var farmer: Node2D = room(FARM).get_node_or_null(FARMER_MARKER) as Node2D
	var at: Vector2 = room(FARM).to_local(farmer.global_position) if farmer != null else Vector2.ZERO
	check(farmer != null and at.x < BALES_LEFT and at.x > BALES_LEFT - FARMER_NEAR and absf(at.y - FLOOR_LINE) < NEAR,
			"the farmer stands on the path by the hay bales (%s)" % at.round())


## Walks from a point on the path out of the room, into the room beside it, onto its floor.
func _walk_out(from_x: float, action: String, into: String, what: String) -> void:
	go(FARM, Vector2(from_x, FLOOR_LINE - DROP))
	await frames(SETTLE)
	await hold(action, func() -> bool: return current() == into, WALK, true)
	await frames(SETTLE)
	check(current() == into and rey.is_on_floor() and absf(spot(into).y - NEIGHBOUR_FLOOR) < NEAR, what)
