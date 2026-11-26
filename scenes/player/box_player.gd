extends CharacterBody2D
## A stand-in for Rey while the rooms are built: a box that runs and jumps, with no attacks.
## Its feet are at the node's origin and its hitbox is Rey's (96 x 144 px). Every frame it tells
## the art shaders where it is (the global shader parameter player_position), so plants lean away.

const SIZE: Vector2 = Vector2(96.0, 144.0)
const FILL: Color = Color("#2b3442")
const EDGE: Color = Color("#d8c8a4")
const EYE_COLOR: Color = Color("#f2e6c8")
const EDGE_WIDTH: float = 3.0
const EYE_SIZE: Vector2 = Vector2(8.0, 16.0)
const EYE_HEIGHT: float = 104.0   ## Eyes' centre above the feet, px.
const EYE_GAP: float = 12.0       ## Each eye's distance from the middle of the face, px.
const PLATFORM_LAYER: int = 4  ## The physics layer of thin platforms (scripts/tools/room_builder.gd).
const LOOK_SHIFT: float = 0.18    ## How far the face turns toward where it runs, as a share of the width.

@export var run_speed: float = 520.0
@export var acceleration: float = 4200.0
@export var friction: float = 5200.0
@export var air_control: float = 0.75  ## Share of the ground acceleration it has in the air.
@export var gravity: float = 2600.0
@export var fall_gravity_scale: float = 1.6
@export var max_fall_speed: float = 1500.0
@export var jump_velocity: float = 1060.0  ## About 4.5 tiles high.
@export var jump_cut: float = 0.45  ## Share of the upward speed kept when jump is let go early.
@export var coyote_time: float = 0.1
@export var jump_buffer_time: float = 0.12
@export var water_speed_scale: float = 0.6
@export var drop_time: float = 0.25  ## Seconds Rey falls through thin platforms after pressing down.

var _coyote_timer: float = 0.0
var _jump_buffer_timer: float = 0.0
var _is_in_water: bool = false
var _drop_timer: float = 0.0
var _face: Node2D

@onready var _camera: Camera2D = $Camera


func _ready() -> void:
	_build_look()


func _physics_process(delta: float) -> void:
	_update_timers(delta)
	_apply_gravity(delta)
	_run(delta)
	_jump()
	_drop_through(delta)
	move_and_slide()
	RenderingServer.global_shader_parameter_set("player_position", global_position)


## Keeps the camera inside a room (pixels): it glides there, or snaps when is_glide is false.
func set_camera_limits(limits: Rect2i, is_glide: bool = false) -> void:
	_camera.limit_smoothed = is_glide
	_camera.limit_left = limits.position.x
	_camera.limit_top = limits.position.y
	_camera.limit_right = limits.end.x
	_camera.limit_bottom = limits.end.y
	if not is_glide:
		_camera.reset_smoothing()


## Called by WaterSurface: wading is slower.
func set_in_water(is_in_water: bool) -> void:
	_is_in_water = is_in_water


func _update_timers(delta: float) -> void:
	_coyote_timer = coyote_time if is_on_floor() else maxf(0.0, _coyote_timer - delta)
	if Input.is_action_just_pressed("jump"):
		_jump_buffer_timer = jump_buffer_time
	else:
		_jump_buffer_timer = maxf(0.0, _jump_buffer_timer - delta)


## Pressing down on a thin platform drops Rey through it.
func _drop_through(delta: float) -> void:
	if is_on_floor() and Input.is_action_just_pressed("down"):
		_drop_timer = drop_time
	_drop_timer = maxf(0.0, _drop_timer - delta)
	set_collision_mask_value(PLATFORM_LAYER, _drop_timer <= 0.0)


func _apply_gravity(delta: float) -> void:
	if is_on_floor():
		return
	var pull: float = gravity * (fall_gravity_scale if velocity.y > 0.0 else 1.0)
	velocity.y = minf(velocity.y + pull * delta, max_fall_speed)


func _run(delta: float) -> void:
	var direction: float = Input.get_axis("move_left", "move_right")
	var top_speed: float = run_speed * (water_speed_scale if _is_in_water else 1.0)
	var control: float = 1.0 if is_on_floor() else air_control
	if is_zero_approx(direction):
		velocity.x = move_toward(velocity.x, 0.0, friction * control * delta)
		return
	velocity.x = move_toward(velocity.x, direction * top_speed, acceleration * control * delta)
	_face.position.x = SIZE.x * LOOK_SHIFT * signf(direction)


func _jump() -> void:
	if _jump_buffer_timer > 0.0 and _coyote_timer > 0.0:
		velocity.y = -jump_velocity
		_jump_buffer_timer = 0.0
		_coyote_timer = 0.0
	if Input.is_action_just_released("jump") and velocity.y < 0.0:
		velocity.y *= jump_cut


func _build_look() -> void:
	var half_width: float = SIZE.x / 2.0
	var corners: PackedVector2Array = PackedVector2Array([Vector2(-half_width, -SIZE.y), Vector2(half_width, -SIZE.y),
			Vector2(half_width, 0.0), Vector2(-half_width, 0.0)])
	var body: Polygon2D = Polygon2D.new()
	body.polygon = corners
	body.color = FILL
	add_child(body)
	var outline: Line2D = Line2D.new()
	outline.points = corners
	outline.closed = true
	outline.width = EDGE_WIDTH
	outline.default_color = EDGE
	add_child(outline)
	_face = Node2D.new()
	_face.position.x = SIZE.x * LOOK_SHIFT
	add_child(_face)
	for side: float in [-1.0, 1.0]:
		var eye: Polygon2D = Polygon2D.new()
		var centre: Vector2 = Vector2(EYE_GAP * side, -EYE_HEIGHT)
		var half: Vector2 = EYE_SIZE / 2.0
		eye.polygon = PackedVector2Array([centre - half, centre + Vector2(half.x, -half.y), centre + half,
				centre + Vector2(-half.x, half.y)])
		eye.color = EYE_COLOR
		_face.add_child(eye)
