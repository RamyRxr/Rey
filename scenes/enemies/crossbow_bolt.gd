class_name CrossbowBolt
extends Node2D
## A crossbow soldier's bolt: it flies straight along its heading (turned to point that way) and
## hurts Rey if it hits him. It breaks on a wall, and Rey's strike breaks it in the air (which
## fills his charge like any hit).

const TEXTURE: Texture2D = preload("res://assets/art/characters/crossbow/bolt.png")
const HIT_SIZE: Vector2 = Vector2(70.0, 16.0)
const GLOW: Color = Color(1.4, 1.2, 1.2)   ## Its red tip glows a little.

@export var speed: float = 900.0
@export var lifetime: float = 2.5

var heading: Vector2 = Vector2.RIGHT
var _age: float = 0.0
var _sprite: Sprite2D
var _hitbox: HitboxComponent
var _hurtbox: HurtboxComponent


func _ready() -> void:
	add_to_group(&"enemy_attacks")
	rotation = heading.angle()
	_sprite = Sprite2D.new()
	_sprite.texture = TEXTURE
	_sprite.flip_v = heading.x < 0.0   # Flying left, it stays the right way up.
	_sprite.modulate = GLOW
	add_child(_sprite)
	_hitbox = HitboxComponent.hurting_rey(HIT_SIZE)
	add_child(_hitbox)
	_hitbox.hit_landed.connect(func(_hurtbox: HurtboxComponent) -> void: queue_free())
	var health: HealthComponent = HealthComponent.new()
	health.name = "Health"
	health.max_health = 1
	add_child(health)
	health.died.connect(queue_free)
	_hurtbox = HurtboxComponent.new()
	_hurtbox.collision_layer = Layers.ENEMY_HURTBOX
	_hurtbox.collision_mask = 0
	var shape: CollisionShape2D = CollisionShape2D.new()
	var box: RectangleShape2D = RectangleShape2D.new()
	box.size = HIT_SIZE
	shape.shape = box
	_hurtbox.add_child(shape)
	add_child(_hurtbox)


## Parried by Rey: it flies back the way it came, now hurting enemies (its shooter) instead of him.
func parried(_by: Node2D) -> void:
	heading = -heading
	rotation = heading.angle()
	_sprite.flip_v = heading.x < 0.0
	_hurtbox.collision_layer = 0   # Not hit by itself, nor by Rey's dagger.
	_hitbox.collision_layer = Layers.PLAYER_HITBOX
	_hitbox.collision_mask = Layers.ENEMY_HURTBOX
	_hitbox.set_on(true)


func _physics_process(delta: float) -> void:
	_age += delta
	var step: Vector2 = heading * speed * delta
	var tip: Vector2 = global_position + heading * HIT_SIZE.x / 2.0
	var query: PhysicsRayQueryParameters2D = PhysicsRayQueryParameters2D.create(tip, tip + step, Layers.WORLD)
	if _age >= lifetime or not get_world_2d().direct_space_state.intersect_ray(query).is_empty():
		queue_free()
		return
	global_position += step
