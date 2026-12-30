extends SceneTree
## The base of the game's tests (tests/test_*.gd). Each test starts the real game (scenes/main.tscn)
## and overrides run(): a short script that puts Rey somewhere, presses actions, waits, and checks
## what happened. Each check prints a PASS or FAIL line; the test then quits, with exit code 1 if
## any check failed. Run one from the project folder:
## [codeblock]
## godot --headless --path . --fixed-fps 60 --script res://tests/test_moves.gd
## [/codeblock]
## or all of them with tests/run_tests.sh. --fixed-fps 60 makes every frame 1/60 s however fast the
## computer runs them, so the tests are quick and always play out the same. The game's physics takes more
## than one step in each: the tests count their time in frames of 1/60 s (frames()).

const MAIN_SCENE: String = "res://scenes/main.tscn"
const FRAMES_PER_SECOND: float = 60.0   ## What the tests call a frame.
const LOAD_WAIT_MS: int = 10000   ## At most this long (ms) waiting for rooms still loading, before quitting.
const NUDGE: Vector2 = Vector2(0.0, 60.0)   ## Rey's speed when put somewhere: a pixel a frame, down.
const ACTIONS: PackedStringArray = ["move_left", "move_right", "up", "down", "jump", "attack", "secondary",
		"roll", "interact", "heal", "pause", "parry"]

var main: Node
var rey: Player
var game: Node
var _checks: int = 0
var _failures: int = 0


func _initialize() -> void:
	GameScreens.has_start = has_start_screen()
	change_scene_to_file(MAIN_SCENE)
	_start.call_deferred()


## The test itself: each test overrides it (and may await in it).
func run() -> void:
	pass


## True for a test about enemies; the others play with none, so none gets in their way.
func has_enemies() -> bool:
	return false


## True for a test about the start screen; the others begin in the game at once.
func has_start_screen() -> bool:
	return false


