extends "res://tests/game_test.gd"
## The Vault at night, the cellar under the Main House: its painting is the room alone (it has no
## window), its floor on the floor line; Rey stands on the middle of its painted floor; every platform
## on it (the tall shelf and one of its shelves, the crates, the sacks, the table, the wall shelf, a
## barrel, a crate, the barrels by the far wall) holds him; the shaft down from the hall's trapdoor
## opens over the painted hatch; the secret door lies over the painted one on the left wall, its
## foot on the floor; and nothing of the hall above is drawn over its ceiling (the hall's painting
## carries on a little past its floor, under the vault's).

const VAULT: String = "vault"
const FLOOR_LINE: float = 816.0       ## The middle of the painted floor (px from the room's top).
const START: float = 1100.0           ## Where he stands on the floor first (px from the room's left).
const HATCH_LEFT: float = 1481.0      ## The painted hatch in the ceiling runs from here...
const HATCH_RIGHT: float = 1620.0     ## ...to here (px from the room's left).
const DOOR_MIDDLE: float = 135.0      ## The middle of the painted secret door.
const SHAFT: String = "Exits/ExitToMainHouseHall/Shape"
const SECRET_DOOR: String = "Doors/DoorToSecretRoom"
const HALL: String = "main_house_hall"
const MOVING_LAYER: String = "Art/Gameplay"   ## A room's layer that moves with the gameplay.
const SETTLE: int = 30                ## Frames to land.
const DROP: float = 40.0              ## Rey is put this far (px) over where he stands, and falls onto it.
const NEAR: float = 1.5               ## px: feet this close to a line stand on it.


func run() -> void:
	go(VAULT, Vector2(START, FLOOR_LINE - DROP))
	await frames(SETTLE)
	check(rey.is_on_floor() and absf(spot(VAULT).y - FLOOR_LINE) < NEAR, "Rey stands on the middle of the vault's floor")
	check_indoor_layers(VAULT, false)
	await check_ledges(VAULT, "every platform on the painting holds him")
	_check_shaft()
	_check_secret_door()
	_check_hall_under()


## The way up to the hall (the shaft its trapdoor drops him down) opens over the painted hatch.
func _check_shaft() -> void:
	var shape: CollisionShape2D = room(VAULT).get_node_or_null(SHAFT) as CollisionShape2D
	var box: RectangleShape2D = shape.shape as RectangleShape2D if shape != null else null
	var left: float = shape.position.x - box.size.x / 2.0 if box != null else INF
	var right: float = shape.position.x + box.size.x / 2.0 if box != null else -INF
	check(left <= HATCH_LEFT and right >= HATCH_RIGHT,
			"the shaft down from the hall's trapdoor opens over the painted hatch (%d to %d px)" % [left, right])


## The secret door's area takes in the painted door and stands on the floor.
func _check_secret_door() -> void:
	var door: Node = room(VAULT).get_node_or_null(SECRET_DOOR)
	var area: Rect2 = door.get_meta("rect", Rect2()) as Rect2 if door != null else Rect2()
	check(area.has_point(Vector2(DOOR_MIDDLE, FLOOR_LINE - 1.0)) and is_equal_approx(area.end.y, FLOOR_LINE),
			"the secret door lies over the painted one, its foot on the floor (%s)" % area)


## Every picture of the hall's room layer that reaches into the vault is drawn under the vault's own.
func _check_hall_under() -> void:
	var vault_layer: CanvasItem = room(VAULT).get_node_or_null(MOVING_LAYER) as CanvasItem
	var hall_layer: Node = room(HALL).get_node_or_null(MOVING_LAYER)
	var size: Vector2 = Vector2(room(VAULT).get_meta("size_tiles", Vector2i.ZERO) as Vector2i) * TILE
	var vault_area: Rect2 = Rect2(room(VAULT).global_position, size)
	var pictures: Array[Node] = hall_layer.get_children() if hall_layer != null else ([] as Array[Node])
	var over: int = 0
	var reaching: int = 0
	for child: Node in pictures:
		var picture: Sprite2D = child as Sprite2D
		if picture == null or not (picture.global_transform * picture.get_rect()).intersects(vault_area):
			continue
		reaching += 1
		if vault_layer == null or drawn_z(picture) >= drawn_z(vault_layer):
			over += 1
	check(vault_layer != null and hall_layer != null and reaching > 0 and over == 0,
			"nothing of the hall's room layer is drawn over the vault's ceiling (%d of %d reaching in)" % [over, reaching])
