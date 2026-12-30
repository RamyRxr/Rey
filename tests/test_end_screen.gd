extends "res://tests/game_test.gd"
## The end screen: it thanks the player a moment after Rey takes the first Heart key, where the demo
## ends for now, and lets him keep exploring.

const BY_THE_ALTAR: Vector2 = Vector2(1300.0, 780.0)   ## In the Secret Room, right of the altar.
const FEET_BELOW: float = 60.0   ## px: Rey's feet this far under an item, he touches it.
const DRAWN: int = 6             ## Drawn frames to let a screen open or close.


func run() -> void:
	go("secret_room", BY_THE_ALTAR)
	await frames(10)
	await _take(Pickup.Item.MAP_PIECE)
	await frames(_wait())
	check(bool(game.get("has_map_piece")) and screen_name() == "", "taking the map piece alone ends nothing")
	await _take(Pickup.Item.HEART_KEY)
	check(bool(game.get("has_heart_key")) and screen_name() == "", "Rey takes the first Heart key, and the game goes on a moment")
	await _check_paused_before_it()
	await frames(_wait())
	await _drawn()
	check(screen_name() == "end_screen" and paused, "...then the end screen thanks the player, and the game stops")
	await press_key(KEY_SPACE)
	check(screen_name() == "end_screen", "a jump pressed as it opens doesn't close it")
	await press_key(KEY_ESCAPE)
	check(screen_name() == "end_screen", "...nor does a pause")
	await frames(roundi(screen().pick_delay * FRAMES_PER_SECOND) + DRAWN)
	check(picked() == "KeepExploring", "a moment later, Keep exploring is picked out")
	await press_key(KEY_ESCAPE)
	check(screen_name() == "" and not paused, "...and pausing then goes back to the game")
	game.call("use_key", "has_heart_key")   # The things he holds change again.
	await frames(_wait())
	check(screen_name() == "", "the end screen doesn't come again")


## Paused in the moment before it, the pause menu stays: the end screen waits its turn.
func _check_paused_before_it() -> void:
	await press_key(KEY_ESCAPE)
	await frames(_wait())
	await _drawn()
	check(screen_name() == "pause_menu", "paused just then, the end screen waits")
	await press_key(KEY_ENTER)
	check(screen_name() == "" and not paused, "...and the game goes on first")


## Lets a screen open or close.
func _drawn() -> void:
	for _frame: int in DRAWN:
		await process_frame


## Puts Rey on the item in the Secret Room.
func _take(item: Pickup.Item) -> void:
	var pickup: Pickup = find_in("secret_room", func(node: Node) -> bool: return node is Pickup and node.item == item) as Pickup
	check(pickup != null, "%s floats there" % Pickup.NAMES[item])
	if pickup != null:
		place(pickup.global_position + Vector2(0.0, FEET_BELOW))
		await frames(5)


## Frames a little longer than the end screen waits.
func _wait() -> int:
	return roundi((GameScreens.END_DELAY + 0.2) * FRAMES_PER_SECOND)
