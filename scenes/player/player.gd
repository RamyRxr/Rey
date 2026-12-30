class_name Player
extends CharacterBody2D
## Rey. His feet are at the node's origin and his body is 96 x 144 px. What he is doing is one state
## of his StateMachine (scripts/states/); this script holds his numbers and the moves the states share.
## Hitting with the Blue Dagger fills its charge, which heals him. Every frame he tells the art
## shaders where he is (the global shader parameter player_position), so plants lean away.

signal charge_changed(charge: int, maximum: int)
signal died
signal came_back   ## He is back on his feet at a save point (respawn), the screen still dark.

const SAFE_GROUND_TIME: float = 0.2   ## Standing this long on the ground makes it the safe ground.
const GAME_STATE: NodePath = ^"/root/GameState"   ## Looked up, not named, so headless tools load this.
const PLATFORM_LAYER_NUMBER: int = 4   ## Layers.PLATFORM, as a layer number for set_collision_mask_value().
const MIDDLE: Vector2 = Vector2(0.0, -72.0)   ## His middle, from his feet.
const LADDER_REACH: Vector2 = MIDDLE   ## The point of him that must be on a ladder.
const LADDER_TOP_MARGIN: float = 12.0   ## He stops climbing with his middle this far below a ladder's top (px).
const FEEL_FLOOR: Vector2 = Vector2(0.0, 60.0)   ## Put somewhere by a door, he feels for a floor this fast (down).
const STRIKE_SHAKE: float = 0.25       ## Camera shake when a strike lands...
const DOOR_SHIELD: float = 0.3         ## Going through a door, nothing hurts him until this long (s) after it.
const BLOCKED_RECOIL: float = 2.2       ## A blocked side strike pushes him back this many times as far.
const HURT_SHAKE: float = 1.0          ## ...and when he is hurt.

@export_group("Running and jumping")
@export var run_speed: float = 520.0
@export var acceleration: float = 4200.0
@export var friction: float = 5200.0
@export var air_control: float = 0.75   ## Share of the ground acceleration he has in the air.
@export var gravity: float = 2600.0
@export var fall_gravity_scale: float = 1.6
@export var max_fall_speed: float = 1500.0
@export var jump_velocity: float = 1060.0   ## About 4.5 tiles high.
@export var jump_cut: float = 0.45   ## Share of the upward speed kept when jump is let go early.
@export var coyote_time: float = 0.1
@export var jump_buffer_time: float = 0.12
@export var air_jumps: int = 1   ## Jumps in the air before he lands again: the double jump, as high as the first.
@export var apex_speed: float = 150.0   ## Slower than this up or down (px/s), he is at the top of a jump...
@export var apex_gravity_scale: float = 0.5   ## ...where, holding jump, gravity pulls only this share as hard.
@export var corner_slip: float = 20.0   ## Rising into a ceiling's corner by this little (px), he slips round it.
@export var drop_time: float = 0.25   ## Seconds he falls through thin platforms after pressing down.
@export var water_speed_scale: float = 0.6
@export_group("Dash and wall")
@export var dash_speed: float = 1300.0
@export var dash_time: float = 0.2
@export var dash_cooldown: float = 0.6
@export var dash_shield_time: float = 0.2   ## A dash dodges what would hurt him for this long from its start, as a roll.
@export var wall_slide_speed: float = 200.0
@export var wall_jump_velocity: Vector2 = Vector2(560.0, 980.0)
@export var wall_jump_lock: float = 0.15   ## Seconds his push away from the wall can't be steered back.
@export var wall_grace: float = 0.1   ## Jump this soon after leaving a wall still jumps off it.
@export var climb_speed: float = 380.0   ## Up and down a ladder (px/s).
@export var climb_pull: float = 12.0     ## How fast he is drawn to a ladder's middle (per second).
@export var ladder_regrab: float = 0.3   ## After jumping off a ladder, he can't grab one again for this long.
@export_group("Blue Dagger")
@export var combo_window: float = 0.35   ## Strike again within this long to go on with the combo.
@export var pogo_velocity: float = 950.0
@export var strike_recoil: float = 260.0   ## How far a side strike that lands pushes him back (px/s).
@export var charge_max: int = 99
@export var charge_per_hit: int = 11
@export var heal_cost: int = 33
@export var heal_amount: int = 1
@export var heal_time: float = 0.9
@export_group("Parry")
@export var parry_time: float = 0.2            ## How long a parry's barrier is up.
@export var parry_miss_cooldown: float = 0.5   ## A parry that blocked nothing can't be tried again for this long.
@export var parry_grace: float = 0.3           ## After a parry, nothing hurts him for this long.
@export var parry_freeze: float = 0.08         ## Blades meeting (a parry, a clash) stop the game this long.
@export_group("Being hurt")
@export var invincible_time: float = 1.3
@export var hurt_time: float = 0.25
@export var hurt_knockback: Vector2 = Vector2(520.0, 520.0)
@export var hurt_freeze: float = 0.12
@export var strike_freeze: float = 0.035
@export var death_time: float = 0.9

