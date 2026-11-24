class_name Pendulum
extends Node2D
## Swings gently from its own origin, like a hanging lantern. Sheared, its bottom stays level
## instead of tilting, like the seat of a swing on two ropes.

@export var degrees: float = 2.0   ## How far it swings to each side.
@export var seconds: float = 4.0   ## One swing there and back.
@export var is_sheared: bool = false

var _time: float = 0.0


func _process(delta: float) -> void:
	_time = fmod(_time + delta, seconds)
	var angle: float = deg_to_rad(degrees) * sin(TAU * _time / seconds)
	if is_sheared:
		skew = angle
	else:
		rotation = angle
