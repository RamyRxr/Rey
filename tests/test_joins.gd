extends "res://tests/game_test.gd"
## The outdoor rooms' paintings run on across every join. Two pictures meet at each, one lighter or
## bluer than the other, and the line where they met showed, down through the ground. Now at each
## join the two front layers' touching columns are the same colour (where both are solid), and so is
## their ground, a strip of it either side, under the path: each side is tinted toward the other near
## the join, and the two are blended right at it. Between Rey's Home and Village Lane, the Home's bush
## also carries on into the Lane, over the start of the Lane's bank, which was cut off straight with
## a block of bushes on it. Every one of these paintings also keeps its colours on its soft edges, as
## painted: they were darkened, the more see-through the darker, so each outline had a dark rim.

const ROOMS: Array[String] = ["reys_home", "village_lane", "village_square", "farmlands", "farmlands_east",
		"main_house"]                              ## The outdoor rooms, west to east.
const TOUCH_DIFF: float = 0.012                   ## Touching columns differ by at most this on average (colours 0 to 1)...
const GROUND_ROWS: Vector2i = Vector2i(930, 1104) ## ...and the ground under the path (px from the eastern room's top),
const STRIP: int = 48                             ## a strip this wide either side,
const GROUND_DIFF: float = 0.012                  ## by at most this in any colour.
const EDGE_STRIDE: int = 4                        ## Soft edges: every this many px across and down are looked at,
const FAINT_EDGE: Vector2 = Vector2(0.05, 0.25)   ## where a pixel this see-through (alpha) is a faint edge
const STRONG_EDGE: Vector2 = Vector2(0.75, 0.95)  ## and one this opaque a strong edge.
const EDGE_LIGHT: float = 0.6                     ## Faint edges are at least this light, as a share of strong ones.


func run() -> void:
	for key: String in ROOMS:
		main.call("_room", key)   # Loaded, not entered: only their paintings are looked at.
	for index: int in range(ROOMS.size() - 1):
		_check_join(ROOMS[index], ROOMS[index + 1])
	for key: String in ROOMS:
		_check_edges(key)


func _check_join(west: String, east: String) -> void:
	var left: Image = painting(west)
	var right: Image = painting(east)
	if left == null or right == null:
		check(false, "%s and %s have paintings in front" % [west, east])
		return
	var offset: int = roundi(room(west).global_position.y - room(east).global_position.y)   # East row = west row + offset.
	var touch: float = _touching_difference(left, right, offset)
	var ground: float = _ground_difference(left, right, offset)
	check(touch <= TOUCH_DIFF and ground <= GROUND_DIFF,
			"%s runs on into %s with no line (touching columns differ by %.3f, the ground by %.3f)"
			% [west, east, touch, ground])


## The painting's faint edges are about as light as its strong ones, on average: darkened, they were
## a fifth as light.
func _check_edges(key: String) -> void:
	var image: Image = painting(key)
	if image == null:
		check(false, "%s has a painting in front" % key)
		return
	var faint: Vector2 = Vector2.ZERO    # Lightness summed, pixels counted.
	var strong: Vector2 = Vector2.ZERO
	for row: int in range(0, image.get_height(), EDGE_STRIDE):
		for column: int in range(0, image.get_width(), EDGE_STRIDE):
			var pixel: Color = image.get_pixel(column, row)
			if pixel.a > FAINT_EDGE.x and pixel.a < FAINT_EDGE.y:
				faint += Vector2(pixel.get_luminance(), 1.0)
			elif pixel.a > STRONG_EDGE.x and pixel.a < STRONG_EDGE.y:
				strong += Vector2(pixel.get_luminance(), 1.0)
	var strong_light: float = strong.x / maxf(strong.y, 1.0)
	var share: float = (faint.x / maxf(faint.y, 1.0)) / maxf(strong_light, 1.0e-4)
	check(faint.y > 0.0 and strong.y > 0.0 and share >= EDGE_LIGHT,
			"%s's painting keeps its colours on its soft edges (faint edges %.2f as light as strong ones)"
			% [key, share])


## How much the west painting's last column and the east one's first differ, on average over the rows
## where both are solid (colours 0 to 1; 1 if there are none).
func _touching_difference(left: Image, right: Image, offset: int) -> float:
	var total: float = 0.0
	var count: int = 0
	for row: int in range(maxi(0, offset), mini(right.get_height(), left.get_height() + offset)):
		var west: Color = left.get_pixel(left.get_width() - 1, row - offset)
		var east: Color = right.get_pixel(0, row)
		if west.a > SOLID_ALPHA and east.a > SOLID_ALPHA:
			total += (absf(west.r - east.r) + absf(west.g - east.g) + absf(west.b - east.b)) / 3.0
			count += 1
	return total / count if count > 0 else 1.0


## The largest difference in any colour between the two paintings' ground: a STRIP px wide strip either
## side of the join, under the path.
func _ground_difference(left: Image, right: Image, offset: int) -> float:
	var height: int = GROUND_ROWS.y - GROUND_ROWS.x
	var west: Color = _mean(left, Rect2i(left.get_width() - STRIP, GROUND_ROWS.x - offset, STRIP, height))
	var east: Color = _mean(right, Rect2i(0, GROUND_ROWS.x, STRIP, height))
	return maxf(absf(west.r - east.r), maxf(absf(west.g - east.g), absf(west.b - east.b)))


## The average colour of a stretch of a painting (px).
func _mean(image: Image, area: Rect2i) -> Color:
	var sum: Vector3 = Vector3.ZERO
	for row: int in range(area.position.y, area.end.y):
		for column: int in range(area.position.x, area.end.x):
			var pixel: Color = image.get_pixel(column, row)
			sum += Vector3(pixel.r, pixel.g, pixel.b)
	var count: float = float(maxi(area.get_area(), 1))
	return Color(sum.x / count, sum.y / count, sum.z / count)
