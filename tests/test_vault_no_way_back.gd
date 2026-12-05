extends "res://tests/game_test.gd"
## In the vault, the trapdoor's ladder is broken: from every platform, jumping every way and steering
## for every length of time, with or without a double jump, Rey must never get back up into the hall.

const VAULT: String = "vault"
const PAINTING_SCALE: float = 1920.0 / 1659.0   ## The vault's painting px -> room px.
const FEET_ABOVE: float = 31.0                  ## Put a little above each platform (px).
## Platform spots in the painting's px.
const SPOTS: Array[Vector2] = [Vector2(1310, 685), Vector2(1250, 685), Vector2(1380, 685), Vector2(1500, 566),
		Vector2(1460, 566), Vector2(1590, 566), Vector2(880, 592), Vector2(800, 560), Vector2(700, 446),
		Vector2(560, 446), Vector2(300, 417), Vector2(440, 464), Vector2(1200, 685), Vector2(1600, 685)]
const STEER_SECONDS: Array[float] = [0.0, 0.1, 0.2, 0.3, 0.45, 0.6, 0.9]
const SETTLE: int = 15        ## Frames to land before each jump...
const JUMP_FRAMES: int = 110  ## ...and to watch it.
const DOUBLE_JUMP_AT: Array[int] = [-1, 14, 22, 30]   ## Frames into the jump he jumps again (-1: he doesn't).


func run() -> void:
	main.call("_enter", VAULT, false)
	await frames(60)
	var escapes: int = 0
	var tries: int = 0
	for spot: Vector2 in SPOTS:
		for direction: float in [-1.0, 0.0, 1.0]:
			for seconds: float in (STEER_SECONDS if direction != 0.0 else [0.0] as Array[float]):
				for again: int in DOUBLE_JUMP_AT:
					tries += 1
					if await _escapes(spot, direction, seconds, again):
						escapes += 1
	check(escapes == 0, "from %d jumps in the vault, none gets back up into the hall (%d did)" % [tries, escapes])


func _escapes(spot: Vector2, direction: float, seconds: float, again: int) -> bool:
	release_all()
	put(VAULT, spot * PAINTING_SCALE - Vector2(0.0, FEET_ABOVE))
	await frames(SETTLE)
	Input.action_press("jump")
	var steer: String = "move_right" if direction > 0.0 else "move_left"
	var has_escaped: bool = false
	for frame: int in JUMP_FRAMES:
		if direction != 0.0 and frame < seconds * 60.0:
			Input.action_press(steer)
		else:
			Input.action_release(steer)
		if frame == again - 1:
			Input.action_release("jump")
		elif frame == again:
			Input.action_press("jump")
		await frames(1)
		has_escaped = has_escaped or current() != VAULT
	release_all()
	if has_escaped:
		main.call("_enter", VAULT, false)
	return has_escaped
