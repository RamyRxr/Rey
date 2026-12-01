class_name Kobo
extends CharacterBody2D
## Kobo, commander of the army attacking the West Village: the demo's boss (docs/GDD.md, section 8).
##
## He waits in the Main House courtyard. When Rey comes close he roars, walls of fire shut the
## courtyard (KoboArena) and he fights in three phases, each faster and with more moves:
## 1. his great axe: an overhead smash and a sweep;
## 2. (from phase_two_at health, after a roar) also a charge, and his chained hook (KoboHook);
## 3. (from phase_three_at) also a leap that lands with shockwaves (Shockwave), after which his axe
##    sticks in the ground: Rey's opening.
## Each move is a list of Steps played in turn: a pose held for a while (or until something happens),
## moving him and with an attack area while it lasts. If Rey dies the fight starts over; when Kobo
## dies he drops his key (KoboKey). His feet are at his origin; Rey passes through him but is hurt.

signal fight_started(left: float, right: float)   ## The arena's walls (world px, x).
signal fight_ended
signal defeated

enum Phase { WAITING, ONE, TWO, THREE, DEAD }

const FRAMES: SpriteFrames = preload("res://assets/art/characters/kobo/kobo_frames.tres")
const GAME_STATE: NodePath = ^"/root/GameState"
const BODY_HIT: Vector2 = Vector2(130.0, 230.0)        ## Touching him hurts, in this box above his feet.
const SMASH_HIT: Rect2 = Rect2(80.0, -230.0, 270.0, 230.0)   ## Attack areas, from his feet, facing right.
const SWEEP_HIT: Rect2 = Rect2(10.0, -200.0, 410.0, 130.0)
const LANDING_HIT: Rect2 = Rect2(-210.0, -110.0, 420.0, 110.0)
const HAND: Vector2 = Vector2(90.0, -230.0)            ## Where his hook leaves his hand.
const PACE: PackedFloat32Array = [1.0, 1.0, 0.85, 0.7]  ## Wind-ups and rests take this share, per phase.
const PHASE_TINT: Color = Color(1.3, 0.92, 0.92)       ## His cracks blaze in phase three.
const FLASH: Color = Color(2.2, 2.2, 2.2)
const FLASH_SECONDS: float = 0.1
const KEY_DELAY: float = 1.4    ## Seconds after he falls that his key pops out.
const SMASH_SHAKE: float = 0.6
const LANDING_SHAKE: float = 0.9
const ROAR_SHAKE: float = 0.5

@export_group("Arena")
@export var arena_from: float = -1270.0   ## The arena's left wall, px from where he starts...
@export var arena_to: float = 890.0       ## ...and its right wall.
@export var wake_reach: float = 560.0     ## Rey this close across (and inside the arena) starts the fight...
@export var wake_height: float = 400.0    ## ...if he is this close up or down too (not in the hall below).
@export_group("Moving")
@export var gravity: float = 2600.0
@export var walk_speed: float = 150.0     ## In phase one; faster after.
@export var walk_speedup: float = 1.25    ## Per phase after the first.
@export var charge_speed: float = 950.0
@export var charge_time: float = 1.1
@export var leap_speed: float = 1300.0    ## Upwards, leaping.
@export var leap_reach: float = 900.0     ## The fastest he moves across, leaping (px/s).
@export_group("Fight")
@export var phase_two_at: int = 30
@export var phase_three_at: int = 15
@export var close_reach: float = 340.0    ## Rey closer than this: he swings his axe...
@export var far_reach: float = 600.0      ## ...farther than this: he charges, throws his hook or leaps.
@export var rest_time: float = 0.7        ## A pause after each move, before the next.
@export var stuck_time: float = 1.2       ## How long his axe sticks after a leap, or he reels after hitting a wall.

var phase: Phase = Phase.WAITING
var facing: float = -1.0

