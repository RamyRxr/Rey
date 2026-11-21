class_name LightFlicker
extends Sprite2D
## Makes a glow sprite waver like a flame: its brightness (modulate alpha, as the glow is drawn
## additively) moves by up to amount around where it started.

@export var amount: float = 0.2  ## 0.2 wavers by up to 20%.
@export var speed: float = 7.0

var _base_energy: float = 1.0
var _time: float = 0.0


func _ready() -> void:
	_base_energy = modulate.a
	_time = randf() * 100.0


func _process(delta: float) -> void:
	_time += delta * speed
	var waver: float = sin(_time) * 0.5 + sin(_time * 2.7 + 1.3) * 0.3 + sin(_time * 6.1) * 0.2
	modulate.a = _base_energy * (1.0 + amount * waver)
