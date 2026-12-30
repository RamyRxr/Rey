extends "res://tests/game_test.gd"
## Rey's jumps in the air: a double jump as high as his first, once until he lands; a pogo gives it
## back (Kobo's fight: double jump, pogo off his head, jump again); jumping off a ladder doesn't use
## it up; holding jump he hangs at the top of a jump; and a jump that clips a ceiling's corner slips
## round it instead of stopping dead (a ceiling further over his head still stops him, and climbing
## a ladder he never slips off its middle).

const LANE: String = "village_lane"
const START: Vector2 = Vector2(1700.0, 900.0)   ## Open sky: no ledge to land on within two jumps.
const RISE_FRAMES: int = 50          ## Long enough to reach the top of a jump.
const SAME_HEIGHT: float = 0.1       ## The double jump is as high as the first, give or take this share.
const HANG_FRAMES: int = 9           ## Holding jump, he is near the top of it at least this many frames.
const POGO_HEIGHT: float = 200.0
const DUMMY_SCENE: PackedScene = preload("res://scenes/enemies/training_dummy.tscn")
const DUMMY_AT: Vector2 = Vector2(1700.0, 912.0)
const CELLAR: String = "hidden_room"
const LADDER_FOOT: Vector2 = Vector2(689.0, 812.0)
const CLIP: float = 10.0             ## The ceiling's corner is this far (px) over his head's edge...
const CLIP_TOO_FAR: float = 30.0     ## ...or, further than he slips, this far.
const CEILING_OVER_HEAD: float = 100.0
const CEILING_SIZE: Vector2 = Vector2(200.0, 40.0)
const REY_SIZE: Vector2 = Vector2(96.0, 144.0)
const SLIPPED_PAST: float = 60.0     ## Slipping round it, he rises at least this far past it (px).
const STOPPED_SLACK: float = 2.0     ## Stopped by it, he rises no more than this past it (px).
const ON_THE_LADDER: int = 15        ## Frames he climbs first, drawn to the ladder's middle...
const CLIMB_GAP: float = 40.0        ## ...then a ceiling this far over his head (px)...
const CLIMB_FRAMES: int = 30         ## ...that he climbs into this long.
const OFF_THE_MIDDLE: float = 1.0    ## Climbing, he keeps within this of the ladder's middle (px).


func run() -> void:
	go(LANE, START)
	await frames(20)
	await _same_height()
	await _hang()
	await _pogo_gives_it_back()
	await _ladder_keeps_it()
	await _corner()
	await _corner_too_far()
	await _climb_into_a_corner()


func _same_height() -> void:
	put(LANE, START)
	await frames(20)
	var ground: float = rey.global_position.y
	Input.action_press("jump")
	var first: float = ground - await _highest(RISE_FRAMES)
	Input.action_release("jump")
	await _land()
	Input.action_press("jump")
	await frames(3)               # Off the ground...
	while rey.velocity.y < 0.0:   # ...up to the top of his jump...
		await frames(1)
	Input.action_release("jump")
	await frames(1)
	var from: float = rey.global_position.y
	Input.action_press("jump")    # ...then jump again.
	var second: float = from - await _highest(RISE_FRAMES)
	check(second > 0.0 and absf(second - first) <= first * SAME_HEIGHT,
			"a double jump goes as high as his first (%d px, then %d px)" % [first, second])
	Input.action_release("jump")
	await frames(1)
	Input.action_press("jump")    # A third, in the same jump, is refused.
	await frames(2)
	check(rey.velocity.y > 0.0, "...once until he lands (falling at %d px/s)" % rey.velocity.y)
	Input.action_release("jump")
	await _land()


func _hang() -> void:
	var near_top: int = 0
	Input.action_press("jump")
	for _frame: int in RISE_FRAMES:
		await frames(1)
		if not rey.is_on_floor() and absf(rey.velocity.y) < rey.apex_speed:
			near_top += 1
	Input.action_release("jump")
	check(near_top >= HANG_FRAMES, "holding jump, he hangs at the top of it (%d frames)" % near_top)
	await _land()


func _pogo_gives_it_back() -> void:
	var dummy: Node2D = DUMMY_SCENE.instantiate() as Node2D
	dummy.position = DUMMY_AT
	room(LANE).add_child(dummy)
	var over: Vector2 = dummy.global_position + Vector2(0.0, -POGO_HEIGHT)
	place(over)
	await frames(2)
	await tap("jump")   # His double jump, used up.
	while rey.velocity.y < 0.0 or rey.global_position.y < over.y:
		await frames(1)
	Input.action_press("down")
	await tap("attack")
	await frames(2)
	Input.action_release("down")
	for _frame: int in 10:
		await frames(1)
	Input.action_press("jump")   # Held: letting go would cut it short.
	await frames(3)
	check(rey.velocity.y < -rey.jump_velocity * 0.8,
			"a pogo gives his double jump back: double jump, pogo, jump again (%d px/s)" % rey.velocity.y)
	Input.action_release("jump")
	dummy.queue_free()
	await _land()


