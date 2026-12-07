class_name Trapdoor
extends Node2D
## A trapdoor in a room's floor: the room's grid cells of the "trapdoor" kind (D), solid while shut.
## Rey standing on it presses down or interact: with both its keys it opens for good (its cells go,
## a dark opening shows) and he drops through; without, a line says which key it wants. Its first
## lock takes Kobo's key, its second, silver one the secret room key's, as the vault below has no
## way back up but its secret door, which that key opens. scenes/main.gd adds one to each room that has such cells, and opens those
## already opened (GameState.opened_trapdoors).

signal opened

const KIND: String = "trapdoor"
const KEY: String = "has_kobo_key"   ## The GameState flag of the key that opens it (and is used up)...
const ALSO_NEEDS: String = "has_secret_key"   ## ...and of the key its silver lock wants to see.
const SILVER_TEXT: String = "A second lock, of silver. Its key waits up in the old tree."
const OPEN_ACTIONS: PackedStringArray = ["down", "interact"]
const GAME_STATE: NodePath = ^"/root/GameState"
const STAND_MARGIN: float = 8.0        ## Rey's feet this close below its top, or...
const REACH_ABOVE: float = 52.0        ## ...this far above it (on a thin floor laid over it): he is on it.
const HINT_ABOVE: float = 190.0        ## The locked line shows this far above his feet.
const HINT_PAUSE: float = 1.2          ## Seconds before the line can show again.
const HOLE_COLOR: Color = Color(0.03, 0.02, 0.02, 0.92)
const HOLE_Z: int = -10                ## Over the room's painting, behind Rey.

var is_open: bool = false
var _terrain: TileMapLayer
var _cells: Array[Vector2i] = []
var _bounds: Rect2 = Rect2()           ## Its cells (in the terrain's space).
var _room_key: String = ""
var _player: Player
var _hint_pause: float = 0.0


## The terrain's trapdoor cells (none if it has no trapdoor).
static func find_cells(terrain: TileMapLayer) -> Array[Vector2i]:
	var cells: Array[Vector2i] = []
	for cell: Vector2i in terrain.get_used_cells():
		var data: TileData = terrain.get_cell_tile_data(cell)
		if data != null and str(data.get_custom_data("kind")) == KIND:
			cells.append(cell)
	return cells


func setup(terrain: TileMapLayer, cells: Array[Vector2i], room_key: String, player: Player, was_opened: bool) -> void:
	_terrain = terrain
	_cells = cells
	_room_key = room_key
	_player = player
	var size: Vector2 = Vector2(terrain.tile_set.tile_size)
	_bounds = Rect2(terrain.map_to_local(cells[0]) - size / 2.0, size)
	for cell: Vector2i in cells:
		_bounds = _bounds.merge(Rect2(terrain.map_to_local(cell) - size / 2.0, size))
	if was_opened:
		open()


func _physics_process(delta: float) -> void:
	_hint_pause = maxf(0.0, _hint_pause - delta)
	if is_open or _player == null or not _is_rey_on_it():
		return
	for action: String in OPEN_ACTIONS:
		if Input.is_action_just_pressed(action):
			_try_open()
			return


func _is_rey_on_it() -> bool:
	if not _player.is_on_floor():
		return false
	var feet: Vector2 = _terrain.to_local(_player.global_position)
	var height: float = _bounds.position.y - feet.y
	return feet.x > _bounds.position.x and feet.x < _bounds.end.x and height >= -STAND_MARGIN and height <= REACH_ABOVE


func _try_open() -> void:
	var game: Node = get_node_or_null(GAME_STATE)
	var has_key: bool = game != null and bool(game.get(KEY))
	if has_key and bool(game.get(ALSO_NEEDS)):
		open()
		game.call("use_key", KEY)
		var opened_rooms: PackedStringArray = game.get("opened_trapdoors")
		if not opened_rooms.has(_room_key):
			opened_rooms.append(_room_key)
			game.set("opened_trapdoors", opened_rooms)
		return
	if _hint_pause <= 0.0:
		_hint_pause = HINT_PAUSE
		FloatingText.pop(get_parent(), get_parent().to_local(_player.global_position) - Vector2(0.0, HINT_ABOVE),
				SILVER_TEXT if has_key else str(Pickup.LOCKED_TEXTS[KEY]))


## Opens it: its cells stop being solid and a dark opening shows where it was.
func open() -> void:
	if is_open:
		return
	is_open = true
	for cell: Vector2i in _cells:
		_terrain.erase_cell(cell)
	var hole: Polygon2D = Polygon2D.new()
	hole.polygon = PackedVector2Array([_bounds.position, Vector2(_bounds.end.x, _bounds.position.y), _bounds.end,
			Vector2(_bounds.position.x, _bounds.end.y)])
	hole.color = HOLE_COLOR
	hole.z_index = HOLE_Z
	hole.position = _terrain.position
	add_child(hole)
	opened.emit()
