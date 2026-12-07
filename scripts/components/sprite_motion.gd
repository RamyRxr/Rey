class_name SpriteMotion
extends Node2D
## Gives frame-by-frame art the in-between motion its few drawings lack, at the game's full frame
## rate. The drawing (a child AnimatedSprite2D) sits in this node, which squashes and stretches it
## on springs, pivoting on the feet at its origin: it breathes while still, leans into its speed,
## stretches with its speed in the air and tilts with it, squashes on landing, and shrinks for a
## moment as it turns round. It can also leave a faint ghost of the drawing as it was, fading at
## once, so a snap from one pose to the next reads as movement, or a trail of them (a dash).
## Its owner calls update() every frame and the one-off moves (land, takeoff, turn, ghost) as they
## happen.

const SILHOUETTE: Shader = preload("res://assets/shaders/silhouette.gdshader")

## A push of this speed per share, times the spring's speed (the square root of its stiffness),
## squashes it by about that share at its deepest (damping takes the rest).
const PUSH_PER_SHARE: float = 1.7
const LONGEST_STEP: float = 1.0 / 30.0   ## A slower frame moves the springs this far only (stays steady)...
const SHAPE_RANGE: Vector2 = Vector2(0.5, 1.5)   ## ...and its shape stays within this share of its size.

@export_group("Springs")
@export var stiffness: float = 320.0       ## How hard its shape springs back...
@export var damping: float = 16.0          ## ...and how fast the wobble dies away.
@export var tilt_ease: float = 12.0        ## How fast it leans and tilts (per second).
@export_group("Moving")
@export var breath_depth: float = 0.018    ## Still, it breathes in and out by this share of its height...
@export var breath_seconds: float = 2.6    ## ...once every this long.
@export var lean_degrees: float = 4.0      ## On the ground at top speed it leans this far forward.
@export var air_tilt_degrees: float = 6.0  ## In the air at top speed across, it tilts this far.
@export var stretch_per_speed: float = 0.00006   ## In the air it stretches this share per px/s up or down...
@export var most_stretch: float = 0.08     ## ...up to this share.
@export var turn_width: float = 0.55       ## Turning round, it is this narrow for a moment.
@export_group("Ghosts")
@export var ghost_alpha: float = 0.35      ## A ghost starts this see-through...
@export var ghost_seconds: float = 0.1     ## ...and fades out in this long.
@export var trail_every: float = 0.03      ## A trail leaves a ghost this often (s)...
@export var trail_glow: Color = Color(0, 0, 0, 0)   ## ...as a glowing shape of this colour (if set)...
@export var trail_alpha: float = 0.5       ## ...this see-through...
@export var trail_seconds: float = 0.18    ## ...fading out in this long.

var sprite: AnimatedSprite2D
var character: Node2D   ## Who it belongs to: its ghosts are left behind it, beside it in the world.
var _shape: Vector2 = Vector2.ONE
var _shape_speed: Vector2 = Vector2.ZERO
var _time: float = 0.0
var _since_ghost: float = 0.0
var _glow: ShaderMaterial


## Puts the drawing in this node, placed as its frames say (scripts/tools/sprite_builder.gd): its feet
## at this node's origin, and shrunk to its size in the game. owner is the character it belongs to.
func hold(drawing: AnimatedSprite2D, owner_character: Node2D) -> void:
	sprite = drawing
	character = owner_character
	if drawing.sprite_frames != null:
		drawing.offset = drawing.sprite_frames.get_meta(&"offset", Vector2.ZERO) as Vector2
		drawing.scale = Vector2.ONE * float(drawing.sprite_frames.get_meta(&"scale", 1.0))
	add_child(drawing)


