class_name HudItems
extends Control
## The HUD, top right: the keys and the map piece Rey has found, each on its iron plate, in a row in
## the order he found them (GameState.items_held()). A new one pops in, big and bright, and settles;
## a key fades out once it has opened its lock (GameState.use_key). The row lays out a holder for each
## plate, and the plate pops inside it: a row sets the scale of what it lays out back to 1. Its
## pictures are cut by blender/build_hud.py at twice their size here (filtered by how big the screen
## shows them: Sharpness).

const GAME_STATE: NodePath = ^"/root/GameState"
## Each item's plate, by its GameState flag (Pickup.FLAGS).
const PLATES: Dictionary = {
	"has_kobo_key": preload("res://assets/art/ui/found_kobo_key.png"),
	"has_secret_key": preload("res://assets/art/ui/found_secret_key.png"),
	"has_heart_key": preload("res://assets/art/ui/found_heart_key.png"),
	"has_map_piece": preload("res://assets/art/ui/found_map_piece.png"),
}
const PLATE: String = "Plate"                  ## The plate's name in its holder.
const SHOWN: float = 0.5                       ## The plates are drawn at this share of their size.
const MARGIN: Vector2 = Vector2(36.0, 28.0)    ## The row's top right, in from the screen's (as the HUD's left side).
const GAP: int = 8                             ## Between the plates (px).
const POP_SCALE: float = 1.7                   ## A new plate starts this big...
const POP_FLASH: Color = Color(2.2, 2.2, 2.2)  ## ...and this bright...
const POP_SECONDS: float = 0.5                 ## ...and settles in this long.
const FADE_SECONDS: float = 0.6                ## A used key's plate fades out this long.

var _row: HBoxContainer
var _holders: Dictionary = {}   ## Flag -> the holder of its plate, for the items shown, left to right.


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	_row = HBoxContainer.new()
	_row.name = "Row"
	_row.mouse_filter = MOUSE_FILTER_IGNORE
	_row.alignment = BoxContainer.ALIGNMENT_END
	_row.add_theme_constant_override("separation", GAP)
	_row.anchor_left = 1.0
	_row.anchor_right = 1.0
	_row.offset_left = -MARGIN.x
	_row.offset_right = -MARGIN.x
	_row.offset_top = MARGIN.y
	_row.grow_horizontal = Control.GROW_DIRECTION_BEGIN   # It grows to the left as plates are added.
	add_child(_row)
	var game: Node = get_node_or_null(GAME_STATE)
	if game != null:
		game.connect("items_changed", _on_items_changed)
	_on_items_changed()


func _process(_delta: float) -> void:
	texture_filter = Sharpness.filter_for(SHOWN, get_viewport())


## The items whose plates show (not those fading out), left to right.
func shown_items() -> PackedStringArray:
	return PackedStringArray(_holders.keys())


func _on_items_changed() -> void:
	var game: Node = get_node_or_null(GAME_STATE)
	var held: PackedStringArray = game.call("items_held") if game != null else PackedStringArray()
	var shown: Dictionary = {}
	for flag: String in _holders:
		if held.has(flag):
			shown[flag] = _holders[flag]
		else:
			_fade_out(_holders[flag] as Control)
	for flag: String in held:
		if not shown.has(flag) and PLATES.has(flag):
			var holder: Control = _holder(flag)
			_row.add_child(holder)
			_pop_in(holder.get_node(PLATE) as TextureRect)
			shown[flag] = holder
	_holders = shown


## A plate in its holder: the row lays out the holder, and the plate fills it.
func _holder(flag: String) -> Control:
	var texture: Texture2D = PLATES[flag]
	var holder: Control = Control.new()
	holder.name = flag.trim_prefix("has_").to_pascal_case()
	holder.custom_minimum_size = texture.get_size() * SHOWN
	holder.size_flags_vertical = Control.SIZE_SHRINK_BEGIN   # Its own height: the plate's middle is its pivot.
	holder.mouse_filter = MOUSE_FILTER_IGNORE
	var plate: TextureRect = TextureRect.new()
	plate.name = PLATE
	plate.texture = texture
	plate.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	plate.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	plate.mouse_filter = MOUSE_FILTER_IGNORE
	plate.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	plate.pivot_offset = holder.custom_minimum_size / 2.0
	holder.add_child(plate)
	return holder


func _pop_in(plate: TextureRect) -> void:
	plate.scale = Vector2.ONE * POP_SCALE
	plate.modulate = POP_FLASH
	var pop: Tween = plate.create_tween().set_parallel()
	pop.tween_property(plate, "scale", Vector2.ONE, POP_SECONDS).from(Vector2.ONE * POP_SCALE) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_property(plate, "modulate", Color.WHITE, POP_SECONDS).from(POP_FLASH)


func _fade_out(holder: Control) -> void:
	var fade: Tween = holder.create_tween()
	fade.tween_property(holder, "modulate:a", 0.0, FADE_SECONDS)
	fade.tween_callback(holder.queue_free)
