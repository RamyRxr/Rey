extends "res://tests/game_test.gd"
## The save point, thorns, dying and coming back, and the wall slide and wall jump. (No room has
## thorns now: the test lays a few on the Farmlands East's path, as the grids' "^" would.)

const SQUARE: String = "village_square"
const FIELD: String = "farmlands_east"
const SECRET: String = "secret_room"
const SAFE_GROUND: Vector2 = Vector2(1560.0, 912.0)   ## On the Farmlands East's path, between two bushes...
const THORN_CELLS: Array[Vector2i] = [Vector2i(35, 18), Vector2i(36, 18), Vector2i(37, 18)]   ## ...thorns on it (tiles)...
const THORNS: Vector2 = Vector2(36.5 * TILE, 760.0)   ## ...and over them, in the air, no bush between.
const BY_THE_WALL: Vector2 = Vector2(1800.0, 300.0)   ## In the air, by the Secret Room's east wall.
const DROP: float = 40.0                              ## Rey is put this far (px) over where he stands.
const HAZARD_KIND: String = "hazard"                  ## The thorns' tile kind (room_builder.gd's "^").
const COMING_BACK: int = 160                          ## Frames to fade, come back and fade in.


func run() -> void:
	main.call("_enter", SQUARE, false)
	var save: Node2D = room(SQUARE).get_node("Markers/SavePoint") as Node2D
	place(save.global_position)
	await frames(10)
	check(str(game.get("respawn_room")) == SQUARE, "touching the save point makes it where he comes back")
	await _thorns()
	await _dying()
	await _wall_jump()


func _thorns() -> void:
	go(FIELD, SAFE_GROUND - Vector2(0.0, DROP))
	_lay_thorns(FIELD)
	await frames(35)
	var health: int = rey.health.health
	put(FIELD, THORNS)
	await frames(60)
	check(rey.health.health == health - 1, "thorns take a mask (%d -> %d)" % [health, rey.health.health])
	check(current() == FIELD and spot(FIELD).distance_to(SAFE_GROUND) < 200.0,
			"...and put him back on the ground he stood on (%s, at %s)" % [current(), spot(FIELD).round()])


func _dying() -> void:
	await frames(int(rey.invincible_time * 60.0))   # Until he can be hurt again.
	rey.health.take_damage(rey.health.health - 1)
	put(FIELD, THORNS)
	await frames(60)
	check(state() == &"Death", "thorns with 1 mask left kill him (%s)" % state())
	await frames(COMING_BACK)
	check(current() == SQUARE and rey.health.is_full(), "he comes back at the save point, healed (%s, health %d)"
			% [current(), rey.health.health])


func _wall_jump() -> void:
	game.set("has_wall_jump", true)
	go(SECRET, BY_THE_WALL)
	Input.action_press("move_right")
	var has_slid: bool = false
	var slide_speed: float = 0.0
	for _frame: int in 45:
		await frames(1)
		if state() == &"WallSlide":
			has_slid = true
			slide_speed = rey.velocity.y
	Input.action_release("move_right")
	check(has_slid and is_equal_approx(slide_speed, rey.wall_slide_speed),
			"pressing into a wall in the air, he slides down it at %d px/s" % slide_speed)
	await tap("jump", 4)
	await frames(6)
	check(rey.velocity.x < 0.0 and state() == &"Jump", "jump kicks him off it, away and up (%s, %s)" % [rey.velocity.round(), state()])


## Lays thorns in the room's terrain at THORN_CELLS: the tile whose kind is the thorns'.
func _lay_thorns(key: String) -> void:
	var terrain: TileMapLayer = room(key).get_node("Terrain") as TileMapLayer
	var source_id: int = terrain.tile_set.get_source_id(0)
	var source: TileSetAtlasSource = terrain.tile_set.get_source(source_id) as TileSetAtlasSource
	for index: int in source.get_tiles_count():
		var coords: Vector2i = source.get_tile_id(index)
		if str(source.get_tile_data(coords, 0).get_custom_data("kind")) == HAZARD_KIND:
			for cell: Vector2i in THORN_CELLS:
				terrain.set_cell(cell, source_id, coords)
			return
	check(false, "the rooms' tiles have thorns (a tile of kind %s)" % HAZARD_KIND)
