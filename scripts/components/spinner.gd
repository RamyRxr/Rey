class_name Spinner
extends Node2D
## Turns steadily round its own origin (a windmill's sails).

@export var speed: float = 0.35  ## Radians per second; negative turns the other way.


func _process(delta: float) -> void:
	rotation = wrapf(rotation + speed * delta, -PI, PI)
