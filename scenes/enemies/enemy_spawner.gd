class_name EnemySpawner
extends RefCounted
## Puts the enemies in a room, at its grid's enemy markers (scripts/tools/room_builder.gd names
## them): sword soldiers (s), crossbow soldiers (g), walker bugs (E) and lantern moths (V). An enemy
## Rey has killed (GameState.killed_enemies, by "room/marker") stays dead until he dies.

const SCENES: Dictionary = {
	"WalkerSoldier": preload("res://scenes/enemies/sword_soldier.tscn"),
	"RangedSoldier": preload("res://scenes/enemies/crossbow_soldier.tscn"),
	"WalkerBug": preload("res://scenes/enemies/walker_bug.tscn"),
	"FlyerBug": preload("res://scenes/enemies/lantern_moth.tscn"),
}
const MARKER_GROUPS: PackedStringArray = ["Markers", "AttackOnly"]

static var is_on: bool = true   ## The game's tests that aren't about enemies turn them off.


## Adds the room's enemies, but not the killed ones.
static func add_enemies(room: Node2D, key: String, killed: PackedStringArray) -> void:
	if not is_on:
		return
	for group: String in MARKER_GROUPS:
		var markers: Node = room.get_node_or_null(group)
		if markers == null:
			continue
		for marker: Node in markers.get_children():
			var kind: String = _kind(str(marker.name))
			var id: String = "%s/%s" % [key, marker.name]
			if not (marker is Marker2D and SCENES.has(kind)) or killed.has(id):
				continue
			var enemy: Enemy = (SCENES[kind] as PackedScene).instantiate() as Enemy
			enemy.id = id
			enemy.position = room.to_local((marker as Marker2D).global_position)
			room.add_child(enemy)


## Takes the room's enemies (and their bolts) away and puts them all back where they started.
static func respawn(room: Node2D, key: String, killed: PackedStringArray) -> void:
	for child: Node in room.get_children():
		if child is Enemy or child.is_in_group(&"enemy_attacks"):
			room.remove_child(child)
			child.queue_free()
	add_enemies(room, key, killed)


## The marker's kind: its name without the number on the end ("WalkerSoldier2" is a WalkerSoldier).
static func _kind(marker_name: String) -> String:
	var end: int = marker_name.length()
	while end > 0 and marker_name[end - 1].is_valid_int():
		end -= 1
	return marker_name.substr(0, end)
