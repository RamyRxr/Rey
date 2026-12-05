extends "res://tests/game_test.gd"
## Which of his drawings Rey shows: his idle breathes in and back out, his second strike swings
## without turning him round, his jump goes from pushing off through a drawing for each speed up or
## down (never back) to landing, and his climb moves only while he does, backwards going down.

const LANE: String = "village_lane"
const START: Vector2 = Vector2(600.0, 900.0)
const CELLAR: String = "hidden_room"
const LADDER_FOOT: Vector2 = Vector2(689.0, 812.0)
const JUMP_DRAWINGS: int = 6
const CLIMB_DRAWINGS: int = 4

var sprite: AnimatedSprite2D


func run() -> void:
	sprite = (rey.look.get("_body") as SpriteMotion).sprite
	_breathing()
	_second_strike()
	go(LANE, START)
	await frames(30)
	await _jumping()
	await _climbing()


func _breathing() -> void:
	var drawings: SpriteFrames = sprite.sprite_frames
	check(drawings.get_frame_count(&"idle") == 6
			and drawings.get_frame_texture(&"idle", 4) == drawings.get_frame_texture(&"idle", 2)
			and drawings.get_frame_texture(&"idle", 5) == drawings.get_frame_texture(&"idle", 1),
			"his idle breathes in over four drawings and back out over the same ones")


## Strike 2's sheet drew its two middle drawings facing the other way, so it borrows strike 1's
## slash for them until a new sheet comes.
func _second_strike() -> void:
	var drawings: SpriteFrames = sprite.sprite_frames
	var is_borrowed: bool = true
	for drawing: int in [1, 2]:
		is_borrowed = is_borrowed and drawings.get_frame_texture(&"strike_2", drawing) \
				== drawings.get_frame_texture(&"strike_1", drawing)
	check(is_borrowed, "strike 2 swings with strike 1's slash, never the drawings that turn him round")


func _jumping() -> void:
	var shown: Array[String] = []
	var drawings: Array[int] = []
	Input.action_press("jump")
	for _frame: int in 90:
		await frames(1)
		var animation: String = String(sprite.animation)
		if shown.is_empty() or shown.back() != animation:
			shown.append(animation)
		if animation == "jump":
			drawings.append(sprite.frame)
	Input.action_release("jump")
	var start: int = shown.find("takeoff")
	var expected: Array[String] = ["takeoff", "jump", "land"]
	check(start >= 0 and shown.slice(start, start + 3) == expected,
			"a jump: pushing off, in the air, landing (%s)" % [shown])
	var is_onward: bool = not drawings.is_empty()
	for index: int in range(1, drawings.size()):
		is_onward = is_onward and drawings[index] >= drawings[index - 1]
	check(is_onward and drawings.front() == 0 and drawings.back() == JUMP_DRAWINGS - 1,
			"...going through its drawings with his speed, never back (%s)" % [_steps(drawings)])


func _climbing() -> void:
	go(CELLAR, LADDER_FOOT)
	await frames(8)
	Input.action_press("up")
	var up: Array[int] = await _climb_drawings(40)
	Input.action_release("up")
	await frames(2)
	var still: Array[int] = await _climb_drawings(30)
	Input.action_press("down")
	var down: Array[int] = await _climb_drawings(20)
	Input.action_release("down")
	check(_moves(up, 1) >= 3 and _moves(up, -1) == 0, "climbing up, his climb plays (%s)" % [_steps(up)])
	check(not still.is_empty() and _moves(still, 1) + _moves(still, -1) == 0,
			"holding on still, it holds still (%s)" % [_steps(still)])
	check(_moves(down, -1) >= 2 and _moves(down, 1) == 0, "climbing down, it plays backwards (%s)" % [_steps(down)])


## The climb's drawings he shows over count frames.
func _climb_drawings(count: int) -> Array[int]:
	var drawings: Array[int] = []
	for _frame: int in count:
		await frames(1)
		if state() == &"Climb" and sprite.animation == &"climb":
			drawings.append(sprite.frame)
	return drawings


## How many times the drawings go on to the next one that way (1 on, -1 back), round the loop.
func _moves(drawings: Array[int], way: int) -> int:
	var count: int = 0
	for index: int in range(1, drawings.size()):
		if drawings[index] == posmod(drawings[index - 1] + way, CLIMB_DRAWINGS):
			count += 1
	return count


## The drawings without repeats, to print: [0, 0, 1, 1, 1, 2] is [0, 1, 2].
func _steps(drawings: Array[int]) -> Array[int]:
	var steps: Array[int] = []
	for drawing: int in drawings:
		if steps.is_empty() or steps.back() != drawing:
			steps.append(drawing)
	return steps
