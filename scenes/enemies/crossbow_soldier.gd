class_name CrossbowSoldier
extends Enemy
## A crossbowman of Kobo's army (the ranged enemy, the grids' "g"). He patrols; when he sees Rey he
## keeps his distance (stepping back when Rey comes close) and shoots: he aims with a red glint on
## the bolt (the warning), shoots a CrossbowBolt at Rey (from a ledge, down at him), then must
## reload, bent over with his foot in the stirrup: Rey's moment to rush him. A strike while he aims
## spoils his shot.

const FRAMES: SpriteFrames = preload("res://assets/art/characters/crossbow/crossbow_frames.tres")
const MUZZLE: Vector2 = Vector2(78.0, -115.0)   ## The bolt's tip as he aims (from his feet, facing right).
const GLINT_SIZE: float = 9.0
const GLINT_COLOR: Color = Color(2.0, 0.35, 0.3)
const GLINT_PULSES: float = 3.0   ## The glint pulses this many times while he aims.
const STEEPEST_SHOT: float = deg_to_rad(50.0)   ## He shoots at Rey no steeper than this.

@export_group("Fighting")
@export var keep_away: float = 330.0      ## Rey closer than this across: he steps back...
@export var back_speed: float = 190.0
@export var back_time: float = 0.7        ## ...for at most this long.
@export var alert_time: float = 0.45
@export var aim_time: float = 0.75
@export var shoot_time: float = 0.25
@export var reload_time: float = 1.3      ## Rey's moment to rush him.

var _glint: Polygon2D


func _frames() -> SpriteFrames:
	return FRAMES


func _ready() -> void:
	super._ready()
	_glint = Polygon2D.new()
	var points: PackedVector2Array = PackedVector2Array()
	for index: int in 8:
		var reach: float = GLINT_SIZE if index % 2 == 0 else GLINT_SIZE * 0.35
		points.append(Vector2.from_angle(TAU * index / 8.0) * reach)
	_glint.polygon = points
	_glint.color = GLINT_COLOR
	_glint.visible = false
	add_child(_glint)
	_play(&"walk")


func _act(delta: float) -> void:
	_glint.visible = state == &"aim"
	match state:
		&"patrol":
			patrol(delta, &"walk", &"idle")
			if sees_rey():
				face_rey()
				velocity.x = 0.0
				_play(&"alert")
				_change(&"alert")
		&"alert":
			velocity.x = 0.0
			if _state_time >= alert_time:
				_aim()
		&"aim":
			velocity.x = 0.0
			face_rey()
			_glint.position = Vector2(MUZZLE.x * facing, MUZZLE.y)
			_glint.scale = Vector2.ONE * (1.0 + 0.4 * sin(_state_time * TAU * GLINT_PULSES / aim_time))
			if has_lost_rey(delta):
				_change(&"patrol")
			elif _is_too_close() and can_go(-facing):
				_step_back()
			elif _state_time >= aim_time:
				if sees_rey():
					_shoot()
				else:
					_change(&"patrol")   # Rey slipped out of sight (or to a save point): he holds his shot.
		&"back":
			if not walk(-signf(_rey.global_position.x - global_position.x), back_speed) \
					or not _is_too_close() or _state_time >= back_time:
				velocity.x = 0.0
				_aim()
			else:
				face_rey()
		&"shoot":
			velocity.x = 0.0
			if _state_time >= shoot_time:
				_play(&"reload")
				_change(&"reload")
		&"reload":
			velocity.x = 0.0
			if _state_time >= reload_time:
				_hurt_over()   # Aims again if he still sees Rey.


func _on_hurt(from: HitboxComponent) -> void:
	_glint.visible = false   # Hit (or killed) while aiming, his shot is spoiled.
	super._on_hurt(from)


func _is_attacking() -> bool:
	return state == &"shoot"


func _hurt_over() -> void:
	if sees_rey():
		_aim()
	else:
		_change(&"patrol")


func _is_too_close() -> bool:
	return rey_distance() < keep_away


func _aim() -> void:
	face_rey()
	_play(&"aim")
	_change(&"aim")


func _step_back() -> void:
	_play(&"step_back")
	_change(&"back")


func _shoot() -> void:
	_glint.visible = false
	var muzzle: Vector2 = global_position + Vector2(MUZZLE.x * facing, MUZZLE.y)
	var level: Vector2 = Vector2(facing, 0.0)
	var aim: float = clampf(level.angle_to(rey_middle() - muzzle), -STEEPEST_SHOT, STEEPEST_SHOT)
	var bolt: CrossbowBolt = CrossbowBolt.new()
	bolt.heading = level.rotated(aim)
	bolt.position = get_parent().to_local(muzzle)
	get_parent().add_child(bolt)
	_play(&"shoot")
	_change(&"shoot")
