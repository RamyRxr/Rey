extends Node2D
## A small bird perched on a roof, a fence or a branch (its feet at the node's origin). It pecks,
## hops and looks around, flies off when Rey comes close, and comes back a while after he leaves.

enum State { PERCHED, FLYING, AWAY }

const FLAP_SPEED: float = 13.0         ## Wing beats, in radians per second.
const FLY_TIME: float = 3.0            ## Seconds it flies before it is out of sight.
const TAKE_OFF_SPEED: Vector2 = Vector2(170.0, -160.0)
const LIFT: float = -60.0              ## Extra upward pull while flying, px/s².
const IDLE_WAIT: Vector2 = Vector2(1.2, 3.5)  ## Seconds between pecks and hops (min, max).
const HOP_HEIGHT: float = 6.0
const PECK_ANGLE: float = 0.7          ## How far the head dips to peck (radians).
const PECK_TIMES: Vector2 = Vector2(0.12, 0.15)  ## Seconds to dip, then to come back up.
const HOP_TIMES: Vector2 = Vector2(0.1, 0.12)    ## Seconds up, then down.
const PECK_CHANCE: float = 0.55        ## Of each idle move: a peck, else a hop.
const TURN_CHANCE: float = 0.4         ## Of each hop: turning round first.
const WING_REST: float = -0.3          ## The wings' middle angle while flapping (radians).
const WING_SWING: float = 0.9          ## How far the wings swing either side of it.
const WING_LAG: float = 0.6            ## The far wing beats this much later.
const RETURN_FADE: float = 0.6         ## Seconds to fade back in on its perch.

@export var scare_distance: float = 220.0  ## Flies off when Rey is this close (px).
@export var return_after: float = 20.0     ## Seconds before it comes back, once Rey is gone.

var _state: State = State.PERCHED
var _home: Vector2 = Vector2.ZERO
var _velocity: Vector2 = Vector2.ZERO
var _timer: float = 0.0
var _flap: float = 0.0
var _body: Node2D
var _head: Node2D
var _wings: Array[Node2D] = []


func _ready() -> void:
	_home = position
	_build()
	_timer = randf_range(IDLE_WAIT.x, IDLE_WAIT.y)
	scale.x = 1.0 if randf() < 0.5 else -1.0


func _process(delta: float) -> void:
	match _state:
		State.PERCHED:
			_perch(delta)
		State.FLYING:
			_fly(delta)
		State.AWAY:
			_wait_to_return(delta)


func _perch(delta: float) -> void:
	if InkShapes.nearest_player(get_tree(), global_position)["distance"] < scare_distance:
		_take_off()
		return
	_timer -= delta
	if _timer > 0.0:
		return
	_timer = randf_range(IDLE_WAIT.x, IDLE_WAIT.y)
	var tween: Tween = create_tween()
	if randf() < PECK_CHANCE:
		tween.tween_property(_head, "rotation", PECK_ANGLE, PECK_TIMES.x)
		tween.tween_property(_head, "rotation", 0.0, PECK_TIMES.y)
	else:
		if randf() < TURN_CHANCE:
			scale.x = -scale.x
		tween.tween_property(_body, "position:y", -HOP_HEIGHT, HOP_TIMES.x).set_ease(Tween.EASE_OUT)
		tween.tween_property(_body, "position:y", 0.0, HOP_TIMES.y).set_ease(Tween.EASE_IN)


func _take_off() -> void:
	_state = State.FLYING
	_timer = FLY_TIME
	var player: Node2D = InkShapes.nearest_player(get_tree(), global_position)["player"]
	var away: float = 1.0 if player == null or player.global_position.x < global_position.x else -1.0
	scale.x = away
	_velocity = Vector2(TAKE_OFF_SPEED.x * away, TAKE_OFF_SPEED.y)
	for wing: Node2D in _wings:
		wing.visible = true


func _fly(delta: float) -> void:
	_flap += delta * FLAP_SPEED
	for index: int in _wings.size():
		_wings[index].rotation = WING_REST + sin(_flap + index * WING_LAG) * WING_SWING
	_velocity.y += LIFT * delta
	position += _velocity * delta
	_timer -= delta
	if _timer <= 0.0:
		_state = State.AWAY
		visible = false
		_timer = return_after


func _wait_to_return(delta: float) -> void:
	_timer -= delta
	var home: Vector2 = (get_parent() as Node2D).to_global(_home)
	if _timer > 0.0 or InkShapes.nearest_player(get_tree(), home)["distance"] < scare_distance * 2.0:
		return
	position = _home
	for wing: Node2D in _wings:
		wing.visible = false
	modulate.a = 0.0
	visible = true
	create_tween().tween_property(self, "modulate:a", 1.0, RETURN_FADE)
	_state = State.PERCHED
	_timer = randf_range(IDLE_WAIT.x, IDLE_WAIT.y)


func _build() -> void:
	_body = Node2D.new()
	add_child(_body)
	for leg_x: float in [-1.0, 3.0]:
		InkShapes.line(_body, PackedVector2Array([Vector2(leg_x, -4.0), Vector2(leg_x, 0.0)]), InkShapes.FILL, 1.2)
	_wings.append(_make_wing(Color("#0e0b09")))
	InkShapes.fill(_body, PackedVector2Array([Vector2(-8, -10), Vector2(-19, -4), Vector2(-17, -1), Vector2(-7, -7)]))
	var outline: PackedVector2Array = InkShapes.ellipse(Vector2(0.0, -10.0), Vector2(11.0, 6.5), 18, -0.25)
	InkShapes.fill(_body, outline)
	InkShapes.top_rim(_body, outline)
	_head = Node2D.new()
	_head.position = Vector2(8.0, -14.0)
	_body.add_child(_head)
	var head: PackedVector2Array = InkShapes.ellipse(Vector2(1.0, -2.0), Vector2(5.0, 5.0), 14)
	InkShapes.fill(_head, head)
	InkShapes.top_rim(_head, head)
	InkShapes.fill(_head, PackedVector2Array([Vector2(5, -3), Vector2(11, -1.5), Vector2(5, -0.5)]))
	InkShapes.fill(_head, InkShapes.ellipse(Vector2(2.5, -3.0), Vector2(1.1, 1.1), 8), InkShapes.RIM)
	_wings.append(_make_wing(InkShapes.FILL))


func _make_wing(color: Color) -> Node2D:
	var wing: Node2D = Node2D.new()
	wing.position = Vector2(1.0, -12.0)
	wing.visible = false
	_body.add_child(wing)
	var shape: PackedVector2Array = PackedVector2Array([Vector2(0, 0), Vector2(-4, -10), Vector2(-15, -17), Vector2(-9, -4)])
	InkShapes.fill(wing, shape, color)
	InkShapes.top_rim(wing, shape)
	return wing
