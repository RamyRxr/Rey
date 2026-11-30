extends PlayerState
## Knocked back by a hit, with no control for a moment. After thorns, Rey is put back on the last
## safe ground.

const SLOW_DOWN: float = 0.25   ## Share of his friction that slows the knockback.

var _time_left: float = 0.0


func enter(_previous: StringName) -> void:
	_time_left = player.hurt_time


func physics_update(delta: float) -> void:
	_time_left -= delta
	player.apply_gravity(delta)
	player.velocity.x = move_toward(player.velocity.x, 0.0, player.friction * SLOW_DOWN * delta)
	if _time_left > 0.0:
		return
	if player.is_returning_from_hazard:
		player.return_to_safe_ground()
	if player.health.is_dead():
		machine.change(&"Death")
	else:
		settle()
