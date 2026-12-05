extends "res://tests/game_test.gd"
## The motion between the drawings (SpriteMotion): standing still, Rey breathes through his idle's
## drawings, with no breath of the motion's on top; he leans as he runs, squashes as he lands, leaves
## a ghost of the pose he strikes from and a trail as he dashes; an enemy narrows for a moment as it
## turns round.

const LANE: String = "village_lane"
const START: Vector2 = Vector2(600.0, 900.0)
const DROP: float = 400.0   ## He falls onto the ground from this high (px).

var body: SpriteMotion


func run() -> void:
	body = rey.look.get("_body") as SpriteMotion
	go(LANE, START)
	await frames(60)
	await _breathing()
	await _running()
	await _landing()
	await _ghosts()
	await _turning()


func _breathing() -> void:
	var heights: Array[float] = []
	var idle_frames: Array[int] = []
	for _frame: int in 160:
		await frames(1)
		heights.append(body.scale.y)
		if body.sprite.animation == &"idle" and not idle_frames.has(body.sprite.frame):
			idle_frames.append(body.sprite.frame)
	check(idle_frames.size() >= 4, "standing still, he breathes: his idle plays (%d of its frames)" % idle_frames.size())
	check(heights.max() - heights.min() < 0.01, "...with no breath of the motion's on top (%.3f to %.3f)"
			% [heights.min(), heights.max()])


func _running() -> void:
	Input.action_press("move_right")
	await frames(30)
	var lean: float = rad_to_deg(body.rotation)
	Input.action_release("move_right")
	check(lean > 1.0, "running right, he leans into it (%.1f degrees)" % lean)
	await frames(40)
	check(absf(rad_to_deg(body.rotation)) < 1.0, "stopped, he stands up straight again")


func _landing() -> void:
	place(rey.global_position + Vector2(0.0, -DROP))
	var lowest: float = 1.0
	for _frame: int in 60:
		await frames(1)
		lowest = minf(lowest, body.scale.y)
	check(lowest < 0.95 and lowest > 0.75, "landing, he squashes, but not flat (to %.2f of his height)" % lowest)
	check(absf(body.scale.y - 1.0) < 0.03, "...then springs back")


func _ghosts() -> void:
	var before: int = _ghost_count()
	await tap("attack")
	check(_ghost_count() > before, "a strike leaves a ghost of the pose he swings from")
	await frames(30)
	check(_ghost_count() == before, "...which fades away")
	await frames(30)
	Input.action_press("roll")
	var most: int = 0
	for _frame: int in 12:
		await frames(1)
		most = maxi(most, _ghost_count() - before)
	Input.action_release("roll")
	check(most >= 3, "dashing, he leaves a trail of ghosts (%d at once)" % most)


func _turning() -> void:
	var dummy: Enemy = (load("res://scenes/enemies/sword_soldier.tscn") as PackedScene).instantiate() as Enemy
	dummy.position = room(LANE).to_local(rey.global_position + Vector2(300.0, -10.0))
	room(LANE).add_child(dummy)
	await frames(20)
	var motion: SpriteMotion = dummy.get("_motion") as SpriteMotion
	dummy.face(-dummy.facing)
	await frames(1)
	check(motion.scale.x < 0.8, "an enemy turning round is narrow for a moment (%.2f)" % motion.scale.x)
	await frames(30)
	check(absf(motion.scale.x - 1.0) < 0.05, "...then full width again")
	dummy.queue_free()


## Ghosts left in the world beside Rey: sprites that are main's children.
func _ghost_count() -> int:
	return main.get_children().filter(func(node: Node) -> bool: return node is Sprite2D).size()