func _start() -> void:
	while current_scene == null or _find_rey() == null:
		await physics_frame
	main = current_scene
	rey = _find_rey()
	rey.strike_freeze = 0.0   # No hit-stop: it is timed by the real clock, and with --fixed-fps
	rey.hurt_freeze = 0.0     # the frames run far faster than it, so the game would stand still.
	rey.parry_freeze = 0.0
	game = root.get_node("GameState")
	EnemySpawner.is_on = has_enemies()
	if not has_enemies():
		get_nodes_in_group(&"enemies").map(func(enemy: Node) -> void: enemy.queue_free())
	await frames(2)
	await run()
	await _settle()
	print("%d checks, %d failed" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


# --- Checking ------------------------------------------------------------------------------------

func check(is_ok: bool, what: String) -> void:
	_checks += 1
	if not is_ok:
		_failures += 1
	print(("PASS " if is_ok else "FAIL ") + what)


# --- Time and input ------------------------------------------------------------------------------

## Waits for count frames of 1/60 s.
func frames(count: int) -> void:
	for _step: int in roundi(count * Engine.physics_ticks_per_second / FRAMES_PER_SECOND):
		await physics_frame


## Presses an action for a few frames, then lets it go.
func tap(action: String, held: int = 2) -> void:
	Input.action_press(action)
	await frames(held)
	Input.action_release(action)


func release_all() -> void:
	for action: String in ACTIONS:
		Input.action_release(action)


## Presses a key and lets it go, as a player does. (tap() only presses an action: the menus' buttons
## don't feel that.) key is where it is on a QWERTY keyboard.
func press_key(key: Key) -> void:
	var event: InputEventKey = InputEventKey.new()
	event.physical_keycode = key
	event.keycode = key
	await _press(event)


## Presses a gamepad's button and lets it go.
func press_pad(button: JoyButton) -> void:
	var event: InputEventJoypadButton = InputEventJoypadButton.new()
	event.button_index = button
	await _press(event)


## It waits in drawn frames: they go on while the game is stopped, and through a hit's freeze.
func _press(event: InputEvent) -> void:
	for is_pressed: bool in [true, false]:
		event.set("pressed", is_pressed)
		Input.parse_input_event(event.duplicate() as InputEvent)
		await process_frame
		await process_frame


# --- Screens -------------------------------------------------------------------------------------

## The start screen, pause menu or end screen that shows now, or null.
func screen() -> MenuScreen:
	return (main.get("_screens") as GameScreens).shown()


## Which screen shows, by its scene in scenes/ui/ ("start_screen", "pause_menu" or "end_screen"), or "" in
## the game.
func screen_name() -> String:
	return screen().scene_file_path.get_file().get_basename() if screen() != null else ""


## The choice picked out on it.
func picked() -> String:
	var button: Control = root.gui_get_focus_owner()
	return str(button.name) if button != null else ""


## Waits until the game has started over, and takes its new scene and Rey.
func wait_for_new_game() -> void:
	var old: Node = main
	while current_scene == null or current_scene == old or _find_rey() == null:
		await process_frame
	main = current_scene
	rey = _find_rey()


# --- Rooms and Rey -------------------------------------------------------------------------------

func rooms() -> Dictionary:
	return main.get("_rooms")


func room(key: String) -> Node2D:
	return rooms().get(key) as Node2D


func current() -> String:
	return str(main.get("_current"))


## Makes key the current room and puts Rey at a point in it (px from its top-left). Its neighbours,
## which the game loads in the background, are loaded at once: with --fixed-fps the frames run far
## faster than the background loading, which goes at the computer's own pace.
func go(key: String, at: Vector2) -> void:
	main.call("_enter", key, false)
	for loading: String in (main.get("_loading") as Dictionary).keys():
		main.call("_room", loading)
	put(key, at)


func put(key: String, at: Vector2) -> void:
	place(room(key).global_position + at)


## Puts Rey at a point of the world. He starts with a nudge down: standing still, Godot would keep
## saying he is on the floor where he was, and he would hover there.
func place(at: Vector2) -> void:
	rey.global_position = at
	rey.velocity = NUDGE


## The states Rey goes through over count frames while he is in the room key, each once in a row:
## [Idle, Fall, Idle] if he stood, fell and stood again.
func states_in(key: String, count: int) -> Array[StringName]:
	var seen: Array[StringName] = []
	for _frame: int in count:
		await frames(1)
		if current() == key and (seen.is_empty() or seen.back() != state()):
			seen.append(state())
	return seen


## Where Rey's feet are in a room (px from its top-left).
func spot(key: String) -> Vector2:
	return rey.global_position - room(key).global_position


## The room's first child (or child of its children, if deep) that the test accepts.
func find_in(key: String, test: Callable, is_deep: bool = false) -> Node:
	var found: Array[Node] = room(key).find_children("*", "", is_deep, false) if is_deep else room(key).get_children()
	for node: Node in found:
		if test.call(node):
			return node
	return null


func state() -> StringName:
	return rey.states.current.name


## The z a canvas item is drawn at: its own, plus its parents' while it is relative to them.
func drawn_z(item: CanvasItem) -> int:
	var z: int = item.z_index
	var node: CanvasItem = item
	while node.z_as_relative and node.get_parent() is CanvasItem:
		node = node.get_parent() as CanvasItem
		z += node.z_index
	return z


# --- Painted rooms -------------------------------------------------------------------------------

const MANIFEST: String = "res://assets/art/%s/layers.json"   ## A painted room's layers and ledges.
const TILE: float = 48.0               ## px per tile (ledges are listed in tiles).
const LEDGE_DROP: float = 40.0         ## Rey is put this far (px) over a ledge's middle...
const LEDGE_SETTLE: int = 30           ## ...and falls onto it for this many frames.
const LEDGE_NEAR: float = 1.5          ## px: his feet this close to a ledge's line stand on it.
const REY_HALF_WIDTH: float = 48.0     ## Half Rey's body width (px): on a slope, his lower corner rests on it this far from his middle.
const NIGHT_LAYERS: Dictionary = {&"Sky": 0.86, &"Forest": 0.92, &"Gameplay": 1.0}   ## Night painting: layer, scroll.
const WINDOW_LAYERS: Dictionary = {&"Sky": 0.86, &"Gameplay": 1.0}   ## Indoors: the night through the windows, the room.
const ROOM_LAYER: Dictionary = {&"Gameplay": 1.0}                    ## Indoors without a window: the room alone.
const PAINTING: String = "Art/Gameplay/Gameplay0"   ## A painted room's layer in front, as big as the room...
const SOLID_ALPHA: float = 0.5         ## ...where a pixel more opaque than this is solid.


## A night painting's three layers scroll as painted, and the one with the path is drawn where it is
## (not lifted: the picture was placed so its path is on the floor line).
func check_night_layers(key: String) -> void:
	var is_right: bool = true
	for layer_name: StringName in NIGHT_LAYERS:
		var layer: Parallax2D = room(key).get_node_or_null(NodePath("Art/" + String(layer_name))) as Parallax2D
		is_right = is_right and layer != null and is_equal_approx(layer.scroll_scale.x, float(NIGHT_LAYERS[layer_name]))
	check(is_right, "its night painting is in three layers: sky, far forest and the room")
	var gameplay: Parallax2D = room(key).get_node_or_null("Art/Gameplay") as Parallax2D
	check(gameplay != null and is_zero_approx(gameplay.global_position.y - room(key).global_position.y),
			"...and the room's layer isn't lifted: its path is on the floor line as painted")


## An indoor night painting is the room's layer alone, or with windows the night seen through them
## behind it, scrolling a little slower; and the room's layer isn't lifted (the picture was placed so
## its floor is on the floor line).
func check_indoor_layers(key: String, has_windows: bool) -> void:
	var art: Node = room(key).get_node_or_null("Art")
	var layers: Array[Node] = art.find_children("*", "Parallax2D", false, false) if art != null else ([] as Array[Node])
	var expected: Dictionary = WINDOW_LAYERS if has_windows else ROOM_LAYER
	var is_right: bool = layers.size() == expected.size()
	for layer: Node in layers:
		is_right = is_right and expected.has(layer.name) \
				and is_equal_approx((layer as Parallax2D).scroll_scale.x, float(expected[layer.name]))
	check(is_right, "its night painting is the room%s" % (" and the night through its windows" if has_windows else " alone"))
	var gameplay: Parallax2D = art.get_node_or_null("Gameplay") as Parallax2D if art != null else null
	check(gameplay != null and is_zero_approx(gameplay.global_position.y - room(key).global_position.y),
			"...and the room's layer isn't lifted: its floor is on the floor line as painted")


## Drops Rey onto the middle of every ledge in a painted room's layers.json and checks each one holds
## him: his feet on the highest point of its line under his body (on a slope, his body's corner rests
## on it). A ledge that isn't a line of points from left to right inside the room doesn't hold him.
func check_ledges(key: String, what: String) -> void:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(MANIFEST % key))
	var manifest: Dictionary = parsed if parsed is Dictionary else {}
	var ledges: Array = manifest.get("ledges", [])
	var tiles: Array = manifest.get("room_tiles", [])
	var size: Vector2 = Vector2(float(tiles[0]), float(tiles[1])) * TILE if tiles.size() == 2 else Vector2.ZERO
	var held: int = 0
	for ledge: Array in ledges:
		var points: Array[Vector2] = []
		for point: Array in ledge:
			points.append(Vector2(float(point[0]), float(point[1])) * TILE)
		if not _is_line_in_room(points, size):
			print("  the ledge %s isn't a line of points from left to right inside the room" % [ledge])
			continue
		var index: int = floori((points.size() - 2) / 2.0)   # Its middle stretch.
		var middle: Vector2 = (points[index] + points[index + 1]) / 2.0
		put(key, middle - Vector2(0.0, LEDGE_DROP))
		await frames(LEDGE_SETTLE)
		var feet: Vector2 = spot(key)
		if rey.is_on_floor() and absf(feet.y - _highest_under(points, feet.x)) < LEDGE_NEAR:
			held += 1
		else:
			print("  the ledge at %s didn't hold him: he is at %s" % [middle.round(), feet.round()])
	check(not ledges.is_empty() and held == ledges.size(), "%s (%d of %d)" % [what, held, ledges.size()])


