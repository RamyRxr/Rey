extends Node2D
## A small flock that crosses a background layer every so often, in a loose V, flapping.
## Positions are in its layer's pixels; width is how far the layer reaches.

const SPACING: Vector2 = Vector2(-14.0, 7.0)  ## Each bird's place behind the one ahead.
const SPEED: float = 55.0                    ## Pixels per second across the layer.
const FLAP_SPEED: float = 11.0
const BIRD_COLOR: Color = Color(0.3, 0.24, 0.19, 0.85)
const START_OUTSIDE: float = 150.0     ## How far outside the layer a crossing starts (px)...
const END_OUTSIDE: float = 200.0       ## ...and how far past the other side it ends.
const HEIGHT_JITTER: float = 60.0      ## Each crossing's height varies by up to this (px).
const BOB: Vector2 = Vector2(6.0, 0.7) ## The flock's slow rise and fall: px/s, and its rate.
const WING_SWING: float = 0.6          ## How far the wings swing (radians).
const WING_LAG: float = 1.3            ## Each bird beats this much after the one before.

@export var height: float = 300.0   ## The flock's height in the layer (px).
@export var width: float = 2000.0   ## The layer's width (px).
@export var every: float = 16.0     ## Seconds between crossings.
@export var count: int = 5

var _birds: Array[Node2D] = []
var _wait: float = 0.0
var _direction: float = 1.0
var _time: float = 0.0


func _ready() -> void:
	for index: int in count:
		_birds.append(_make_bird())
	visible = false
	_wait = randf_range(2.0, every)


func _process(delta: float) -> void:
	_time += delta
	if not visible:
		_wait -= delta
		if _wait <= 0.0:
			_start()
		return
	position.x += SPEED * _direction * delta
	position.y += sin(_time * BOB.y) * BOB.x * delta
	for index: int in _birds.size():
		var bird: Node2D = _birds[index]
		var beat: float = sin(_time * FLAP_SPEED + index * WING_LAG)
		(bird.get_child(0) as Node2D).rotation = -beat * WING_SWING
		(bird.get_child(1) as Node2D).rotation = beat * WING_SWING
	if (_direction > 0.0 and position.x > width + END_OUTSIDE) or (_direction < 0.0 and position.x < -END_OUTSIDE):
		visible = false
		_wait = every


func _start() -> void:
	_direction = 1.0 if randf() < 0.5 else -1.0
	position = Vector2(-START_OUTSIDE if _direction > 0.0 else width + START_OUTSIDE,
			height + randf_range(-HEIGHT_JITTER, HEIGHT_JITTER))
	for index: int in _birds.size():
		var row: int = int((index + 1) / 2.0)
		var side: float = 1.0 if index % 2 == 0 else -1.0
		_birds[index].position = Vector2(SPACING.x * row * _direction, SPACING.y * row * side)
	visible = true


func _make_bird() -> Node2D:
	var bird: Node2D = Node2D.new()
	add_child(bird)
	for side: float in [-1.0, 1.0]:
		var wing: Node2D = Node2D.new()
		bird.add_child(wing)
		InkShapes.fill(wing, PackedVector2Array([Vector2(0, 0), Vector2(5 * side, -3), Vector2(9 * side, -1)]), BIRD_COLOR)
	InkShapes.fill(bird, InkShapes.ellipse(Vector2.ZERO, Vector2(2.5, 1.5), 8), BIRD_COLOR)
	return bird
