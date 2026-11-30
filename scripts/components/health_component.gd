class_name HealthComponent
extends Node
## Health for anything that can be hurt: Rey, enemies, practice dummies. Rey's health is counted in
## masks, as whole numbers.

signal health_changed(current: int, maximum: int)
signal damaged(amount: int)
signal healed(amount: int)
signal died

@export var max_health: int = 5
@export var is_endless: bool = false   ## Never dies: it fills up again (a practice dummy).

var health: int = 0


func _ready() -> void:
	health = max_health


func is_dead() -> bool:
	return health <= 0


func is_full() -> bool:
	return health >= max_health


func take_damage(amount: int) -> void:
	if is_dead() or amount <= 0:
		return
	health = maxi(0, health - amount)
	damaged.emit(amount)
	if health == 0 and is_endless:
		health = max_health
	health_changed.emit(health, max_health)
	if health == 0:
		died.emit()


func heal(amount: int) -> void:
	if is_dead() or amount <= 0 or is_full():
		return
	var before: int = health
	health = mini(max_health, health + amount)
	healed.emit(health - before)
	health_changed.emit(health, max_health)


## Back to full health (respawning, or resting at a save point).
func refill() -> void:
	health = max_health
	health_changed.emit(health, max_health)
