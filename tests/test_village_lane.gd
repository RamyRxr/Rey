extends "res://tests/game_test.gd"
## Village Lane, painted at night: its painting is in three layers with its path on the floor line
## (none is lifted); every platform on it (the rock step, the lamp post, the cottage's chimney and
## roof, the well, the cart, the watchtower's base and balcony, the bucket, the bench, the barrels,
## the big tree's lookout, the log pile, the round house's chimney and roof) holds Rey; the bush by
## the big tree's trunk, the lit hole in its leaves over the lookout, and the lookout's east end and
## brace are in the room's layer, so they stay with the tree as the layers behind it slide (the bush
## came away from the trunk, and the hole's glow drifted off the door); the rock step
## stops him at the Lane's west end; walking in from Rey's Home, he walks on the path (under the Home's
## bush, carried on into the Lane) up to the bank's face, a tile in, where the rock step starts; a
## double jump takes him from the watchtower's balcony onto the lookout, where the lore tablet is; and
## walking east he gets onto the Village Square's floor.

const LANE: String = "village_lane"
const SQUARE: String = "village_square"
const HOME: String = "reys_home"
const FLOOR_LINE: float = 912.0       ## The middle of the painted path (px from the room's top).
const SQUARE_FLOOR: float = 912.0     ## Village Square's floor line.
const STEP_FACE: float = 192.0        ## The rock step's face (px from the room's left): it stops Rey's middle
const WALL_MARGIN: float = 4.0        ## half his width from it, give or take this much (px).
const BANK_FACE: float = 48.0         ## The bank's west face, a tile in: the rock step starts there.
const HOME_FLOOR: float = 912.0       ## Rey's Home's floor line (px from its top)...
const FROM_HOME_END: float = 200.0    ## ...where he walks east from, this far (px) from its east end...
const TO_THE_BANK: int = 120          ## ...for this many frames (he reaches the bank sooner).
const BALCONY: Vector2 = Vector2(1150.0, 494.8)   ## On the watchtower's balcony, near its right end (px).
const LOOKOUT_LEFT: float = 1548.0    ## The lookout's deck from here...
const LOOKOUT_RIGHT: float = 1853.0   ## ...to here (px from the room's left)...
const LOOKOUT_FLOOR: float = 384.4    ## ...at this height.
const TABLET: String = "Markers/LoreTablet1"
const TABLET_NEAR: float = 2.0        ## px: the tablet's marker stands this close to the deck.
const WEST_START: float = 600.0       ## Where he walks west to the step from (px from the room's left)...
const STEP_WALK: int = 90             ## ...for this many frames (he reaches it sooner).
const EAST_START: float = 2000.0      ## Where he walks east to the Square from.
const JUMP_HOLD: int = 24             ## Frames jump is held: about to the top of the jump.
const LANDING: int = 120              ## Frames he may take to land.
const SETTLE: int = 30                ## Frames to land.
const DROP: float = 40.0              ## Rey is put this far (px) over where he stands, and falls onto it.
const WALK: int = 60 * 6              ## Frames he may take to walk out of the room.
const NEAR: float = 1.5               ## px: feet this close to a line stand on it.
const TREE_PARTS: Dictionary = {      ## Parts of the big tree (px from the room's top-left) in the room's layer...
	"the bush by the big tree's trunk": Rect2i(1786, 571, 91, 208),
	"the lit hole in its leaves over the lookout": Rect2i(1639, 247, 78, 60),
	"the lookout's east end, with the brace under it": Rect2i(1816, 404, 26, 8),
}
const IN_FRONT: float = 0.95          ## ...each solid there at least this much.


func run() -> void:
	go(LANE, Vector2(WEST_START, FLOOR_LINE - DROP))
	await frames(SETTLE)
	check(rey.is_on_floor() and absf(spot(LANE).y - FLOOR_LINE) < NEAR, "Rey stands on the middle of the Lane's path")
	check_night_layers(LANE)
	_check_tree_parts()
	await check_ledges(LANE, "every platform on the painting holds him")
	put(LANE, Vector2(WEST_START, FLOOR_LINE - DROP))
	await hold("move_left", func() -> bool: return false, STEP_WALK)
	var stop: Vector2 = spot(LANE)
	check(rey.is_on_floor() and absf(stop.x - (STEP_FACE + REY_HALF_WIDTH)) < WALL_MARGIN,
			"the rock step at the west end stops him (at %s)" % stop.round())
	await _up_to_the_bank()
	await _onto_the_lookout()
	_check_tablet()
	put(LANE, Vector2(EAST_START, FLOOR_LINE - DROP))
	await hold("move_right", func() -> bool: return current() == SQUARE, WALK, true)
	await frames(SETTLE)
	check(current() == SQUARE and rey.is_on_floor() and absf(spot(SQUARE).y - SQUARE_FLOOR) < NEAR,
			"walking east, he gets onto the Village Square's floor")


## The big tree's bush, the lit hole in its leaves and the lookout's east end are in the room's layer.
func _check_tree_parts() -> void:
	for part: String in TREE_PARTS:
		var share: float = solid_share(LANE, TREE_PARTS[part])
		check(share >= IN_FRONT, "%s is in the room's layer, so it stays with the tree (%.2f of it solid)"
				% [part, share])


## Walking east from Rey's Home without jumping, he walks on along the path, under the Home's bush
## carried on into the Lane, until the rock step stops him where the bank's face is painted, a tile in.
func _up_to_the_bank() -> void:
	var home_width: float = float((room(HOME).get_meta("size_tiles", Vector2i.ZERO) as Vector2i).x) * TILE
	go(HOME, Vector2(home_width - FROM_HOME_END, HOME_FLOOR - DROP))
	await frames(SETTLE)
	await hold("move_right", func() -> bool: return false, TO_THE_BANK)
	var right_side: float = spot(LANE).x + REY_HALF_WIDTH
	check(rey.is_on_floor() and absf(right_side - BANK_FACE) < WALL_MARGIN and absf(spot(LANE).y - FLOOR_LINE) < NEAR,
			"walking in from Rey's Home, he walks on the path up to the bank's face, a tile in (his right side at %d px, feet at %d)"
			% [roundi(right_side), roundi(spot(LANE).y)])


## From the watchtower's balcony, running right with a jump and a second one at its top, he lands
## on the big tree's lookout.
func _onto_the_lookout() -> void:
	put(LANE, BALCONY - Vector2(0.0, DROP))
	await frames(SETTLE)
	Input.action_press("move_right")
	await tap("jump", JUMP_HOLD)
	await tap("jump", JUMP_HOLD)
	for _frame: int in LANDING:
		await frames(1)
		if rey.is_on_floor():
			break
	Input.action_release("move_right")
	await frames(SETTLE)
	var feet: Vector2 = spot(LANE)
	check(rey.is_on_floor() and absf(feet.y - LOOKOUT_FLOOR) < NEAR and feet.x > LOOKOUT_LEFT
			and feet.x < LOOKOUT_RIGHT, "a double jump from the watchtower's balcony takes him onto the lookout (%s)"
			% feet.round())


## The lore tablet's marker stands on the lookout's deck, where its glowing stone is painted.
func _check_tablet() -> void:
	var tablet: Node2D = room(LANE).get_node_or_null(TABLET) as Node2D
	var at: Vector2 = room(LANE).to_local(tablet.global_position) if tablet != null else Vector2.ZERO
	check(tablet != null and absf(at.y - LOOKOUT_FLOOR) < TABLET_NEAR and at.x > LOOKOUT_LEFT
			and at.x < LOOKOUT_RIGHT, "the lore tablet stands on the lookout (%s)" % at.round())
