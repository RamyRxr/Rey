class_name HitboxComponent
extends Area2D
## Something that deals damage: Rey's dagger, an enemy's body or attack. While it is on, every
## HurtboxComponent it touches is hit once; turning it off and on again lets it hit them again.
## It also says when it touches a hazard (thorns), so a downward strike can bounce off them.

signal hit_landed(hurtbox: HurtboxComponent)
signal hit_blocked(hurtbox: HurtboxComponent)   ## A guard (a shield, a shell) stopped it.
signal hit_hazard

@export var damage: int = 1
@export var knockback: float = 600.0   ## How hard it pushes what it hits away (px/s).
@export var is_on: bool = true
@export var is_weapon: bool = false   ## A blade or a claw, not a body: Rey's strike clashes with it.

var direction: Vector2 = Vector2.ZERO   ## The way it strikes (Rey's dagger); zero for a body or a bolt.

var _hit_already: Array[HurtboxComponent] = []
var _has_hit_hazard: bool = false


func _ready() -> void:
	monitorable = is_weapon   # Only Rey's strike looks for hitboxes: weapons, to clash with.
	area_entered.connect(_on_area_entered)
	body_entered.connect(_on_body_entered)
	set_on(is_on)


func set_on(on: bool) -> void:
	is_on = on
	_hit_already.clear()
	_has_hit_hazard = false
	set_deferred("monitoring", on)


func _physics_process(_delta: float) -> void:
	if not is_on or not monitoring:
		return
	for area: Area2D in get_overlapping_areas():
		_on_area_entered(area)


func _on_area_entered(area: Area2D) -> void:
	var hurtbox: HurtboxComponent = area as HurtboxComponent
	if not is_on or hurtbox == null or _hit_already.has(hurtbox):
		return
	_hit_already.append(hurtbox)
	if hurtbox.blocks(self):
		hit_blocked.emit(hurtbox)
	elif hurtbox.receive_hit(self):
		hit_landed.emit(hurtbox)


func _on_body_entered(_body: Node2D) -> void:   # Only hazards are in its mask.
	if is_on and not _has_hit_hazard:
		_has_hit_hazard = true
		hit_hazard.emit()


## A new hitbox that hurts Rey (an enemy's body or attack): a box of size, centred on it.
static func hurting_rey(size: Vector2, amount: int = 1) -> HitboxComponent:
	var hitbox: HitboxComponent = HitboxComponent.new()
	hitbox.damage = amount
	hitbox.collision_layer = Layers.ENEMY_HITBOX
	hitbox.collision_mask = Layers.PLAYER_HURTBOX
	var shape: CollisionShape2D = CollisionShape2D.new()
	shape.name = "Shape"
	var box: RectangleShape2D = RectangleShape2D.new()
	box.size = size
	shape.shape = box
	hitbox.add_child(shape)
	return hitbox
