extends "res://tests/game_test.gd"
## The pause menu: pausing stops the game, and it goes on where it was; or it starts over, with
## nothing kept from before.

const SQUARE: Vector2 = Vector2(700.0, 900.0)   ## On the path in the Village Square, with its soldiers about.
const LEFT_FROM: String = "farmlands_east"      ## The room he is in when he goes back to the start.
const RUN: int = 20      ## Frames he runs before the pause, and after.
const PAUSED: int = 40   ## Frames the pause is watched for: longer than its fade.
const FREEZE_MS: int = 250   ## A hit stops the game's time this long, by the real clock: long enough to pause in it.


func has_enemies() -> bool:
	return true


func run() -> void:
	go("village_square", SQUARE)
	await frames(RUN)
	await _check_pause()
	await _check_mouse()
	await _check_freeze()
	await _check_starting_over()


func _check_pause() -> void:
	Input.action_press("move_right")
	await frames(RUN)
	await _tap_pause()
	check(screen_name() == "pause_menu" and paused, "pausing opens the pause menu and stops the game")
	var stood: PackedVector2Array = _places()
	await _drawn(PAUSED)
	check(stood.size() > 1 and _places() == stood, "Rey and the %d enemies stand still behind it" % (stood.size() - 1))
	check(picked() == "Continue", "Continue is picked out")
	await _tap_pause()
	check(screen_name() == "" and not paused, "pausing again goes on with the game")
	await frames(RUN)
	check(rey.global_position.x > stood[0].x + 50.0, "Rey runs on")
	Input.action_release("move_right")
	await _tap_pause()
	await press_key(KEY_SPACE)
	check(screen_name() == "" and not paused, "so does Continue, with Space")
	await frames(3)
	check(rey.is_on_floor() and state() != &"Jump", "...and Rey doesn't jump from it")


## The mouse picks what it moves over, and a click chooses it.
func _check_mouse() -> void:
	await _tap_pause()
	await _drawn(PAUSED)
	var quit_choice: Vector2 = _middle_of("Quit")
	await _move_mouse(quit_choice, Vector2.ZERO)
	check(picked() == "Continue", "a mouse resting where Quit comes up doesn't pick it")
	await _move_mouse(quit_choice, Vector2(4.0, 0.0))
	check(picked() == "Quit", "moving over it does")
	await _move_mouse(_middle_of("Continue"), Vector2(0.0, -4.0))
	await _click(_middle_of("Continue"))
	check(screen_name() == "" and not paused, "a click on Continue goes on with the game")


## A hit stops the game's time for a moment: paused in that moment, the menu still opens and works.
func _check_freeze() -> void:
	rey.freeze(FREEZE_MS / 1000.0)
	await _tap_pause()
	await _drawn(PAUSED)
	check(is_zero_approx(Engine.time_scale), "paused in a hit's freeze, the game's time stands still")
	check(screen_name() == "pause_menu" and _shown_share() > 0.99, "...and the menu opens")
	await press_key(KEY_ENTER)
	OS.delay_msec(FREEZE_MS)
	await _drawn(PAUSED)
	check(screen_name() == "" and is_equal_approx(Engine.time_scale, 1.0), "...and the game's time runs again after it")


func _check_starting_over() -> void:
	game.call("find_item", "has_secret_key")
	game.call("set_respawn", "village_square", rey.global_position)
	game.set("is_kobo_defeated", true)
	game.set("killed_enemies", PackedStringArray(["village_square/Soldier1"]))
	GameScreens.has_start = true
	main.call("_enter", LEFT_FROM, false)   # The rooms beside it start loading, and are still at it as he leaves.
	put(LEFT_FROM, SQUARE)
	await _tap_pause()
	var loading: Array = (main.get("_loading") as Dictionary).values()
	await press_key(KEY_S)
	check(picked() == "StartOver", "S goes to Back to the start")
	await press_key(KEY_ENTER)
	await _tap_pause()
	check(paused and screen_name() == "pause_menu", "it fades to black, and pausing does nothing any more")
	await wait_for_new_game()
	check(screen_name() == "start_screen" and not paused, "it goes back to the start screen")
	check(current() == "reys_home", "...in Rey's home")
	var fresh: Node = (load("res://scripts/autoload/game_state.gd") as GDScript).new()
	var kept: PackedStringArray = []
	for property: Dictionary in fresh.get_script().get_script_property_list():
		if property["usage"] & PROPERTY_USAGE_SCRIPT_VARIABLE and game.get(property["name"]) != fresh.get(property["name"]):
			kept.append(property["name"])
	fresh.free()
	check(kept.is_empty(), "...with nothing kept from the game before %s" % (kept if not kept.is_empty() else ""))
	var is_left: bool = loading.any(func(path: String) -> bool:
		return ResourceLoader.load_threaded_get_status(path) != ResourceLoader.THREAD_LOAD_INVALID_RESOURCE)
	check(not loading.is_empty() and not is_left, "...nor any of the %d rooms that were still loading" % loading.size())


## How much of the screen shows, as it fades in: 0 to 1.
func _shown_share() -> float:
	return (screen().get_node("Screen") as Control).modulate.a


func _places() -> PackedVector2Array:
	var places: PackedVector2Array = [rey.global_position]
	for enemy: Node in get_nodes_in_group(&"enemies"):
		places.append((enemy as Node2D).global_position)
	return places


## Where a choice is in the window, which is tiny when the game runs without a display.
func _middle_of(choice: String) -> Vector2:
	return root.get_final_transform() * (screen().find_child(choice, true, false) as Control).get_global_rect().get_center()


## Puts the mouse somewhere, saying it moved by this much.
func _move_mouse(to: Vector2, by: Vector2) -> void:
	var motion: InputEventMouseMotion = InputEventMouseMotion.new()
	motion.position = to
	motion.global_position = to
	motion.relative = by
	Input.parse_input_event(motion)
	await _drawn(2)


func _click(at: Vector2) -> void:
	for is_pressed: bool in [true, false]:
		var button: InputEventMouseButton = InputEventMouseButton.new()
		button.button_index = MOUSE_BUTTON_LEFT
		button.position = at
		button.global_position = at
		button.pressed = is_pressed
		Input.parse_input_event(button)
		await _drawn(2)


## Taps pause and waits in drawn frames, which go on while the game is stopped.
func _tap_pause() -> void:
	Input.action_press("pause")
	await _drawn(2)
	Input.action_release("pause")
	await _drawn(2)


func _drawn(count: int) -> void:
	for _frame: int in count:
		await process_frame
