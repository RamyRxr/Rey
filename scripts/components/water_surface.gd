class_name WaterSurface
extends Node2D
## A stretch of shallow water. It draws itself with water.gdshader over whatever wades in, slows
## Rey down while he is in it (calls set_in_water() on him), and splashes and ripples when he or a
## frog goes in. scripts/tools/room_life_builder.gd adds one for each water area of a room.

const SHADER: Shader = preload("res://assets/shaders/water.gdshader")
const PLAYER_COLLISION_BIT: int = 4
const DROP_COLOR: Color = Color(0.85, 0.78, 0.62, 0.9)
const RIPPLE_COLOR: Color = Color(0.9, 0.78, 0.55, 0.7)
const RIPPLE_TIME: float = 0.9
const WADE_RIPPLE_EVERY: float = 0.35  ## Seconds between ripples while Rey walks in the water.
const WADE_MIN_SPEED: float = 60.0     ## Rey must move at least this fast (px/s) to ripple.
const WADE_RIPPLE: float = 0.6         ## Strength of the ripples while wading.
const SPLASH_DROPS: int = 14           ## Drops in a full splash.
const SPLASH_MIN_DROPS: int = 4
const FULL_SPLASH_SPEED: float = 600.0 ## Falling this fast (px/s) makes a full splash.
const SPLASH_STRENGTH: Vector2 = Vector2(0.4, 1.2)  ## Weakest and strongest splash.
const RIPPLE_START: Vector2 = Vector2(0.2, 0.05)    ## A ripple's scale as it starts, and as it ends:
const RIPPLE_END: Vector2 = Vector2(1.2, 0.22)      ## a flat ring, wider than it is tall.
const RIPPLE_SINK: float = 2.0         ## Ripples sit this far (px) under the surface line.
## The drops thrown up by a splash. Ranges are Vector2(min, max).
const DROPS: Dictionary = {
	"lifetime": 0.8, "explosiveness": 0.9, "spread": 50.0, "speed": Vector2(120.0, 260.0),
	"gravity": Vector2(0.0, 900.0), "size": Vector2(0.08, 0.16),
}

@export var area: Rect2 = Rect2(0.0, 0.0, 480.0, 240.0)  ## In this node's pixels; the top edge is the surface.
@export var surface_color: Color = Color(0.86, 0.7, 0.46)  ## The bright surface line and the glints.
@export var is_painted: bool = false  ## The room's painted layers show the water, so this draws none.

var _drops: CPUParticles2D
var _ripple_texture: GradientTexture2D
var _wader: CharacterBody2D
var _wade_timer: float = 0.0


func _ready() -> void:
	add_to_group("water")
	if not is_painted:
		_add_body()
	_add_trigger()
	_drops = _make_drops()
	add_child(_drops)
	_ripple_texture = _make_ring_texture()


func _process(delta: float) -> void:
	if _wader == null:
		return
	_wade_timer -= delta
	if _wade_timer <= 0.0 and absf(_wader.velocity.x) > WADE_MIN_SPEED:
		_wade_timer = WADE_RIPPLE_EVERY
		ripple(to_local(_wader.global_position).x, WADE_RIPPLE)


## True if a global x is over this water.
func covers(global_x: float) -> bool:
	var x: float = to_local(Vector2(global_x, 0.0)).x
	return x >= area.position.x and x <= area.end.x


## The surface's global height.
func surface_y() -> float:
	return to_global(area.position).y


## Throws up drops and a ripple at a local x on the surface (strength 1 for a full splash).
func splash(x: float, strength: float = 1.0) -> void:
	_drops.position = Vector2(x, area.position.y)
	_drops.amount = maxi(SPLASH_MIN_DROPS, roundi(SPLASH_DROPS * strength))
	_drops.restart()
	ripple(x, strength)


