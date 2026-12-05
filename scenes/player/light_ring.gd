class_name LightRing
extends Node2D
## A ring of the Blue Dagger's light that widens as it fades: under Rey's feet when he jumps in the
## air (LightRing.new() as it is), and round him while he parries (barrier()). Drawn, not painted:
## its colour is brighter than white, so it glows.

const COLOR: Color = Color(0.55, 1.5, 2.0, 0.9)   ## The dagger's cyan, boosted to bloom.
const POINTS: int = 48
const BEHIND_REY: int = -1
const IN_FRONT_OF_REY: int = 1
const JUMP_RADIUS: Vector2 = Vector2(64.0, 14.0)      ## A jump's ring, flat under his feet...
const JUMP_GROWTH: float = 1.9                         ## ...widening fast...
const JUMP_SECONDS: float = 0.3
const JUMP_WIDTH: float = 5.0
const BARRIER_RADIUS: Vector2 = Vector2(90.0, 100.0)   ## A parry's barrier, round all of him...
const BARRIER_GROWTH: float = 1.12                     ## ...barely widening...
const BARRIER_WIDTH: float = 7.0                       ## ...and drawn thicker.

var radius: Vector2 = JUMP_RADIUS     ## Half its width and height as it starts (px)...
var growth: float = JUMP_GROWTH       ## ...how many times as big it ends...
var seconds: float = JUMP_SECONDS     ## ...this long after.
var line_width: float = JUMP_WIDTH
var layer: int = BEHIND_REY


## The barrier of a parry, round him for seconds.
static func barrier(time: float) -> LightRing:
	var ring: LightRing = LightRing.new()
	ring.radius = BARRIER_RADIUS
	ring.growth = BARRIER_GROWTH
	ring.seconds = time
	ring.line_width = BARRIER_WIDTH
	ring.layer = IN_FRONT_OF_REY
	return ring


func _ready() -> void:
	z_index = layer
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(self, "scale", Vector2.ONE * growth, seconds).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tween.tween_property(self, "modulate:a", 0.0, seconds)
	tween.chain().tween_callback(queue_free)


func _draw() -> void:
	var points: PackedVector2Array = PackedVector2Array()
	for index: int in POINTS + 1:
		var angle: float = TAU * float(index) / float(POINTS)
		points.append(Vector2(cos(angle) * radius.x, sin(angle) * radius.y))
	draw_polyline(points, COLOR, line_width, true)
