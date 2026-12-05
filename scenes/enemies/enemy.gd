class_name Enemy
extends CharacterBody2D
## The base of the demo's enemies (docs/GDD.md, section 8): the sword and crossbow soldiers, the
## walker bug and the lantern moth. It plays the enemy's frame-by-frame animations, takes Rey's
## strikes (a white flash and a push back), hurts Rey when he touches it, sees him, patrols round
## where it started, and dies: it falls, fades away, and GameState remembers it (killed_enemies)
## until Rey dies. Its drawings move between frames (SpriteMotion): it breathes, leans, squashes as
## it lands or is hit, turns, and leaves a ghost of the pose it snaps from. Each enemy is a small state machine: state is a name, the enemy's _act() runs
## it, and the base runs &"hurt" and &"dead". Its feet are at its origin (a moth's are just under
## it); Rey passes through it.

signal defeated(id: String)

const GAME_STATE: NodePath = ^"/root/GameState"
const FLASH: Color = Color(2.2, 2.2, 2.2)
const FLASH_SECONDS: float = 0.1
const FADE_AFTER: float = 2.0      ## Its body lies this long (s) after it dies...
const FADE_SECONDS: float = 0.8    ## ...then fades away.
const TURN_PAUSE: float = 0.8      ## Patrolling, it waits this long (s) before it turns back.
const LEDGE_AHEAD: float = 30.0    ## It looks for the ground this far past its front...
const LEDGE_DEPTH: float = 70.0    ## ...this far down.
const FROM_ABOVE: float = 0.7      ## Without a way, a hit from higher than this share of it comes from above.
const HURT_SLOWDOWN: float = 4.0   ## Reeling, its push dies away this many times a second.
const STEP_AHEAD: float = 8.0      ## Checking its leash, it looks this far ahead (px).
const SAVE_MARKER: NodePath = ^"Markers/SavePoint"   ## In its room, the save point it keeps away from.
const SPARK_COLOR: Color = Color(1.0, 0.95, 0.8)
const SPARK_SIZE: float = 34.0
const SPARK_SECONDS: float = 0.18
const LANDING_FROM: float = 300.0     ## Landing faster than this (px/s), it squashes...
const HARDEST_LANDING: float = 1200.0 ## ...hardest at this speed...
const LAND_SQUASH: float = 0.15       ## ...by this share of its height.
const HURT_SQUASH: float = 0.06
const LEAN_SPEED: float = 2.5         ## It leans fully at this many times its walking speed.
const STILL: float = 1.0              ## Slower than this (px/s), it stands still and breathes.
## Switching between these, it leaves no ghost: they are steps of its walking, not new poses.
const NO_GHOST: Array[StringName] = [&"idle", &"walk", &"charge", &"crawl", &"scuttle", &"hover", &"fly"]

@export_group("Body")
@export var max_health: int = 5
@export var contact_damage: int = 1
@export var body_size: Vector2 = Vector2(70.0, 150.0)   ## Its body (touching it hurts Rey)...
@export var body_middle: Vector2 = Vector2(0.0, -75.0)  ## ...centred here from its feet, facing right.
@export_group("Moving")
@export var gravity: float = 2600.0
@export var walk_speed: float = 110.0
@export var patrol_reach: float = 240.0   ## It walks up to this far either side of where it started...
@export var leash: float = 420.0          ## ...and never goes farther than this from there.
@export_group("Senses")
@export var sight_reach: float = 650.0    ## It sees Rey this close across...
@export var sight_height: float = 220.0   ## ...and up or down, with nothing solid between.
@export var forget_time: float = 2.0      ## Not seeing him this long, it goes back to patrolling.
## A save point is safe: it keeps at least this far from one (across, px), and leaves Rey alone
## while he is this close to one, so he never comes back after dying into a fight.
@export var save_distance: float = 420.0
@export_group("Hurt")
@export var hurt_push: float = 320.0      ## Rey's strike pushes it back this fast (px/s)...
@export var hurt_time: float = 0.22       ## ...and it reels this long, unless it is mid-attack.

var id: String = ""        ## "room/marker": GameState remembers it by this when it dies.
var facing: float = -1.0
var state: StringName = &"patrol"
var health: HealthComponent
var hurtbox: HurtboxComponent

