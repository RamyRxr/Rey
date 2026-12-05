class_name Hud
extends Control
## The HUD: Rey's masks of health along the top left, and beside them the Blue Dagger's charge, a
## round vessel that fills as he hits and empties as he heals. Shows the Player it is given (watch()).

const MASK_SIZE: Vector2 = Vector2(34.0, 42.0)
const MASK_GAP: float = 12.0
const VESSEL_RADIUS: float = 46.0
const MARGIN: Vector2 = Vector2(48.0, 40.0)
const FULL: Color = Color("#f2ead6")
const EMPTY: Color = Color(0.95, 0.92, 0.84, 0.18)
const EDGE: Color = Color("#1b2029")
const CHARGE: Color = Color("#6fd3ff")
const CHARGE_EMPTY: Color = Color(0.1, 0.16, 0.22, 0.7)
const HEAL_MARK: Color = Color(0.9, 0.97, 1.0, 0.8)
const DAGGER_SIZE: Vector2 = Vector2(12.0, 34.0)   ## A throwing dagger's mark, under the masks...
const DAGGER_SHAPE: PackedVector2Array = [Vector2(0.5, 0.0), Vector2(1.0, 0.65), Vector2(0.5, 1.0), Vector2(0.0, 0.65)]   ## ...its corners, as shares of its size.
const LINE_WIDTH: float = 2.0   ## The heal marks, and the daggers' edges (px).
const DAGGER_GAP: float = 10.0
const DAGGER_DROP: float = 14.0   ## Below the masks (px).

var _health: int = 0
var _max_health: int = 0
var _charge: int = 0
var _max_charge: int = 1
var _heal_cost: int = 1
var _daggers_in_hand: int = 0
var _daggers: int = 0


func watch(player: Player) -> void:
	player.health.health_changed.connect(_on_health)
	player.charge_changed.connect(_on_charge)
	_heal_cost = player.heal_cost
	player.daggers.daggers_changed.connect(_on_daggers)
	_on_daggers(player.daggers.in_hand(), DaggerThrower.COUNT)
	_on_health(player.health.health, player.health.max_health)
	_on_charge(player.charge, player.charge_max)


func _on_health(current: int, maximum: int) -> void:
	_health = current
	_max_health = maximum
	queue_redraw()


func _on_daggers(in_hand: int, total: int) -> void:
	_daggers_in_hand = in_hand
	_daggers = total
	queue_redraw()


func _on_charge(current: int, maximum: int) -> void:
	_charge = current
	_max_charge = maxi(1, maximum)
	queue_redraw()


func _draw() -> void:
	var vessel: Vector2 = MARGIN + Vector2(VESSEL_RADIUS, VESSEL_RADIUS)
	_draw_vessel(vessel)
	var start: Vector2 = Vector2(vessel.x + VESSEL_RADIUS + MASK_GAP * 2.0, MARGIN.y + VESSEL_RADIUS - MASK_SIZE.y)
	for index: int in _max_health:
		_draw_mask(start + Vector2(index * (MASK_SIZE.x + MASK_GAP), 0.0), index < _health)
	for index: int in _daggers:   # The throwing daggers he has in hand, bright; those out, faint.
		var corner: Vector2 = start + Vector2(index * (DAGGER_SIZE.x + DAGGER_GAP), MASK_SIZE.y + DAGGER_DROP)
		_draw_dagger(corner, index < _daggers_in_hand)


func _draw_vessel(centre: Vector2) -> void:
	draw_circle(centre, VESSEL_RADIUS + 4.0, EDGE)
	draw_circle(centre, VESSEL_RADIUS, CHARGE_EMPTY)
	var share: float = float(_charge) / float(_max_charge)
	var level: float = centre.y + VESSEL_RADIUS - share * VESSEL_RADIUS * 2.0
	var points: PackedVector2Array = PackedVector2Array()
	for step: int in 33:
		var angle: float = TAU * float(step) / 32.0
		var point: Vector2 = centre + Vector2.from_angle(angle) * VESSEL_RADIUS
		points.append(Vector2(point.x, maxf(point.y, level)))
	if share > 0.0:
		draw_colored_polygon(points, CHARGE)
	for mark: int in range(1, floori(float(_max_charge) / float(_heal_cost)) + 1):   # A line per heal it pays for.
		var y: float = centre.y + VESSEL_RADIUS - float(mark * _heal_cost) / float(_max_charge) * VESSEL_RADIUS * 2.0
		var half: float = sqrt(maxf(0.0, VESSEL_RADIUS * VESSEL_RADIUS - (y - centre.y) * (y - centre.y)))
		var color: Color = HEAL_MARK if _charge >= mark * _heal_cost else EDGE
		draw_line(Vector2(centre.x - half, y), Vector2(centre.x + half, y), color, LINE_WIDTH)


func _draw_dagger(corner: Vector2, is_in_hand: bool) -> void:
	var blade: PackedVector2Array = PackedVector2Array()
	for share: Vector2 in DAGGER_SHAPE:
		blade.append(corner + share * DAGGER_SIZE)
	draw_colored_polygon(blade, CHARGE if is_in_hand else EMPTY)
	draw_polyline(blade + PackedVector2Array([blade[0]]), EDGE, LINE_WIDTH)


func _draw_mask(corner: Vector2, is_full: bool) -> void:
	var w: float = MASK_SIZE.x
	var h: float = MASK_SIZE.y
	var shape: PackedVector2Array = PackedVector2Array([corner + Vector2(w * 0.5, 0.0), corner + Vector2(w, h * 0.3),
			corner + Vector2(w * 0.85, h), corner + Vector2(w * 0.15, h), corner + Vector2(0.0, h * 0.3)])
	draw_colored_polygon(shape, FULL if is_full else EMPTY)
	draw_polyline(shape + PackedVector2Array([shape[0]]), EDGE, 3.0)
