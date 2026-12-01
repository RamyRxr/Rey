class_name Shockwave
extends Node2D
## A wave of dust and broken stone that runs along the ground from where Kobo lands his leap. Rey
## jumps over it. Its origin is on the ground.

const SPEED: float = 760.0   ## px/s
const LIFE: float = 0.85     ## Seconds it runs for...
const FADE: float = 0.2      ## ...fading out over the last of them.
const HIT_SIZE: Vector2 = Vector2(80.0, 64.0)
const DUST: Color = Color("#3b2a24")
const EDGE: Color = Color("#140d0a")
const EDGE_WIDTH: float = 3.0
const HOT: Color = Color(1.0, 0.42, 0.16)          ## The red-hot crest of the wave (Kobo's cracks)...
const HOT_WIDTH: float = 4.0
const GLOW: Color = Color(1.0, 0.36, 0.14, 0.75)   ## ...and the glow behind it.
const GLOW_SIZE: Vector2 = Vector2(220.0, 130.0)
const PUFF: Color = Color(0.45, 0.37, 0.33, 0.8)   ## Dust kicked up behind it.
const PUFFS: int = 18
const PUFF_LIFE: float = 0.45
## The wave's outline, facing right, from its foot.
const OUTLINE: PackedVector2Array = [Vector2(-46.0, 0.0), Vector2(-30.0, -26.0), Vector2(-6.0, -58.0),
		Vector2(12.0, -44.0), Vector2(26.0, -66.0), Vector2(40.0, -30.0), Vector2(48.0, 0.0)]

var _direction: float = 1.0
var _life: float = LIFE


func setup(direction: float) -> void:
	_direction = direction


func _ready() -> void:
	var dust: Polygon2D = Polygon2D.new()
	dust.polygon = OUTLINE
	dust.color = DUST
	var edge: Line2D = Line2D.new()
	edge.points = OUTLINE
	edge.closed = true
	edge.width = EDGE_WIDTH
	edge.default_color = EDGE
	var crest: Line2D = Line2D.new()
	crest.points = OUTLINE.slice(1, OUTLINE.size() - 1)
	crest.width = HOT_WIDTH
	crest.default_color = HOT
	var glow: Sprite2D = InkShapes.glow(GLOW, GLOW_SIZE)
	glow.position.y = -GLOW_SIZE.y / 4.0
	var look: Node2D = Node2D.new()
	look.scale.x = _direction
	look.add_child(glow)
	look.add_child(dust)
	look.add_child(edge)
	look.add_child(crest)
	look.add_child(_dust_puffs())
	add_child(look)
	var hitbox: HitboxComponent = HitboxComponent.hurting_rey(HIT_SIZE)
	hitbox.position.y = -HIT_SIZE.y / 2.0
	add_child(hitbox)


func _dust_puffs() -> CPUParticles2D:
	var puffs: CPUParticles2D = CPUParticles2D.new()
	puffs.amount = PUFFS
	puffs.lifetime = PUFF_LIFE
	puffs.local_coords = false   # Left behind as the wave runs on.
	puffs.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	puffs.emission_rect_extents = Vector2(30.0, 6.0)
	puffs.direction = Vector2(-0.4, -1.0)
	puffs.spread = 25.0
	puffs.gravity = Vector2(0.0, 300.0)
	puffs.initial_velocity_min = 120.0
	puffs.initial_velocity_max = 260.0
	puffs.scale_amount_min = 4.0
	puffs.scale_amount_max = 9.0
	puffs.color = PUFF
	return puffs


func _physics_process(delta: float) -> void:
	position.x += _direction * SPEED * delta
	_life -= delta
	modulate.a = clampf(_life / FADE, 0.0, 1.0)
	if _life <= 0.0:
		queue_free()
