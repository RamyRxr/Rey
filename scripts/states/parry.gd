extends PlayerState
## A parry: for a moment (Player.parry_time) a barrier of the Blue Dagger's light blocks any blow
## that can be parried (Player.parries). He stands his ground, slowing to a stop. A parry that blocks
## a blow lets him act at once; one that blocks nothing leaves him unable to parry for a moment.

var _time_left: float = 0.0


func enter(_previous: StringName) -> void:
	_time_left = player.parry_time
	player.start_parry()


func exit() -> void:
	player.end_parry()


func physics_update(delta: float) -> void:
	_time_left -= delta
	player.apply_gravity(delta)
	player.velocity.x = move_toward(player.velocity.x, 0.0, player.friction * delta)
	if player.has_parried() or _time_left <= 0.0:
		settle()