var facing: float = 1.0
var charge: int = 0
var is_returning_from_hazard: bool = false
var _coyote_timer: float = 0.0
var _jump_buffer_timer: float = 0.0
var _is_jump_pending: bool = false
var _can_cut_jump: bool = false   ## He is rising from a jump, which letting go cuts short (not a pogo).
var _drop_timer: float = 0.0
var _dash_cooldown_timer: float = 0.0
var _has_air_dash: bool = true
var _air_jumps_left: int = 1
var _wall_lock_timer: float = 0.0
var _wall_grace_timer: float = 0.0
var _last_wall_side: float = 1.0
var _invincible_timer: float = 0.0
var _shield_timer: float = 0.0   ## While above 0, nothing hurts him: a dash or a parry (not a hit).
var _is_parrying: bool = false
var _has_parried: bool = false
var _parry_cooldown_timer: float = 0.0
var _combo_step: int = 0
var _combo_timer: float = 0.0
var _is_in_water: bool = false
var _safe_ground: Vector2 = Vector2.ZERO
var _safe_timer: float = 0.0
var _fall_speed: float = 0.0   ## How fast he was falling just before this frame's move.
var _freeze_until: int = 0     ## When the current freeze ends (ms of real time), or 0.
var _is_climbing: bool = false
var _ladder_lock_timer: float = 0.0

@onready var health: HealthComponent = $Health
@onready var hurtbox: HurtboxComponent = $Hurtbox
@onready var strike: PlayerStrike = $Strike
@onready var look: PlayerLook = $Look
@onready var camera: PlayerCamera = $Camera
@onready var states: StateMachine = $StateMachine
var daggers: DaggerThrower   ## His two throwing daggers (made in _ready).


func _ready() -> void:
	hurtbox.collision_layer = Layers.PLAYER_HURTBOX
	hurtbox.collision_mask = Layers.HAZARD
	strike.collision_layer = Layers.PLAYER_HITBOX
	strike.collision_mask = Layers.ENEMY_HURTBOX | Layers.HAZARD | Layers.ENEMY_HITBOX   # Hitboxes: to clash.
	hurtbox.hurt.connect(_on_hurt)
	hurtbox.guard = parries
	hurtbox.blocked.connect(_on_parried)
	hurtbox.body_entered.connect(_on_hazard)
	hurtbox.set_deferred("monitoring", true)   # It watches for thorns.
	strike.landed.connect(_on_strike_landed)
	strike.blocked.connect(_on_strike_blocked)
	_safe_ground = global_position
	daggers = DaggerThrower.new()
	daggers.name = "Daggers"
	add_child(daggers)
	daggers.setup(self)
	states.state_changed.connect(look.on_state_changed)
	states.setup(self)


func _physics_process(delta: float) -> void:
	_update_timers(delta)
	_drop_through()
	_cut_jump()
	states.physics_update(delta)
	_fall_speed = velocity.y
	_slip_round_corner(delta)
	move_and_slide()
	_remember_safe_ground(delta)
	RenderingServer.global_shader_parameter_set("player_position", global_position)


# --- Called by the world ------------------------------------------------------------------------

## Keeps the camera inside a room (pixels): it glides there, or snaps when is_glide is false.
func set_camera_limits(limits: Rect2i, is_glide: bool = false) -> void:
	camera.set_limits(limits, is_glide)


