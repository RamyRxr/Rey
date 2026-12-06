extends "res://tests/game_test.gd"
## The rooms' backgrounds: rooms side by side blend their backgrounds over a band at the line where
## they meet (the room on the right fades in as the one on the left fades out), a sky never fades
## out, and glows still add light. Village Lane shows its own far forest: Rey's Home, painted anew
## at night, no longer lends it its own. The Main House ends the map: with no room to its right, its
## far forest shows whole up to its east edge, never fading out. (No room has a glow in a background
## now: one is put in the Main House's far forest to check that it adds light.)

const HOME: String = "reys_home"
const LANE: String = "village_lane"
const SQUARE: String = "village_square"
const HOUSE: String = "main_house"
const NEVER: float = 1.0e8   ## px: a fade set past this never happens.


func run() -> void:
	go(LANE, Vector2(1400.0, 900.0))
	await frames(20)
	var band: float = main.get("BACKGROUND_BAND")
	var lane_forest: Sprite2D = _picture(LANE, &"Forest")
	check(lane_forest != null and lane_forest.texture.resource_path.contains(LANE), "the Lane's far forest is its own")
	var lane_x: float = room(LANE).global_position.x
	var square_x: float = room(SQUARE).global_position.x
	check(is_equal_approx(_band(LANE, &"Sky", &"fade_in_from"), lane_x - band / 2.0),
			"the Lane's sky fades in over a band at its left edge")
	check(is_equal_approx(_band(LANE, &"Forest", &"fade_in_to"), lane_x + band / 2.0)
			and is_equal_approx(_band(HOME, &"Forest", &"fade_out_from"), lane_x - band / 2.0),
			"at the Lane, Rey's Home's forest fades out as the Lane's fades in")
	check(is_equal_approx(_band(SQUARE, &"Forest", &"fade_in_to"), square_x + band / 2.0)
			and is_equal_approx(_band(LANE, &"Forest", &"fade_out_from"), square_x - band / 2.0),
			"at the Square, the Lane's forest fades out as the Square's fades in")
	check(_band(LANE, &"Sky", &"fade_out_from") > NEVER, "a sky never fades out")
	var house: Node2D = main.call("_room", HOUSE) as Node2D   # Loaded, not entered: only its backgrounds are looked at.
	check(house != null and _band(HOUSE, &"Forest", &"fade_out_from") > NEVER,
			"the Main House ends the map: its far forest shows whole up to its east edge, never fading out")
	var art: Node = house.get_node_or_null("Art") if house != null else null
	var forest: Node = art.get_node_or_null("Forest") if art != null else null
	var glow: Sprite2D = Sprite2D.new()   # A lamp's glow, adding light, in its far forest...
	var additive: CanvasItemMaterial = CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	glow.material = additive
	if forest != null:
		forest.add_child(glow)
		art.call("set_background_bands", band, true, false)   # ...banded, as when the room is placed.
	var banded: ShaderMaterial = glow.material as ShaderMaterial
	check(banded != null and banded.shader.code.contains("blend_add"), "a glow in a background still adds light")


## The room's first picture in a background layer.
func _picture(key: String, layer: StringName) -> Sprite2D:
	var node: Node = room(key).get_node_or_null(NodePath("Art/" + String(layer)))
	for child: Node in node.get_children() if node != null else []:
		if child is Sprite2D:
			return child as Sprite2D
	return null


## A band setting of the layer's picture; one never set is the shader's default (no fade).
func _band(key: String, layer: StringName, setting: StringName) -> float:
	var material: ShaderMaterial = _picture(key, layer).material as ShaderMaterial
	var value: Variant = material.get_shader_parameter(setting) if material != null else null
	if value != null:
		return float(value)
	return -2.0e9 if String(setting).begins_with("fade_in") else 2.0e9
