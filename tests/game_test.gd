extends SceneTree
## The base of the game's tests (tests/test_*.gd). Each test starts the real game (scenes/main.tscn)
## and overrides run(): a short script that puts Rey somewhere, presses actions, waits, and checks
## what happened. Each check prints a PASS or FAIL line; the test then quits, with exit code 1 if
## any check failed. Run one from the project folder:
## [codeblock]
## godot --headless --path . --fixed-fps 60 --script res://tests/test_moves.gd
## [/codeblock]
## or all of them with tests/run_tests.sh. --fixed-fps 60 makes every frame 1/60 s however fast the
## computer runs them, so the tests are quick and always play out the same.

const MAIN_SCENE: String = "res://scenes/main.tscn"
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
	change_scene_to_file(MAIN_SCENE)
	_start.call_deferred()


## The test itself: each test overrides it (and may await in it).
func run() -> void:
	pass


## True for a test about enemies; the others play with none, so none gets in their way.
func has_enemies() -> bool:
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

func frames(count: int) -> void:
	for _frame: int in count:
		await physics_frame


## Presses an action for a few frames, then lets it go.
func tap(action: String, held: int = 2) -> void:
	Input.action_press(action)
	await frames(held)
	Input.action_release(action)


func release_all() -> void:
	for action: String in ACTIONS:
		Input.action_release(action)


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
