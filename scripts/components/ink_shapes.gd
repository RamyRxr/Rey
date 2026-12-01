class_name InkShapes
extends RefCounted
## Small drawing helpers for creatures drawn in code in the ink look: dark filled shapes with a
## pale line of sunlight along their top edge.

const FILL: Color = Color("#15110e")
const RIM: Color = Color(0.85, 0.72, 0.49, 0.85)
const RIM_WIDTH: float = 1.3
const GLOW_TEXTURE_SIZE: int = 128


## Points round an ellipse (centre, radii), turned by angle radians.
static func ellipse(centre: Vector2, radii: Vector2, steps: int = 16, angle: float = 0.0) -> PackedVector2Array:
	var points: PackedVector2Array = PackedVector2Array()
	for step: int in steps:
		var turn: float = TAU * step / steps
		points.append(centre + Vector2(cos(turn) * radii.x, sin(turn) * radii.y).rotated(angle))
	return points


## A filled shape added to parent.
static func fill(parent: Node2D, points: PackedVector2Array, color: Color = FILL) -> Polygon2D:
	var shape: Polygon2D = Polygon2D.new()
	shape.polygon = points
	shape.color = color
	shape.antialiased = true
	parent.add_child(shape)
	return shape


## A line through points added to parent (legs, a rim of light, a butterfly's body).
static func line(parent: Node2D, points: PackedVector2Array, color: Color = RIM, width: float = RIM_WIDTH) -> Line2D:
	var stroke: Line2D = Line2D.new()
	stroke.points = points
	stroke.default_color = color
	stroke.width = width
	stroke.antialiased = true
	stroke.joint_mode = Line2D.LINE_JOINT_ROUND
	stroke.begin_cap_mode = Line2D.LINE_CAP_ROUND
	stroke.end_cap_mode = Line2D.LINE_CAP_ROUND
	parent.add_child(stroke)
	return stroke


## The upper part of a closed outline (the points whose y is above its middle), as a rim line.
static func top_rim(parent: Node2D, outline: PackedVector2Array) -> Line2D:
	var top: float = INF
	var bottom: float = -INF
	for point: Vector2 in outline:
		top = minf(top, point.y)
		bottom = maxf(bottom, point.y)
	var middle: float = (top + bottom) / 2.0
	var rim: PackedVector2Array = PackedVector2Array()
	for point: Vector2 in outline:
		if point.y <= middle:
			rim.append(point)
	return line(parent, rim)


## The nodes in group "player" closest to a global point, and how far it is (INF if none).
static func nearest_player(tree: SceneTree, from: Vector2) -> Dictionary:
	var best: Node2D = null
	var distance: float = INF
	for node: Node in tree.get_nodes_in_group("player"):
		var player: Node2D = node as Node2D
		if player == null:
			continue
		var gap: float = player.global_position.distance_to(from)
		if gap < distance:
			best = player
			distance = gap
	return {"player": best, "distance": distance}


## A soft additive glow of color, an ellipse size across, brightest in its middle.
static func glow(color: Color, size: Vector2) -> Sprite2D:
	var gradient: Gradient = Gradient.new()
	gradient.colors = PackedColorArray([color, Color(color, color.a * 0.35), Color(color, 0.0)])
	gradient.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	var texture: GradientTexture2D = GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	texture.width = GLOW_TEXTURE_SIZE
	texture.height = GLOW_TEXTURE_SIZE
	var sprite: Sprite2D = Sprite2D.new()
	sprite.texture = texture
	sprite.scale = size / float(GLOW_TEXTURE_SIZE)
	var additive: CanvasItemMaterial = CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	sprite.material = additive
	return sprite
