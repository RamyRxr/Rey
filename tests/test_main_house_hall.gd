extends "res://tests/game_test.gd"
## The Main House Hall at night: its painting is the room and, behind its four windows, the night
## outside, sliding a little behind the glass; Rey stands on the middle of its painted floor; every
## platform on it (the landing inside the door and its steps, the crates, shelves, barrel, cupboard
## and the crate on it, the table, the gallery, the mantel, the little table by the fire (the barrels
## beside it are too narrow for him to stand on alone), the stairs and the passage) holds him; the stairs take him down to the passage, and back up
## (a hop at the top step, which lies under the floor's front edge as painted); and the trapdoor down
## to the vault lies under the painted hatch: with both its keys (Kobo's, and the secret room key for
## its silver lock), down on the middle of the hatch drops him into the vault.

const HALL: String = "main_house_hall"
const FLOOR_LINE: float = 816.0       ## The middle of the painted floor (px from the room's top)...
const PASSAGE_LINE: float = 1008.0    ## ...and the passage's, at the stairs' foot.
const START: float = 700.0            ## Where he stands on the floor first (px from the room's left).
const BY_THE_STAIRS: float = 1380.0   ## On the floor, by the top of the stairs...
const ON_THE_PASSAGE: float = 1900.0  ## ...and on the passage, past their foot.
const FLOOR_END: float = 1440.0       ## The floor ends here, over the stairs...
const AGAINST: float = 4.0            ## ...and his body this close to its side is up against it.
const HATCH_LEFT: float = 1925.0      ## The painted hatch over the trapdoor runs from here...
const HATCH_RIGHT: float = 2106.0     ## ...to here (px from the room's left).
const VAULT: String = "vault"
const FALL: int = 120                 ## Frames he may take to fall into the vault.
const JUMP_HOLD: int = 24             ## Frames jump is held: about to the top of the jump.
const LANDING: int = 120              ## Frames he may take to land.
const SETTLE: int = 30                ## Frames to land.
const DROP: float = 40.0              ## Rey is put this far (px) over where he stands, and falls onto it.
const WALK: int = 60 * 5              ## Frames he may take to walk down or up the stairs.
const NEAR: float = 1.5               ## px: feet this close to a line stand on it.


func run() -> void:
	go(HALL, Vector2(START, FLOOR_LINE - DROP))
	await frames(SETTLE)
	check(rey.is_on_floor() and absf(spot(HALL).y - FLOOR_LINE) < NEAR, "Rey stands on the middle of the hall's floor")
	check_indoor_layers(HALL, true)
	await check_ledges(HALL, "every platform on the painting holds him")
	await _down_and_up_the_stairs()
	_check_trapdoor()
	await _down_the_hatch()


## From the floor by the stairs, walking right takes him down them onto the passage; walking back
## left takes him up them, and a hop from the top step puts him back on the floor.
func _down_and_up_the_stairs() -> void:
	put(HALL, Vector2(BY_THE_STAIRS, FLOOR_LINE - DROP))
	await frames(SETTLE)
	await hold("move_right", func() -> bool: return spot(HALL).x > ON_THE_PASSAGE, WALK)
	await frames(SETTLE)
	var feet: Vector2 = spot(HALL)
	check(rey.is_on_floor() and absf(feet.y - PASSAGE_LINE) < NEAR and feet.x > ON_THE_PASSAGE,
			"walking right, he goes down the stairs onto the passage (%s)" % feet.round())
	await hold("move_left", func() -> bool: return spot(HALL).x < FLOOR_END + REY_HALF_WIDTH + AGAINST, WALK)
	Input.action_press("jump")
	Input.action_press("move_left")
	for _frame: int in JUMP_HOLD:
		await frames(1)
		if spot(HALL).x < FLOOR_END - AGAINST:
			Input.action_release("move_left")   # Over the floor: he lets the stick go.
	release_all()
	for _frame: int in LANDING:
		await frames(1)
		if rey.is_on_floor():
			break
	await frames(SETTLE)
	feet = spot(HALL)
	check(rey.is_on_floor() and absf(feet.y - FLOOR_LINE) < NEAR and feet.x < FLOOR_END,
			"walking back up them, a hop from the top step puts him on the floor (%s)" % feet.round())


## The trapdoor's cells (solid until both its keys open them) lie under the painted hatch.
func _check_trapdoor() -> void:
	var terrain: TileMapLayer = room(HALL).get_node_or_null("Terrain") as TileMapLayer
	var cells: Array[Vector2i] = Trapdoor.find_cells(terrain) if terrain != null else ([] as Array[Vector2i])
	var left: float = INF
	var right: float = -INF
	for cell: Vector2i in cells:
		var middle: float = terrain.position.x + terrain.map_to_local(cell).x
		left = minf(left, middle - TILE / 2.0)
		right = maxf(right, middle + TILE / 2.0)
	check(not cells.is_empty() and left <= HATCH_LEFT + TILE / 2.0 and right >= HATCH_RIGHT - TILE / 2.0
			and right - left <= HATCH_RIGHT - HATCH_LEFT + 1.5 * TILE,
			"the trapdoor down to the vault lies under the painted hatch, little wider (%d to %d px)" % [left, right])


## With both its keys, down on the middle of the painted hatch opens the trapdoor and drops him into
## the vault.
func _down_the_hatch() -> void:
	game.set("has_kobo_key", true)
	game.set("has_secret_key", true)
	put(HALL, Vector2((HATCH_LEFT + HATCH_RIGHT) / 2.0, PASSAGE_LINE - DROP))
	await frames(SETTLE)
	await tap("down")
	for _frame: int in FALL:
		await frames(1)
		if current() == VAULT:
			break
	check(current() == VAULT, "with both keys, down on the middle of the hatch drops him into the vault (%s at %s)"
			% [current(), rey.global_position.round()])
