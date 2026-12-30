extends "res://tests/game_test.gd"
## The game starts with the view on Rey. (The camera was set before he was put in his place, so the view
## started over the next room and slid to him.)

const STILL: float = 4.0   ## The view may move this little (px) in the first second, as he only stands there.


func run() -> void:
	change_scene_to_file(MAIN_SCENE)   # Started again, to look from the very first frame.
	while current_scene == null or current_scene == main or _find_rey() == null:
		await process_frame
	main = current_scene
	rey = _find_rey()
	var first: Rect2 = rey.camera.view_rect()
	check(first.has_point(rey.global_position), "the game starts with Rey in view")
	await frames(60)
	var moved: float = first.position.distance_to(rey.camera.view_rect().position)
	check(moved < STILL, "and the view stays there: it moved %.0f px in the first second" % moved)
