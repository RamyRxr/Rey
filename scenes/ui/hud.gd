class_name Hud
extends Control
## The HUD, top left: the Blue Dagger's charge in a round vessel, whose glass fills with its light as
## Rey hits and empties as he heals (a line across it at each heal's worth; the last is its top), the
## whole vessel glowing when it is full; beside it his masks of health as gems, which crack, break and go dark as
## he loses them; and under them his two throwing daggers, glowing in his hand and dark while out.
## Its pictures are cut by blender/build_hud.py at twice their size here, so they stay sharp on
## screens bigger than 1080p (filtered by how big the screen shows them: Sharpness). Shows the
## Player it is given (watch()).

const VESSEL_EMPTY: Texture2D = preload("res://assets/art/ui/vessel_empty.png")
const VESSEL_LIGHT: Texture2D = preload("res://assets/art/ui/vessel_light.png")   ## Just the glass's light, in place.
const VESSEL_FULL: Texture2D = preload("res://assets/art/ui/vessel_full.png")
const GEM_FULL: Texture2D = preload("res://assets/art/ui/gem_full.png")
const GEM_CRACKING: Texture2D = preload("res://assets/art/ui/gem_cracking.png")
const GEM_BREAKING: Texture2D = preload("res://assets/art/ui/gem_breaking.png")
const GEM_EMPTY: Texture2D = preload("res://assets/art/ui/gem_empty.png")
const DAGGER_GLOWING: Texture2D = preload("res://assets/art/ui/dagger_glowing.png")
const DAGGER_GONE: Texture2D = preload("res://assets/art/ui/dagger_gone.png")
const SHOWN: float = 0.5                         ## The pictures are drawn at this share of their size.
const MARGIN: Vector2 = Vector2(36.0, 28.0)      ## The vessel's top left (px).
const GEMS_AT: Vector2 = Vector2(128.0, 4.0)     ## The first gem's top left, from the vessel's (px).
const GEM_GAP: float = 2.0                       ## Between the gems (px).
const DAGGERS_BELOW: float = 2.0                 ## The daggers' tops, below the gems' bottoms (px).
const CRACK_TIME: float = 0.12   ## A lost gem shows cracking this long (s)...
const BREAK_TIME: float = 0.18   ## ...then breaking this long, then dark.
const HEAL_MARK: Color = Color(0.9, 0.97, 1.0, 0.8)    ## A line across the glass for each heal: lit...
const HEAL_MARK_DIM: Color = Color(0.03, 0.05, 0.08, 0.6)   ## ...or not yet.
const LINE_WIDTH: float = 2.0    ## The heal lines (px).
const LINE_INSET: float = 6.0    ## They stop this far inside the glass's edge (px of the pictures).

var _health: int = 0
var _max_health: int = 0
var _charge: int = 0
var _max_charge: int = 1
var _heal_cost: int = 1
var _daggers_in_hand: int = 0
var _daggers: int = 0
var _time: float = 0.0                            ## The HUD's own clock (s).
var _lost_at: PackedFloat64Array = PackedFloat64Array()   ## When each gem was lost (s), or -INF.
var _glass: Rect2 = Rect2()                       ## The vessel's glass, in its pictures (px).


func _ready() -> void:
	_glass = Rect2(VESSEL_LIGHT.get_image().get_used_rect())


func _process(delta: float) -> void:
	texture_filter = Sharpness.filter_for(SHOWN, get_viewport())
	var was_breaking: bool = _is_breaking()
	_time += delta
	if was_breaking:
		queue_redraw()


func watch(player: Player) -> void:
	player.health.health_changed.connect(_on_health)
	player.charge_changed.connect(_on_charge)
	_heal_cost = maxi(1, player.heal_cost)
	player.daggers.daggers_changed.connect(_on_daggers)
	_on_daggers(player.daggers.in_hand(), DaggerThrower.COUNT)
	_on_health(player.health.health, player.health.max_health)
	_on_charge(player.charge, player.charge_max)


