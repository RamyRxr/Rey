class_name SwordSoldier
extends Enemy
## A foot soldier of Kobo's army (the walker, the grids' "s"). He patrols; when he sees Rey his red
## eyes flare (alert) and he charges. Close enough, he raises his sword (a clear wind-up), slashes,
## and stays bent over for a moment: Rey's opening. Struck twice from the front in quick succession,
## he raises his shield: strikes from the front bounce off it until he lowers it and slashes back.
## Strikes from behind or above still land.

const FRAMES: SpriteFrames = preload("res://assets/art/characters/soldier/soldier_frames.tres")
const SLASH_HIT: Rect2 = Rect2(10.0, -165.0, 115.0, 165.0)   ## As far as his sword is drawn reaching.
const SLASH_LUNGE: float = 240.0   ## He steps into his slash this fast (px/s).

@export_group("Fighting")
@export var charge_speed: float = 330.0
@export var slash_reach: float = 150.0    ## Rey this close across: he slashes.
@export var alert_time: float = 0.45
@export var windup_time: float = 0.45
@export var slash_time: float = 0.2
@export var recover_time: float = 0.6     ## Bent over after his slash: Rey's opening.
@export var block_hits: int = 2           ## Struck this often from the front...
@export var block_window: float = 1.2     ## ...within this long (s), he raises his shield...
@export var block_time: float = 1.0       ## ...for this long, then slashes.


func _frames() -> SpriteFrames:
	return FRAMES


func _ready() -> void:
	super._ready()
	hurtbox.guard = func(from: HitboxComponent) -> bool: return state == &"block" and is_from_front(from)
	_play(&"walk")


func _act(delta: float) -> void:
	match state:
		&"patrol":
			patrol(delta, &"walk", &"idle")
			if sees_rey():
				_alert()
		&"alert":
			velocity.x = 0.0
			if _state_time >= alert_time:
				_change(&"chase")
		&"chase":
			if has_lost_rey(delta):
				_change(&"patrol")
			elif rey_distance() <= slash_reach:
				_windup()
			else:
				chase(charge_speed, &"charge", &"idle")
		&"windup":
			velocity.x = 0.0
			if _state_time >= windup_time:
				_slash()
		&"slash":
			velocity.x = move_toward(velocity.x, 0.0, SLASH_LUNGE * delta / slash_time)
			if _state_time >= slash_time:
				stop_attack()
				velocity.x = 0.0
				_play(&"recover")
				_change(&"recover")
		&"recover":
			velocity.x = 0.0
			if _state_time >= recover_time:
				_change(&"chase")
		&"block":
			velocity.x = 0.0
			if _state_time >= block_time:
				_windup()


func _is_attacking() -> bool:
	return state in [&"windup", &"slash", &"block"]


func _hurt_over() -> void:
	_change(&"chase")


## Two quick strikes from the front: up goes his shield (not mid-slash, nor bent over after it).
func _struck(from: HitboxComponent) -> bool:
	if not is_from_front(from) or state in [&"windup", &"slash", &"recover", &"block"]:
		return false
	if not is_hit_often(block_hits, block_window):
		return false
	stop_attack()
	velocity.x = 0.0
	face_rey()
	_play(&"block")
	_change(&"block")
	return true


func _alert() -> void:
	face_rey()
	velocity.x = 0.0
	_play(&"alert")
	_change(&"alert")


func _windup() -> void:
	face_rey()
	velocity.x = 0.0
	_play(&"slash_windup")
	_change(&"windup")


func _slash() -> void:
	velocity.x = facing * SLASH_LUNGE
	aim_attack(SLASH_HIT)
	_play(&"slash")
	_change(&"slash")
