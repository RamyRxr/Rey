class_name PlayerLook
extends Node2D
## What Rey looks like: his frame-by-frame animations (assets/art/characters/rey/, cut from his pose
## sheets by blender/build_character.py and built by scripts/tools/sprite_builder.gd), picked every
## frame from what he is doing. His jump shows the drawing for his speed up or down, and his climb
## (up a ladder, or hand over hand up a chain, seen from behind) plays only while he moves,
## backwards going down. Between his drawings, the motion (SpriteMotion):
## breathing while he heals (his idle's drawings breathe by themselves), leaning as he runs,
## stretching in the air, squashing as he lands, a quick turn, a ghost of the pose he leaves and a
## trail as he dashes. Also a blink while he can't be hurt, a blue tint while he heals, a flash when
## he heals or is hit, and a fade when he dies. His feet are at this node's origin.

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
## In the air he shows his jump's first drawing rising fastest, and the next one past each of these
## speeds (px/s, up is below 0): rising, tucking in at the top, then falling.
const JUMP_SPEEDS: Array[float] = [-800.0, -500.0, -260.0, 260.0, 700.0]
const RUN_SPEED_SHARE: Vector2 = Vector2(0.5, 1.2)   ## His run plays this fast, slowest to fastest.
const CLIMB_STILL_SPEED: float = 1.0  ## Slower than this up or down a ladder (px/s), he holds still.
const LAND_SQUASH: float = 0.18       ## Landing at his fastest fall, he squashes by this share...
const HARDEST_LANDING: float = 1500.0 ## ...which is this fast (px/s).
const JUMP_STRETCH: float = 0.1       ## Pushing off the ground, a wall, or a pogo, he stretches.
const HURT_SQUASH: float = 0.08
const BREATHING: Array[StringName] = [&"Heal"]
const NOT_LEANING: Array[StringName] = [&"WallSlide", &"Climb", &"Death", &"Heal", &"Dash"]
## Snapping between these, he leaves no ghost: his run's frames already flow into each other.
const NO_GHOST: Array[StringName] = [&"run", &"idle", &"climb", &"climb_chain"]
const THROW_SECONDS: float = 0.18     ## Throwing a dagger, he is seen throwing this long...
const THROWING: Array[StringName] = [&"Idle", &"Run", &"Jump", &"Fall"]   ## ...in these states.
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
var _since_throw: float = THROW_SECONDS
var _barrier: LightRing   ## A parry's barrier, while it is up.


func _ready() -> void:
	_player = get_parent() as Player
	_body = SpriteMotion.new()
	add_child(_body)
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = FRAMES
	_body.hold(_sprite, _player)
	_body.trail_glow = DASH_TRAIL
	_sprite.play(&"idle")


func _process(delta: float) -> void:
	_time += delta
	_since_jump += delta
	_since_kick += delta
	_since_landing += delta
	_since_throw += delta
	_sprite.self_modulate.a = BLINK_ALPHA if _is_blinking and fmod(_time * BLINK_SPEED, 2.0) < 1.0 else 1.0
	if _player == null or _player.states.current == null:
		return
	var state: StringName = _player.states.current.name
	_show(_pick(state))
	_sprite.speed_scale = _playing_speed(state)
	# Only in the air: touching down, he has stopped falling a frame before he is seen landing.
	if _sprite.animation == &"jump" and not _player.is_on_floor():
		var drawing: int = _jump_drawing()
		if _sprite.frame != drawing:
			_sprite.frame = drawing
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


## A parry's barrier of light round him, for seconds (or until hide_barrier()).
func show_barrier(seconds: float) -> void:
	hide_barrier()
	_barrier = LightRing.barrier(seconds)
	_barrier.position = Player.MIDDLE
	add_child(_barrier)


func hide_barrier() -> void:
	if is_instance_valid(_barrier):
		_barrier.queue_free()
	_barrier = null


## A dagger thrown: he thrusts his arm out (strike 3's thrust, until a throw is drawn).
func throw() -> void:
	_since_throw = 0.0
	_sprite.play(&"throw")
	_sprite.frame = 0


## A jump in the air: he tucks as off a pogo, and a ring of the Blue Dagger's light flashes under him.
func air_jump() -> void:
	bounce()
	var ring: LightRing = LightRing.new()
	_player.get_parent().add_child(ring)
	ring.global_position = _player.global_position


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
	if _since_throw < THROW_SECONDS and THROWING.has(state):
		return &"throw"
	match state:
		&"Idle":
			if _since_landing < LAND_SECONDS:
				return &"land"
			var is_looking_up: bool = Input.is_action_pressed("up") and _player.is_physics_processing()   # Not while he is held.
			return &"look_up" if is_looking_up else &"idle"
		&"Run":
			return &"run"
		&"Jump":
			return _rising()
		&"Fall":
			return &"jump"
		&"Attack":
			return _strike
		&"Dash":
			return &"dash"
		&"WallSlide":
			return &"wall_slide"
		&"Climb":
			return &"climb_chain" if _player.is_on_chain() else &"climb"
		&"Parry":
			return &"parry"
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
	return &"jump"


## How fast his animation plays: his run with his speed; his climb while he moves, backwards going
## down; his jump not at all (its drawing goes by his speed).
func _playing_speed(state: StringName) -> float:
	if _sprite.animation == &"jump":
		return 0.0
	if state == &"Run":
		return clampf(absf(_player.velocity.x) / _player.run_speed, RUN_SPEED_SHARE.x, RUN_SPEED_SHARE.y)
	if state == &"Climb":
		return -signf(_player.velocity.y) if absf(_player.velocity.y) > CLIMB_STILL_SPEED else 0.0
	return 1.0


## His jump's drawing for his speed up or down.
func _jump_drawing() -> int:
	var drawing: int = 0
	for speed: float in JUMP_SPEEDS:
		if _player.velocity.y > speed:
			drawing += 1
	return drawing


func _show(animation: StringName) -> void:
	if _sprite.animation == animation:
		return
	if not (NO_GHOST.has(animation) and NO_GHOST.has(_sprite.animation)):
		_body.ghost()   # The pose he leaves fades as the new one shows: no hard snap.
	_sprite.play(animation)
