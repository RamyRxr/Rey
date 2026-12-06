extends "res://tests/game_test.gd"
## The Main House at night, Kobo's courtyard: its painting is in three layers with its path on the
## floor line (none is lifted); every platform on it (the bushes and the lamp post's arm by the big
## tree, the broken arch, a bush, the cart, the well's rim and roof, the barrels, the shed's roof, the
## balcony, the roof and its chimneys, the porch roof) holds Rey; from the barrels by the shed a jump
## takes him onto the shed's roof, and another onto the balcony that runs across the house; Kobo waits
## on the path by the well, his arena running from the lamp post past the shed and ending before the
## house's door; Rey walks out west onto the Farmlands East's floor; and the map ends here: walking
## east, even jumping, he stops at the wall at the room's east edge. (Kobo is beaten first, so he
## doesn't wake and get in the way.)

const HOUSE: String = "main_house"
const FIELD: String = "farmlands_east"
const FLOOR_LINE: float = 912.0       ## The middle of the painted path (px from the room's top)...
const FIELD_FLOOR: float = 912.0      ## ...and the Farmlands East's floor line.
const START: float = 1200.0           ## Where he stands on the path first (px from the room's left).
const ON_BARRELS: Vector2 = Vector2(49.5 * TILE, 16.8 * TILE)   ## On the two barrels by the shed.
const SHED_OVER: float = 47.0 * TILE  ## Over the shed's roof he lets the stick go...
const SHED_TOP: float = 13.37 * TILE  ## ...and lands this high on it (px from the room's top).
const BALCONY_OVER: float = 48.4 * TILE   ## Over the balcony he lets the stick go...
const BALCONY_TOP: float = 11.6 * TILE    ## ...and lands this high on it.
const STEP_NEAR: float = 8.0          ## His feet this close (px) to a roof's top stand on it.
const KOBO_SCENE: PackedScene = preload("res://scenes/boss/kobo.tscn")
const KOBO_MARKER: String = "AttackOnly/Kobo"
const LAMP_POST_LEFT: float = 4.23 * TILE   ## The lamp post by the big tree starts here (px from the room's left)...
const SHED_RIGHT: float = 48.3 * TILE       ## ...the shed by the house ends here...
const DOOR_LEFT: float = 57.0 * TILE        ## ...and the house's door starts here.
const JUMP_HOLD: int = 24             ## Frames jump is held: about to the top of the jump.
const LANDING: int = 120              ## Frames he may take to land.
const WEST_START: float = 400.0       ## Where he walks west out of the room from (px from its left)...
const EAST_START: float = 2950.0      ## ...and east, to the wall.
const SETTLE: int = 30                ## Frames to land.
const DROP: float = 40.0              ## Rey is put this far (px) over where he stands, and falls onto it.
const WALK: int = 60 * 6              ## Frames he may take to walk out of the room.
const NEAR: float = 1.5               ## px: feet this close to a line stand on it.


func run() -> void:
	game.set("is_kobo_defeated", true)
	game.set("has_kobo_key", true)
	go(HOUSE, Vector2(START, FLOOR_LINE - DROP))
	await frames(SETTLE)
	check(rey.is_on_floor() and absf(spot(HOUSE).y - FLOOR_LINE) < NEAR, "Rey stands on the middle of the Main House's path")
	check_night_layers(HOUSE)
	await check_ledges(HOUSE, "every platform on the painting holds him")
	await _up_to_the_balcony()
	_check_arena()
	await _walk_out(WEST_START, "move_left", FIELD, FIELD_FLOOR, "walking west, he gets onto the Farmlands East's floor")
	await _east_wall()


## From the barrels by the shed, a jump steered left takes him onto the shed's roof; from there, a
## jump steered right onto the balcony.
func _up_to_the_balcony() -> void:
	put(HOUSE, ON_BARRELS - Vector2(0.0, DROP))
	await frames(SETTLE)
	await _jump_to("move_left", func(x: float) -> bool: return x < SHED_OVER)
	var feet: Vector2 = spot(HOUSE)
	check(rey.is_on_floor() and absf(feet.y - SHED_TOP) < STEP_NEAR,
			"from the barrels, a jump takes him onto the shed's roof (%s)" % feet.round())
	await _jump_to("move_right", func(x: float) -> bool: return x > BALCONY_OVER)
	feet = spot(HOUSE)
	check(rey.is_on_floor() and absf(feet.y - BALCONY_TOP) < STEP_NEAR,
			"...and from the roof, onto the balcony across the house (%s)" % feet.round())


## Jumps, steering with the action until he is past where he lets the stick go, then lands.
func _jump_to(steer: String, is_past: Callable) -> void:
	Input.action_press("jump")
	Input.action_press(steer)
	for _frame: int in JUMP_HOLD:
		await frames(1)
		if is_past.call(spot(HOUSE).x):
			Input.action_release(steer)
	release_all()
	for _frame: int in LANDING:
		await frames(1)
		if rey.is_on_floor():
			break
	await frames(SETTLE)


## Kobo's marker stands on the path, and the arena he shuts when he wakes runs from the lamp post past
## the shed, ending before the house's door: the courtyard is his, the door and its guards are not.
func _check_arena() -> void:
	var marker: Node2D = room(HOUSE).get_node_or_null(KOBO_MARKER) as Node2D
	var at: Vector2 = room(HOUSE).to_local(marker.global_position) if marker != null else Vector2.ZERO
	var probe: Kobo = KOBO_SCENE.instantiate() as Kobo
	var from: float = at.x + probe.arena_from
	var to: float = at.x + probe.arena_to
	probe.free()
	check(marker != null and absf(at.y - FLOOR_LINE) < NEAR and from < LAMP_POST_LEFT and to > SHED_RIGHT and to < DOOR_LEFT,
			"Kobo waits on the path; his arena runs from the lamp post past the shed, short of the door (%d to %d px)" % [from, to])


## Walks from a point on the path out of the room, into the room beside it, onto its floor.
func _walk_out(from_x: float, action: String, into: String, floor_line: float, what: String) -> void:
	go(HOUSE, Vector2(from_x, FLOOR_LINE - DROP))
	await frames(SETTLE)
	await hold(action, func() -> bool: return current() == into, WALK, true)
	await frames(SETTLE)
	check(current() == into and rey.is_on_floor() and absf(spot(into).y - floor_line) < NEAR, what)


## The map ends at the Main House: walking east along its path, jumping when stopped, he gets to the
## wall at the room's east edge and stays in the room.
func _east_wall() -> void:
	go(HOUSE, Vector2(EAST_START, FLOOR_LINE - DROP))
	await frames(SETTLE)
	await hold("move_right", func() -> bool: return current() != HOUSE, WALK, true)
	await frames(SETTLE)
	var width: float = float((room(HOUSE).get_meta("size_tiles", Vector2i.ZERO) as Vector2i).x) * TILE
	var wall_face: float = width - TILE   # Its last column is the wall.
	check(current() == HOUSE and absf(spot(HOUSE).x + REY_HALF_WIDTH - wall_face) < NEAR,
			"walking east, the map ends: he stops at the wall at the room's east edge (his right side at %d, the wall at %d)"
			% [spot(HOUSE).x + REY_HALF_WIDTH, wall_face])
