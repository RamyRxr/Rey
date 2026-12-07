extends "res://tests/game_test.gd"
## The Farmlands East, the farm's second field, painted at night: its painting is in three layers with
## its path on the floor line (none is lifted); every platform on it (the cart, the pergola's roof, the
## mushrooms up the great tree, a rock and two bushes) holds Rey; the mushrooms make a stair up the
## tree: jumping from cap to cap, he gets from the path to the highest; its three moss beetles start on the path,
## far enough apart, each with all of its reach inside the room; and he walks out both ways, onto the
## Farmlands' floor and the Main House's. Its painting is whole up to the Main House: the two pictures
## split one great tree between them (a lamp post either side), so along the join, all down the trunk,
## both rooms' paintings are solid (first cut off before its lamp post, the room had lost half of the tree).
## The mushroom tree's foot (its roots and the moss, plants and rocks between them) is all in the
## painting's front layer, with the trunk: half of it in the far layer, it came apart from the tree
## as the layers slid. The painting is flat (no depth): its front layer is the whole picture, solid
## but for a strip at each end, so nothing behind it shows and the trees look as painted wherever the
## camera is (as the layers slid, the sky and forest seen through the leaves changed).

const FIELD: String = "farmlands_east"
const FARM: String = "farmlands"
const HOUSE: String = "main_house"
const FLOOR_LINE: float = 912.0       ## The middle of the painted path (px from the room's top)...
const NEIGHBOUR_FLOOR: float = 912.0  ## ...and the Farmlands' and the Main House's floor line.
const START: float = 650.0            ## Where he stands on the path first (px from the room's left).
const UNDER_STAIR: float = 1176.0     ## On the path under the lowest mushroom, clear of the next (px from the room's left).
## The mushrooms up the tree, from the lowest: where he lets the stick go on his way to each cap (px
## from the room's left) and the height of its top (px from the room's top). A jump may take him past one.
const STAIR: Array[Vector2] = [Vector2(1152.0, 734.0), Vector2(1100.0, 684.5), Vector2(905.0, 518.4),
		Vector2(850.0, 466.1)]
const STEP_NEAR: float = 8.0          ## His feet this close (px) to a cap's top stand on it.
const BUG_MARKER: String = "Markers/WalkerBug"
const BUGS: int = 3
const BUG_SPACING: float = 9.0 * 48.0 ## Enemies start at least this far apart (px)...
const LEASH: float = 420.0            ## ...and go no farther than this from where they start.
const JUMP_HOLD: int = 24             ## Frames jump is held: about to the top of the jump.
const LANDING: int = 120              ## Frames he may take to land.
const WEST_START: float = 400.0       ## Where he walks west out of the room from (px from its left)...
const EAST_START: float = 2000.0      ## ...and east.
const SETTLE: int = 30                ## Frames to land.
const DROP: float = 40.0              ## Rey is put this far (px) over where he stands, and falls onto it.
const WALK: int = 60 * 6              ## Frames he may take to walk out of the room.
const NEAR: float = 1.5               ## px: feet this close to a line stand on it.
const TRUNK_ROWS: Vector2i = Vector2i(300, 700)     ## Down the great tree's trunk at the join (px from the top),
const SOLID_SHARE: float = 0.9                      ## ...this share of each painting's edge must be solid.
const TREE_FOOT: Rect2i = Rect2i(820, 750, 380, 125)  ## The mushroom tree's foot, between its roots (px)...
const FOOT_SHARE: float = 0.98                       ## ...this share of it solid in the front layer.
const FLAT_EDGE: int = 200       ## The painting is solid all over but its first and last this many px,
const FLAT_STEP: int = 4         ## ...looked at every this many px across and down...
const FLAT_ALPHA: float = 0.99   ## ...each spot at least this opaque.


func run() -> void:
	go(FIELD, Vector2(START, FLOOR_LINE - DROP))
	await frames(SETTLE)
	check(rey.is_on_floor() and absf(spot(FIELD).y - FLOOR_LINE) < NEAR, "Rey stands on the middle of the Farmlands East's path")
	check_night_layers(FIELD)
	_check_tree_across_join()
	_check_tree_foot()
	_check_flat()
	await check_ledges(FIELD, "every platform on the painting holds him")
	await _up_the_mushrooms()
	_check_bugs()
	await _walk_out(WEST_START, "move_left", FARM, "walking west, he gets onto the Farmlands' floor")
	await _walk_out(EAST_START, "move_right", HOUSE, "walking east, he gets onto the Main House's floor")


## The great tree carries on across the join: down its trunk, the Farmlands East's painting is solid
## along its east edge and the Main House's along its west edge.
func _check_tree_across_join() -> void:
	var field: float = _solid_share(FIELD, true)
	var house: float = _solid_share(HOUSE, false)
	check(field >= SOLID_SHARE and house >= SOLID_SHARE,
			"its painting runs whole to the Main House's: the great tree carries on across the join (solid %d%% | %d%%)"
			% [roundi(field * 100.0), roundi(house * 100.0)])


