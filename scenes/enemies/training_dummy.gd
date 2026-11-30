extends Node2D
## A practice dummy: a straw post on a stand that Rey can hit as much as he likes. It rocks when hit,
## never breaks, and fills the Blue Dagger's charge like an enemy. Only for tuning the combat.

const SIZE: Vector2 = Vector2(70.0, 150.0)
const POST: Color = Color("#5b4630")
const STRAW: Color = Color("#c8a660")
const EDGE: Color = Color("#20180f")
const ROCK_DEGREES: float = 14.0
const ROCK_SECONDS: float = 0.5
const STRAW_FROM: float = 0.35   ## The straw starts this share of its height up...
const STRAW_TOP: float = 0.8     ## ...and is this share as wide at the top.

@onready var _look: Node2D = $Look
@onready var _hurtbox: HurtboxComponent = $Hurtbox


func _ready() -> void:
	_hurtbox.collision_layer = Layers.ENEMY_HURTBOX
	_build_look()
	_hurtbox.hurt.connect(_on_hurt)


func _on_hurt(from: HitboxComponent) -> void:
	var side: float = signf(global_position.x - from.global_position.x)
	_look.rotation = deg_to_rad(ROCK_DEGREES) * (side if not is_zero_approx(side) else 1.0)
	_look.modulate = Color(2.0, 2.0, 2.0)
	var settle: Tween = create_tween().set_parallel()
	settle.tween_property(_look, "rotation", 0.0, ROCK_SECONDS).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	settle.tween_property(_look, "modulate", Color.WHITE, 0.15)


func _build_look() -> void:
	var half: float = SIZE.x / 2.0
	var post: Polygon2D = Polygon2D.new()
	post.polygon = PackedVector2Array([Vector2(-8, 0), Vector2(8, 0), Vector2(8, -SIZE.y), Vector2(-8, -SIZE.y)])
	post.color = POST
	_look.add_child(post)
	var straw: Polygon2D = Polygon2D.new()
	straw.polygon = PackedVector2Array([Vector2(-half, -SIZE.y * STRAW_FROM), Vector2(half, -SIZE.y * STRAW_FROM),
			Vector2(half * STRAW_TOP, -SIZE.y), Vector2(-half * STRAW_TOP, -SIZE.y)])
	straw.color = STRAW
	_look.add_child(straw)
	var outline: Line2D = Line2D.new()
	outline.points = straw.polygon
	outline.closed = true
	outline.width = 3.0
	outline.default_color = EDGE
	_look.add_child(outline)