## False while he is hurt or dying: doors and save points ignore him then.
func can_use_doors() -> bool:
	return not states.is_in(&"Hurt") and not states.is_in(&"Death") and not health.is_dead()


## Standing where a door can take him: not in the air, nor striking (up and down also aim his strikes).
func is_steady_for_door() -> bool:
	return is_on_floor() and not states.is_in(&"Attack") and not Input.is_action_pressed("attack")


## Held still while a door's fade takes him through it: nothing hurts him. It runs out with his own
## physics, which is stopped until he is through.
func shield_for_door() -> void:
	_shield(DOOR_SHIELD)


## Called by WaterSurface: wading is slower.
func set_in_water(is_in_water: bool) -> void:
	_is_in_water = is_in_water


## Put somewhere else by a door (scenes/main.gd): holding the ladder there if is_on_ladder, else off
## any ladder he was climbing.
func arrive(at: Vector2, is_on_ladder: bool) -> void:
	velocity = Vector2.ZERO
	global_position = at
	daggers.gather()   # Daggers he threw don't fly home to him across the world.
	if is_on_ladder:
		states.change(&"Climb")
	elif states.is_in(&"Climb"):
		states.change(&"Idle")


## Feels for the floor where a door put him, staying put (scenes/main.gd calls it as his physics
## starts again). Godot's is_on_floor() still says what move_and_slide() found where he was before
## the door, so for a frame his state would stand or fall by that floor.
func feel_floor() -> void:
	var at: Vector2 = global_position
	_set_platforms_solid()
	velocity = FEEL_FLOOR
	move_and_slide()
	global_position = at
	velocity = Vector2.ZERO


## Back on his feet at a save point: full health, an empty charge, standing.
func respawn(at: Vector2) -> void:
	global_position = at
	velocity = Vector2.ZERO
	_safe_ground = at
	health.refill()
	_set_charge(0)
	_invincible_timer = 0.0
	_shield_timer = 0.0
	hurtbox.is_invincible = false
	is_returning_from_hazard = false
	daggers.gather()
	look.reset()
	states.change(&"Idle")
	camera.reset_smoothing()   # No glide from where he fell.
	came_back.emit()


# --- Movement, used by the states ----------------------------------------------------------------

func move_input() -> float:
	return Input.get_axis("move_left", "move_right")


## Pulls him down, harder falling than rising. In a jump (can_hang), holding jump at its top he hangs
## there a moment, so a jump is easier to steer onto a ledge.
func apply_gravity(delta: float, can_hang: bool = false) -> void:
	if is_on_floor():
		return
	var pull: float = gravity * (fall_gravity_scale if velocity.y > 0.0 else 1.0)
	if can_hang and absf(velocity.y) < apex_speed and Input.is_action_pressed("jump"):
		pull *= apex_gravity_scale
	velocity.y = minf(velocity.y + pull * delta, max_fall_speed)


func run(delta: float) -> void:
	var direction: float = move_input()
	if _wall_lock_timer > 0.0:
		return
	var top_speed: float = run_speed * (water_speed_scale if _is_in_water else 1.0)
	var control: float = 1.0 if is_on_floor() else air_control
	if is_zero_approx(direction):
		velocity.x = move_toward(velocity.x, 0.0, friction * control * delta)
		return
	velocity.x = move_toward(velocity.x, direction * top_speed, acceleration * control * delta)
	if not states.is_in(&"Attack"):   # He keeps facing the way he strikes.
		face(signf(direction))


func face(direction: float) -> void:
	if not is_zero_approx(direction):
		facing = signf(direction)
		look.set_facing(facing)


## True (and the jump is used up) if jump was pressed just now, or a moment ago, while he could jump.
func try_jump() -> bool:
	if _jump_buffer_timer <= 0.0 or _coyote_timer <= 0.0:
		return false
	_jump_buffer_timer = 0.0
	_coyote_timer = 0.0
	_is_jump_pending = true
	return true


## Gives him the jump's speed, once after try_jump() (or jumping off a ladder).
func start_pending_jump() -> void:
	if not _is_jump_pending:
		return
	_is_jump_pending = false
	_can_cut_jump = true
	velocity.y = -jump_velocity


