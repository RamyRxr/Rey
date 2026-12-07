extends "res://tests/game_test.gd"
## Which of his drawings Rey shows, and how big: his frames are drawn twice his size in the game and
## shown at half, so he stands 160 px tall with his feet on his origin; his idle is a breeze in his
## cloak and hair, 16 drawings round and round; his second strike and his climb up a chain have their
## own drawings; his jump goes from pushing off through a drawing for each speed up or down (never
## back) to landing; and his climb moves only while he does, backwards going down.

const LANE: String = "village_lane"
const START: Vector2 = Vector2(600.0, 900.0)
const CELLAR: String = "hidden_room"
const LADDER_FOOT: Vector2 = Vector2(689.0, 812.0)
const JUMP_DRAWINGS: int = 6
const CLIMB_DRAWINGS: int = 4
const SHOWN: float = 0.5        ## His frames are shown at this share of their size...
const HEIGHT: float = 160.0     ## ...so that standing he is this tall (px, with his hair)...
const NEAR: float = 3.0         ## ...give or take this much, and his feet this close to his origin.
const STRIKE_DRAWINGS: int = 4
const BREEZE_DRAWINGS: int = 16

var sprite: AnimatedSprite2D


func run() -> void:
	sprite = (rey.look.get("_body") as SpriteMotion).sprite
	_size()
	_breeze()
	_second_strike()
	_chain_climb()
	go(LANE, START)
	await frames(30)
	await _jumping()
	await _climbing()


## His idle: a breeze lifts his cloak and hair and lets them fall, 16 drawings, none shown twice.
func _breeze() -> void:
	var drawings: SpriteFrames = sprite.sprite_frames
	var shown: Array[Texture2D] = []
	for drawing: int in drawings.get_frame_count(&"idle"):
		var texture: Texture2D = drawings.get_frame_texture(&"idle", drawing)
		if not shown.has(texture):
			shown.append(texture)
	check(drawings.get_frame_count(&"idle") == BREEZE_DRAWINGS and shown.size() == BREEZE_DRAWINGS
			and drawings.get_animation_loop(&"idle"), "his idle is a breeze in his cloak and hair, %d drawings round and round"
			% shown.size())


## Standing, the drawn part of his idle frame is HEIGHT tall once shrunk, its lowest pixel on his feet.
func _size() -> void:
	var texture: Texture2D = sprite.sprite_frames.get_frame_texture(&"idle", 0)
	var image: Image = Image.load_from_file(ProjectSettings.globalize_path(texture.resource_path))
	var drawn: Rect2i = image.get_used_rect()
	var feet: float = (float(drawn.end.y) - image.get_height() / 2.0 + sprite.offset.y) * sprite.scale.y
	check(sprite.scale.is_equal_approx(Vector2.ONE * SHOWN), "his frames are shown at half their size (%s)" % sprite.scale)
	check(absf(drawn.size.y * sprite.scale.y - HEIGHT) < NEAR and absf(feet) < NEAR,
			"...so he stands %d px tall, his feet %.1f px from his origin" % [roundi(drawn.size.y * sprite.scale.y), feet])


## Strike 2 has its own four drawings now (its first sheet drew two of them turned round).
func _second_strike() -> void:
	var drawings: SpriteFrames = sprite.sprite_frames
	var is_own: bool = drawings.get_frame_count(&"strike_2") == STRIKE_DRAWINGS
	for drawing: int in STRIKE_DRAWINGS:
		is_own = is_own and drawings.get_frame_texture(&"strike_2", drawing) \
				!= drawings.get_frame_texture(&"strike_1", drawing)
	check(is_own, "strike 2 swings with its own four drawings")


## Up a chain (the secret room's well) he climbs hand over hand, with its own four drawings.
func _chain_climb() -> void:
	var drawings: SpriteFrames = sprite.sprite_frames
	var is_own: bool = drawings.has_animation(&"climb_chain") and drawings.get_frame_count(&"climb_chain") == CLIMB_DRAWINGS
	for drawing: int in CLIMB_DRAWINGS if is_own else 0:
		is_own = is_own and drawings.get_frame_texture(&"climb_chain", drawing) \
				!= drawings.get_frame_texture(&"climb", drawing)
	check(is_own, "up a chain he climbs with its own four drawings")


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