## True if the points (px) make a line: at least two, from left to right, inside a room of this size (px).
func _is_line_in_room(points: Array[Vector2], size: Vector2) -> bool:
	if points.size() < 2:
		return false
	for index: int in points.size():
		var point: Vector2 = points[index]
		var is_inside: bool = point.x >= 0.0 and point.y >= 0.0 and point.x <= size.x and point.y <= size.y
		if not is_inside or (index > 0 and point.x <= points[index - 1].x):
			return false
	return true


## The highest point (smallest y, px) of a line of points under Rey's body, his middle at x.
func _highest_under(points: Array[Vector2], x: float) -> float:
	var top: float = INF
	for index: int in points.size() - 1:
		var from: Vector2 = points[index]
		var to: Vector2 = points[index + 1]
		var left: float = maxf(from.x, x - REY_HALF_WIDTH)
		var right: float = minf(to.x, x + REY_HALF_WIDTH)
		for at: float in ([left, right] if left <= right else []):
			top = minf(top, lerpf(from.y, to.y, (at - from.x) / (to.x - from.x)))
	return top


## The image of a painted room's layer in front (null if it has none).
func painting(key: String) -> Image:
	var picture: Sprite2D = room(key).get_node_or_null(PAINTING) as Sprite2D
	if picture == null or picture.texture == null:
		return null
	var image: Image = picture.texture.get_image()
	if image == null or image.is_empty():
		return null
	if image.is_compressed():
		image.decompress()
	return image