## Letting go of jump as he rises cuts the jump short, whatever he does by then (striking, say): so it is
## looked at here, every physics frame, and not in each state.
func _cut_jump() -> void:
	if not _can_cut_jump or velocity.y >= 0.0 or not Input.is_action_just_released("jump"):
		return
	_can_cut_jump = false
	velocity.y *= jump_cut


## True (and a jump in the air is used up) if jump was pressed just now, or a moment ago, while he
## is in the air with one left: the double jump, which goes as high as his first.
func try_air_jump() -> bool:
	if _jump_buffer_timer <= 0.0 or _air_jumps_left <= 0 or is_on_floor():
		return false
	_jump_buffer_timer = 0.0
	_air_jumps_left -= 1
	velocity.y = -jump_velocity
	_can_cut_jump = true
	look.air_jump()
	return true


func land() -> void:
	refresh_air_moves()
	look.land(_fall_speed)


## Gives back his air dash and his double jump: on landing, on a wall or a ladder, and with a pogo.
func refresh_air_moves() -> void:
	_has_air_dash = true
	_air_jumps_left = air_jumps


# --- Wall ---------------------------------------------------------------------------------------

func can_wall_slide() -> bool:
	var game: Node = get_node_or_null(GAME_STATE)
	var has_wall_jump: bool = game != null and bool(game.get("has_wall_jump"))
	if not has_wall_jump or is_on_floor() or not is_on_wall() or velocity.y < 0.0:
		return false
	return signf(move_input()) == -wall_side()


## True if he has run into a wall in front of him (not one behind him he is leaving).
func is_against_wall_ahead() -> bool:
	return is_on_wall() and signf(get_wall_normal().x) == -facing


## Which way is away from the wall he touches: 1 (right) or -1 (left).
func wall_side() -> float:
	return signf(get_wall_normal().x)


## Called while he slides down a wall, so a jump just after he lets go still kicks off it.
func touch_wall() -> void:
	_wall_grace_timer = wall_grace
	_last_wall_side = wall_side()


## True (and the wall jump is used up) if jump is pressed just after he left a wall.
func try_late_wall_jump() -> bool:
	if _wall_grace_timer <= 0.0 or not Input.is_action_just_pressed("jump"):
		return false
	_wall_grace_timer = 0.0
	wall_jump(_last_wall_side)
	return true


func wall_jump(away: float = 0.0) -> void:
	if is_zero_approx(away):
		away = wall_side()
	velocity = Vector2(away * wall_jump_velocity.x, -wall_jump_velocity.y)
	_jump_buffer_timer = 0.0   # This press is his wall jump, not a double jump too.
	_can_cut_jump = true
	face(away)
	_wall_lock_timer = wall_jump_lock
	look.kick_off_wall()


# --- Ladders ------------------------------------------------------------------------------------

## The ladder he is on (its rectangle, world px), or an empty Rect2 if there is none.
func ladder_rect() -> Rect2:
	var ladder: Area2D = _ladder()
	var shape: CollisionShape2D = ladder.get_node_or_null("Shape") as CollisionShape2D if ladder != null else null
	var box: RectangleShape2D = shape.shape as RectangleShape2D if shape != null else null
	return Rect2(shape.global_position - box.size / 2.0, box.size) if box != null else Rect2()


## Whether what he climbs is a chain (scripts/tools/painted_layer_builder.gd): hand over hand.
func is_on_chain() -> bool:
	var ladder: Area2D = _ladder()
	return ladder != null and bool(ladder.get_meta("is_chain", false))


## The ladder (or chain) at his LADDER_REACH, or null.
func _ladder() -> Area2D:
	var query: PhysicsPointQueryParameters2D = PhysicsPointQueryParameters2D.new()
	query.position = global_position + LADDER_REACH
	query.collide_with_areas = true
	query.collide_with_bodies = false
	query.collision_mask = Layers.LADDER
	for found: Dictionary in get_world_2d().direct_space_state.intersect_point(query, 1):
		return found.get("collider") as Area2D
	return null


