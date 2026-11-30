extends PlayerState
## Standing still and focusing the Blue Dagger's charge into health: each heal_time held heals
## heal_amount and spends heal_cost of the charge. Letting go stops it; a hit cuts it off.

var _held: float = 0.0


func enter(_previous: StringName) -> void:
	_held = 0.0
	player.set_healing(true)


func exit() -> void:
	player.set_healing(false)


func physics_update(delta: float) -> void:
	player.apply_gravity(delta)
	player.velocity.x = move_toward(player.velocity.x, 0.0, player.friction * delta)
	if not Input.is_action_pressed("heal") or not player.is_on_floor():
		settle()
		return
	_held += delta
	if _held < player.heal_time:
		return
	player.heal_once()
	_held = 0.0
	if not player.can_heal():
		settle()