## A flat ring that spreads and fades on the surface at a local x.
func ripple(x: float, strength: float = 1.0) -> void:
	var ring: Sprite2D = Sprite2D.new()
	ring.texture = _ripple_texture
	ring.modulate = RIPPLE_COLOR
	ring.position = Vector2(x, area.position.y + RIPPLE_SINK)
	ring.scale = RIPPLE_START * strength
	add_child(ring)
	var tween: Tween = ring.create_tween().set_parallel()
	tween.tween_property(ring, "scale", RIPPLE_END * strength, RIPPLE_TIME).set_ease(Tween.EASE_OUT)
	tween.tween_property(ring, "modulate:a", 0.0, RIPPLE_TIME)
	tween.chain().tween_callback(ring.queue_free)


func _add_body() -> void:
	var body: Polygon2D = Polygon2D.new()
	body.name = "Body"
	body.polygon = PackedVector2Array([area.position, Vector2(area.end.x, area.position.y), area.end,
			Vector2(area.position.x, area.end.y)])
	var look: ShaderMaterial = ShaderMaterial.new()
	look.shader = SHADER
	look.set_shader_parameter("surface_y", area.position.y)
	look.set_shader_parameter("surface_color", surface_color)
	body.material = look
	add_child(body)


func _add_trigger() -> void:
	var trigger: Area2D = Area2D.new()
	trigger.name = "Trigger"
	trigger.collision_layer = 0
	trigger.collision_mask = PLAYER_COLLISION_BIT
	trigger.monitorable = false
	var shape: CollisionShape2D = CollisionShape2D.new()
	var box: RectangleShape2D = RectangleShape2D.new()
	box.size = area.size
	shape.shape = box
	shape.position = area.get_center()
	trigger.add_child(shape)
	trigger.body_entered.connect(_on_body_entered)
	trigger.body_exited.connect(_on_body_exited)
	add_child(trigger)


func _on_body_entered(body: Node2D) -> void:
	if not body is CharacterBody2D:
		return
	_wader = body as CharacterBody2D
	splash(to_local(body.global_position).x,
			clampf(absf(_wader.velocity.y) / FULL_SPLASH_SPEED, SPLASH_STRENGTH.x, SPLASH_STRENGTH.y))
	if body.has_method("set_in_water"):
		body.call("set_in_water", true)


func _on_body_exited(body: Node2D) -> void:
	if body != _wader:
		return
	_wader = null
	if body.has_method("set_in_water"):
		body.call("set_in_water", false)


func _make_drops() -> CPUParticles2D:
	var drops: CPUParticles2D = CPUParticles2D.new()
	drops.name = "Drops"
	drops.emitting = false
	drops.one_shot = true
	drops.explosiveness = float(DROPS["explosiveness"])
	drops.lifetime = float(DROPS["lifetime"])
	drops.texture = _make_dot_texture()
	drops.direction = Vector2.UP
	drops.spread = float(DROPS["spread"])
	var speed: Vector2 = DROPS["speed"]
	drops.initial_velocity_min = speed.x
	drops.initial_velocity_max = speed.y
	drops.gravity = DROPS["gravity"]
	var size: Vector2 = DROPS["size"]
	drops.scale_amount_min = size.x
	drops.scale_amount_max = size.y
	drops.color = DROP_COLOR
	drops.local_coords = false
	return drops


static func _make_dot_texture() -> GradientTexture2D:
	var gradient: Gradient = Gradient.new()
	gradient.set_color(0, Color(1.0, 1.0, 1.0, 1.0))
	gradient.set_color(1, Color(1.0, 1.0, 1.0, 0.0))
	return _radial_texture(gradient, 64)


static func _make_ring_texture() -> GradientTexture2D:
	var gradient: Gradient = Gradient.new()
	gradient.offsets = PackedFloat32Array([0.0, 0.7, 0.85, 1.0])
	gradient.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
	return _radial_texture(gradient, 256)


static func _radial_texture(gradient: Gradient, size: int) -> GradientTexture2D:
	var texture: GradientTexture2D = GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	texture.width = size
	texture.height = size
	return texture
