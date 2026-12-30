class_name KoboArena
extends Node2D
## The walls that shut Rey in with Kobo while they fight: one at each side of the courtyard, seen as
## a wall of fire from the burning village. Open, they let everything through and can't be seen.

const WALL_SIZE: Vector2 = Vector2(60.0, 1600.0)
const FIRE_SHADER: Shader = preload("res://assets/shaders/fire_wall.gdshader")
const FIRE_SIZE: Vector2 = Vector2(360.0, 760.0)   ## The view ends at the wall: its inner half shows.
const SEEDS: float = 97.0   ## A wall's seed for its flames is under this.
const EMBERS_WIDTH: float = 90.0
const EMBER_COLOR: Color = Color(1.0, 0.6, 0.25)
const EMBERS: int = 26
const EMBER_LIFE: float = 1.6
const EMBER_SPEED: Vector2 = Vector2(60.0, 150.0)   ## Slowest and fastest an ember rises (px/s).
const FADE_SECONDS: float = 0.4

var _walls: Array[CollisionShape2D] = []
var _fade: Tween


## Puts a wall at each side (world px, x), standing on floor_y. It starts open.
func setup(left: float, right: float, floor_y: float) -> void:
	top_level = true
	global_position = Vector2.ZERO
	_add_wall(Vector2(left - WALL_SIZE.x / 2.0, floor_y))
	_add_wall(Vector2(right + WALL_SIZE.x / 2.0, floor_y))
	visible = false
	modulate.a = 0.0
	_set_solid(false)


func close() -> void:
	_set_solid(true)
	visible = true
	_fade_to(1.0)


func open() -> void:
	_set_solid(false)
	_fade_to(0.0).tween_callback(hide)


func _fade_to(alpha: float) -> Tween:
	if _fade != null:
		_fade.kill()
	_fade = create_tween()
	_fade.tween_property(self, "modulate:a", alpha, FADE_SECONDS)
	return _fade


func _set_solid(is_solid: bool) -> void:
	for shape: CollisionShape2D in _walls:
		shape.set_deferred("disabled", not is_solid)


func _add_wall(foot: Vector2) -> void:
	var body: StaticBody2D = StaticBody2D.new()
	body.collision_layer = Layers.WORLD
	body.collision_mask = 0
	body.position = foot
	var shape: CollisionShape2D = CollisionShape2D.new()
	var box: RectangleShape2D = RectangleShape2D.new()
	box.size = WALL_SIZE
	shape.shape = box
	shape.position.y = -WALL_SIZE.y / 2.0
	body.add_child(shape)
	_walls.append(shape)
	body.add_child(_fire(foot.x))
	body.add_child(_embers())
	add_child(body)


## Flames standing on the floor (none below it), brightest at their foot, dying out up and to the sides.
## The shader draws all of it. Each wall burns its own way, by where it stands (place_x).
func _fire(place_x: float) -> ColorRect:
	var flames: ShaderMaterial = ShaderMaterial.new()
	flames.shader = FIRE_SHADER
	flames.set_shader_parameter(&"size_px", FIRE_SIZE)
	flames.set_shader_parameter(&"seed", fposmod(place_x, SEEDS))
	var fire: ColorRect = ColorRect.new()
	fire.size = FIRE_SIZE
	fire.position = Vector2(-FIRE_SIZE.x / 2.0, -FIRE_SIZE.y)
	fire.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fire.material = flames
	return fire


func _embers() -> CPUParticles2D:
	var embers: CPUParticles2D = CPUParticles2D.new()
	embers.amount = EMBERS
	embers.lifetime = EMBER_LIFE
	embers.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	embers.emission_rect_extents = Vector2(EMBERS_WIDTH / 2.0, 20.0)
	embers.position.y = -20.0
	embers.direction = Vector2.UP
	embers.spread = 12.0
	embers.gravity = Vector2.ZERO
	embers.initial_velocity_min = EMBER_SPEED.x
	embers.initial_velocity_max = EMBER_SPEED.y
	embers.scale_amount_min = 2.0
	embers.scale_amount_max = 4.0
	embers.color = EMBER_COLOR
	return embers
