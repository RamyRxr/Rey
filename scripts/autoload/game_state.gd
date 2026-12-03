extends Node
## Global game state: unlocked abilities, upgrades, boss flags, and where Rey comes back after he dies.
## Registered as the "GameState" autoload.

const GAME_TITLE: String = "Rey: Blade of Chaos"
const WALL_JUMP_ARGUMENT: String = "--wall-jump"   ## Pass it after "--" to try the wall jump before it is found.

var has_wall_jump: bool = false   ## From the first Heart key, at the Heart door.
var is_kobo_defeated: bool = false   ## Kobo, the boss in the Main House courtyard, is dead...
var has_kobo_key: bool = false       ## ...and Rey has picked up the key he dropped.
var opened_trapdoors: PackedStringArray = []   ## The rooms whose trapdoor Rey has opened (with that key).
var killed_enemies: PackedStringArray = []   ## The enemies Rey has killed ("room/marker"): back when he dies.
var respawn_room: String = ""     ## The room of the last save point Rey touched ("" for the start)...
var respawn_position: Vector2 = Vector2.ZERO   ## ...and where his feet go there (world px).


func _ready() -> void:
	get_window().title = GAME_TITLE
	has_wall_jump = OS.get_cmdline_user_args().has(WALL_JUMP_ARGUMENT)


func set_respawn(room: String, at: Vector2) -> void:
	if room == respawn_room and at.is_equal_approx(respawn_position):
		return
	respawn_room = room
	respawn_position = at
