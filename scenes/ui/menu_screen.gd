class_name MenuScreen
extends CanvasLayer
## A screen over the game with choices to pick from: the start screen, the pause menu and the end
## screen, each a scene in scenes/ui/ with this script. Its choices are the MenuChoice buttons in its
## "Choices"; it says which one the player chose by the button's name (chosen), and scenes/ui/game_screens.gd
## does it. The arrow keys, W and S, a gamepad or the mouse pick one, and Enter, Space, a gamepad's A
## or a click choose it (Project Settings > Input Map: ui_up, ui_down and ui_accept).
##
## It works while the game is stopped, and its tweens go by the real time (a hit may have stopped the
## game's: Player.freeze).

signal chosen(choice: StringName)
signal closed   ## It has faded out.

const FADE_SECONDS: float = 0.18
const PICTURE_SHOWN: float = 0.5   ## Its pictures are drawn at this share of their size (Sharpness).

## Whether pausing again (Esc, or Start) closes it, like its first choice does.
@export var can_close: bool = true
## Its first choice is picked out this long after it opens (s), and pausing closes it from then on. It is
## for a screen that comes while the player is still playing: the key he jumps with, or pauses with, would
## close it unread.
@export var pick_delay: float = 0.0

var _is_ready: bool = false   ## Its first choice has been picked out.
var _is_done: bool = false    ## One choice ends it: as it fades, the others (and that one again) do nothing.

@onready var _screen: Control = $Screen
@onready var _choices: Container = %Choices


func _ready() -> void:
	for choice: MenuChoice in _choices.get_children():
		choice.pressed.connect(_on_pressed.bind(choice.name))
	_screen.modulate.a = 0.0
	_fade_to(1.0)
	var pick: Tween = create_tween().set_ignore_time_scale()
	pick.tween_callback(_pick_first).set_delay(pick_delay)


func _process(_delta: float) -> void:
	_screen.texture_filter = Sharpness.filter_for(PICTURE_SHOWN, get_viewport())


## Whether pausing closes it now.
func can_close_now() -> bool:
	return can_close and _is_ready


## Fades out, then frees itself.
func close() -> void:
	_is_done = true
	_fade_to(0.0).tween_callback(func() -> void:
		closed.emit()
		queue_free())


## Picks the first choice, unless the mouse has picked one already. (One still picked on a screen that is
## fading out doesn't count.)
func _pick_first() -> void:
	_is_ready = true
	var picked: Control = get_viewport().gui_get_focus_owner()
	if picked == null or not _screen.is_ancestor_of(picked):
		(_choices.get_child(0) as MenuChoice).grab_focus()


func _on_pressed(choice: StringName) -> void:
	if _is_done:
		return
	_is_done = true
	chosen.emit(choice)


func _fade_to(alpha: float) -> Tween:
	var fade: Tween = create_tween().set_ignore_time_scale()
	fade.tween_property(_screen, "modulate:a", alpha, FADE_SECONDS)
	return fade
