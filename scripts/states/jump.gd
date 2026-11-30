extends PlayerState
## Going up: from a jump, a wall jump, or a bounce. Letting go of jump early cuts a jump short.


func enter(_previous: StringName) -> void:
	if player.take_jump():   # Only a jump from the ground starts here; the others set their own speed.
		player.velocity.y = -player.jump_velocity


func physics_update(delta: float) -> void:
	player.apply_gravity(delta)
	player.run(delta)
	if Input.is_action_just_released("jump") and player.velocity.y < 0.0:
		player.velocity.y *= player.jump_cut
	if try_actions(false):
		return
	if player.velocity.y >= 0.0:
		machine.change(&"Fall")
	elif player.is_on_floor():
		settle()
