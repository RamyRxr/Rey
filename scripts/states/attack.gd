extends PlayerState
## A strike of the Blue Dagger. To the side it is a 3-hit combo: two quick slashes, then a stronger
## thrust that lunges forward, if attack is pressed again soon enough. Holding up strikes up; holding
## down in the air strikes down, and a downward strike that hits bounces Rey up off it (a pogo).
## Rey keeps moving while he strikes, and pressing attack near the end queues the next strike.

const QUEUE_FROM: float = 0.45   ## Attack pressed after this share of the swing queues the next one.

var _time_left: float = 0.0
var _length: float = 0.0
var _direction: Vector2 = Vector2.RIGHT
var _is_queued: bool = false
var _has_bounced: bool = false


func enter(_previous: StringName) -> void:
	_direction = player.attack_direction()
	_length = player.start_strike(_direction)
	_time_left = _length
	_is_queued = false
	_has_bounced = false


func exit() -> void:
	player.end_strike()


func physics_update(delta: float) -> void:
	_time_left -= delta
	player.apply_gravity(delta)
	player.run(delta)
	player.update_strike(_length - _time_left)
	if _direction == Vector2.DOWN and player.strike_has_bounced() and not _has_bounced:
		_has_bounced = true
		player.pogo()
	if Input.is_action_just_pressed("attack") and _time_left < _length * (1.0 - QUEUE_FROM):
		_is_queued = true
	if player.is_on_floor() and player.try_jump():
		machine.change(&"Jump")
	elif player.try_air_jump():   # In the air a double jump cuts the strike short, as a dash does.
		machine.change(&"Jump")
	elif player.wants_dash():
		machine.change(&"Dash")
	elif player.wants_parry():   # A parry cuts the strike short too.
		machine.change(&"Parry")
	elif _time_left <= 0.0:
		_finish()


func _finish() -> void:
	if _is_queued:
		machine.change(&"Attack")
	elif player.is_on_floor():
		settle()
	elif player.velocity.y < 0.0:
		machine.change(&"Jump")
	else:
		machine.change(&"Fall")