## The middle of the ladder he is on (x, world px), or NAN if there is none.
func ladder_x() -> float:
	var ladder: Rect2 = ladder_rect()
	return NAN if not ladder.has_area() else ladder.get_center().x


## Up on a ladder (or a chain) starts climbing it, unless he is at its top already (there is nowhere
## to climb up to); down starts it too, once he is off the floor.
func wants_climb() -> bool:
	if _ladder_lock_timer > 0.0 or Input.is_action_pressed("attack"):
		return false
	var ladder: Rect2 = ladder_rect()
	if not ladder.has_area():
		return false
	if Input.is_action_pressed("down") and not is_on_floor():
		return true
	return Input.is_action_pressed("up") and not is_at_ladder_top(ladder)


## At the ladder's top: his middle is up to it, so up climbs no further.
func is_at_ladder_top(ladder: Rect2) -> bool:
	return global_position.y + LADDER_REACH.y <= ladder.position.y + LADDER_TOP_MARGIN


## Holding on at the top of the ladder or chain he climbs: there a press of up takes him through a
## door reached from a ladder (scenes/main.gd).
func is_at_climb_top() -> bool:
	var ladder: Rect2 = ladder_rect()
	return states.is_in(&"Climb") and ladder.has_area() and is_at_ladder_top(ladder)


func set_climbing(is_climbing: bool) -> void:
	_is_climbing = is_climbing


func jump_off_ladder() -> void:
	_is_jump_pending = true
	_jump_buffer_timer = 0.0   # This press is his jump off, not a double jump too.
	_coyote_timer = 0.0
	_ladder_lock_timer = ladder_regrab


# --- Dash ---------------------------------------------------------------------------------------

func wants_dash() -> bool:
	if not Input.is_action_just_pressed("roll") or _dash_cooldown_timer > 0.0:
		return false
	return is_on_floor() or _has_air_dash


func start_dash(may_turn: bool = true) -> void:
	if may_turn:
		face(move_input())
	if not is_on_floor():
		_has_air_dash = false
	_dash_cooldown_timer = dash_cooldown
	_shield(dash_shield_time)   # Thorns still catch him: they are ground, not a hit.


# --- The Blue Dagger ----------------------------------------------------------------------------

func wants_attack() -> bool:
	return Input.is_action_just_pressed("attack")


func attack_direction() -> Vector2:
	if Input.is_action_pressed("up"):
		return Vector2.UP
	if Input.is_action_pressed("down") and not is_on_floor():
		return Vector2.DOWN
	return Vector2(facing, 0.0)


## Starts a strike that way, and how long it lasts. Side strikes go round the 3-hit combo.
func start_strike(direction: Vector2) -> float:
	var step: int = 0
	if is_zero_approx(direction.y):
		_combo_step = (_combo_step % 3) + 1 if _combo_timer > 0.0 else 1
		step = _combo_step
		if step == 3:
			velocity.x += facing * strike.final_lunge
	look.show_strike(direction, step)
	return strike.start(direction, step)


func update_strike(elapsed: float) -> void:
	strike.update(elapsed)
	var swing: HitboxComponent = strike.clashing_swing()
	if swing != null:
		_clash(swing)


func end_strike() -> void:
	strike.stop()
	_combo_timer = combo_window


func strike_has_bounced() -> bool:
	return strike.has_bounced


func pogo() -> void:
	velocity.y = -pogo_velocity
	_can_cut_jump = false   # A bounce, not a jump: it goes its whole height.
	refresh_air_moves()
	_dash_cooldown_timer = 0.0
	look.bounce()


func _on_strike_landed(_hurtbox_hit: HurtboxComponent, direction: Vector2) -> void:
	_set_charge(charge + charge_per_hit)
	freeze(strike_freeze)
	camera.shake(STRIKE_SHAKE)
	if is_zero_approx(direction.y):
		velocity.x -= direction.x * strike_recoil


## A shield or a shell stopped the strike: no charge, a harder push back, and the hit-stop.
func _on_strike_blocked(_hurtbox_hit: HurtboxComponent, direction: Vector2) -> void:
	freeze(strike_freeze)
	if is_zero_approx(direction.y):
		velocity.x -= direction.x * strike_recoil * BLOCKED_RECOIL


