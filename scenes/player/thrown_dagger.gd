class_name ThrownDagger
extends Node2D
## One of Rey's two throwing daggers (DaggerThrower): a blue spirit copy of the Blue Dagger. It flies
## out the way he threw it, slows to a stop, and comes back to him, faster and faster, through
## anything; caught, it is his to throw again. It hurts each enemy it passes once going out and once
## coming back, but fills no charge, breaks crossbow bolts, and a wall or a shield sends it back early
## (turned by a shield, it can't hit again what it already passed, the shield included).

signal caught

const OUT_SPEED: float = 1500.0          ## px/s as it leaves his hand...
const REACH: float = 460.0               ## ...slowing to a stop this far (px) out.
const BACK_SPEED: float = 1800.0         ## Coming back, it speeds up to this (px/s)...
const BACK_ACCELERATION: float = 5200.0  ## ...this fast (px/s²).
const CATCH_DISTANCE: float = 56.0       ## This near his middle, he catches it.
const DAMAGE: int = 1
const HIT_SIZE: Vector2 = Vector2(60.0, 26.0)
const BLADE: PackedVector2Array = [Vector2(30, 0), Vector2(6, -6), Vector2(-14, -4), Vector2(-14, 4), Vector2(6, 6)]
const GRIP: PackedVector2Array = [Vector2(-14, -2.5), Vector2(-28, -2.5), Vector2(-28, 2.5), Vector2(-14, 2.5)]
const GUARD: PackedVector2Array = [Vector2(-12, -10), Vector2(-16, -10), Vector2(-16, 10), Vector2(-12, 10)]
const BLADE_COLOR: Color = Color(0.5, 1.4, 1.9, 0.95)   ## The dagger's spirit cyan, boosted to glow.
const GRIP_COLOR: Color = Color(0.3, 0.75, 1.0, 0.9)
const SPIN_SPEED: float = 26.0           ## Coming back, it spins (radians a second).

var _player: Player
var _velocity: Vector2 = Vector2.ZERO
var _is_returning: bool = false
var _hitbox: HitboxComponent


func setup(player: Player, way: float) -> void:
	_player = player
	_velocity = Vector2(way * OUT_SPEED, 0.0)


func _ready() -> void:
	_hitbox = HitboxComponent.new()
	_hitbox.damage = DAMAGE
	_hitbox.collision_layer = Layers.PLAYER_HITBOX
	_hitbox.collision_mask = Layers.ENEMY_HURTBOX
	var shape: CollisionShape2D = CollisionShape2D.new()
	var box: RectangleShape2D = RectangleShape2D.new()
	box.size = HIT_SIZE
	shape.shape = box
	_hitbox.add_child(shape)
	add_child(_hitbox)
	_hitbox.hit_blocked.connect(func(_hurtbox: HurtboxComponent) -> void: come_back(false))
	_aim_hits()
	rotation = _velocity.angle()


## Turns it round to come back to him (it flew its reach, hit a wall or a shield, or he called it).
## Unless can_hit_again is false (a shield turned it), each enemy can be hit once more on the way back.
func come_back(can_hit_again: bool = true) -> void:
	if _is_returning:
		return
	_is_returning = true
	if can_hit_again:
		_hitbox.set_on(true)


func is_returning() -> bool:
	return _is_returning


func _physics_process(delta: float) -> void:
	if _player == null or not is_instance_valid(_player):
		queue_free()
		return
	if _is_returning:
		_fly_back(delta)
	else:
		_fly_out(delta)


func _fly_out(delta: float) -> void:
	var speed: float = maxf(0.0, _velocity.length() - OUT_SPEED * OUT_SPEED / (2.0 * REACH) * delta)
	_velocity = _velocity.normalized() * speed
	var motion: Vector2 = _velocity * delta
	var wall: Dictionary = get_world_2d().direct_space_state.intersect_ray(
			PhysicsRayQueryParameters2D.create(global_position, global_position + motion, Layers.WORLD))
	if not wall.is_empty():
		global_position = wall["position"]
		come_back()
		return
	global_position += motion
	if is_zero_approx(speed):
		come_back()


func _fly_back(delta: float) -> void:
	var to_him: Vector2 = _player.global_position + Player.MIDDLE - global_position
	if to_him.length() <= CATCH_DISTANCE:
		caught.emit()
		queue_free()
		return
	var speed: float = minf(_velocity.length() + BACK_ACCELERATION * delta, BACK_SPEED)
	_velocity = to_him.normalized() * speed
	global_position += _velocity * delta
	rotation += SPIN_SPEED * delta
	_aim_hits()


## The way its hits push: along its flight, side to side (never down: that would be a pogo strike).
func _aim_hits() -> void:
	var side: float = signf(_velocity.x)
	_hitbox.direction = Vector2(side if not is_zero_approx(side) else 1.0, 0.0)


func _draw() -> void:
	draw_colored_polygon(GUARD, GRIP_COLOR)
	draw_colored_polygon(GRIP, GRIP_COLOR)
	draw_colored_polygon(BLADE, BLADE_COLOR)
