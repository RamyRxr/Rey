extends "res://tests/game_test.gd"
## Rey's dash dodges, like a roll in Dead Cells: dashing through something that hurts (an enemy's
## body, a swing) doesn't hurt him, though walking into the same thing does.

const LANE: String = "village_lane"
const START: Vector2 = Vector2(1500.0, 900.0)
const AHEAD: float = 130.0                        ## The harm is this far (px) in front of him...
const HARM_SIZE: Vector2 = Vector2(60.0, 140.0)   ## ...this big, like an enemy's body.
const WATCH_FRAMES: int = 30


func run() -> void:
	go(LANE, START)
	await frames(20)
	rey.face(1.0)
	var harm: HitboxComponent = HitboxComponent.hurting_rey(HARM_SIZE)
	harm.global_position = rey.global_position + Vector2(AHEAD, -HARM_SIZE.y / 2.0)
	main.add_child(harm)
	await frames(2)
	var health: int = rey.health.health
	Input.action_press("roll")
	await _touching(harm, WATCH_FRAMES)
	Input.action_release("roll")
	check(rey.health.health == health and rey.global_position.x > harm.global_position.x,
			"dashing through something that hurts doesn't hurt him (health %d -> %d)" % [health, rey.health.health])
	place(harm.global_position + Vector2(-AHEAD, HARM_SIZE.y / 2.0))
	await frames(10)
	Input.action_press("move_right")
	await _touching(harm, WATCH_FRAMES)
	Input.action_release("move_right")
	check(rey.health.health < health, "...though walking into it does (health %d -> %d)" % [health, rey.health.health])
	harm.queue_free()


## Waits count frames with the harm re-armed every frame, as an enemy's body is.
func _touching(harm: HitboxComponent, count: int) -> void:
	for _frame: int in count:
		harm.set_on(true)
		await frames(1)
