extends "res://tests/game_test.gd"
## The walls of fire round Kobo's fight stand on the floor: none of their flames is drawn over the
## earth below it (half of each used to be).

const HOUSE: String = "main_house"
const CLOSE: Vector2 = Vector2(1050.0, 900.0)
const WALLS: int = 2


func run() -> void:
	go(HOUSE, CLOSE)
	await frames(30)
	var kobo: Kobo = find_in(HOUSE, func(node: Node) -> bool: return node is Kobo) as Kobo
	var fires: Array[Node] = (kobo.get("_arena") as Node).find_children("*", "ColorRect", true, false)
	check(fires.size() == WALLS, "a wall of fire at each side of the courtyard (%d)" % fires.size())
	var lowest: float = -INF
	for fire: ColorRect in fires:
		lowest = maxf(lowest, fire.get_global_rect().end.y)
	check(absf(lowest - (kobo.get("_start") as Vector2).y) < 1.0,
			"their flames stand on the floor, none below it (%d px, floor %d px)" % [lowest, (kobo.get("_start") as Vector2).y])