var _rey: Player
var _start: Vector2 = Vector2.ZERO
var _steps: Array[Step] = []
var _step: Step
var _step_time: float = 0.0
var _rest: float = 0.0
var _last_move: StringName = &""
var _repeats: int = 0
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _sprite: AnimatedSprite2D
var _body: Node2D
var _contact: HitboxComponent
var _attack: HitboxComponent
var _arena: KoboArena

@onready var health: HealthComponent = $Health
@onready var hurtbox: HurtboxComponent = $Hurtbox


## One pose of a move: held for seconds (or until until() is true), moving him forward at speed
## (unless is_airborne: a leap moves itself), hurting Rey in hit while it lasts.
class Step:
	var animation: StringName
	var seconds: float
	var speed: float = 0.0
	var hit: Rect2 = Rect2()
	var is_airborne: bool = false
	var on_start: Callable = Callable()
	var until: Callable = Callable()

	func _init(pose: StringName, time: float) -> void:
		animation = pose
		seconds = time


func _ready() -> void:
	_start = global_position
	_rng.randomize()
	_body = Node2D.new()
	add_child(_body)
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = FRAMES
	_sprite.offset = FRAMES.get_meta(&"offset", Vector2.ZERO) as Vector2
	_body.add_child(_sprite)
	_contact = HitboxComponent.hurting_rey(BODY_HIT)
	_contact.position.y = -BODY_HIT.y / 2.0
	add_child(_contact)
	_attack = HitboxComponent.hurting_rey(Vector2.ONE)
	add_child(_attack)
	_attack.set_on(false)
	hurtbox.collision_layer = Layers.ENEMY_HURTBOX
	hurtbox.hurt.connect(_on_hurt)
	health.health_changed.connect(_on_health_changed)
	health.died.connect(_die)
	_rey = get_tree().get_first_node_in_group(&"player") as Player
	if _rey != null:
		_rey.died.connect(_on_rey_died)
	_arena = KoboArena.new()
	add_child(_arena)
	_arena.setup(_start.x + arena_from, _start.x + arena_to, _start.y)
	_face(facing)
	_sprite.play(&"idle")


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y += gravity * delta
	match phase:
		Phase.WAITING:
			velocity.x = 0.0
			_wait_for_rey()
		Phase.DEAD:
			velocity.x = 0.0
		_:
			_contact.set_on(true)   # Hurts Rey again whenever he can be hurt.
			if _step != null:
				_play_step(delta)
			else:
				_choose(delta)
	move_and_slide()


# --- The fight starting, phases, and its end -----------------------------------------------------

func _wait_for_rey() -> void:
	if _rey == null or _rey.health.is_dead():
		return
	var x: float = _rey.global_position.x
	var is_inside: bool = x > _start.x + arena_from and x < _start.x + arena_to
	var is_level: bool = absf(_rey.global_position.y - global_position.y) < wake_height
	if is_inside and is_level and absf(x - global_position.x) < wake_reach:
		_start_fight()


func _start_fight() -> void:
	phase = Phase.ONE
	_arena.close()
	fight_started.emit(_start.x + arena_from, _start.x + arena_to)
	_face_rey()
	_run([_roar()])


func _on_health_changed(current: int, _maximum: int) -> void:
	if phase == Phase.ONE and current <= phase_two_at:
		_enter_phase(Phase.TWO)
	elif phase == Phase.TWO and current <= phase_three_at:
		_enter_phase(Phase.THREE)


## He reels and roars, then fights on with more moves. Mid-leap he lands (and is stuck) first.
func _enter_phase(next: Phase) -> void:
	phase = next
	_body.modulate = PHASE_TINT if next == Phase.THREE else Color.WHITE
	var roar: Array[Step] = [Step.new(&"hurt", 0.4), _roar()]
	if _step != null and _step.is_airborne:
		_steps.append_array(roar)
	else:
		_run(roar)


func _roar() -> Step:
	var roar: Step = Step.new(&"roar", 1.3)
	roar.on_start = func() -> void: _shake(ROAR_SHAKE)
	return roar


