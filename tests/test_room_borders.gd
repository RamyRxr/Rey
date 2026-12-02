extends "res://tests/game_test.gd"
## Walking across each border between rooms side by side (world_layout.json's "sides"), both ways:
## Rey goes into the next room, and the camera doesn't jump.

const START_IN: float = 160.0     ## Rey starts this far (px) from the border...
const START_HEIGHT: float = 10.0   ## ...just above the floor line (the openings between rooms are at floor level).
const WALK: int = 70              ## Frames he walks: far enough to cross.
const SETTLE: int = 60
const SMOOTH: float = 80.0        ## The camera never moves more than this in a frame while he walks (px).


func run() -> void:
	game.set("is_kobo_defeated", true)   # Kobo's arena would hold Rey in the Main House.
	var layout: Dictionary = main.get("_layout")
	for left: String in layout:
		for right: String in layout[left].get("sides", []):
			var left_rect: Rect2 = layout[left]["rect"]
			var right_rect: Rect2 = layout[right]["rect"]
			if right_rect.position.x < left_rect.end.x - 1.0:
				continue   # Each border once, from its left room.
			var floor_y: float = minf(left_rect.end.y, right_rect.end.y) - left_rect.position.y - 192.0
			await _cross(left, right, Vector2(left_rect.size.x - START_IN, floor_y - START_HEIGHT), "move_right")
			await _cross(right, left, Vector2(START_IN, floor_y + left_rect.position.y - right_rect.position.y - START_HEIGHT),
					"move_left")


func _cross(from: String, to: String, at: Vector2, action: String) -> void:
	go(from, at)
	await frames(SETTLE)
	var jump: float = 0.0
	var view: Vector2 = rey.camera.get_screen_center_position()
	Input.action_press(action)
	for _frame: int in WALK:
		await frames(1)
		var now: Vector2 = rey.camera.get_screen_center_position()
		jump = maxf(jump, now.distance_to(view))
		view = now
	Input.action_release(action)
	check(current() == to, "walking from %s, Rey crosses into %s (%s)" % [from, to, current()])
	check(jump < SMOOTH, "...and the camera follows smoothly (biggest step %d px)" % jump)
