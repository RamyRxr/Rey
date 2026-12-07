extends "res://tests/game_test.gd"
## The Secret Room at night, behind the vault's secret door: its painting is the room alone (it has
## no window), its floor on the floor line; Rey stands on the middle of its painted floor; every
## platform on it (the crates and the chest by the well, the braziers, the altar, the chest, the
## crates by the door) holds him; the secret door back to the vault lies over the painted one on the
## right, its foot on the floor; the well's chain is climbable where it is painted, from under the
## beam down to where Rey standing on the floor takes hold of it, and the way up to the Main House is
## at its top; and the map piece and the first Heart key float over the altar, where the painting no
## longer has them.

const SECRET: String = "secret_room"
const FLOOR_LINE: float = 864.0       ## The middle of the painted floor (px from the room's top).
const START: float = 1000.0           ## Where he stands on the floor first (px from the room's left).
const DOOR_MIDDLE: float = 1811.0     ## The middle of the painted door back to the vault.
const DOOR: String = "Doors/DoorToVault"
const WAY_UP: String = "Doors/DoorToMainHouse"
const CHAIN: String = "Ladders/Chain0/Shape"
const CHAIN_MIDDLE: float = 286.5     ## The painted chain hangs here (px from the room's left)...
const BEAM: float = 160.0             ## ...from under the beam above (px from the room's top).
const NEAR_CHAIN: float = 3.0         ## px: the climbable chain's middle this close to the painted one.
const ALTAR: Rect2 = Rect2(890.0, 480.0, 240.0, 130.0)   ## Over the altar, where its things float (px).
const SETTLE: int = 30                ## Frames to land.
const DROP: float = 40.0              ## Rey is put this far (px) over where he stands, and falls onto it.
const NEAR: float = 1.5               ## px: feet this close to a line stand on it.


func run() -> void:
	go(SECRET, Vector2(START, FLOOR_LINE - DROP))
	await frames(SETTLE)
	check(rey.is_on_floor() and absf(spot(SECRET).y - FLOOR_LINE) < NEAR, "Rey stands on the middle of the secret room's floor")
	check_indoor_layers(SECRET, false)
	_check_altar()   # Before he stands on the altar, which takes them.
	await check_ledges(SECRET, "every platform on the painting holds him")
	_check_door(DOOR, DOOR_MIDDLE, "the door back to the vault lies over the painted one")
	_check_chain()


## A door's area takes in the middle of what is painted for it, and stands on the floor.
func _check_door(path: String, middle: float, what: String) -> void:
	var door: Node = room(SECRET).get_node_or_null(path)
	var area: Rect2 = door.get_meta("rect", Rect2()) as Rect2 if door != null else Rect2()
	check(area.has_point(Vector2(middle, FLOOR_LINE - 1.0)) and is_equal_approx(area.end.y, FLOOR_LINE),
			"%s, its foot on the floor (%s)" % [what, area])


## The chain's area lies over the painted chain, from under the beam down to where Rey, standing on
## the floor, holds it (his middle); the way up takes in where he holds its top.
func _check_chain() -> void:
	var shape: CollisionShape2D = room(SECRET).get_node_or_null(CHAIN) as CollisionShape2D
	var box: RectangleShape2D = shape.shape as RectangleShape2D if shape != null else null
	var chain: Rect2 = Rect2(room(SECRET).to_local(shape.global_position) - box.size / 2.0, box.size) \
			if box != null else Rect2()
	var is_chain: bool = shape != null and bool(shape.get_parent().get_meta("is_chain", false))
	check(is_chain and absf(chain.get_center().x - CHAIN_MIDDLE) < NEAR_CHAIN and chain.position.y < BEAM
			and chain.has_point(Vector2(CHAIN_MIDDLE, FLOOR_LINE + Player.MIDDLE.y)),
			"the well's chain is climbable where it is painted, down to Rey's reach from the floor (%s)" % chain)
	var way_up: Node = room(SECRET).get_node_or_null(WAY_UP)
	var area: Rect2 = way_up.get_meta("rect", Rect2()) as Rect2 if way_up != null else Rect2()
	var held_top: Vector2 = Vector2(chain.get_center().x, chain.position.y + Player.LADDER_TOP_MARGIN)
	check(area.has_point(held_top) and bool(way_up.get_meta("from_ladder", false)),
			"the way up to the Main House is at its top, while he climbs (%s)" % area)


## The map piece and the first Heart key float over the altar.
func _check_altar() -> void:
	var items: Array[Pickup.Item] = []
	for node: Node in room(SECRET).get_children():
		var pickup: Pickup = node as Pickup
		if pickup != null and ALTAR.has_point(pickup.position):
			items.append(pickup.item)
	check(items.size() == 2 and items.has(Pickup.Item.MAP_PIECE) and items.has(Pickup.Item.HEART_KEY),
			"the map piece and the first Heart key float over the altar (%s)" % [items])
