class_name PlayerStrike
extends HitboxComponent
## The Blue Dagger's strike: a hitbox that turns on for a moment of each swing, placed to the side,
## above or below Rey. The combo's third side strike is longer and does more damage. Tells Rey what
## it hit (landed), what blocked it (blocked: a shield, a shell), and whether a downward strike hit
## something to bounce off (has_bounced).

signal landed(hurtbox: HurtboxComponent, direction: Vector2)
signal blocked(hurtbox: HurtboxComponent, direction: Vector2)

@export var side_size: Vector2 = Vector2(170.0, 120.0)
@export var up_size: Vector2 = Vector2(130.0, 170.0)
@export var down_size: Vector2 = Vector2(130.0, 160.0)
@export var strike_time: float = 0.26      ## A whole quick strike, s.
@export var final_strike_time: float = 0.36
@export var active_from: float = 0.03      ## The dagger hits from this long into the swing...
@export var active_until: float = 0.15     ## ...until this long.
@export var final_damage: int = 2
@export var final_lunge: float = 420.0     ## The third strike's push forward (px/s).

const BODY_HALF: Vector2 = Vector2(48.0, 72.0)

var has_bounced: bool = false
var has_clashed: bool = false   ## It met an enemy's swing this strike (a clash): blades that clash don't cut.
var _active_until_now: float = 0.15

@onready var _shape: CollisionShape2D = $Shape
@onready var _box: RectangleShape2D = _shape.shape as RectangleShape2D


func _ready() -> void:
	super._ready()
	set_on(false)
	hit_landed.connect(func(hurtbox: HurtboxComponent) -> void:
		has_bounced = has_bounced or direction == Vector2.DOWN
		landed.emit(hurtbox, direction))
	hit_blocked.connect(func(hurtbox: HurtboxComponent) -> void:
		has_bounced = has_bounced or direction == Vector2.DOWN
		blocked.emit(hurtbox, direction))
	hit_hazard.connect(func() -> void:
		has_bounced = has_bounced or direction == Vector2.DOWN)


## Starts a strike that way (step 1 to 3 of the side combo, 0 up or down); how long it lasts.
func start(way: Vector2, step: int) -> float:
	direction = way
	has_bounced = false
	has_clashed = false
	damage = final_damage if step == 3 else 1
	_place(direction)
	var length: float = final_strike_time if step == 3 else strike_time
	_active_until_now = active_until + (final_strike_time - strike_time if step == 3 else 0.0)
	return length


func update(elapsed: float) -> void:
	var should_be_on: bool = not has_clashed and elapsed >= active_from and elapsed <= _active_until_now
	if should_be_on != is_on:
		set_on(should_be_on)


func stop() -> void:
	if is_on:
		set_on(false)


## An enemy's swing (a weapon, not a body) the blade meets, the first time it meets one this strike;
## the strike is then done.
func clashing_swing() -> HitboxComponent:
	if has_clashed or not is_on or not monitoring:   # Turned on this frame, it looks from the next.
		return null
	for area: Area2D in get_overlapping_areas():
		var swing: HitboxComponent = area as HitboxComponent
		if swing != null and swing.is_weapon and swing.is_on:
			has_clashed = true
			set_on(false)
			return swing
	return null


func _place(way: Vector2) -> void:
	if way == Vector2.UP:
		_box.size = up_size
		_shape.position = Player.MIDDLE + Vector2(0.0, -BODY_HALF.y - up_size.y / 2.0)
	elif way == Vector2.DOWN:
		_box.size = down_size
		_shape.position = Vector2(0.0, down_size.y / 2.0)
	else:
		_box.size = side_size
		_shape.position = Player.MIDDLE + Vector2(way.x * (BODY_HALF.x + side_size.x / 2.0), 0.0)
