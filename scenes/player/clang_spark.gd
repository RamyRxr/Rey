class_name ClangSpark
extends Node2D
## The flash where blades meet (a parry, a clash): a star of white-blue rays that bursts and fades.
## Brighter than white, so it glows.

const COLOR: Color = Color(1.6, 1.9, 2.3)
const RAYS: int = 8
const LONG_RAY: float = 46.0   ## Every other ray is this long (px)...
const SHORT_RAY: float = 22.0  ## ...and the rest this long.
const RAY_WIDTH: float = 4.0
const SECONDS: float = 0.2
const GROWTH: float = 1.6
const IN_FRONT: int = 5


## A spark at a point of the world, in parent.
static func burst(parent: Node, at: Vector2) -> void:
	var spark: ClangSpark = ClangSpark.new()
	parent.add_child(spark)
	spark.global_position = at


func _ready() -> void:
	z_index = IN_FRONT
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(self, "scale", Vector2.ONE * GROWTH, SECONDS)
	tween.tween_property(self, "modulate:a", 0.0, SECONDS)
	tween.chain().tween_callback(queue_free)


func _draw() -> void:
	for ray: int in RAYS:
		var length: float = LONG_RAY if ray % 2 == 0 else SHORT_RAY
		draw_line(Vector2.ZERO, Vector2.from_angle(TAU * float(ray) / float(RAYS)) * length, COLOR, RAY_WIDTH, true)
