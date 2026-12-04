class_name WalkerBug
extends Enemy
## A moss beetle from the Elderwood's bug nest (the walker bug, the grids' "E"). It crawls to and
## fro; when it sees Rey it rears up (notice) and scuttles at him. Close enough, it crouches with
## its pink spots blazing (the wind-up) and lunges in a long low bite; landing, its mandibles stick
## in the ground for a moment: Rey's opening. Struck twice in quick succession it pulls into its
## mossy shell, and strikes from the side bounce off; but a strike from above (a pogo) flips it onto
## its back, stunned, its belly open to strikes, and harmless to touch until it rights itself.

const FRAMES: SpriteFrames = preload("res://assets/art/characters/bug/bug_frames.tres")
const BITE_HIT: Rect2 = Rect2(20.0, -90.0, 75.0, 90.0)   ## Its mandibles, in front of it.
const LIFT_OFF: float = 0.1   ## A lunge lasts at least this long (s), before it can land...
const LONGEST_LUNGE: float = 1.5   ## ...and no longer than this (a drop under it): then it is stuck.

@export_group("Fighting")
@export var scuttle_speed: float = 280.0
@export var lunge_reach: float = 300.0    ## Rey this close across: it lunges...
@export var lunge_speed: Vector2 = Vector2(620.0, 520.0)   ## ...this fast ahead, and up.
@export var notice_time: float = 0.5
@export var windup_time: float = 0.5
@export var stuck_time: float = 0.8       ## Its mandibles stuck in the ground: Rey's opening.
@export var guard_hits: int = 2           ## Struck this often...
@export var guard_window: float = 1.2     ## ...within this long (s), it pulls into its shell...
@export var guard_time: float = 1.4       ## ...for this long, then lunges.
@export var flip_time: float = 1.6        ## Flipped onto its back this long.


func _frames() -> SpriteFrames:
	return FRAMES


func _ready() -> void:
	super._ready()
	hurtbox.guard = func(from: HitboxComponent) -> bool: return state == &"guard" and not is_from_above(from)
	_play(&"crawl")


func _act(delta: float) -> void:
	match state:
		&"patrol":
			patrol(delta, &"crawl", &"idle")
			if sees_rey():
				face_rey()
				velocity.x = 0.0
				_play(&"notice")
				_change(&"notice")
		&"notice":
			velocity.x = 0.0
			if _state_time >= notice_time:
				_change(&"scuttle")
		&"scuttle":
			if has_lost_rey(delta):
				_change(&"patrol")
			elif rey_distance() <= lunge_reach and is_on_floor() and can_go(signf(rey_middle().x - global_position.x)):
				_windup()   # Not off a ledge, nor past its leash.
			else:
				chase(scuttle_speed, &"scuttle", &"idle")
		&"windup":
			velocity.x = 0.0
			if _state_time >= windup_time:
				_lunge()
		&"lunge":
			if (_state_time >= LIFT_OFF and is_on_floor()) or _state_time >= LONGEST_LUNGE:
				stop_attack()
				velocity.x = 0.0
				_play(&"stuck")
				_change(&"stuck")
		&"stuck":
			velocity.x = 0.0
			if _state_time >= stuck_time:
				_change(&"scuttle")
		&"guard":
			velocity.x = 0.0
			if _state_time >= guard_time:
				_windup()
		&"flipped":
			velocity.x = 0.0
			if _state_time >= flip_time:
				_change(&"scuttle")


func _is_trailing() -> bool:
	return state == &"lunge"


func _is_attacking() -> bool:
	return state in [&"windup", &"lunge", &"guard", &"flipped"]


func _is_touch_harmful() -> bool:
	return state != &"flipped"


func _hurt_over() -> void:
	_change(&"scuttle")


## A strike from above on its shell flips it; two quick strikes otherwise and it hides in its shell.
func _struck(from: HitboxComponent) -> bool:
	if state == &"guard" and is_from_above(from):
		velocity.x = 0.0
		_play(&"flipped")
		_change(&"flipped")
		return true
	if state in [&"windup", &"lunge", &"stuck", &"guard", &"flipped"]:
		return false
	if not is_hit_often(guard_hits, guard_window):
		return false
	stop_attack()
	velocity.x = 0.0
	face_rey()
	_play(&"guard")
	_change(&"guard")
	return true


func _windup() -> void:
	face_rey()
	velocity.x = 0.0
	_play(&"windup")
	_change(&"windup")


func _lunge() -> void:
	velocity = Vector2(facing * lunge_speed.x, -lunge_speed.y)
	aim_attack(BITE_HIT)
	_play(&"lunge")
	_change(&"lunge")
