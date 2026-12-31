class_name KoboHook
extends Node2D
## Kobo's chained hook, thrown ahead of him: it flies out, then is pulled back on its chain, harmless
## then, and hangs there until he puts the chain away. If it catches Rey on the way out it hurts him
## and yanks him towards Kobo.

const OUT_SPEED: float = 1150.0      ## px/s
const BACK_SPEED: float = 1500.0
const REACH: float = 720.0           ## How far it flies before it comes back (px)...
const FLIGHT_HEIGHT: float = -95.0   ## ...at this height above Kobo's feet (Rey's middle),
const DROP_SPEED: float = 700.0      ## dropping to it from his hand this fast (px/s).
const CAUGHT_DISTANCE: float = 16.0  ## This close to his hand, it is back.
## Where the chain he is drawn holding ends (from his feet, facing right), in the poses that hold one:
## the hook's own chain goes on from there.
const CHAIN_ENDS: Dictionary[StringName, Vector2] = {
	&"hook_throw": Vector2(191.0, -249.0),
	&"hook_pull": Vector2(103.0, -205.0),
}
const YANK: Vector2 = Vector2(1100.0, 380.0)   ## Rey's speed towards Kobo (and up) when it catches him.
const HIT_SIZE: Vector2 = Vector2(72.0, 56.0)
const HOOK_RADIUS: float = 26.0
const HOOK_POINTS: int = 10
const IRON: Color = Color("#2a2b31")
const EDGE: Color = Color("#0d0d10")
const CHAIN_WIDTH: float = 7.0
const EDGE_WIDTH: float = 3.0

var _kobo: Kobo
var _hand: Vector2 = Vector2.ZERO   ## Where he holds it, from his feet, facing right.
var _facing: float = 1.0
var _travelled: float = 0.0
var _is_coming_back: bool = false
var _chain: Line2D
var _hitbox: HitboxComponent


## Thrown by kobo from his hand (from his feet, facing right), the way he faces.
func setup(kobo: Kobo, hand: Vector2, facing: float) -> void:
	_kobo = kobo
	_hand = hand
	_facing = facing


func _ready() -> void:
	global_position = _hand_position()
	_chain = Line2D.new()
	_chain.width = CHAIN_WIDTH
	_chain.default_color = IRON
	_chain.top_level = true
	add_child(_chain)
	add_child(_hook_shape())
	_hitbox = HitboxComponent.hurting_rey(HIT_SIZE)
	add_child(_hitbox)
	_hitbox.hit_landed.connect(_on_hit)


func _physics_process(delta: float) -> void:
	if not is_instance_valid(_kobo):
		queue_free()
		return
	var is_held: bool = CHAIN_ENDS.has(_kobo.drawn_pose())
	if is_held:
		_hand = CHAIN_ENDS[_kobo.drawn_pose()]
	var hand: Vector2 = _hand_position()
	if not _is_coming_back:
		global_position.x += _facing * OUT_SPEED * delta
		global_position.y = move_toward(global_position.y, _kobo.global_position.y + FLIGHT_HEIGHT, DROP_SPEED * delta)
		_travelled += OUT_SPEED * delta
		if _travelled >= REACH:
			_come_back()
	else:
		global_position = global_position.move_toward(hand, BACK_SPEED * delta)
		if not is_held and global_position.distance_to(hand) <= CAUGHT_DISTANCE:
			queue_free()
	_chain.points = PackedVector2Array([hand, global_position])


func _hand_position() -> Vector2:
	return _kobo.global_position + Vector2(_hand.x * _facing, _hand.y)


func _on_hit(hurtbox: HurtboxComponent) -> void:
	var rey: Player = hurtbox.get_parent() as Player
	if rey != null:
		rey.velocity = Vector2(-_facing * YANK.x, -YANK.y)
	_come_back()


## Parried by Rey: it bounces off him and is pulled back.
func parried(_by: Node2D) -> void:
	_come_back()


## Pulled back on its chain: harmless on the way, so jumping it out is enough.
func _come_back() -> void:
	_is_coming_back = true
	_hitbox.set_on(false)


## A hooked crescent of iron with a dark edge, opening towards Kobo.
func _hook_shape() -> Node2D:
	var shape: Node2D = Node2D.new()
	var points: PackedVector2Array = PackedVector2Array()
	for index: int in HOOK_POINTS:
		var angle: float = lerpf(-PI * 0.75, PI * 0.75, float(index) / float(HOOK_POINTS - 1))
		points.append(Vector2.from_angle(angle) * HOOK_RADIUS)
	var curve: Line2D = Line2D.new()
	curve.points = points
	curve.width = HOOK_RADIUS * 0.45
	curve.default_color = IRON
	var edge: Line2D = curve.duplicate() as Line2D
	edge.width += EDGE_WIDTH * 2.0
	edge.default_color = EDGE
	shape.add_child(edge)
	shape.add_child(curve)
	shape.scale.x = _facing
	return shape
