class_name LanternMoth
extends Enemy
## A lantern moth from the Elderwood (the flyer, the grids' "V"). It hovers round where it started,
## bobbing; when it sees Rey its abdomen flares (notice) and it flies to a spot above and beside
## him. There it pulls back with its wings raised (the wind-up), then dives at where he was. A dive
## that hits the ground or a wall leaves it stunned; after each dive it climbs back up, beating its
## wings hard: Rey's opening. It flies through no walls. Dead, it falls to the ground.

const FRAMES: SpriteFrames = preload("res://assets/art/characters/moth/moth_frames.tres")
const BOB_HEIGHT: float = 12.0    ## Hovering, it bobs up and down this far (px)...
const BOB_SPEED: float = 1.4      ## ...this many times a second...
const DRIFT_SPEED: float = 0.35   ## ...and drifts to and fro this many times a second.
const ARRIVED: float = 40.0       ## This close to its spot (px), it is there.
const PULL_BACK: Vector2 = Vector2(70.0, 90.0)   ## Winding up, it drifts back and up this fast.
const DIVE_GRACE: float = 0.05   ## Touching something this early in a dive doesn't stop it.

@export_group("Fighting")
@export var fly_speed: float = 170.0
@export var dive_speed: float = 780.0
@export var hover_spot: Vector2 = Vector2(260.0, -230.0)   ## Where it waits to dive, from Rey's middle.
@export var notice_time: float = 0.5
@export var windup_time: float = 0.6
@export var dive_time: float = 0.75       ## A dive that hits nothing ends after this long.
@export var stunned_time: float = 0.7
@export var rise_speed: float = 160.0
@export var rise_time: float = 0.9        ## Climbing back up: Rey's opening.
@export var rest_time: float = 1.2        ## At least this long (s) between dives.

var _dive: Vector2 = Vector2.ZERO
var _rest: float = 0.0


func _frames() -> SpriteFrames:
	return FRAMES


func _is_flying() -> bool:
	return true


func _ready() -> void:
	super._ready()
	_play(&"hover")


func _act(delta: float) -> void:
	_rest = maxf(0.0, _rest - delta)
	match state:
		&"patrol":
			_hover_home()
			if sees_rey():
				face_rey()
				velocity = Vector2.ZERO
				_play(&"notice")
				_change(&"notice")
		&"notice":
			velocity = Vector2.ZERO
			if _state_time >= notice_time:
				_change(&"approach")
		&"approach":
			_approach(delta)
		&"windup":
			velocity = Vector2(-facing * PULL_BACK.x, -PULL_BACK.y)
			if _state_time >= windup_time:
				_dive = (rey_middle() - body_centre()).normalized()
				face(_dive.x)
				_play(&"dive")
				_change(&"dive")
		&"dive":
			velocity = _dive * dive_speed
			if _state_time > DIVE_GRACE and get_slide_collision_count() > 0:
				velocity = Vector2.ZERO
				_play(&"stunned")
				_change(&"stunned")
			elif _state_time >= dive_time:
				_rise()
		&"stunned":
			velocity = Vector2.ZERO
			if _state_time >= stunned_time:
				_rise()
		&"rise":
			velocity = Vector2(0.0, -rise_speed)
			if _state_time >= rise_time:
				_rest = rest_time
				_change(&"approach")


func _is_trailing() -> bool:
	return state == &"dive"


func _is_attacking() -> bool:
	return state in [&"windup", &"dive"]


func _hurt_over() -> void:
	_change(&"approach")


## Bobs and drifts round where it started.
func _hover_home() -> void:
	var drift: float = sin(_clock * TAU * DRIFT_SPEED / 4.0) * patrol_reach * 0.5
	var home: Vector2 = _start + Vector2(drift, sin(_clock * TAU * BOB_SPEED) * BOB_HEIGHT)
	_fly_to(home, fly_speed * 0.5)
	_play(&"hover")


## Flies to its spot above and beside Rey (on the side it is on), and dives from there.
func _approach(delta: float) -> void:
	if has_lost_rey(delta):
		_change(&"patrol")
		return
	var side: float = signf(global_position.x - _rey.global_position.x)
	var spot: Vector2 = rey_middle() + Vector2(hover_spot.x * (side if side != 0.0 else 1.0), hover_spot.y)
	if spot.distance_to(_start) > leash:
		spot = _start + (spot - _start).limit_length(leash)
	var is_there: bool = _fly_to(spot, fly_speed)
	face_rey()
	_play(&"hover" if is_there else &"fly")
	if is_there and _rest <= 0.0:
		velocity = Vector2.ZERO
		_play(&"windup")
		_change(&"windup")


## Flies its body towards a point: true once it is there.
func _fly_to(point: Vector2, speed: float) -> bool:
	var to: Vector2 = point - body_centre()
	if to.length() <= ARRIVED:
		velocity = velocity.move_toward(Vector2.ZERO, speed)
		return true
	velocity = to.normalized() * speed
	if absf(to.x) > ARRIVED:
		face(to.x)
	return false


func _rise() -> void:
	_play(&"rise")
	_change(&"rise")