func _die() -> void:
	phase = Phase.DEAD
	_steps.clear()
	_step = null
	_attack.set_on(false)
	_contact.set_on(false)
	hurtbox.is_invincible = true
	_sprite.play(&"death")
	get_tree().call_group(&"kobo_attacks", &"queue_free")
	var game: Node = get_node_or_null(GAME_STATE)
	if game != null:
		game.set("is_kobo_defeated", true)
	get_tree().create_timer(KEY_DELAY, false, true).timeout.connect(_drop_key)


func _drop_key() -> void:
	var key: KoboKey = KoboKey.new()
	key.position = get_parent().to_local(global_position)   # Before it is added: it pops up from here.
	get_parent().add_child(key)
	_arena.open()
	fight_ended.emit()
	defeated.emit()


## Rey fell: the fight starts over, Kobo back where he waited, whole again.
func _on_rey_died() -> void:
	if phase == Phase.WAITING or phase == Phase.DEAD:
		return
	phase = Phase.WAITING
	_steps.clear()
	_step = null
	_attack.set_on(false)
	health.refill()
	global_position = _start
	velocity = Vector2.ZERO
	_body.modulate = Color.WHITE
	_face(-1.0)
	_sprite.play(&"idle")
	_arena.open()
	get_tree().call_group(&"kobo_attacks", &"queue_free")
	fight_ended.emit()


func _on_hurt(_from: HitboxComponent) -> void:
	_sprite.modulate = FLASH
	create_tween().tween_property(_sprite, "modulate", Color.WHITE, FLASH_SECONDS)


# --- Playing a move -------------------------------------------------------------------------------

func _run(steps: Array[Step]) -> void:
	_steps = steps
	_next_step()


func _next_step() -> void:
	_attack.set_on(false)
	if _steps.is_empty():
		_step = null
		_rest = rest_time * PACE[phase]
		_sprite.play(&"idle")
		return
	_step = _steps.pop_front()
	_step_time = 0.0
	_sprite.play(_step.animation)
	if _step.hit.has_area():
		_aim_attack(_step.hit)
	if _step.on_start.is_valid():
		_step.on_start.call()


func _play_step(delta: float) -> void:
	if not _step.is_airborne:
		velocity.x = facing * _step.speed
	_step_time += delta
	var is_done: bool = _step.until.is_valid() and bool(_step.until.call())
	if is_done or _step_time >= _step.seconds:
		_next_step()


func _aim_attack(area: Rect2) -> void:
	var shape: CollisionShape2D = _attack.get_node("Shape") as CollisionShape2D
	(shape.shape as RectangleShape2D).size = area.size
	shape.position = Vector2(facing * (area.position.x + area.size.x / 2.0), area.position.y + area.size.y / 2.0)
	_attack.set_on(true)


# --- Choosing a move ------------------------------------------------------------------------------

func _choose(delta: float) -> void:
	if _rey == null:
		return
	_face_rey()
	if _rest > 0.0:
		_rest -= delta
		velocity.x = 0.0
		return
	var distance: float = absf(_rey.global_position.x - global_position.x)
	var move: StringName = _pick_move(distance)
	if move.is_empty():
		velocity.x = facing * walk_speed * pow(walk_speedup, float(phase - Phase.ONE))
		_show(&"walk")
		return
	_repeats = _repeats + 1 if move == _last_move else 0
	_last_move = move
	_run(_move_steps(move))


## The move for how far away Rey is, or none (walk closer). Never the same move three times running.
func _pick_move(distance: float) -> StringName:
	var choices: Array[StringName] = []
	if distance < close_reach:
		choices = [&"smash", &"sweep"]
		if phase == Phase.THREE:
			choices.append(&"leap")
	elif distance > far_reach and phase != Phase.ONE:
		choices = [&"hook", &"charge"]
		if phase == Phase.THREE:
			choices.append_array([&"leap", &"hook"])
	elif phase != Phase.ONE and _rng.randf() < 0.5:
		choices = [&"hook"]
	var others: Array = choices.filter(func(move: StringName) -> bool: return move != _last_move)
	if _repeats >= 1 and not others.is_empty():
		choices.assign(others)
	return choices[_rng.randi_range(0, choices.size() - 1)] if not choices.is_empty() else &""


