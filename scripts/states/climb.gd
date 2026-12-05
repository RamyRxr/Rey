extends PlayerState
## Climbing a ladder: up and down move him along it, he is drawn to its middle, and nothing pulls
## him down. He stops at its top (his middle level with it) instead of climbing off into the air.
## Jump lets go with a jump (and he can't grab a ladder again for a moment); climbing down onto the
## floor, or off its bottom, ends it. On a ladder he can't strike or dash.


func enter(_previous: StringName) -> void:
	player.set_climbing(true)
	player.refresh_air_moves()


func exit() -> void:
	player.set_climbing(false)


func physics_update(_delta: float) -> void:
	var ladder: Rect2 = player.ladder_rect()
	if not ladder.has_area():
		player.velocity.y = 0.0
		settle()
		return
	var vertical: float = Input.get_axis("up", "down")
	var middle: float = player.global_position.y + Player.LADDER_REACH.y
	if vertical < 0.0 and middle <= ladder.position.y + Player.LADDER_TOP_MARGIN:
		vertical = 0.0   # At the top.
	player.velocity = Vector2((ladder.get_center().x - player.global_position.x) * player.climb_pull,
			vertical * player.climb_speed)
	if Input.is_action_just_pressed("jump"):
		player.jump_off_ladder()
		machine.change(&"Jump")
	elif vertical > 0.0 and player.is_on_floor():
		settle()
