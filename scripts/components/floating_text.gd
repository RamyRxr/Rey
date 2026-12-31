class_name FloatingText
extends RefCounted
## A short line of text that rises and fades where something happened: an item's name when Rey picks
## it up, or why a door won't open.

const SIZE: int = 30
const OUTLINE_SIZE: int = 8
const OUTLINE: Color = Color("#08080a")
const RISE: float = 70.0      ## px
const SECONDS: float = 1.8
const Z: int = 70             ## In front of the rooms' layers.
const MARGIN: float = 24.0    ## px: it stays this far inside the view's sides.


## Shows text centred on at (in parent's space), rising and fading out. By a side of the view it moves
## over, so that all of it can be read.
static func pop(parent: Node, at: Vector2, text: String) -> void:
	var label: Label = Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", SIZE)
	label.add_theme_constant_override("outline_size", OUTLINE_SIZE)
	label.add_theme_color_override("font_outline_color", OUTLINE)
	label.z_index = Z
	parent.add_child(label)
	# The label hasn't moved from parent's origin yet, so its space is still parent's.
	var view: Rect2 = label.get_global_transform_with_canvas().affine_inverse() * label.get_viewport_rect()
	var width: float = label.get_minimum_size().x
	var left: float = clampf(at.x - width / 2.0, view.position.x + MARGIN, view.end.x - MARGIN - width)
	label.position = Vector2(left, at.y)
	var rise: Tween = label.create_tween().set_parallel()
	rise.tween_property(label, "position:y", label.position.y - RISE, SECONDS)
	rise.tween_property(label, "modulate:a", 0.0, SECONDS).set_ease(Tween.EASE_IN)
	rise.chain().tween_callback(label.queue_free)
