extends "res://tests/game_test.gd"
## The start screen: the title over Rey's home, what every key does, and Play or Quit. Rey waits until
## the player starts.

const PLACE: float = 1.0      ## px: closer than this, he (or the view) hasn't moved.
const HELD: int = 40          ## Frames an action is held: longer than the camera waits to look up or down.
const RUN: int = 30           ## Frames he runs, to see that he can.


func has_start_screen() -> bool:
	return true


func run() -> void:
	check(_curtain() > 0.5, "the game opens from black")
	check(screen_name() == "start_screen", "...on its start screen")
	check(not _is_hud_shown(), "...without the HUD")
	await _check_rey_waits()
	_check_controls()
	check(picked() == "Play", "Play is picked out")
	await press_key(KEY_S)
	check(picked() == "Quit", "S goes down to Quit")
	await press_key(KEY_W)
	check(picked() == "Play", "W goes back up to Play")
	await press_pad(JOY_BUTTON_DPAD_DOWN)
	check(picked() == "Quit", "so does a gamepad")
	await press_key(KEY_UP)
	await press_pad(JOY_BUTTON_A)
	check(screen_name() == "" and not _is_hud_shown(), "A on a gamepad starts the game")
	await frames(3)
	check(state() == &"Idle" and rey.is_on_floor(), "Rey stands there: A didn't make him jump too (%s)" % state())
	var from: float = rey.global_position.x
	Input.action_press("move_right")
	await frames(RUN)
	Input.action_release("move_right")
	check(rey.global_position.x > from + rey.run_speed * 0.3, "and now he runs")
	check(_is_hud_shown(), "...and the HUD has come back, once the title has faded out")


func _is_hud_shown() -> bool:
	return (main.get_node("HUD") as CanvasLayer).visible


## How black the screen is: 0 to 1.
func _curtain() -> float:
	return ((main.get("_screens") as GameScreens).get("_curtain") as ColorRect).color.a


## No key moves him or the view, nor closes the screen.
func _check_rey_waits() -> void:
	var from: Vector2 = rey.global_position
	var view: Vector2 = rey.camera.view_rect().position
	var poses: Dictionary[StringName, bool] = {}   # What he is drawn doing, as each key is held.
	for action: String in ["move_right", "jump", "attack", "roll", "up", "down", "pause"]:
		Input.action_press(action)
		await frames(HELD)
		poses[(rey.look.get("_sprite") as AnimatedSprite2D).animation] = true
		Input.action_release(action)
	check(rey.global_position.distance_to(from) < PLACE, "Rey waits: no key moves him")
	check(poses.keys() == [&"idle"], "...nor makes him look up %s" % [poses.keys()])
	check(rey.camera.view_rect().position.distance_to(view) < PLACE, "...nor the view")
	check(screen_name() == "start_screen", "...nor closes the screen")
	check(is_zero_approx(_curtain()), "the black has gone by now")


## The list names a key and a gamepad button for everything Rey does, as the Input Map has them.
func _check_controls() -> void:
	var list: ControlsList = screen().find_child("Controls", true, false) as ControlsList
	check(list != null, "the controls are on it")
	var listed: Array = []
	var is_named: bool = true
	for what: String in ControlsList.ROWS:
		listed.append_array(ControlsList.ROWS[what])
		is_named = is_named and not ControlsList.key_names(ControlsList.ROWS[what]).is_empty() \
				and not ControlsList.pad_names(ControlsList.ROWS[what]).is_empty()
	check(is_named, "...each with its key and its gamepad button")
	var missing: Array = Array(ACTIONS).filter(func(action: String) -> bool:
		return not listed.has(action) and action != "interact")   # Interact only does what up does at a door.
	check(missing.is_empty(), "...and none is missing %s" % [missing if not missing.is_empty() else ""])
	check(ControlsList.key_names(["attack"]) == PackedStringArray(["J"])
			and ControlsList.pad_names(["attack"]) == PackedStringArray(["X"]), "...such as J or X to strike")