var _rey: Player
var _start: Vector2 = Vector2.ZERO
var _state_time: float = 0.0
var _unseen_time: float = 0.0
var _turn_wait: float = 0.0
var _clock: float = 0.0                ## Seconds it has been in the game, for counting hits.
var _quick_hits: Array[float] = []     ## When its last counted hits landed.
var _save_x: float = NAN               ## Its room's save point (world x), if it has one.
var _sprite: AnimatedSprite2D
var _motion: SpriteMotion
var _has_played: bool = false   ## Its first animation shows with no ghost of the one before.
var _contact: HitboxComponent
var _attack: HitboxComponent
var _body_shape: CollisionShape2D
var _hurt_shape: CollisionShape2D


# --- What each enemy gives ------------------------------------------------------------------------

## Its animations.
func _frames() -> SpriteFrames:
	return null


## Runs its own states (all but &"hurt" and &"dead").
func _act(_delta: float) -> void:
	pass


## True in the states where Rey's strikes hurt it without making it reel (a wind-up, an attack).
func _is_attacking() -> bool:
	return false


## A strike landed: true if the enemy handled it itself (it blocked, flipped...), so it won't reel.
func _struck(_from: HitboxComponent) -> bool:
	return false


## What it does once it stops reeling.
func _hurt_over() -> void:
	_change(&"patrol")


func _is_flying() -> bool:
	return false


## True while it leaves a trail of ghosts (a dive, a lunge).
func _is_trailing() -> bool:
	return false


## True while touching it hurts Rey.
func _is_touch_harmful() -> bool:
	return true


# --- Setting up ----------------------------------------------------------------------------------

func _ready() -> void:
	add_to_group(&"enemies")
	_start = global_position
	collision_layer = 0
	collision_mask = Layers.WORLD if _is_flying() else Layers.WORLD | Layers.PLATFORM
	_body_shape = _box(body_size * Vector2(0.6, 1.0))
	add_child(_body_shape)
	health = HealthComponent.new()
	health.name = "Health"
	health.max_health = max_health
	add_child(health)
	hurtbox = HurtboxComponent.new()
	hurtbox.name = "Hurtbox"
	hurtbox.collision_layer = Layers.ENEMY_HURTBOX
	hurtbox.collision_mask = 0
	_hurt_shape = _box(body_size)
	hurtbox.add_child(_hurt_shape)
	add_child(hurtbox)
	_contact = HitboxComponent.hurting_rey(body_size * 0.8, contact_damage)
	add_child(_contact)
	_attack = HitboxComponent.hurting_rey(Vector2.ONE)
	_attack.is_weapon = true
	add_child(_attack)
	_attack.set_on(false)
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = _frames()
	_sprite.offset = _sprite.sprite_frames.get_meta(&"offset", Vector2.ZERO) as Vector2
	_motion = SpriteMotion.new()
	add_child(_motion)
	_motion.hold(_sprite, self)
	hurtbox.hurt.connect(_on_hurt)
	hurtbox.blocked.connect(_on_blocked)
	health.died.connect(_die)
	_rey = get_tree().get_first_node_in_group(&"player") as Player
	var save: Node2D = get_parent().get_node_or_null(SAVE_MARKER) as Node2D if get_parent() != null else null
	if save != null:
		_save_x = save.global_position.x
	face(facing)


func _box(size: Vector2) -> CollisionShape2D:
	var shape: CollisionShape2D = CollisionShape2D.new()
	var box: RectangleShape2D = RectangleShape2D.new()
	box.size = size
	shape.shape = box
	return shape


# --- Every frame ---------------------------------------------------------------------------------

func _physics_process(delta: float) -> void:
	_clock += delta
	_state_time += delta
	if (not _is_flying() or state == &"dead") and not is_on_floor():
		velocity.y += gravity * delta
	match state:
		&"hurt":
			var slowed: float = hurt_push * HURT_SLOWDOWN * delta
			velocity.x = move_toward(velocity.x, 0.0, slowed)
			if _is_flying():
				velocity.y = move_toward(velocity.y, 0.0, slowed)
			if _state_time >= hurt_time:
				_hurt_over()
		&"dead":
			velocity.x = move_toward(velocity.x, 0.0, hurt_push * HURT_SLOWDOWN * delta)
		_:
			_act(delta)
	if state != &"dead":
		_contact.set_on(_is_touch_harmful())   # Hurts Rey again whenever he can be hurt.
	var falling: float = velocity.y
	var was_on_floor: bool = is_on_floor()
	move_and_slide()
	_move_drawing(delta, falling, was_on_floor)


