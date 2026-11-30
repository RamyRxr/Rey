class_name HurtboxComponent
extends Area2D
## Where something can be hit. A HitboxComponent touching it hurts its HealthComponent (the node at
## health_path), unless it is invincible for now.

signal hurt(from: HitboxComponent)

@export var health_path: NodePath = ^"../Health"

var is_invincible: bool = false

@onready var health: HealthComponent = get_node_or_null(health_path) as HealthComponent


func _ready() -> void:
	monitoring = false


## Called by the hitbox: true if the hit landed.
func receive_hit(hitbox: HitboxComponent) -> bool:
	if is_invincible or health == null or health.is_dead():
		return false
	health.take_damage(hitbox.damage)
	hurt.emit(hitbox)
	return true
