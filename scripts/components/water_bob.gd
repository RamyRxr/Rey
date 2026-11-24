class_name WaterBob
extends Node2D
## Rises, sinks and rocks like a moored boat.

@export var degrees: float = 1.0   ## How far it rocks to each side.
@export var lift: float = 2.0      ## How far it rises and sinks, in pixels.
@export var seconds: float = 6.0   ## One rise and fall.

var _rest_y: float = 0.0
var _time: float = 0.0


func _ready() -> void:
	_rest_y = position.y


func _process(delta: float) -> void:
	_time = fmod(_time + delta, seconds * 2.0)
	position.y = _rest_y + lift * sin(TAU * _time / seconds)
	rotation = deg_to_rad(degrees) * sin(PI * _time / seconds)