## The motion between its drawings, after it has moved this frame.
func _move_drawing(delta: float, falling: float, was_on_floor: bool) -> void:
	if is_on_floor() and not was_on_floor and falling > LANDING_FROM:
		_motion.squash(LAND_SQUASH * clampf(falling / HARDEST_LANDING, 0.0, 1.0))
	var is_alive: bool = state != &"dead"
	var is_grounded: bool = is_on_floor() or not _is_flying()
	var is_still: bool = absf(velocity.x) < STILL and (is_on_floor() or _is_flying())
	_motion.update(delta, velocity, walk_speed * LEAN_SPEED, is_grounded, is_alive and is_still, is_alive)
	_motion.trail(_is_trailing())


func _change(next: StringName) -> void:
	state = next
	_state_time = 0.0
	_unseen_time = 0.0


func _play(animation: StringName) -> void:
	if _sprite.animation == animation and _sprite.is_playing():
		return
	var is_new_pose: bool = not (NO_GHOST.has(animation) and NO_GHOST.has(_sprite.animation))
	if _has_played and _sprite.animation != animation and is_new_pose:
		_motion.ghost()   # The pose it leaves fades as the new one shows: no hard snap.
	_has_played = true
	_sprite.play(animation)


func face(direction: float) -> void:
	if is_zero_approx(direction):
		return
	if signf(direction) != facing:
		_motion.turn()
	facing = signf(direction)
	_sprite.flip_h = facing < 0.0
	var middle: Vector2 = Vector2(body_middle.x * facing, body_middle.y)
	_body_shape.position = middle
	_hurt_shape.position = middle
	_contact.position = middle


func face_rey() -> void:
	if _rey != null:
		face(_rey.global_position.x - global_position.x)


# --- Seeing Rey ----------------------------------------------------------------------------------

func rey_middle() -> Vector2:
	return _rey.global_position + Player.MIDDLE


func body_centre() -> Vector2:
	return global_position + Vector2(body_middle.x * facing, body_middle.y)


## Rey alive, close enough, not resting by a save point, and nothing solid between.
func sees_rey() -> bool:
	if _rey == null or _rey.health.is_dead() or is_near_save(_rey.global_position.x):
		return false
	var to: Vector2 = rey_middle() - body_centre()
	if absf(to.x) > sight_reach or absf(to.y) > sight_height:
		return false
	return _is_clear(body_centre(), rey_middle())


## Counts how long Rey has been out of sight: true once it has forgotten him.
func has_lost_rey(delta: float) -> bool:
	_unseen_time = 0.0 if sees_rey() else _unseen_time + delta
	return _unseen_time >= forget_time


func rey_distance() -> float:
	return absf(_rey.global_position.x - global_position.x) if _rey != null else INF


func _is_clear(from: Vector2, to: Vector2) -> bool:
	var query: PhysicsRayQueryParameters2D = PhysicsRayQueryParameters2D.create(from, to, Layers.WORLD)
	return get_world_2d().direct_space_state.intersect_ray(query).is_empty()


# --- Walking -------------------------------------------------------------------------------------

## True if world x is within save_distance of its room's save point.
func is_near_save(x: float) -> bool:
	return not is_nan(_save_x) and absf(x - _save_x) < save_distance


## True if it can step that way: ground ahead, no wall, not past its leash, nor nearer a save point.
func can_go(direction: float) -> bool:
	var next_x: float = global_position.x + direction * STEP_AHEAD
	if is_near_save(next_x) and absf(next_x - _save_x) < absf(global_position.x - _save_x):
		return false
	var away: float = absf(global_position.x + direction * STEP_AHEAD - _start.x)
	if away > leash and away > absf(global_position.x - _start.x):
		return false   # Past its leash (pushed, or after a lunge) it may still go back.
	if is_on_wall() and get_wall_normal().x * direction < 0.0:
		return false
	var ahead: Vector2 = global_position + Vector2(direction * (body_size.x / 2.0 + LEDGE_AHEAD), -10.0)
	var query: PhysicsRayQueryParameters2D = PhysicsRayQueryParameters2D.create(
			ahead, ahead + Vector2(0.0, LEDGE_DEPTH), Layers.WORLD | Layers.PLATFORM)
	return not get_world_2d().direct_space_state.intersect_ray(query).is_empty()


## Walks that way at speed if it can (else stands): true if it moves.
func walk(direction: float, speed: float) -> bool:
	face(direction)
	var can: bool = can_go(direction)
	velocity.x = direction * speed if can else 0.0
	return can


## Walks to and fro round where it started, waiting a moment at each end.
func patrol(delta: float, walking: StringName, standing: StringName) -> void:
	if _turn_wait > 0.0:
		_turn_wait -= delta
		velocity.x = 0.0
		_play(standing)
		if _turn_wait <= 0.0:
			face(-facing)
		return
	var offset: float = global_position.x - _start.x
	if absf(offset) > patrol_reach and signf(offset) == facing:
		face(-facing)   # Back towards where it started, after a chase.
	var is_at_end: bool = offset * facing >= patrol_reach
	if is_at_end or not walk(facing, walk_speed):
		velocity.x = 0.0
		_turn_wait = TURN_PAUSE
		_play(standing)
		return
	_play(walking)


