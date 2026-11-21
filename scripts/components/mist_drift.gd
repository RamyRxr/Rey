class_name MistDrift
extends Sprite2D
## A soft patch of mist drifting sideways along its band, coming back round at the far end.

@export var speed: float = 10.0  ## Pixels per second; negative drifts left.
@export var band_left: float = 0.0
@export var band_right: float = 1000.0


func _process(delta: float) -> void:
	position.x += speed * delta
	var half_width: float = texture.get_width() * absf(scale.x) / 2.0 if texture != null else 0.0
	if speed > 0.0 and position.x - half_width > band_right:
		position.x = band_left - half_width
	elif speed < 0.0 and position.x + half_width < band_left:
		position.x = band_right + half_width
