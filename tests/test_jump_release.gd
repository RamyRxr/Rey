extends "res://tests/game_test.gd"
## Letting go of jump early cuts a jump short whatever Rey does by then: striking, or after a parry (it
## did only while he did nothing else: every jump with a strike in it went to its full height). It never
## cuts short what isn't a jump: a pogo's bounce, or being knocked away.

const LANE: String = "village_lane"
const START: Vector2 = Vector2(600.0, 900.0)
const RISE: int = 40           ## Frames to reach the top of any jump.
const POGO_AFTER: int = 12     ## Frames after his jump, still held, that he bounces: its press is used up.
const KNOCK: Vector2 = Vector2(0.0, -600.0)   ## A push straight up (px/s).
const CUT_SHARE: float = 0.7   ## A cut jump goes no higher than this share of a full one, nor a cut rise faster.


func run() -> void:
	go(LANE, START)
	await frames(20)
	var full: float = await _jump_height(RISE, false)
	var cut: float = await _jump_height(6, false)
	var cut_striking: float = await _jump_height(6, true)
	check(cut < full * CUT_SHARE, "let go early, a jump is cut short (%d of %d px)" % [cut, full])
	check(cut_striking < full * CUT_SHARE, "...and so is one he strikes in (%d of %d px)" % [cut_striking, full])
	await _cut_after_a_parry()
	await _pogo_is_not_cut()
	await _knock_is_not_cut()


## How high he gets (px) holding jump this many frames, striking just before he lets go if asked.
func _jump_height(held: int, is_striking: bool) -> float:
	put(LANE, START)
	await frames(30)
	var floor_y: float = rey.global_position.y
	var top: float = floor_y
	Input.action_press("jump")
	for frame: int in RISE:
		if is_striking and frame == held - 3:
			Input.action_press("attack")
		if frame == held:
			release_all()
		await frames(1)
		top = minf(top, rey.global_position.y)
	release_all()
	await frames(40)
	return floor_y - top


func _cut_after_a_parry() -> void:
	await _hold_a_jump(2)
	await tap("parry")
	while state() == &"Parry":
		await frames(1)
	var speeds: Vector2 = await _let_go()
	check(speeds.x > 0.0 and speeds.y < speeds.x * CUT_SHARE,
			"...and one he parried in, let go after the parry (rising at %d, then %d px/s)" % [speeds.x, speeds.y])


func _pogo_is_not_cut() -> void:
	await _hold_a_jump(POGO_AFTER)
	rey.pogo()
	await frames(2)
	var speeds: Vector2 = await _let_go()
	check(speeds.x > 0.0 and speeds.y > speeds.x * CUT_SHARE,
			"letting go of jump doesn't cut a pogo's bounce (rising at %d, then %d px/s)" % [speeds.x, speeds.y])


func _knock_is_not_cut() -> void:
	await _hold_a_jump(POGO_AFTER)
	rey.knock_back(KNOCK)
	await frames(2)
	var speeds: Vector2 = await _let_go()
	check(speeds.x > 0.0 and speeds.y > speeds.x * CUT_SHARE,
			"...nor his being knocked away (rising at %d, then %d px/s)" % [speeds.x, speeds.y])


## Jumps from the floor and keeps jump held, this many frames so far.
func _hold_a_jump(held: int) -> void:
	release_all()
	put(LANE, START)
	await frames(40)
	Input.action_press("jump")
	await frames(held)


## Lets go of jump: how fast he rises (px/s) just before (x), and just after (y).
func _let_go() -> Vector2:
	var before: float = -rey.velocity.y
	Input.action_release("jump")
	await frames(2)
	return Vector2(before, -rey.velocity.y)