## How much of a stretch (px, from the room's top-left) of a painted room's layer in front is solid:
## 0 to 1. The part of the stretch outside the painting counts as not solid.
func solid_share(key: String, area: Rect2i) -> float:
	var image: Image = painting(key)
	if image == null or area.get_area() == 0:
		return 0.0
	var inside: Rect2i = area.intersection(Rect2i(Vector2i.ZERO, image.get_size()))
	var solid: int = 0
	for row: int in range(inside.position.y, inside.end.y):
		for column: int in range(inside.position.x, inside.end.x):
			if image.get_pixel(column, row).a > SOLID_ALPHA:
				solid += 1
	return float(solid) / float(area.get_area())


## Holds an action until is_done says so, or for at most limit frames, then lets it go. With
## can_jump, he jumps whenever something stops him on the ground (a step), as a player would.
func hold(action: String, is_done: Callable, limit: int, can_jump: bool = false) -> void:
	const BLOCKED: int = 12     ## Frames without moving across before he jumps...
	const JUMP_HELD: int = 28   ## ...holding jump this long.
	const STILL: float = 1.0    ## px: moving less than this across in a frame, he isn't moving.
	Input.action_press(action)
	var last_x: float = rey.global_position.x
	var still: int = 0
	var jumping: int = 0
	for _frame: int in limit:
		await frames(1)
		if is_done.call():
			break
		jumping = maxi(jumping - 1, 0)
		if jumping == 0:
			Input.action_release("jump")
		still = still + 1 if absf(rey.global_position.x - last_x) < STILL else 0
		last_x = rey.global_position.x
		if can_jump and still >= BLOCKED and jumping == 0 and rey.is_on_floor():
			Input.action_press("jump")
			jumping = JUMP_HELD
			still = 0
	Input.action_release(action)
	Input.action_release("jump")


func _find_rey() -> Player:
	if current_scene == null:
		return null
	for child: Node in current_scene.get_children():
		if child is Player:
			return child
	return null


## Lets go of every action and waits for rooms still loading, so quitting doesn't cut a load short.
## It waits by the clock: the frames run far faster than the loading (thousands of them a second).
func _settle() -> void:
	release_all()
	var started: int = Time.get_ticks_msec()
	while not (main.get("_loading") as Dictionary).is_empty():
		if Time.get_ticks_msec() - started > LOAD_WAIT_MS:
			check(false, "rooms still loading %.0f s after the test: %s" % [LOAD_WAIT_MS / 1000.0,
					(main.get("_loading") as Dictionary).keys()])
			return
		await physics_frame