func _ladder_keeps_it() -> void:
	go(CELLAR, LADDER_FOOT)
	await frames(8)
	Input.action_press("up")
	await frames(20)
	Input.action_release("up")
	await tap("jump")   # Off the ladder...
	var fastest_up: float = 0.0
	for _frame: int in 12:
		await frames(1)
		fastest_up = minf(fastest_up, rey.velocity.y)
	Input.action_press("jump")   # ...and he still has his double jump.
	await frames(3)
	check(rey.velocity.y < -rey.jump_velocity * 0.8, "jumping off a ladder keeps his double jump (%d px/s)" % rey.velocity.y)
	Input.action_release("jump")
	await _land()


func _corner() -> void:
	go(LANE, START)
	await frames(20)
	var feet: Vector2 = rey.global_position
	var ceiling: StaticBody2D = _ceiling_over(feet, CLIP, CEILING_OVER_HEAD)
	await frames(2)
	Input.action_press("jump")
	var top: float = feet.y - await _highest(RISE_FRAMES)
	Input.action_release("jump")
	check(top > CEILING_OVER_HEAD + SLIPPED_PAST and rey.global_position.x > feet.x,
			"a jump that clips a ceiling's corner slips round it (up %d px, %+d px across)" % [top, rey.global_position.x - feet.x])
	ceiling.queue_free()
	await _land()


func _corner_too_far() -> void:
	go(LANE, START)
	await frames(20)
	var feet: Vector2 = rey.global_position
	var ceiling: StaticBody2D = _ceiling_over(feet, CLIP_TOO_FAR, CEILING_OVER_HEAD)
	await frames(2)
	Input.action_press("jump")
	var top: float = feet.y - await _highest(RISE_FRAMES)
	Input.action_release("jump")
	var across: float = rey.global_position.x - feet.x
	check(top < CEILING_OVER_HEAD + STOPPED_SLACK and absf(across) < OFF_THE_MIDDLE,
			"...but %d px over his head, the ceiling stops him (up %d px, %+d px across)" % [CLIP_TOO_FAR, top, across])
	ceiling.queue_free()
	await _land()


func _climb_into_a_corner() -> void:
	go(CELLAR, LADDER_FOOT)
	await frames(8)
	Input.action_press("up")
	await frames(ON_THE_LADDER)
	var ceiling: StaticBody2D = _ceiling_over(rey.global_position, CLIP, CLIMB_GAP)
	var farthest: float = 0.0
	for _frame: int in CLIMB_FRAMES:
		await frames(1)
		farthest = maxf(farthest, absf(rey.global_position.x - rey.ladder_x()))
	var is_climbing: bool = state() == &"Climb"
	Input.action_release("up")
	check(is_climbing and farthest < OFF_THE_MIDDLE,
			"climbing a ladder into a ceiling's corner, he stays on its middle (%.1f px off it)" % farthest)
	ceiling.queue_free()


## A ceiling (a test body) gap px over his head, its corner clip px past his head's left edge.
func _ceiling_over(feet: Vector2, clip: float, gap: float) -> StaticBody2D:
	var ceiling: StaticBody2D = StaticBody2D.new()
	ceiling.collision_layer = Layers.WORLD
	var shape: CollisionShape2D = CollisionShape2D.new()
	var box: RectangleShape2D = RectangleShape2D.new()
	box.size = CEILING_SIZE
	shape.shape = box
	ceiling.add_child(shape)
	var head_left: float = feet.x - REY_SIZE.x / 2.0
	ceiling.position = Vector2(head_left + clip - CEILING_SIZE.x / 2.0, feet.y - REY_SIZE.y - gap - CEILING_SIZE.y / 2.0)
	main.add_child(ceiling)
	return ceiling


## The highest he gets (world y: smallest) over count frames.
func _highest(count: int) -> float:
	var highest: float = rey.global_position.y
	for _frame: int in count:
		await frames(1)
		highest = minf(highest, rey.global_position.y)
	return highest


func _land() -> void:
	for _frame: int in 120:
		await frames(1)
		if rey.is_on_floor() and rey.velocity.y >= 0.0:
			break
	await frames(6)
