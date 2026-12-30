extends Node
## Global game state: unlocked abilities, upgrades, boss flags, the items Rey has found, and where he
## comes back after he dies. Registered as the "GameState" autoload.

signal items_changed   ## Rey found an item or used a key (the HUD shows them: scenes/ui/hud_items.gd).

const GAME_TITLE: String = "Rey: Blade of Chaos"
const WALL_JUMP_ARGUMENT: String = "--wall-jump"   ## Pass it after "--" to try the wall jump before it is found.

var has_wall_jump: bool = false   ## From the first Heart key, at the Heart door.
var is_kobo_defeated: bool = false   ## Kobo, the boss in the Main House courtyard, is dead...
var has_kobo_key: bool = false       ## ...and Rey has picked up the key he dropped.
var has_secret_key: bool = false     ## From the top of the Village Lane's tree: it opens the vault's secret door.
var has_heart_key: bool = false      ## The first Heart key, from the Secret Room's altar...
var has_map_piece: bool = false      ## ...with the West Village's map piece.
var found_items: PackedStringArray = []   ## The flags of the items Rey found (Pickup.FLAGS), in that order...
var used_keys: PackedStringArray = []     ## ...and of the keys he has used (they leave the HUD).
var opened_trapdoors: PackedStringArray = []   ## The rooms whose trapdoor Rey has opened (with its keys).
var killed_enemies: PackedStringArray = []   ## The enemies Rey has killed ("room/marker"): back when he dies.
var respawn_room: String = ""     ## The room of the last save point Rey touched ("" for the start)...
var respawn_position: Vector2 = Vector2.ZERO   ## ...and where his feet go there (world px).


func _ready() -> void:
	get_window().title = GAME_TITLE
	has_wall_jump = OS.get_cmdline_user_args().has(WALL_JUMP_ARGUMENT)


## A new game: every variable above goes back to how a fresh one starts, so nothing Rey found, opened
## or beat is kept.
func start_over() -> void:
	var fresh: Node = (get_script() as GDScript).new() as Node
	for property: Dictionary in (get_script() as GDScript).get_script_property_list():
		if property["usage"] & PROPERTY_USAGE_SCRIPT_VARIABLE:
			set(property["name"], fresh.get(property["name"]))
	fresh.free()
	has_wall_jump = OS.get_cmdline_user_args().has(WALL_JUMP_ARGUMENT)
	items_changed.emit()


## Rey picks up an item (its flag, one of Pickup.FLAGS): the flag goes on, and the HUD shows it.
func find_item(flag: String) -> void:
	if found_items.has(flag):
		return
	set(flag, true)
	found_items = found_items + PackedStringArray([flag])
	items_changed.emit()


## A key Rey found opens its lock: it leaves the HUD. Its flag stays on, so what it opened stays open.
func use_key(flag: String) -> void:
	if used_keys.has(flag) or not found_items.has(flag):
		return
	used_keys = used_keys + PackedStringArray([flag])
	items_changed.emit()


## The items the HUD shows: found, and (keys) not used yet, in the order Rey found them.
func items_held() -> PackedStringArray:
	var held: PackedStringArray = []
	for flag: String in found_items:
		if not used_keys.has(flag):
			held.append(flag)
	return held


func set_respawn(room: String, at: Vector2) -> void:
	if room == respawn_room and at.is_equal_approx(respawn_position):
		return
	respawn_room = room
	respawn_position = at
