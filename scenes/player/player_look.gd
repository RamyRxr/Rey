class_name PlayerLook
extends Node2D
## What Rey looks like: his frame-by-frame animations (assets/art/characters/rey/, cut from his pose
## sheets by blender/build_character.py and built by scripts/tools/sprite_builder.gd), picked every
## frame from what he is doing, with the motion between his drawings (SpriteMotion): breathing,
## leaning as he runs, stretching in the air, squashing as he lands, a quick turn, a ghost of the
## pose he leaves and a trail as he dashes. Also a blink while he can't be hurt, a blue tint while
## he heals, a flash when he heals or is hit, and a fade when he dies. His feet are at this node's
## origin.

const FRAMES: SpriteFrames = preload("res://assets/art/characters/rey/rey_frames.tres")
const BLINK_SPEED: float = 18.0
const BLINK_ALPHA: float = 0.35
const HEALING_TINT: Color = Color(0.85, 0.95, 1.2)
const HEAL_FLASH: Color = Color(1.6, 2.0, 2.4)
const HURT_FLASH: Color = Color(2.5, 2.5, 2.5)
const HEAL_FLASH_SECONDS: float = 0.3
const HURT_FLASH_SECONDS: float = 0.15
const DEATH_FADE_SECONDS: float = 0.6
const RETURN_FADE_SECONDS: float = 0.25
const LAND_SPEED: float = 900.0       ## Landing faster than this, he is seen landing...
const LAND_SECONDS: float = 0.1       ## ...for this long.
const TAKEOFF_SECONDS: float = 0.06   ## A jump starts with him pushing off, this long.
const KICK_SECONDS: float = 0.2       ## A jump off a wall starts with his kick, this long.
const APEX_SPEED: float = 260.0       ## Slower than this up or down, he is at the top of his jump.
const RUN_SPEED_SHARE: Vector2 = Vector2(0.5, 1.2)   ## His run plays this fast, slowest to fastest.
const CLIMB_BOB_PX: float = 3.0       ## He bobs this much while he climbs...
const CLIMB_BOB_SPEED: float = 14.0   ## ...this fast (radians a second).
const LAND_SQUASH: float = 0.18       ## Landing at his fastest fall, he squashes by this share...
const HARDEST_LANDING: float = 1500.0 ## ...which is this fast (px/s).
const JUMP_STRETCH: float = 0.1       ## Pushing off the ground, a wall, or a pogo, he stretches.
const HURT_SQUASH: float = 0.08
const BREATHING: Array[StringName] = [&"Idle", &"Heal"]
const NOT_LEANING: Array[StringName] = [&"WallSlide", &"Climb", &"Death", &"Heal", &"Dash"]
## Snapping between these, he leaves no ghost: his run's frames already flow into each other.
const NO_GHOST: Array[StringName] = [&"run", &"idle", &"climb"]
const DASH_TRAIL: Color = Color(0.5, 0.95, 1.0, 0.9)   ## The Blue Dagger's spirit cyan (alpha: its glow).

var _player: Player
var _body: SpriteMotion
var _sprite: AnimatedSprite2D
var _time: float = 0.0
var _is_blinking: bool = false
var _strike: StringName = &"strike_1"   ## The strike he is making.
var _since_jump: float = 0.0
var _since_kick: float = KICK_SECONDS
var _since_landing: float = LAND_SECONDS
var _is_bouncing: bool = false          ## Going up off a downward strike.


func _ready() -> void:
	_player = get_parent() as Player
	_body = SpriteMotion.new()
	add_child(_body)
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = FRAMES
	_sprite.offset = FRAMES.get_meta(&"offset", Vector2.ZERO) as Vector2
	_body.hold(_sprite, _player)
	_body.trail_glow = DASH_TRAIL
	_sprite.play(&"idle")


func _process(delta: float) -> void:
	_time += delta
	_since_jump += delta
	_since_kick += delta
	_since_landing += delta
	_sprite.self_modulate.a = BLINK_ALPHA if _is_blinking and fmod(_time * BLINK_SPEED, 2.0) < 1.0 else 1.0
	if _player == null or _player.states.current == null:
		return
	var state: StringName = _player.states.current.name
	_show(_pick(state))
	var is_running: bool = state == &"Run"
	var run_share: float = absf(_player.velocity.x) / _player.run_speed
	_sprite.speed_scale = clampf(run_share, RUN_SPEED_SHARE.x, RUN_SPEED_SHARE.y) if is_running else 1.0
	var is_climbing: bool = state == &"Climb" and absf(_player.velocity.y) > 1.0
	_sprite.position.y = sin(_time * CLIMB_BOB_SPEED) * CLIMB_BOB_PX if is_climbing else 0.0
	_body.update(delta, _player.velocity, _player.run_speed, _player.is_on_floor(),
			BREATHING.has(state), not NOT_LEANING.has(state))
	_body.trail(state == &"Dash")


