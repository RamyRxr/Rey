class_name KoboKey
extends Area2D
## The key Kobo drops when he dies: big, black iron, with a red-tinted bit. It pops up where he
## fell and hovers; Rey takes it by touching it (GameState.has_kobo_key), and its name rises and fades.

signal taken

const GAME_STATE: NodePath = ^"/root/GameState"
const REACH: float = 46.0            ## Rey this close takes it (px).
const POP_HEIGHT: float = 110.0      ## It pops up this high...
const POP_SECONDS: float = 0.45      ## ...this fast,
const BOB_PX: float = 7.0            ## then bobs this much...
const BOB_SPEED: float = 2.6         ## ...this fast (radians a second).
const IRON: Color = Color("#1d1d22")
const EDGE: Color = Color("#08080a")
const BIT: Color = Color("#a3242c")
const GLOW: Color = Color(1.0, 0.32, 0.2, 0.55)
const GLOW_SIZE: int = 150
const RING_RADIUS: float = 17.0
const RING_POINTS: int = 18
const LINE_WIDTH: float = 8.0
const EDGE_WIDTH: float = 3.0
const SHAFT_LENGTH: float = 58.0
const NAME_TEXT: String = "Kobo's key"
const NAME_SIZE: int = 30
const NAME_RISE: float = 70.0
const NAME_SECONDS: float = 1.8

var _look: Node2D
var _time: float = 0.0


func _ready() -> void:
	collision_layer = 0
	collision_mask = Layers.PLAYER
	var shape: CollisionShape2D = CollisionShape2D.new()
	var circle: CircleShape2D = CircleShape2D.new()
	circle.radius = REACH
	shape.shape = circle
	add_child(shape)
	_look = _key_look()
	add_child(_look)
	body_entered.connect(_on_body_entered)
	create_tween().tween_property(self, "position:y", position.y - POP_HEIGHT, POP_SECONDS) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _process(delta: float) -> void:
	_time += delta
	_look.position.y = sin(_time * BOB_SPEED) * BOB_PX


func _on_body_entered(body: Node2D) -> void:
	if not body is Player:
		return
	var game: Node = get_node_or_null(GAME_STATE)
	if game != null:
		game.set("has_kobo_key", true)
	_show_name()
	taken.emit()
	queue_free()


func _show_name() -> void:
	var label: Label = Label.new()
	label.text = NAME_TEXT
	label.add_theme_font_size_override("font_size", NAME_SIZE)
	label.add_theme_constant_override("outline_size", 8)
	label.add_theme_color_override("font_outline_color", EDGE)
	label.z_index = 70
	get_parent().add_child(label)
	label.position = position - Vector2(label.get_minimum_size().x / 2.0, POP_HEIGHT * 0.5)
	var rise: Tween = label.create_tween().set_parallel()
	rise.tween_property(label, "position:y", label.position.y - NAME_RISE, NAME_SECONDS)
	rise.tween_property(label, "modulate:a", 0.0, NAME_SECONDS).set_ease(Tween.EASE_IN)
	rise.chain().tween_callback(label.queue_free)


## A ring, a shaft and a red bit, lying on its side, with a soft red glow behind it.
func _key_look() -> Node2D:
	var look: Node2D = Node2D.new()
	look.add_child(InkShapes.glow(GLOW, Vector2(GLOW_SIZE, GLOW_SIZE)))
	var ring: PackedVector2Array = PackedVector2Array()
	for index: int in RING_POINTS + 1:
		ring.append(Vector2(-SHAFT_LENGTH / 2.0, 0.0) + Vector2.from_angle(TAU * index / RING_POINTS) * RING_RADIUS)
	var shaft: PackedVector2Array = PackedVector2Array([Vector2(-SHAFT_LENGTH / 2.0 + RING_RADIUS, 0.0),
			Vector2(SHAFT_LENGTH / 2.0, 0.0)])
	var bit: PackedVector2Array = PackedVector2Array([Vector2(SHAFT_LENGTH / 2.0 - 4.0, 0.0),
			Vector2(SHAFT_LENGTH / 2.0 - 4.0, 18.0), Vector2(SHAFT_LENGTH / 2.0 - 16.0, 18.0),
			Vector2(SHAFT_LENGTH / 2.0 - 16.0, 8.0)])
	for points: PackedVector2Array in [ring, shaft]:
		look.add_child(_line(points, LINE_WIDTH + EDGE_WIDTH * 2.0, EDGE))
		look.add_child(_line(points, LINE_WIDTH, IRON))
	look.add_child(_line(bit, LINE_WIDTH + EDGE_WIDTH * 2.0, EDGE))
	look.add_child(_line(bit, LINE_WIDTH, BIT))
	return look


func _line(points: PackedVector2Array, width: float, color: Color) -> Line2D:
	var line: Line2D = Line2D.new()
	line.points = points
	line.width = width
	line.default_color = color
	line.joint_mode = Line2D.LINE_JOINT_ROUND
	line.begin_cap_mode = Line2D.LINE_CAP_ROUND
	line.end_cap_mode = Line2D.LINE_CAP_ROUND
	return line
