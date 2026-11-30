class_name PlayerLook
extends Node2D
## What Rey looks like until his sprites are drawn: a dark box with eyes that turn the way he faces,
## a pale slash for each strike, a blink while he can't be hurt, a blue glow while he heals, a stretch
## when he dashes and a squash when he lands.

const SIZE: Vector2 = Vector2(96.0, 144.0)
const FILL: Color = Color("#2b3442")
const EDGE: Color = Color("#d8c8a4")
const EYE_COLOR: Color = Color("#f2e6c8")
const DAGGER_BLUE: Color = Color("#6fd3ff")
const EDGE_WIDTH: float = 3.0
const EYE_SIZE: Vector2 = Vector2(8.0, 16.0)
const EYE_HEIGHT: float = 104.0
const EYE_GAP: float = 12.0
const LOOK_SHIFT: float = 0.18
const SLASH_WIDTH: float = 7.0
const SLASH_SECONDS: float = 0.12
const SLASH_POINTS: int = 9
const SLASH_ARC: float = 1.1
const SLASH_RADIUS: float = 95.0
const BLINK_SPEED: float = 18.0
const LAND_SQUASH_SPEED: float = 1100.0   ## Landing faster than this squashes him.
const SQUASH: Vector2 = Vector2(1.12, 0.88)
const DASH_STRETCH: Vector2 = Vector2(1.25, 0.85)
const SPRING_SECONDS: float = 0.12
const FINAL_SCALE: float = 1.25          ## The combo's last slash is this much bigger.
const SLASH_REACH: float = 0.55          ## The slash's middle, as a share of his width out from his body.
const HEALING_TINT: Color = Color(0.7, 0.9, 1.3)
const HEAL_FLASH: Color = Color(1.6, 2.0, 2.4)
const HURT_FLASH: Color = Color(2.5, 2.5, 2.5)
const BLINK_ALPHA: float = 0.35
const HEAL_FLASH_SECONDS: float = 0.3
const HURT_FLASH_SECONDS: float = 0.15
const DEATH_FADE_SECONDS: float = 0.6
const RETURN_FADE_SECONDS: float = 0.25

var _face: Node2D
var _body: Node2D
var _time: float = 0.0
var _is_blinking: bool = false


func _ready() -> void:
	_body = Node2D.new()
	add_child(_body)
	_build_box()


func _process(delta: float) -> void:
	_time += delta
	_body.modulate.a = BLINK_ALPHA if _is_blinking and fmod(_time * BLINK_SPEED, 2.0) < 1.0 else 1.0


func set_facing(facing: float) -> void:
	_face.position.x = SIZE.x * LOOK_SHIFT * facing


func set_blinking(is_blinking: bool) -> void:
	_is_blinking = is_blinking


func set_healing(is_healing: bool) -> void:
	_body.self_modulate = HEALING_TINT if is_healing else Color.WHITE


func set_dashing(is_dashing: bool) -> void:
	_spring_to(DASH_STRETCH if is_dashing else Vector2.ONE)


func land(fall_speed: float) -> void:
	if fall_speed > LAND_SQUASH_SPEED:
		_body.scale = SQUASH
		_spring_to(Vector2.ONE)


func flash_heal() -> void:
	_body.modulate = HEAL_FLASH
	create_tween().tween_property(_body, "modulate", Color.WHITE, HEAL_FLASH_SECONDS)


func hurt() -> void:
	_body.modulate = HURT_FLASH
	create_tween().tween_property(_body, "modulate", Color.WHITE, HURT_FLASH_SECONDS)


func die() -> void:
	create_tween().tween_property(self, "modulate:a", 0.0, DEATH_FADE_SECONDS)


func fade_in() -> void:
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, RETURN_FADE_SECONDS)


func reset() -> void:
	modulate = Color.WHITE
	_body.modulate = Color.WHITE
	_body.scale = Vector2.ONE
	_is_blinking = false


## The dagger's slash: an arc in front of him, above him or below him.
func show_slash(direction: Vector2, is_final: bool) -> void:
	var slash: Line2D = Line2D.new()
	slash.width = SLASH_WIDTH * (FINAL_SCALE if is_final else 1.0)
	slash.default_color = DAGGER_BLUE if is_final else EDGE
	var middle: Vector2 = Vector2(0.0, -SIZE.y / 2.0) + direction * SIZE.x * SLASH_REACH
	for index: int in SLASH_POINTS:
		var angle: float = direction.angle() + lerpf(-SLASH_ARC, SLASH_ARC, float(index) / float(SLASH_POINTS - 1))
		slash.add_point(middle + Vector2.from_angle(angle) * SLASH_RADIUS * (FINAL_SCALE if is_final else 1.0))
	add_child(slash)
	var fade: Tween = slash.create_tween()
	fade.tween_property(slash, "modulate:a", 0.0, SLASH_SECONDS)
	fade.tween_callback(slash.queue_free)


func _spring_to(target: Vector2) -> void:
	create_tween().tween_property(_body, "scale", target, SPRING_SECONDS)


func _build_box() -> void:
	var half_width: float = SIZE.x / 2.0
	var corners: PackedVector2Array = PackedVector2Array([Vector2(-half_width, -SIZE.y), Vector2(half_width, -SIZE.y),
			Vector2(half_width, 0.0), Vector2(-half_width, 0.0)])
	var body: Polygon2D = Polygon2D.new()
	body.polygon = corners
	body.color = FILL
	_body.add_child(body)
	var outline: Line2D = Line2D.new()
	outline.points = corners
	outline.closed = true
	outline.width = EDGE_WIDTH
	outline.default_color = EDGE
	_body.add_child(outline)
	_face = Node2D.new()
	_face.position.x = SIZE.x * LOOK_SHIFT
	_body.add_child(_face)
	for side: float in [-1.0, 1.0]:
		var eye: Polygon2D = Polygon2D.new()
		var centre: Vector2 = Vector2(EYE_GAP * side, -EYE_HEIGHT)
		var half: Vector2 = EYE_SIZE / 2.0
		eye.polygon = PackedVector2Array([centre - half, centre + Vector2(half.x, -half.y), centre + half,
				centre + Vector2(-half.x, half.y)])
		eye.color = EYE_COLOR
		_face.add_child(eye)
