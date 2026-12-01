class_name PlayerCamera
extends Camera2D
## Follows Rey, looking a little ahead the way he runs, and up or down when he stands still holding
## up or down. Shakes on hits. Kept inside the room he is in (set_limits).

@export var look_ahead: float = 120.0      ## How far ahead of him it looks when he runs (px).
@export var look_vertical: float = 260.0   ## How far up or down it looks (px)...
@export var look_delay: float = 0.4        ## ...after holding up or down this long while standing.
@export var look_speed: float = 3.0
@export var shake_px: float = 14.0
@export var shake_fade: float = 4.0        ## Shakes per second it calms down by.
@export var limit_ease: float = 2.5        ## How fast its limits move to a new room's (share of the way per second).

const RUNNING_SHARE: float = 0.5   ## Faster than this share of his run speed, he is running...
const LEAN_KEEP: float = 0.98      ## ...and when he stops, the lean ahead fades by this much a frame.

var _target: Vector2 = Vector2.ZERO
var _held_vertical: float = 0.0
var _shake: float = 0.0
var _goal: Rect2 = Rect2()  ## Where its limits are going (px).


func _process(delta: float) -> void:
	var player: Player = get_parent() as Player
	if player == null:
		return
	_update_target(player, delta)
	limit_left = _ease_limit(limit_left, _goal.position.x, delta)
	limit_right = _ease_limit(limit_right, _goal.end.x, delta)
	limit_top = _ease_limit(limit_top, _goal.position.y, delta)
	limit_bottom = _ease_limit(limit_bottom, _goal.end.y, delta)
	var lean: Vector2 = offset.lerp(_target, minf(1.0, look_speed * delta))
	_shake = maxf(0.0, _shake - shake_fade * delta)
	var jitter: Vector2 = Vector2(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * shake_px * _shake * _shake
	offset = lean + jitter


## Its limits move there smoothly when gliding (into a room above, below or a little higher, it slides
## over instead of jumping), or at once. Rooms side by side already hold the view, so their limits
## changing doesn't move it.
func set_limits(limits: Rect2i, is_glide: bool) -> void:
	limit_smoothed = false
	_goal = Rect2(limits)
	if not is_glide:
		limit_left = limits.position.x
		limit_right = limits.end.x
		limit_top = limits.position.y
		limit_bottom = limits.end.y
		reset_smoothing()


## What it shows of the world (px).
func view_rect() -> Rect2:
	var size: Vector2 = get_viewport_rect().size / zoom
	return Rect2(get_screen_center_position() - size / 2.0, size)


func _ease_limit(limit: int, goal: float, delta: float) -> int:
	return roundi(move_toward(float(limit), goal, absf(goal - float(limit)) * limit_ease * delta + 1.0))


## A shake from 0 (none) to 1 (a hard hit).
func shake(strength: float) -> void:
	_shake = maxf(_shake, strength)


func _update_target(player: Player, delta: float) -> void:
	var is_running: bool = absf(player.velocity.x) > player.run_speed * RUNNING_SHARE
	_target.x = player.facing * look_ahead if is_running else _target.x * LEAN_KEEP
	var vertical: float = Input.get_axis("up", "down")
	var is_standing: bool = player.is_on_floor() and absf(player.velocity.x) < 1.0
	_held_vertical = _held_vertical + delta if is_standing and not is_zero_approx(vertical) else 0.0
	_target.y = signf(vertical) * look_vertical if _held_vertical >= look_delay else 0.0