## Told by Rey's state machine (Player connects it) each time he changes what he is doing.
func on_state_changed(_previous: StringName, current: StringName) -> void:
	if current == &"Jump" and _player.is_on_floor():   # A jump off the ground, not one going on
		_since_jump = 0.0                                   # after a strike in the air.
		_body.stretch(JUMP_STRETCH)
	if current != &"Jump" and current != &"Attack":
		_is_bouncing = false


func set_facing(facing: float) -> void:
	if _sprite.flip_h != (facing < 0.0):
		_body.turn()
	_sprite.flip_h = facing < 0.0


func set_blinking(is_blinking: bool) -> void:
	_is_blinking = is_blinking


func set_healing(is_healing: bool) -> void:
	var tint: Color = HEALING_TINT if is_healing else Color.WHITE
	_sprite.self_modulate = Color(tint, _sprite.self_modulate.a)


func land(fall_speed: float) -> void:
	_is_bouncing = false
	_body.squash(LAND_SQUASH * clampf(fall_speed / HARDEST_LANDING, 0.0, 1.0))
	if fall_speed > LAND_SPEED:
		_since_landing = 0.0


## A strike of the Blue Dagger that way: step 1 to 3 of the side combo, or 0 up or down.
func show_strike(direction: Vector2, step: int) -> void:
	if direction == Vector2.UP:
		_strike = &"strike_up"
	elif direction == Vector2.DOWN:
		_strike = &"strike_down"
	else:
		_strike = StringName("strike_%d" % clampi(step, 1, 3))
	_body.ghost()   # The pose he swings from.
	_sprite.play(_strike)
	_sprite.frame = 0   # From its start, even when it is the same strike again.


func kick_off_wall() -> void:
	_since_kick = 0.0
	_body.stretch(JUMP_STRETCH)


func bounce() -> void:
	_is_bouncing = true
	_body.stretch(JUMP_STRETCH)


func flash_heal() -> void:
	_body.modulate = HEAL_FLASH
	create_tween().tween_property(_body, "modulate", Color.WHITE, HEAL_FLASH_SECONDS)


func hurt() -> void:
	_body.squash(HURT_SQUASH)
	_body.modulate = HURT_FLASH
	create_tween().tween_property(_body, "modulate", Color.WHITE, HURT_FLASH_SECONDS)


func die() -> void:
	create_tween().tween_property(self, "modulate:a", 0.0, DEATH_FADE_SECONDS)


func fade_in() -> void:
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, RETURN_FADE_SECONDS)


func reset() -> void:
	modulate = Color.WHITE
	_body.modulate = Color.WHITE
	_sprite.self_modulate = Color.WHITE
	_is_blinking = false
	_is_bouncing = false
	_since_landing = LAND_SECONDS
	_body.settle()
	_sprite.play(&"idle")


## The animation for the state he is in.
func _pick(state: StringName) -> StringName:
	match state:
		&"Idle":
			if _since_landing < LAND_SECONDS:
				return &"land"
			return &"look_up" if Input.is_action_pressed("up") else &"idle"
		&"Run":
			return &"run"
		&"Jump":
			return _rising()
		&"Fall":
			return &"apex" if _player.velocity.y < APEX_SPEED else &"fall"
		&"Attack":
			return _strike
		&"Dash":
			return &"dash"
		&"WallSlide":
			return &"wall_slide"
		&"Climb":
			return &"climb"
		&"Heal":
			return &"heal"
		&"Hurt":
			return &"hurt"
		&"Death":
			return &"death"
	return &"idle"


func _rising() -> StringName:
	if _since_kick < KICK_SECONDS:
		return &"wall_kick"
	if _is_bouncing:
		return &"bounce"
	if _since_jump < TAKEOFF_SECONDS:
		return &"takeoff"
	return &"apex" if _player.velocity.y > -APEX_SPEED else &"rise"


func _show(animation: StringName) -> void:
	if _sprite.animation == animation:
		return
	if not (NO_GHOST.has(animation) and NO_GHOST.has(_sprite.animation)):
		_body.ghost()   # The pose he leaves fades as the new one shows: no hard snap.
	_sprite.play(animation)