# --- Parry and clash ----------------------------------------------------------------------------

func wants_parry() -> bool:
	return Input.is_action_just_pressed("parry") and _parry_cooldown_timer <= 0.0


func start_parry() -> void:
	_is_parrying = true
	_has_parried = false
	look.show_barrier(parry_time)


## The barrier comes down. One that blocked nothing leaves him unable to parry for a moment.
func end_parry() -> void:
	_is_parrying = false
	look.hide_barrier()
	if not _has_parried:
		_parry_cooldown_timer = parry_miss_cooldown


func has_parried() -> bool:
	return _has_parried


## His hurtbox's guard: true if his barrier is up and the blow can be parried. What swung or shot it
## says how it takes being parried (parried()): an enemy, a bolt, Kobo, his hook. A shockwave can't be.
func parries(hitbox: HitboxComponent) -> bool:
	var attacker: Node = hitbox.get_parent()
	return _is_parrying and attacker != null and attacker.has_method(&"parried")


## A blow parried: it fills the charge like a hit, he is safe a moment, and the attacker reels.
func _on_parried(from: HitboxComponent) -> void:
	_has_parried = true
	_set_charge(charge + charge_per_hit)
	_shield(parry_grace)
	_clang(from.global_position)
	from.get_parent().call(&"parried", self)


## His strike met an enemy's swing: the blades clang, and both are thrown back, its blow cut short.
func _clash(swing: HitboxComponent) -> void:
	velocity.x = -facing * strike_recoil * BLOCKED_RECOIL
	_shield(parry_grace)
	_clang(swing.global_position)
	var attacker: Node = swing.get_parent()
	if attacker != null and attacker.has_method(&"parried"):
		attacker.call(&"parried", self)


func _clang(at: Vector2) -> void:
	ClangSpark.burst(get_parent(), (global_position + MIDDLE + at) / 2.0)
	freeze(parry_freeze)
	camera.shake(STRIKE_SHAKE)


## Nothing hurts him for seconds (or longer, if he already is).
func _shield(seconds: float) -> void:
	if seconds <= 0.0:   # (A shield of no time would never end.)
		return
	_shield_timer = maxf(_shield_timer, seconds)
	hurtbox.is_invincible = true


# --- Healing ------------------------------------------------------------------------------------

func can_heal() -> bool:
	return charge >= heal_cost and not health.is_full()


func set_healing(is_healing: bool) -> void:
	look.set_healing(is_healing)


func heal_once() -> void:
	health.heal(heal_amount)
	_set_charge(charge - heal_cost)
	look.flash_heal()


func _set_charge(value: int) -> void:
	charge = clampi(value, 0, charge_max)
	charge_changed.emit(charge, charge_max)


# --- Being hurt ---------------------------------------------------------------------------------

func _on_hurt(from: HitboxComponent) -> void:
	var push: float = signf(global_position.x - from.global_position.x)
	_get_hurt(push if not is_zero_approx(push) else -facing)


## Thorns: they hurt, and put him back on the last safe ground.
func _on_hazard(_body: Node2D) -> void:
	if states.is_in(&"Death") or is_returning_from_hazard:
		return
	is_returning_from_hazard = true
	if _invincible_timer <= 0.0:
		health.take_damage(1)
	_get_hurt(-facing)


func _get_hurt(push: float) -> void:
	if states.is_in(&"Death"):
		return
	velocity = Vector2(push * hurt_knockback.x, -hurt_knockback.y)
	_can_cut_jump = false   # No jump any more: he is thrown.
	_invincible_timer = invincible_time
	hurtbox.is_invincible = true
	_combo_step = 0
	freeze(hurt_freeze)
	camera.shake(HURT_SHAKE)
	look.hurt()
	states.change(&"Hurt")


## Knocked away like a hit (a boss's roar), but not hurt.
func knock_back(push: Vector2) -> void:
	if states.is_in(&"Death") or health.is_dead():
		return
	velocity = push
	_can_cut_jump = false
	states.change(&"Hurt")


func return_to_safe_ground() -> void:
	is_returning_from_hazard = false
	global_position = _safe_ground
	velocity = Vector2.ZERO
	look.fade_in()