func _move_steps(move: StringName) -> Array[Step]:
	match move:
		&"smash":
			return _swing(&"smash", SMASH_HIT, 0.7, SMASH_SHAKE)
		&"sweep":
			return _swing(&"sweep", SWEEP_HIT, 0.6, 0.0)
		&"charge":
			return _charge()
		&"hook":
			return _hook()
		&"leap":
			return _leap()
	return []


## A wind-up (the warning), the blow, and a moment stuck after it.
func _swing(name: StringName, area: Rect2, windup: float, shake: float) -> Array[Step]:
	var blow: Step = Step.new(name, 0.22)
	blow.hit = area
	if shake > 0.0:
		blow.on_start = func() -> void: _shake(shake)
	return [Step.new(StringName("%s_windup" % name), windup * PACE[phase]), blow, Step.new(name, 0.45)]


## He leans in, then charges across the courtyard; running into a wall leaves him reeling.
func _charge() -> Array[Step]:
	var run: Step = Step.new(&"charge", charge_time)
	run.speed = charge_speed
	run.until = _has_hit_wall
	return [Step.new(&"leap_crouch", 0.5 * PACE[phase]), run]


func _has_hit_wall() -> bool:
	if not is_on_wall():
		return false
	_shake(SMASH_SHAKE)
	_steps.push_front(Step.new(&"stunned", stuck_time))
	return true


func _hook() -> Array[Step]:
	var throw: Step = Step.new(&"hook_throw", 0.4)
	throw.on_start = _throw_hook
	return [Step.new(&"hook_windup", 0.7 * PACE[phase]), throw, Step.new(&"hook_pull", 0.55)]


func _throw_hook() -> void:
	var hook: KoboHook = KoboHook.new()
	hook.setup(self, HAND, facing)
	hook.add_to_group(&"kobo_attacks")
	get_parent().add_child(hook)


## He crouches, leaps at Rey, and lands with a blow and two shockwaves; then his axe is stuck.
func _leap() -> Array[Step]:
	var rise: Step = Step.new(&"leap_rise", INF)
	rise.is_airborne = true
	rise.on_start = _jump_at_rey
	rise.until = func() -> bool: return velocity.y >= 0.0
	var fall: Step = Step.new(&"leap_fall", INF)
	fall.is_airborne = true
	fall.until = is_on_floor
	var land: Step = Step.new(&"leap_land", 0.3)
	land.hit = LANDING_HIT
	land.on_start = _land
	return [Step.new(&"leap_crouch", 0.5 * PACE[phase]), rise, fall, land, Step.new(&"stunned", stuck_time)]


func _jump_at_rey() -> void:
	var air_time: float = 2.0 * leap_speed / gravity
	var across: float = (_rey.global_position.x - global_position.x) / air_time
	velocity = Vector2(clampf(across, -leap_reach, leap_reach), -leap_speed)


func _land() -> void:
	velocity.x = 0.0
	_shake(LANDING_SHAKE)
	for direction: float in [-1.0, 1.0]:
		var wave: Shockwave = Shockwave.new()
		wave.setup(direction)
		wave.add_to_group(&"kobo_attacks")
		get_parent().add_child(wave)
		wave.global_position = global_position


# --- Small helpers --------------------------------------------------------------------------------

func _face_rey() -> void:
	if _rey != null:
		_face(signf(_rey.global_position.x - global_position.x))


func _face(direction: float) -> void:
	if not is_zero_approx(direction):
		facing = direction
		_sprite.flip_h = facing < 0.0


func _show(animation: StringName) -> void:
	if _sprite.animation != animation:
		_sprite.play(animation)


func _shake(strength: float) -> void:
	if _rey != null:
		_rey.camera.shake(strength)
