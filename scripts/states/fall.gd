extends PlayerState
## In the air, going down: lands, catches a wall (once the wall jump is found), or jumps: off the
## ground if it has only just left it (coyote time), else a double jump if he has one left.


func physics_update(delta: float) -> void:
	player.apply_gravity(delta, true)
	player.run(delta)
	if player.try_jump() or player.try_late_wall_jump() or player.try_air_jump():
		machine.change(&"Jump")
	elif try_actions(false):
		return
	elif player.is_on_floor():
		player.land()
		settle()
	elif player.can_wall_slide():
		machine.change(&"WallSlide")
