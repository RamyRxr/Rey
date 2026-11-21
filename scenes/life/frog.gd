extends Node2D
## A frog sitting by the water (its feet at the node's origin). It puffs its throat now and then
## and hops away when Rey comes close; landing in water, it dives and comes back up later.

enum State { SITTING, HOPPING, UNDER }

const HOP_TIME: float = 0.45
const HOP_DISTANCE: float = 110.0
const HOP_HEIGHT: float = 46.0
const CROAK_WAIT: Vector2 = Vector2(2.0, 5.0)  ## Seconds between throat puffs (min, max).
const BODY_COLOR: Color = Color("#141a12")
const THROAT_PUFF: float = 1.35        ## How much the throat swells when it croaks.
const PUFF_TIMES: Vector2 = Vector2(0.18, 0.25)  ## Seconds to swell, then to shrink back.
const DIVE_SPLASH: float = 0.6         ## Strength of the splash when it dives.
const SURFACE_FADE: float = 0.8        ## Seconds to fade back in when it climbs out.

@export var scare_distance: float = 160.0
@export var surface_after: float = 12.0  ## Seconds under water before it climbs back out.

var _state: State = State.SITTING
var _home: Vector2 = Vector2.ZERO
var _timer: float = 0.0
var _throat: Node2D


func _ready() -> void:
	_home = position
	_build()
	_timer = randf_range(CROAK_WAIT.x, CROAK_WAIT.y)


func _process(delta: float) -> void:
	_timer -= delta
	match _state:
		State.SITTING:
			_sit()
		State.UNDER:
			var home: Vector2 = (get_parent() as Node2D).to_global(_home)
			if _timer <= 0.0 and InkShapes.nearest_player(get_tree(), home)["distance"] > scare_distance * 2.0:
				_surface()
		State.HOPPING:
			pass


func _sit() -> void:
	var nearest: Dictionary = InkShapes.nearest_player(get_tree(), global_position)
	if nearest["distance"] < scare_distance:
		_hop_away(nearest["player"] as Node2D)
		return
	if _timer > 0.0:
		return
	_timer = randf_range(CROAK_WAIT.x, CROAK_WAIT.y)
	var tween: Tween = _throat.create_tween()
	tween.tween_property(_throat, "scale", Vector2.ONE * THROAT_PUFF, PUFF_TIMES.x)
	tween.tween_property(_throat, "scale", Vector2.ONE, PUFF_TIMES.y)


func _hop_away(player: Node2D) -> void:
	_state = State.HOPPING
	var away: float = 1.0 if player == null or player.global_position.x < global_position.x else -1.0
	scale.x = away
	var parent_node: Node2D = get_parent() as Node2D
	var start: Vector2 = position
	var landing: Vector2 = start + Vector2(HOP_DISTANCE * away, 0.0)
	var water: WaterSurface = _water_at(parent_node.to_global(landing))
	if water != null:
		var surface: Vector2 = Vector2(parent_node.to_global(landing).x, water.surface_y())
		landing.y = parent_node.to_local(surface).y
	var tween: Tween = create_tween()
	tween.tween_method(_hop_step.bind(start, landing), 0.0, 1.0, HOP_TIME)
	tween.tween_callback(_land.bind(water))


func _hop_step(t: float, start: Vector2, landing: Vector2) -> void:
	position = start.lerp(landing, t) + Vector2(0.0, -4.0 * HOP_HEIGHT * t * (1.0 - t))


func _land(water: WaterSurface) -> void:
	if water == null:
		_state = State.SITTING
		_timer = randf_range(CROAK_WAIT.x, CROAK_WAIT.y)
		return
	water.splash(water.to_local(global_position).x, DIVE_SPLASH)
	visible = false
	_state = State.UNDER
	_timer = surface_after


func _surface() -> void:
	position = _home
	modulate.a = 0.0
	visible = true
	create_tween().tween_property(self, "modulate:a", 1.0, SURFACE_FADE)
	_state = State.SITTING
	_timer = randf_range(CROAK_WAIT.x, CROAK_WAIT.y)


func _water_at(point: Vector2) -> WaterSurface:
	for node: Node in get_tree().get_nodes_in_group("water"):
		var water: WaterSurface = node as WaterSurface
		if water != null and water.covers(point.x):
			return water
	return null


func _build() -> void:
	var haunch: PackedVector2Array = InkShapes.ellipse(Vector2(-8.0, -4.5), Vector2(6.5, 4.5), 14)
	InkShapes.fill(self, haunch, BODY_COLOR)
	var body: PackedVector2Array = PackedVector2Array([Vector2(-13, 0), Vector2(-14, -6), Vector2(-10, -12),
			Vector2(-2, -15), Vector2(6, -14), Vector2(12, -10), Vector2(14, -5), Vector2(13, 0)])
	InkShapes.fill(self, body, BODY_COLOR)
	InkShapes.top_rim(self, body)
	_throat = Node2D.new()
	_throat.position = Vector2(10.0, -5.0)
	add_child(_throat)
	InkShapes.fill(_throat, InkShapes.ellipse(Vector2.ZERO, Vector2(4.0, 3.0), 12), Color("#2a2a1c"))
	for eye: Vector2 in [Vector2(9.0, -14.0), Vector2(4.5, -15.5)]:
		var bump: PackedVector2Array = InkShapes.ellipse(eye, Vector2(3.2, 3.0), 12)
		InkShapes.fill(self, bump, BODY_COLOR)
		InkShapes.top_rim(self, bump)
		InkShapes.fill(self, InkShapes.ellipse(eye + Vector2(0.6, -0.4), Vector2(1.0, 1.0), 8), InkShapes.RIM)
	InkShapes.line(self, PackedVector2Array([Vector2(8, -6), Vector2(10, 0)]), BODY_COLOR, 2.2)
