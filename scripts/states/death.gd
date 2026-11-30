extends PlayerState
## Rey has fallen: he stops, fades, and the world (scenes/main.gd) brings him back at the last save point.

var _time_left: float = 0.0


func enter(_previous: StringName) -> void:
	_time_left = player.death_time
	player.velocity = Vector2.ZERO
	player.on_death_started()


func physics_update(delta: float) -> void:
	player.apply_gravity(delta)
	player.velocity.x = 0.0
	if _time_left <= 0.0:
		return
	_time_left -= delta
	if _time_left <= 0.0:
		player.finish_dying()
