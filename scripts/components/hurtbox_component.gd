class_name HurtboxComponent
extends Area2D
## Where something can be hit. A HitboxComponent touching it hurts its HealthComponent (the node at
## health_path), unless it is invincible for now, or its guard (a shield, a shell) blocks that hit.

signal hurt(from: HitboxComponent)
signal blocked(from: HitboxComponent)

@export var health_path: NodePath = ^"../Health"

var is_invincible: bool = false
var guard: Callable = Callable()   ## (hitbox: HitboxComponent) -> bool: true if it blocks that hit.

@onready var health: HealthComponent = get_node_or_null(health_path) as HealthComponent


func _ready() -> void:
	monitoring = false


## Called by the hitbox before it hits: true if the guard blocks the hit (and then says so).
func blocks(hitbox: HitboxComponent) -> bool:
	if is_invincible or health == null or health.is_dead() or not guard.is_valid():
		return false
	if not bool(guard.call(hitbox)):
		return false
	blocked.emit(hitbox)
	return true


## Called by the hitbox: true if the hit landed.
func receive_hit(hitbox: HitboxComponent) -> bool:
	if is_invincible or health == null or health.is_dead():
		return false
	health.take_damage(hitbox.damage)
	hurt.emit(hitbox)
	return true
