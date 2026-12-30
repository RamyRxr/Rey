extends "res://tests/game_test.gd"
## Doors only take Rey from his feet: down in the air over the square's trapdoor (a down strike in a
## fight there) or up as he jumps past the Main House's door doesn't. And nothing hurts him while a
## door's fade holds him still.

const SQUARE: String = "village_square"
const HOUSE: String = "main_house"
const HALL: String = "main_house_hall"
const OVER_TRAPDOOR: Vector2 = Vector2(1848.0, 850.0)   ## In the air, his middle in the door's reach.
const BY_THE_DOOR: Vector2 = Vector2(2832.0, 912.0)
const THROUGH: int = 40   ## Frames to go through a door, fades and all.


func run() -> void:
	go(SQUARE, OVER_TRAPDOOR)
	await frames(1)
	Input.action_press("down")
	await tap("attack")
	release_all()
	await frames(THROUGH)
	check(current() == SQUARE, "a down strike over the square's trapdoor leaves him in the square (%s)" % current())
	go(HOUSE, BY_THE_DOOR)
	await frames(20)
	await tap("jump", 6)
	await tap("up")
	await frames(THROUGH)
	check(current() == HOUSE, "up in the air by the Main House's door doesn't take him in (%s)" % current())
	await tap("up")
	var hit: HitboxComponent = HitboxComponent.new()
	main.add_child(hit)
	var was_hurt: bool = rey.hurtbox.receive_hit(hit)
	hit.queue_free()
	await frames(THROUGH)
	check(current() == HALL and not was_hurt and rey.health.is_full(),
			"from his feet it does, and nothing hurts him as it fades (%s, hurt: %s)" % [current(), was_hurt])