## Goes after Rey at speed (standing where it can't): true if it moves.
func chase(speed: float, running: StringName, standing: StringName) -> bool:
	var is_moving: bool = walk(signf(_rey.global_position.x - global_position.x), speed)
	_play(running if is_moving else standing)
	return is_moving


# --- Attacks -------------------------------------------------------------------------------------

## Turns its attack on over area (from its feet, facing right).
func aim_attack(area: Rect2, damage: int = 1) -> void:
	var shape: CollisionShape2D = _attack.get_node("Shape") as CollisionShape2D
	(shape.shape as RectangleShape2D).size = area.size
	var middle: Vector2 = area.get_center()
	shape.position = Vector2(middle.x * facing, middle.y)
	_attack.damage = damage
	_attack.set_on(true)


func stop_attack() -> void:
	_attack.set_on(false)


## True if the hit came from in front of it, and not from above.
func is_from_front(from: HitboxComponent) -> bool:
	var side: float = signf(from.global_position.x - global_position.x)
	return side == facing and not is_from_above(from)


## A downward strike comes from above; anything else (a body) if it is higher than most of it.
func is_from_above(from: HitboxComponent) -> bool:
	if from.direction != Vector2.ZERO:
		return from.direction == Vector2.DOWN
	return from.global_position.y < global_position.y + body_middle.y - body_size.y * (FROM_ABOVE - 0.5)


# --- Hurt and dying ------------------------------------------------------------------------------

func _on_hurt(from: HitboxComponent) -> void:
	_motion.squash(HURT_SQUASH)
	_sprite.modulate = FLASH
	create_tween().tween_property(_sprite, "modulate", Color.WHITE, FLASH_SECONDS)
	if health.is_dead() or _struck(from) or _is_attacking():
		return
	_reel(from.global_position.x)


## Its blow (or its body) parried by Rey, or clashed with: it reels as if hit, unhurt, its blow cut short.
func parried(by: Node2D) -> void:
	if state != &"dead":
		_reel(by.global_position.x)


## Pushed back from a blow that came from from_x (world px), facing it, its own blow cut short.
func _reel(from_x: float) -> void:
	var away: float = signf(global_position.x - from_x)
	away = away if not is_zero_approx(away) else -facing
	face(-away)
	velocity.x = away * hurt_push
	stop_attack()
	_play(&"hurt")
	_change(&"hurt")


## Counts a hit: true when it makes needed hits within window (s); then it counts afresh.
func is_hit_often(needed: int, window: float) -> bool:
	_quick_hits.append(_clock)
	_quick_hits = _quick_hits.filter(func(at: float) -> bool: return _clock - at <= window)
	if _quick_hits.size() < needed:
		return false
	_quick_hits.clear()
	return true


func _on_blocked(from: HitboxComponent) -> void:
	var spark: Polygon2D = Polygon2D.new()
	var points: PackedVector2Array = PackedVector2Array()
	for index: int in 8:
		var reach: float = SPARK_SIZE if index % 2 == 0 else SPARK_SIZE * 0.3
		points.append(Vector2.from_angle(TAU * index / 8.0) * reach)
	spark.polygon = points
	spark.color = SPARK_COLOR
	spark.top_level = true
	spark.global_position = (body_centre() + from.global_position + Player.MIDDLE) / 2.0
	add_child(spark)
	var fade: Tween = spark.create_tween().set_parallel()
	fade.tween_property(spark, "scale", Vector2(1.6, 1.6), SPARK_SECONDS)
	fade.tween_property(spark, "modulate:a", 0.0, SPARK_SECONDS)
	fade.chain().tween_callback(spark.queue_free)


func _die() -> void:
	_change(&"dead")
	stop_attack()
	_contact.set_on(false)
	hurtbox.is_invincible = true
	_play(&"death")
	var game: Node = get_node_or_null(GAME_STATE)
	if game != null and id != "":
		var killed: PackedStringArray = game.get("killed_enemies")
		if not killed.has(id):
			killed.append(id)
			game.set("killed_enemies", killed)
	defeated.emit(id)
	var fade: Tween = create_tween()
	fade.tween_interval(FADE_AFTER)
	fade.tween_property(self, "modulate:a", 0.0, FADE_SECONDS)
	fade.tween_callback(queue_free)
