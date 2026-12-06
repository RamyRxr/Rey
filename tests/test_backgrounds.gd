extends "res://tests/game_test.gd"
## The rooms' backgrounds: rooms side by side blend their backgrounds over a band at the line where
## they meet (the room on the right fades in as the one on the left fades out), a sky never fades
## out, and glows still add light. Village Lane shows its own far forest: Rey's Home, painted anew
## at night, no longer lends it its own. (No room has a glow in a background now: one is put in the
## Elderwood Edge's far forest to check that it adds light.)
## A night painting meets the next room's as painted: no mirrored strip of its edge lies over the next
## room's start (it showed as a ghost copy of what stands there). The Main House meets the Elderwood
## Edge's older painting in a straight cut too (a strip there would lay a ghost of its porch over the
## forest); an older painting with a room to its right would still blend into it, but none has one now
## (the Elderwood Edge, given one at the end, does: so the counts of strips are of real ones).
## Their backgrounds meet in a clean cut as well: blended, the older painting's paler forest showed
## as a box over the Main House's night.

const HOME: String = "reys_home"
const LANE: String = "village_lane"
const SQUARE: String = "village_square"
const HOUSE: String = "main_house"
const FARM: String = "farmlands"
const FIELD: String = "farmlands_east"
const EDGE: String = "elderwood_edge"
const CUT: float = 1.0   ## px: a band this narrow round a room's edge is a clean cut.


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
	main.call("_room", HOUSE)   # Loaded, not entered: only their backgrounds' bands are looked at.
	var edge: Node2D = main.call("_room", EDGE) as Node2D
	var cut: float = edge.global_position.x if edge != null else 0.0   # The Main House ends, the Elderwood Edge starts.
	check(_is_cut_at(HOUSE, &"Sky", &"fade_out", cut) and _is_cut_at(HOUSE, &"Forest", &"fade_out", cut)
			and _is_cut_at(EDGE, &"Sky", &"fade_in", cut) and _is_cut_at(EDGE, &"Forest", &"fade_in", cut),
			"the Main House's night backgrounds stop where the Elderwood Edge's older ones start, in a clean cut")
	var art: Node = edge.get_node_or_null("Art") if edge != null else null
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
	check(_strips(HOME) == 0 and _strips(LANE) == 0 and _strips(SQUARE) == 0,
			"the night paintings meet the next room's as painted: no mirrored strip over its start")
	main.call("_room", FARM)   # Loaded, not entered: only their edges are looked at.
	main.call("_room", FIELD)
	main.call("_room", HOUSE)
	check(_strips(FARM) == 0 and _strips(FIELD) == 0, "the Farmlands, then the Farmlands East, meet the next field and the Main House as painted")
	check(_strips(HOUSE) == 0, "the Main House meets the Elderwood Edge's older painting in a straight cut: no ghost of its porch over it")
	check(is_equal_approx(_band(SQUARE, &"Forest", &"fade_in_to"), square_x + band / 2.0)
			and is_equal_approx(_band(LANE, &"Forest", &"fade_out_from"), square_x - band / 2.0),
			"at the Square, the Lane's forest fades out as the Square's fades in")
	check(_band(LANE, &"Sky", &"fade_out_from") > 1.0e8, "a sky never fades out")
	if art != null:   # Last: the Edge's painting now carries on past its right edge, over nothing.
		art.call("add_right_seam", float((edge.get_meta("size_tiles", Vector2i.ZERO) as Vector2i).x) * TILE)
	check(_strips(EDGE) > 0, "an older painting with a room to its right still carries on over it")


## How many mirrored strips a room's paintings carry on past its right edge (-1: no such room or art).
func _strips(key: String) -> int:
	var loaded: Node2D = room(key)
	var art: Node = loaded.get_node_or_null("Art") if loaded != null else null
	return art.find_children("Seam*", "Sprite2D", true, false).size() if art != null else -1


## The room's first picture in a background layer.
func _picture(key: String, layer: StringName) -> Sprite2D:
	var node: Node = room(key).get_node_or_null(NodePath("Art/" + String(layer)))
	for child: Node in node.get_children() if node != null else []:
		if child is Sprite2D:
			return child as Sprite2D
	return null


## The layer's picture fades (in or out) in a clean cut at that x: its band is a hairline round it.
func _is_cut_at(key: String, layer: StringName, fade: String, x: float) -> bool:
	return absf(_band(key, layer, StringName(fade + "_from")) - x) <= CUT \
			and absf(_band(key, layer, StringName(fade + "_to")) - x) <= CUT


## A band setting of the layer's picture; one never set is the shader's default (no fade).
func _band(key: String, layer: StringName, setting: StringName) -> float:
	var material: ShaderMaterial = _picture(key, layer).material as ShaderMaterial
	var value: Variant = material.get_shader_parameter(setting) if material != null else null
	if value != null:
		return float(value)
	return -2.0e9 if String(setting).begins_with("fade_in") else 2.0e9
