extends PlayerState
## Clinging to a wall and sliding slowly down it; jump kicks off it, up and away. Only once
## GameState.has_wall_jump is on.

const PRESS: float = 10.0   ## px/s he keeps pressed against the wall, so it still counts as touching.


func enter(_previous: StringName) -> void:
	player.refresh_air_moves()


func physics_update(delta: float) -> void:
	player.velocity.y = minf(player.velocity.y + player.gravity * delta, player.wall_slide_speed)
	player.velocity.x = -player.wall_side() * PRESS
	player.touch_wall()
	if Input.is_action_just_pressed("jump"):
		player.wall_jump()
		machine.change(&"Jump")
	elif player.is_on_floor():
		settle()
	elif not player.can_wall_slide():
		machine.change(&"Fall")
	elif player.wants_dash():
		player.face(player.wall_side())
		machine.change(&"Dash")
