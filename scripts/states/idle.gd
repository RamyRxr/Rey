extends PlayerState
## Standing still on the ground.


func physics_update(delta: float) -> void:
	player.apply_gravity(delta)
	player.run(delta)
	if player.try_jump():
		machine.change(&"Jump")
	elif not player.is_on_floor():
		machine.change(&"Fall")
	elif try_actions(true):
		return
	elif not is_zero_approx(player.move_input()):
		machine.change(&"Run")
