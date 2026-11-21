extends Node2D
## A pale butterfly fluttering round its spot (the node's starting position). It darts up and
## away when Rey comes close, then drifts back.

const FLAP_SPEED: float = 18.0          ## Wing beats, in radians per second.
const WANDER_RADIUS: Vector2 = Vector2(55.0, 35.0)
const FLEE_OFFSET: Vector2 = Vector2(150.0, -130.0)
const FLEE_TIME: float = 3.0
const FOLLOW: float = 2.5               ## How quickly it moves toward where it wants to be.
const WING_COLOR: Color = Color("#e3c88e")
const EDGE_COLOR: Color = Color("#2a1e14")

@export var scare_distance: float = 130.0

var _home: Vector2 = Vector2.ZERO
var _time: float = 0.0
var _phases: Vector4 = Vector4.ZERO
var _flee_timer: float = 0.0
var _flee_target: Vector2 = Vector2.ZERO
var _wings: Array[Node2D] = []


func _ready() -> void:
	_home = position
	_time = randf() * 50.0
	_phases = Vector4(randf() * TAU, randf() * TAU, randf_range(0.6, 1.1), randf_range(0.8, 1.4))
	_build()


func _process(delta: float) -> void:
	_time += delta
	var flap: float = 0.25 + 0.75 * absf(sin(_time * FLAP_SPEED / 2.0))
	for wing: Node2D in _wings:
		wing.scale.x = flap * signf(wing.scale.x)
	var nearest: Dictionary = InkShapes.nearest_player(get_tree(), global_position)
	if nearest["distance"] < scare_distance and _flee_timer <= 0.0:
		var player: Node2D = nearest["player"] as Node2D
		var away: float = 1.0 if player.global_position.x < global_position.x else -1.0
		_flee_target = position + Vector2(FLEE_OFFSET.x * away, FLEE_OFFSET.y)
		_flee_timer = FLEE_TIME
	var target: Vector2 = _home + Vector2(sin(_time * _phases.z + _phases.x) * WANDER_RADIUS.x,
			sin(_time * _phases.w + _phases.y) * WANDER_RADIUS.y)
	if _flee_timer > 0.0:
		_flee_timer -= delta
		target = _flee_target
	position = position.lerp(target, clampf(FOLLOW * delta * (2.0 if _flee_timer > 0.0 else 1.0), 0.0, 1.0))
	rotation = clampf((target.x - position.x) * 0.004, -0.4, 0.4)


func _build() -> void:
	for side: float in [-1.0, 1.0]:
		var wing: Node2D = Node2D.new()
		wing.scale.x = side
		add_child(wing)
		for shape: PackedVector2Array in [
				PackedVector2Array([Vector2(0, -1), Vector2(6, -8), Vector2(10, -6), Vector2(8, -1)]),
				PackedVector2Array([Vector2(0, 0), Vector2(6, 2), Vector2(7, 6), Vector2(2, 4)])]:
			InkShapes.fill(wing, shape, WING_COLOR)
			var edge: PackedVector2Array = shape.duplicate()
			edge.append(shape[0])
			InkShapes.line(wing, edge, EDGE_COLOR, 1.0)
		_wings.append(wing)
	InkShapes.line(self, PackedVector2Array([Vector2(0, -5), Vector2(0, 5)]), EDGE_COLOR, 1.8)
