extends PlayerState
## Going up: from a jump, a double jump, a wall jump, or a bounce. Letting go of jump early cuts a
## jump short (Player does that, whatever his state); holding it, he hangs a moment at its top.


func enter(_previous: StringName) -> void:
	player.start_pending_jump()   # From the ground or a ladder; his other jumps set their own speed.


func physics_update(delta: float) -> void:
	player.apply_gravity(delta, true)
	player.run(delta)
	if player.try_air_jump():   # Up again, from here.
		return
	if try_actions(false):
		return
	if player.velocity.y >= 0.0:
		machine.change(&"Fall")
	elif player.is_on_floor():
		settle()