## Moves its shape and tilt for this frame: velocity and top_speed (px/s) say how fast it goes;
## grounded (else in the air or flying), breathing (standing still), leaning (may lean or tilt). The
## drawing is filtered by how big the screen shows it (Sharpness).
func update(delta: float, velocity: Vector2, top_speed: float, is_grounded: bool,
		is_breathing: bool, is_leaning: bool = true) -> void:
	sprite.texture_filter = Sharpness.filter_for(sprite.scale.x, get_viewport())
	delta = minf(delta, LONGEST_STEP)
	_time += delta
	_since_ghost += delta
	var target: Vector2 = Vector2.ONE
	if is_breathing:
		var breath: float = breath_depth * sin(TAU * _time / breath_seconds)
		target += Vector2(-breath * 0.5, breath)
	elif not is_grounded and is_leaning:
		var stretch: float = minf(absf(velocity.y) * stretch_per_speed, most_stretch)
		target += Vector2(-stretch * 0.6, stretch)
	var pull: Vector2 = (target - _shape) * stiffness - _shape_speed * damping
	_shape_speed += pull * delta
	_shape = (_shape + _shape_speed * delta).clampf(SHAPE_RANGE.x, SHAPE_RANGE.y)
	scale = _shape
	var share: float = clampf(velocity.x / maxf(top_speed, 1.0), -1.0, 1.0) if is_leaning else 0.0
	var degrees: float = lean_degrees if is_grounded else air_tilt_degrees
	rotation = lerp_angle(rotation, deg_to_rad(degrees * share), 1.0 - exp(-tilt_ease * delta))


## A springy squash (landing, being hit): wider and shorter, by about share of its height at most.
func squash(share: float) -> void:
	_shape_speed += Vector2(share, -share) * sqrt(stiffness) * PUSH_PER_SHARE


## A springy stretch (pushing off, a bounce): taller and thinner, by about share of its height.
func stretch(share: float) -> void:
	squash(-share)


## Turning round: narrow for a moment, springing back to full width.
func turn() -> void:
	_shape.x = minf(_shape.x, turn_width)


## Back to its plain shape, upright (coming back after dying).
func settle() -> void:
	_shape = Vector2.ONE
	_shape_speed = Vector2.ZERO
	scale = Vector2.ONE
	rotation = 0.0


## Leaves a faint copy of the drawing as it is now (as see-through as alpha; drawn with glow, a
## glowing shape), fading out where it stands, behind its character.
func ghost(alpha: float = -1.0, glow: ShaderMaterial = null, seconds: float = -1.0) -> void:
	if sprite == null or sprite.sprite_frames == null or character == null or not is_inside_tree():
		return
	var world: Node = character.get_parent()
	if world == null:
		return
	var texture: Texture2D = sprite.sprite_frames.get_frame_texture(sprite.animation, sprite.frame)
	if texture == null:
		return
	_since_ghost = 0.0
	var copy: Sprite2D = Sprite2D.new()
	copy.texture = texture
	copy.offset = sprite.offset
	copy.flip_h = sprite.flip_h
	copy.texture_filter = sprite.texture_filter   # As sharp as the drawing (Sharpness).
	var start_alpha: float = ghost_alpha if alpha < 0.0 else alpha
	var tint: Color = sprite.self_modulate * modulate   # With a flash or tint on the drawing's holder.
	copy.modulate = Color(tint, start_alpha * character.modulate.a)
	copy.material = glow
	world.add_child(copy)
	world.move_child(copy, character.get_index())   # Drawn just before its character: behind it.
	copy.global_transform = sprite.global_transform
	var fade: Tween = copy.create_tween()
	fade.tween_property(copy, "modulate:a", 0.0, ghost_seconds if seconds < 0.0 else seconds)
	fade.tween_callback(copy.queue_free)


## While on, leaves a ghost every trail_every seconds.
func trail(is_on: bool) -> void:
	if not is_on or _since_ghost < trail_every:
		return
	if _glow == null and trail_glow.a > 0.0:
		_glow = ShaderMaterial.new()
		_glow.shader = SILHOUETTE
		_glow.set_shader_parameter(&"tint", Color(trail_glow, 1.0))
		_glow.set_shader_parameter(&"strength", trail_glow.a)
	ghost(trail_alpha, _glow, trail_seconds)