func on_death_started() -> void:
	hurtbox.is_invincible = true
	look.die()


## Called by the Death state once he has faded: the world brings him back.
func finish_dying() -> void:
	died.emit()


## Stops the game for a moment, so a hit is felt. Freezes that overlap end at the latest one's end.
## Time comes back in _process, which runs every frame even while time is stopped, by the real clock
## (a timer would not run out when the frames come at a fixed rate, as in tests or recording).
func freeze(seconds: float) -> void:
	_freeze_until = maxi(_freeze_until, Time.get_ticks_msec() + int(seconds * 1000.0))
	Engine.time_scale = 0.0


func _process(_delta: float) -> void:
	if _freeze_until > 0 and Time.get_ticks_msec() >= _freeze_until:
		_freeze_until = 0
		Engine.time_scale = 1.0


func _exit_tree() -> void:
	if _freeze_until > 0:   # Never leave the game stopped.
		_freeze_until = 0
		Engine.time_scale = 1.0


# --- Timers -------------------------------------------------------------------------------------

func _update_timers(delta: float) -> void:
	_coyote_timer = coyote_time if is_on_floor() else maxf(0.0, _coyote_timer - delta)
	if Input.is_action_just_pressed("jump"):
		_jump_buffer_timer = jump_buffer_time
	else:
		_jump_buffer_timer = maxf(0.0, _jump_buffer_timer - delta)
	_dash_cooldown_timer = maxf(0.0, _dash_cooldown_timer - delta)
	if is_on_floor():
		refresh_air_moves()   # Whatever he was doing when he landed.
	_wall_lock_timer = maxf(0.0, _wall_lock_timer - delta)
	_wall_grace_timer = maxf(0.0, _wall_grace_timer - delta)
	_ladder_lock_timer = maxf(0.0, _ladder_lock_timer - delta)
	_combo_timer = maxf(0.0, _combo_timer - delta)
	_parry_cooldown_timer = maxf(0.0, _parry_cooldown_timer - delta)
	if _shield_timer > 0.0:
		_shield_timer -= delta
		if _shield_timer <= 0.0 and _invincible_timer <= 0.0 and not states.is_in(&"Death"):
			hurtbox.is_invincible = false
	if _invincible_timer > 0.0:
		_invincible_timer -= delta
		look.set_blinking(_invincible_timer > 0.0 and not states.is_in(&"Death"))
		if _invincible_timer <= 0.0:
			hurtbox.is_invincible = _shield_timer > 0.0


## Rising into a ceiling whose corner his head only just clips (by corner_slip px or less), he slips
## round it, the nearer way, instead of stopping dead. Thin platforms let him up through them anyway.
## Not on a ladder: there he keeps to its middle.
func _slip_round_corner(delta: float) -> void:
	if velocity.y >= 0.0 or states.is_in(&"Climb"):
		return
	var rise: Vector2 = Vector2(0.0, velocity.y * delta)
	if not test_move(global_transform, rise):
		return
	for step: int in range(1, int(corner_slip) + 1):
		for side: float in [facing, -facing]:
			var shift: Vector2 = Vector2(side * float(step), 0.0)
			if not test_move(global_transform, shift) and not test_move(global_transform.translated(shift), rise):
				global_position += shift
				return


## Pressing down on a thin platform drops him through it.
func _drop_through() -> void:
	if is_on_floor() and Input.is_action_just_pressed("down") and not states.is_in(&"Attack"):
		_drop_timer = drop_time
	_drop_timer = maxf(0.0, _drop_timer - get_physics_process_delta_time())
	_set_platforms_solid()


## Thin platforms hold him, unless he is dropping through one or climbing.
func _set_platforms_solid() -> void:
	set_collision_mask_value(PLATFORM_LAYER_NUMBER, _drop_timer <= 0.0 and not _is_climbing)


## The last place he stood a while on, for thorns to put him back on.
func _remember_safe_ground(delta: float) -> void:
	if not is_on_floor() or is_returning_from_hazard or not hurtbox.get_overlapping_bodies().is_empty():
		_safe_timer = 0.0
		return
	_safe_timer += delta
	if _safe_timer >= SAFE_GROUND_TIME:
		_safe_ground = global_position
