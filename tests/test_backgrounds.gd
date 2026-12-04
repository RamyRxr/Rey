extends "res://tests/game_test.gd"
## The rooms' backgrounds: Village Lane shows Rey's Home's far forest (with the tower) and its lights,
## lined up with it, and rooms side by side blend their backgrounds over a band at the line where
## they meet: the room on the right fades in, a forest two rooms share is cut cleanly at the line
## between them, a sky never fades out, and glows still add light.

const HOME: String = "reys_home"
const LANE: String = "village_lane"
const SQUARE: String = "village_square"


func run() -> void:
	go(LANE, Vector2(1400.0, 900.0))
	await frames(20)
	var band: float = main.get("BACKGROUND_BAND")
	var lane_forest: Sprite2D = _picture(LANE, &"Forest")
	check(lane_forest != null and lane_forest.texture.resource_path.contains(HOME), "the Lane's far forest is Rey's Home's")
	var is_lined_up: bool = await _same_on_screen(HOME, LANE)
	check(is_lined_up, "...lined up with Home's own, wherever the camera is")
	var lane_x: float = room(LANE).global_position.x
	var square_x: float = room(SQUARE).global_position.x
	check(is_equal_approx(_band(LANE, &"Sky", &"fade_in_from"), lane_x - band / 2.0),
			"the Lane's sky fades in over a band at its left edge")
	var lane_cut: float = _band(LANE, &"Forest", &"fade_in_to") - _band(LANE, &"Forest", &"fade_in_from")
	var home_cut: float = _band(HOME, &"Forest", &"fade_out_to") - _band(HOME, &"Forest", &"fade_out_from")
	check(lane_cut <= 1.0 and home_cut <= 1.0 and is_equal_approx(_band(HOME, &"Forest", &"fade_out_from"),
			_band(LANE, &"Forest", &"fade_in_from")), "the forest it shares with Rey's Home is cut cleanly between them")
	check(_count(LANE, &"Forest", "Light") == _count(HOME, &"Forest", "Light"), "...with Rey's Home's lights in it")
	var glow: CanvasItem = room(HOME).get_node("Art/Forest").find_children("Light*", "Sprite2D", false, false)[0]
	check((glow.material as ShaderMaterial).shader.code.contains("blend_add"), "a glow still adds light")
	check(is_equal_approx(_band(SQUARE, &"Forest", &"fade_in_to"), square_x + band / 2.0)
			and is_equal_approx(_band(LANE, &"Forest", &"fade_out_from"), square_x - band / 2.0),
			"at the Square, the Lane's forest fades out as the Square's fades in")
	check(_band(LANE, &"Sky", &"fade_out_from") > 1.0e8, "a sky never fades out")


## The room's first picture in a background layer.
func _picture(key: String, layer: StringName) -> Sprite2D:
	var node: Node = room(key).get_node_or_null(NodePath("Art/" + String(layer)))
	for child: Node in node.get_children() if node != null else []:
		if child is Sprite2D:
			return child as Sprite2D
	return null


func _count(key: String, layer: StringName, prefix: String) -> int:
	return room(key).get_node(NodePath("Art/" + String(layer))).find_children(prefix + "*", "", false, false).size()


## A band setting of the layer's picture; one never set is the shader's default (no fade).
func _band(key: String, layer: StringName, setting: StringName) -> float:
	var material: ShaderMaterial = _picture(key, layer).material as ShaderMaterial
	var value: Variant = material.get_shader_parameter(setting) if material != null else null
	if value != null:
		return float(value)
	return -2.0e9 if String(setting).begins_with("fade_in") else 2.0e9


## Whether the two rooms' forest pictures (the same picture) are seen at the same place, to a pixel,
## at two camera positions: so they show as one.
func _same_on_screen(key_a: String, key_b: String) -> bool:
	var is_same: bool = true
	for at: float in [200.0, 1400.0]:
		put(LANE, Vector2(at, 900.0))
		await frames(60)
		is_same = is_same and _picture(key_a, &"Forest").global_position.distance_to(
				_picture(key_b, &"Forest").global_position) < 1.0
	return is_same
