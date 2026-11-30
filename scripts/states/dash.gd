extends PlayerState
## A quick dash along the ground or through the air, with no gravity while it lasts. Once in the air
## until Rey lands or grabs a wall.

var _time_left: float = 0.0


func enter(previous: StringName) -> void:
	_time_left = player.dash_time
	player.start_dash(previous != &"WallSlide")   # Off a wall he dashes the way he faces: away from it.


func exit() -> void:
	player.end_dash()


func physics_update(delta: float) -> void:
	_time_left -= delta
	player.velocity = Vector2(player.facing * player.dash_speed, 0.0)
	if _time_left <= 0.0 or player.is_against_wall_ahead():
		player.velocity.x = player.facing * player.run_speed   # He comes out of it running.
		settle()
