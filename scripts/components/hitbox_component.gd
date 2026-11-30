class_name HitboxComponent
extends Area2D
## Something that deals damage: Rey's dagger, an enemy's body or attack. While it is on, every
## HurtboxComponent it touches is hit once; turning it off and on again lets it hit them again.
## It also says when it touches a hazard (thorns), so a downward strike can bounce off them.

signal hit_landed(hurtbox: HurtboxComponent)
signal hit_hazard

@export var damage: int = 1
@export var knockback: float = 600.0   ## How hard it pushes what it hits away (px/s).
@export var is_on: bool = true

var _hit_already: Array[HurtboxComponent] = []
var _has_hit_hazard: bool = false


func _ready() -> void:
	monitorable = false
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
	if hurtbox.receive_hit(self):
		hit_landed.emit(hurtbox)


func _on_body_entered(_body: Node2D) -> void:   # Only hazards are in its mask.
	if is_on and not _has_hit_hazard:
		_has_hit_hazard = true
		hit_hazard.emit()
