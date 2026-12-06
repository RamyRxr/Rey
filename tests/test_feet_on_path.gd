extends "res://tests/game_test.gd"
## Rey's feet on the painted paths. Some paintings drew their floor line on the far edge of the path,
## so he seemed to float behind it: their layers that move with the gameplay are drawn a little
## higher (RoomArt.PATH_LIFT), so his boots land on the middle of the path. Only those layers move:
## the floor he stands on stays, the far backgrounds stay lined up with the next room's, rooms whose
## path was already right are as they were, and a lifted painting still reaches past the view's bottom:
## the rows its lift leaves bare at the room's bottom are drawn with it, over the far forest (the rest
## of what carries it on below the room is drawn under every room's own art).
## (The night paintings of Rey's Home, Village Lane, the Village Square and both Farmlands rooms have
## their paths on the floor line already: tests/test_reys_home.gd, tests/test_village_lane.gd,
## tests/test_village_square.gd, tests/test_farmlands.gd, tests/test_farmlands_east.gd.)

const LIFTED: Dictionary = {   ## Room: [where Rey stands (px from its left), its floor line (px from its top)].
	"elderwood_edge": [345.0, 960.0],
}
const UNLIFTED: String = "village_square"
const DROP: float = 40.0   ## Rey is put this far (px) over the floor, and falls onto it.
const MOVING: StringName = &"Gameplay"   ## The layer with the path, which moves with the gameplay...
const FAR: StringName = &"Forest"        ## ...and a far background, which doesn't.


func run() -> void:
	for key: String in LIFTED:
		await _lifted(key)
	go(UNLIFTED, Vector2(1440.0, 860.0))
	await frames(4)
	check(is_zero_approx(_offset(UNLIFTED, MOVING)), "the Village Square's path, already right, is not lifted")


func _lifted(key: String) -> void:
	var stand: Array = LIFTED[key]
	var floor_line: float = float(stand[1])
	go(key, Vector2(float(stand[0]), floor_line - DROP))
	await frames(30)
	var lift: float = float(RoomArt.PATH_LIFT.get(StringName(key), 0.0))
	check(lift > 0.0 and is_equal_approx(_offset(key, MOVING), -lift),
			"%s's path is drawn %d px higher, so Rey stands on its middle" % [key, lift])
	check(rey.is_on_floor() and absf(spot(key).y - floor_line) < 1.0,
			"...while the floor he stands on stays at %d (his feet at %.1f)" % [floor_line, spot(key).y])
	var far: Parallax2D = room(key).get_node(NodePath("Art/" + String(FAR))) as Parallax2D
	var art_y: float = (room(key).get_node("Art") as Node2D).global_position.y
	check(is_equal_approx(far.scroll_offset.y, -art_y * (1.0 - far.scroll_scale.y)),
			"...and its far forest stays put, lined up with the next room's")
	var bottom: float = room(key).global_position.y + float((room(key).get_meta("camera_limits") as Rect2i).end.y)
	check(_painting_bottom(key) >= bottom, "...and the painting still reaches past the bottom of the view")
	var bare: Vector2 = Vector2(room(key).global_position.x + float(stand[0]), bottom - lift / 2.0)
	check(_top_z_at(key, MOVING, bare) > drawn_z(far),
			"...the rows its lift leaves bare at the bottom drawn with it, over the far forest")


## The highest z (as drawn) of the layer's pictures that cover that world spot.
func _top_z_at(key: String, layer: StringName, at: Vector2) -> int:
	var top: int = RenderingServer.CANVAS_ITEM_Z_MIN - 1
	for item: Node in room(key).get_node(NodePath("Art/" + String(layer))).get_children():
		var picture: Sprite2D = item as Sprite2D
		if picture != null and picture.texture != null and (picture.global_transform * picture.get_rect()).has_point(at):
			top = maxi(top, drawn_z(picture))
	return top


## How far (px) a layer that moves with the gameplay is drawn from the room's top: where it is on screen.
func _offset(key: String, layer: StringName) -> float:
	var parallax: Parallax2D = room(key).get_node(NodePath("Art/" + String(layer))) as Parallax2D
	return parallax.global_position.y - room(key).global_position.y


## The bottom (world px) of the lowest picture in the room's layers that move with the gameplay.
func _painting_bottom(key: String) -> float:
	var bottom: float = -INF
	for child: Node in room(key).get_node("Art").get_children():
		var layer: Parallax2D = child as Parallax2D
		if layer == null or layer.scroll_scale != Vector2.ONE:
			continue
		for item: Node in layer.get_children():
			var picture: Sprite2D = item as Sprite2D
			if picture != null and picture.texture != null:
				bottom = maxf(bottom, (picture.global_transform * picture.get_rect()).end.y)
	return bottom
