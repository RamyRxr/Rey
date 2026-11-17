extends Node
## Global game state: unlocked abilities, upgrades, boss flags.
## Registered as the "GameState" autoload.

const GAME_TITLE: String = "Rey: Blade of Chaos"


func _ready() -> void:
	get_window().title = GAME_TITLE
