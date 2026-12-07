class_name Pickup
extends Area2D
## Something Rey picks up: Kobo's key, the secret room key, the first Heart key or the map piece. It
## floats where it lies, bobbing in its own slowly pulsing glow, drawn from its picture
## (assets/art/pickups/, cut by blender/build_hud.py at twice its size). Rey takes it by touching it:
## its GameState flag goes on (GameState.find_item, and the HUD shows its icon at the top right), and
## its name rises and fades (FloatingText). scenes/main.gd puts one at each of a room's item markers
## (M, k and h in the grids) that Rey hasn't taken yet; Kobo's key (KoboKey) falls where Kobo dies.

signal taken

enum Item { KOBO_KEY, SECRET_KEY, HEART_KEY, MAP_PIECE }

const GAME_STATE: NodePath = ^"/root/GameState"
## Each item's GameState flag, name, picture and glow, in the order of Item.
const FLAGS: PackedStringArray = ["has_kobo_key", "has_secret_key", "has_heart_key", "has_map_piece"]
const NAMES: PackedStringArray = ["Kobo's key", "The secret room key", "The first Heart key",
		"The West Village's map piece"]
const PICTURES: Array[Texture2D] = [preload("res://assets/art/pickups/kobo_key.png"),
		preload("res://assets/art/pickups/secret_key.png"), preload("res://assets/art/pickups/heart_key.png"),
		preload("res://assets/art/pickups/map_piece.png")]
const GLOWS: Array[Color] = [Color(1.0, 0.3, 0.18, 0.6), Color(0.55, 0.95, 0.45, 0.5),
		Color(0.3, 0.95, 0.85, 0.65), Color(1.0, 0.82, 0.5, 0.45)]
## What a lock says while Rey lacks its key, by the key's flag.
const LOCKED_TEXTS: Dictionary = {"has_kobo_key": "Locked. Kobo carries the key.",
		"has_secret_key": "A silver lock. Its key waits up in the old tree."}
const LOCKED: String = "Locked."   ## What any other lock says.
## The rooms' item markers (scripts/tools/room_builder.gd's MARKERS) and the items they are.
const MARKERS: Dictionary = {"SecretKey": Item.SECRET_KEY, "HeartKey": Item.HEART_KEY, "MapPiece": Item.MAP_PIECE}
const SHOWN: float = 0.5           ## Its picture is drawn at this share of its size (made at twice it).
const REACH: float = 46.0          ## Rey this close takes it (px).
const BOB_PX: float = 7.0          ## It bobs this much...
const BOB_SPEED: float = 2.6       ## ...this fast (radians a second).
const GLOW_SIZE: Vector2 = Vector2(180.0, 180.0)
const PULSE: float = 0.35          ## Its glow dims by up to this share...
const PULSE_SPEED: float = 1.8     ## ...and comes back, this fast (radians a second).
const NAME_ABOVE: float = 80.0     ## Its name shows this far above it (px).

var item: Item = Item.MAP_PIECE
var _look: Node2D
var _glow: Sprite2D
var _time: float = 0.0
var _is_taken: bool = false


## A pickup of what, at (in the space of the node it will be added to).
static func make(what: Item, at: Vector2) -> Pickup:
	var pickup: Pickup = Pickup.new()
	pickup.item = what
	pickup.position = at
	return pickup


## Whether Rey has taken the item already (its GameState flag is on).
static func is_found(what: Item, game: Node) -> bool:
	return game != null and bool(game.get(FLAGS[what]))


func _ready() -> void:
	collision_layer = 0
	collision_mask = Layers.PLAYER
	var shape: CollisionShape2D = CollisionShape2D.new()
	var circle: CircleShape2D = CircleShape2D.new()
	circle.radius = REACH
	shape.shape = circle
	add_child(shape)
	_look = Node2D.new()
	_look.name = "Look"
	_glow = InkShapes.glow(GLOWS[item], GLOW_SIZE)
	_look.add_child(_glow)
	var picture: Sprite2D = Sprite2D.new()
	picture.name = "Picture"
	picture.texture = PICTURES[item]
	picture.scale = Vector2.ONE * SHOWN
	picture.texture_filter = Sharpness.filter_for(SHOWN, get_viewport())
	_look.add_child(picture)
	add_child(_look)
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	_time += delta
	_look.position.y = sin(_time * BOB_SPEED) * BOB_PX
	_glow.modulate.a = 1.0 - PULSE * (0.5 + 0.5 * sin(_time * PULSE_SPEED))


func _on_body_entered(body: Node2D) -> void:
	if _is_taken or not body is Player:
		return
	_is_taken = true
	var game: Node = get_node_or_null(GAME_STATE)
	if game != null:
		game.call("find_item", FLAGS[item])
	FloatingText.pop(get_parent(), position - Vector2(0.0, NAME_ABOVE), NAMES[item])
	taken.emit()
	queue_free()
