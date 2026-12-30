class_name MenuChoice
extends Button
## One choice of a menu (scenes/ui/menu_screen.gd). The picked one is lit (menu_theme.tres), and a small
## dagger points at it. Moving the mouse over a choice picks it, like the keys do, so there is
## never more than one lit.

const DAGGER: Texture2D = preload("res://assets/art/ui/menu_dagger.png")
const SHOWN: float = 0.5           ## The dagger is drawn at this share of its size.
const DAGGER_GAP: float = 14.0     ## From its point to the words (px).
const SLIDE: float = 16.0          ## It comes from this far left (px)...
const SLIDE_SECONDS: float = 0.12  ## ...in this long.
const HOVER_COLOR: StringName = &"font_hover_color"
const PICKED_COLOR: StringName = &"font_focus_color"

var _slide: float = 0.0:   ## How far left of its place the dagger is (px).
	set(value):
		_slide = value
		queue_redraw()


func _ready() -> void:
	focus_entered.connect(_on_focus_entered)
	focus_exited.connect(remove_theme_color_override.bind(HOVER_COLOR))


## Picked by the mouse only when it really moves: a pointer resting where a menu opens picks nothing.
func _gui_input(event: InputEvent) -> void:
	var motion: InputEventMouseMotion = event as InputEventMouseMotion
	if motion != null and not motion.relative.is_zero_approx() and not has_focus():
		grab_focus()


## Lit under the mouse only while it is picked: the keys may have picked another since.
func _on_focus_entered() -> void:
	add_theme_color_override(HOVER_COLOR, get_theme_color(PICKED_COLOR))
	var slide: Tween = create_tween().set_ignore_time_scale()   # A hit may have stopped the game's time.
	slide.tween_property(self, "_slide", 0.0, SLIDE_SECONDS).from(SLIDE).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)


func _draw() -> void:
	if not has_focus():
		return
	var drawn: Vector2 = DAGGER.get_size() * SHOWN
	var corner: Vector2 = Vector2(-DAGGER_GAP - drawn.x - _slide, (size.y - drawn.y) * 0.5)
	draw_texture_rect(DAGGER, Rect2(corner, drawn), false)