## The vessel's glass, in its pictures (px).
func glass() -> Rect2:
	return _glass


## How much of the glass the charge's light fills, 0 to 1.
func light_share() -> float:
	return clampf(float(_charge) / float(_max_charge), 0.0, 1.0)


## The vessel as drawn: empty, with the light filling its glass, or glowing full.
func vessel_picture() -> Texture2D:
	return VESSEL_FULL if _charge >= _max_charge else VESSEL_EMPTY


func gem_picture(index: int) -> Texture2D:
	if index < _health:
		return GEM_FULL
	if index >= _lost_at.size():
		return GEM_EMPTY
	var since_lost: float = _time - _lost_at[index]
	if since_lost < CRACK_TIME:
		return GEM_CRACKING
	return GEM_BREAKING if since_lost < CRACK_TIME + BREAK_TIME else GEM_EMPTY


func dagger_picture(index: int) -> Texture2D:
	return DAGGER_GLOWING if index < _daggers_in_hand else DAGGER_GONE


func _on_health(current: int, maximum: int) -> void:
	var known: int = _lost_at.size()
	_lost_at.resize(maximum)
	for index: int in range(known, maximum):   # New gems were never lost.
		_lost_at[index] = -INF
	for index: int in range(current, mini(_health, maximum)):
		_lost_at[index] = _time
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


func _is_breaking() -> bool:
	for index: int in range(_health, _max_health):
		if _time - _lost_at[index] < CRACK_TIME + BREAK_TIME:
			return true
	return false


func _draw() -> void:
	_draw_vessel(MARGIN)
	var gems: Vector2 = MARGIN + GEMS_AT
	var gem_size: Vector2 = GEM_FULL.get_size() * SHOWN
	var dagger_size: Vector2 = DAGGER_GLOWING.get_size() * SHOWN
	for index: int in _max_health:
		_draw_picture(gem_picture(index), gems + Vector2(index * (gem_size.x + GEM_GAP), 0.0))
	for index: int in _daggers:   # Each under a gem, from the first.
		var under: Vector2 = gems + Vector2(index * (gem_size.x + GEM_GAP), gem_size.y + DAGGERS_BELOW)
		_draw_picture(dagger_picture(index), under + Vector2((gem_size.x - dagger_size.x) * 0.5, 0.0))


func _draw_picture(picture: Texture2D, corner: Vector2) -> void:
	draw_texture_rect(picture, Rect2(corner, picture.get_size() * SHOWN), false)


func _draw_vessel(corner: Vector2) -> void:
	_draw_picture(vessel_picture(), corner)
	var share: float = light_share()
	if share > 0.0 and share < 1.0:   # The light, cut level across the glass at the charge's height.
		var lit: Rect2 = Rect2(_glass.position.x, _glass.end.y - _glass.size.y * share, _glass.size.x, _glass.size.y * share)
		draw_texture_rect_region(VESSEL_LIGHT, Rect2(corner + lit.position * SHOWN, lit.size * SHOWN), lit)
	var radius: float = _glass.size.x * 0.5
	for mark: int in range(1, floori(float(_max_charge) / float(_heal_cost)) + 1):   # A line per heal it pays for.
		var y: float = _glass.end.y - float(mark * _heal_cost) / float(_max_charge) * _glass.size.y
		var dy: float = y - _glass.get_center().y
		var half: float = sqrt(maxf(0.0, radius * radius - dy * dy)) - LINE_INSET
		if half <= 0.0:
			continue
		var color: Color = HEAL_MARK if _charge >= mark * _heal_cost else HEAL_MARK_DIM
		var left: Vector2 = corner + Vector2(_glass.get_center().x - half, y) * SHOWN
		draw_line(left, left + Vector2(half * 2.0 * SHOWN, 0.0), color, LINE_WIDTH)
