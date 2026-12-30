extends "res://tests/game_test.gd"
## Running at a steady speed, Rey holds still on the screen while the world slides by: the camera moves
## when he does (on the physics steps), however many frames the screen draws between them. It used to
## move every drawn frame, so on a 120 Hz screen he shook by 5 px as he ran.

const FIELD: String = "farmlands_east"
const START: Vector2 = Vector2(300.0, 900.0)
const SETTLE: int = 110        ## Frames of running for the camera to settle behind him.
const MEASURED: int = 40       ## Drawn frames measured.
const FEW_STEPS: int = 40      ## Physics steps a second as it is measured: fewer than the frames drawn (60).
const STEADY: float = 0.6      ## He moves on screen by less than this a frame (px).


func run() -> void:
	check(Engine.physics_ticks_per_second >= 120, "the game moves things 120 times a second (%d)" % Engine.physics_ticks_per_second)
	Engine.physics_ticks_per_second = FEW_STEPS
	go(FIELD, START)
	await frames(20)
	Input.action_press("move_right")
	await frames(SETTLE)
	var last: float = _on_screen()
	var furthest: float = 0.0
	for _frame: int in MEASURED:
		await process_frame
		var now: float = _on_screen()
		furthest = maxf(furthest, absf(now - last))
		last = now
	release_all()
	check(furthest < STEADY, "running, he moves on the screen by %.2f px a frame at most" % furthest)


func _on_screen() -> float:
	return rey.get_global_transform_with_canvas().origin.x
