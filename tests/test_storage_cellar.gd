extends "res://tests/game_test.gd"
## The Storage Cellar at night, under the Village Square: its painting is the room alone (it has no
## window), its floor on the floor line; Rey stands on the middle of its painted floor; every
## platform on it (the tall shelf and two of its shelves, the crates, the barrels, the table, the long
## shelf across the back) holds him; the ladder lies over the painted one, from the floor up into the
## shaft under the square's trapdoor (no higher: the square shows no ladder), which opens over the
## painted hatch; and the way out, up into the square, is at the ladder's top, while he climbs.

const CELLAR: String = "hidden_room"
const FLOOR_LINE: float = 864.0       ## The middle of the painted floor (px from the room's top).
const START: float = 1000.0           ## Where he stands on the floor first (px from the room's left).
const RAILS_LEFT: float = 643.0       ## The painted ladder's rails run from here...
const RAILS_RIGHT: float = 758.0      ## ...to here (px from the room's left)...
const HATCH_LEFT: float = 652.0       ## ...and the lit hatch over it from here...
const HATCH_RIGHT: float = 757.0      ## ...to here.
const LADDER: String = "Ladders/Ladder0/Shape"
const WAY_OUT: String = "Doors/DoorToVillageSquare"
const SHAFT_FOOT: float = 192.0       ## The shaft up to the trapdoor opens into the room here (px).
const SHAFT: String = "Exits/ExitToVillageSquare/Shape"
const NEAR_RAILS: float = 2.0         ## px: the ladder's sides this close to the rails lie on them.
const SETTLE: int = 30                ## Frames to land.
const DROP: float = 40.0              ## Rey is put this far (px) over where he stands, and falls onto it.
const NEAR: float = 1.5               ## px: feet this close to a line stand on it.


func run() -> void:
	go(CELLAR, Vector2(START, FLOOR_LINE - DROP))
	await frames(SETTLE)
	check(rey.is_on_floor() and absf(spot(CELLAR).y - FLOOR_LINE) < NEAR, "Rey stands on the middle of the cellar's floor")
	check_indoor_layers(CELLAR, false)
	await check_ledges(CELLAR, "every platform on the painting holds him")
	var ladder: Rect2 = _box(LADDER)
	check(absf(ladder.position.x - RAILS_LEFT) < NEAR_RAILS and absf(ladder.end.x - RAILS_RIGHT) < NEAR_RAILS
			and is_equal_approx(ladder.end.y, FLOOR_LINE) and ladder.position.y > 0.0 and ladder.position.y < SHAFT_FOOT,
			"the ladder lies over the painted one, from the floor up into the shaft, and no higher (%s)" % ladder)
	var way_out: Node = room(CELLAR).get_node_or_null(WAY_OUT)
	var area: Rect2 = way_out.get_meta("rect", Rect2()) as Rect2 if way_out != null else Rect2()
	var held_top: Vector2 = Vector2(ladder.get_center().x, ladder.position.y + Player.LADDER_TOP_MARGIN)
	check(area.has_point(held_top) and bool(way_out.get_meta("from_ladder", false)),
			"the way out into the square is at the ladder's top, while he climbs (%s)" % area)
	var shaft: Rect2 = _box(SHAFT)
	check(shaft.position.x <= HATCH_LEFT and shaft.end.x >= HATCH_RIGHT,
			"the shaft up to the square's trapdoor opens over the painted hatch (%s)" % shaft)


## A collision box's rect in the room (px from its top-left), or an empty one if it isn't there.
func _box(path: String) -> Rect2:
	var shape: CollisionShape2D = room(CELLAR).get_node_or_null(path) as CollisionShape2D
	var box: RectangleShape2D = shape.shape as RectangleShape2D if shape != null else null
	if box == null:
		return Rect2()
	var corner: Vector2 = room(CELLAR).to_local(shape.global_position) - box.size / 2.0
	return Rect2(corner, box.size)