## The mushroom tree's foot is solid in the painting's front layer, the layer the trunk is in.
func _check_tree_foot() -> void:
	var share: float = solid_share(FIELD, TREE_FOOT)
	check(share >= FOOT_SHARE, "the mushroom tree's foot is in the front layer with its trunk, so it never comes apart (solid %d%%)"
			% roundi(share * 100.0))


## The painting is flat: its front layer is solid all over but for a strip at each end, where its sky
## fades in from the room's edge (the layers behind show there, and blend into the next room's).
func _check_flat() -> void:
	var image: Image = painting(FIELD)
	var looked: int = 0
	var see_through: int = 0
	if image != null:
		for row: int in range(0, image.get_height(), FLAT_STEP):
			for column: int in range(FLAT_EDGE, image.get_width() - FLAT_EDGE, FLAT_STEP):
				looked += 1
				if image.get_pixel(column, row).a < FLAT_ALPHA:
					see_through += 1
	check(looked > 0 and see_through == 0,
			"its painting is flat: solid but for its two end strips, so the trees look as painted from anywhere (%d of %d spots see-through)"
			% [see_through, looked])


## How much of a room's painting is solid down the trunk's rows, along its east (or west) edge: 0 to 1.
func _solid_share(key: String, is_east: bool) -> float:
	var image: Image = painting(key)
	if image == null:
		return 0.0
	var column: int = image.get_width() - 1 if is_east else 0
	return solid_share(key, Rect2i(column, TRUNK_ROWS.x, 1, TRUNK_ROWS.y - TRUNK_ROWS.x))


## From the path under the lowest mushroom, jumping (steered left to the next cap above him), he gets
## onto each cap he lands on and at last onto the highest.
func _up_the_mushrooms() -> void:
	put(FIELD, Vector2(UNDER_STAIR, FLOOR_LINE - DROP))
	await frames(SETTLE)
	var top: Vector2 = STAIR[-1]
	var jumps: int = 0
	var is_on_caps: bool = true
	while jumps < STAIR.size() and absf(spot(FIELD).y - top.y) > STEP_NEAR:
		var next: Vector2 = _next_cap(spot(FIELD).y)
		var steer: String = "move_left" if spot(FIELD).x > next.x else ""
		Input.action_press("jump")
		if not steer.is_empty():
			Input.action_press(steer)
		for _frame: int in JUMP_HOLD:
			await frames(1)
			if not steer.is_empty() and spot(FIELD).x < next.x:
				Input.action_release(steer)   # Over the cap: he lets the stick go.
		release_all()
		await _land()
		jumps += 1
		var feet: Vector2 = spot(FIELD)
		if not rey.is_on_floor() or not STAIR.any(func(cap: Vector2) -> bool: return absf(feet.y - cap.y) < STEP_NEAR):
			print("  jump %d: he is at %s, on no mushroom" % [jumps, feet.round()])
			is_on_caps = false
			break
	check(is_on_caps and absf(spot(FIELD).y - top.y) < STEP_NEAR,
			"the mushrooms make a stair up the tree: from the path to the highest in %d jumps" % jumps)


## The lowest cap higher than his feet (the highest if none is).
func _next_cap(feet_y: float) -> Vector2:
	for cap: Vector2 in STAIR:
		if cap.y < feet_y - STEP_NEAR:
			return cap
	return STAIR[-1]


## Waits until he is on the floor again (or LANDING frames), then a little longer.
func _land() -> void:
	for _frame: int in LANDING:
		await frames(1)
		if rey.is_on_floor():
			break
	await frames(SETTLE)


## The three beetles start on the path, at least BUG_SPACING apart, each with its whole leash inside the room.
func _check_bugs() -> void:
	var spots: Array[float] = []
	var is_on_path: bool = true
	for index: int in range(1, BUGS + 1):
		var marker: Node2D = room(FIELD).get_node_or_null(BUG_MARKER + str(index)) as Node2D
		if marker == null:
			is_on_path = false
			continue
		var at: Vector2 = room(FIELD).to_local(marker.global_position)
		spots.append(at.x)
		is_on_path = is_on_path and absf(at.y - FLOOR_LINE) < NEAR
	spots.sort()
	var width: float = float((room(FIELD).get_meta("size_tiles", Vector2i.ZERO) as Vector2i).x) * TILE
	var is_apart: bool = spots.size() == BUGS
	for index: int in range(1, spots.size()):
		is_apart = is_apart and spots[index] - spots[index - 1] >= BUG_SPACING
	var is_inside: bool = not spots.is_empty() and spots[0] - LEASH >= 0.0 and spots[-1] + LEASH <= width
	check(is_on_path and is_apart and is_inside,
			"its three beetles start on the path, far apart, their reach inside the room (%s in %d px)" % [spots, width])


## Walks from a point on the path out of the room, into the room beside it, onto its floor.
func _walk_out(from_x: float, action: String, into: String, what: String) -> void:
	go(FIELD, Vector2(from_x, FLOOR_LINE - DROP))
	await frames(SETTLE)
	await hold(action, func() -> bool: return current() == into, WALK, true)
	await frames(SETTLE)
	check(current() == into and rey.is_on_floor() and absf(spot(into).y - NEIGHBOUR_FLOOR) < NEAR, what)
