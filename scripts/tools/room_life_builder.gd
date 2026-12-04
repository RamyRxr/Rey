extends RefCounted
## Builds the moving parts of a room's art from the extras in its layers.json: swaying plants and
## turning sails (props), soft lights and light shafts, chimney smoke, motes, falling leaves and
## mist (emitters), water, animals and passing flocks. scripts/tools/room_builder.gd calls add_to()
## for each room with art, after its layers. blender/rey_art/home_layers.py writes the extras.
##
## Positions in layers.json are tiles (y down) in each layer's own space.

const TILE_SIZE: float = 48.0
const SWAY_SHADER: Shader = preload("res://assets/shaders/wind_sway.gdshader")
const BEAM_SHADER: Shader = preload("res://assets/shaders/light_beam.gdshader")
const SPINNER: Script = preload("res://scripts/components/spinner.gd")
const FLICKER: Script = preload("res://scripts/components/light_flicker.gd")
const MIST: Script = preload("res://scripts/components/mist_drift.gd")
const WATER: Script = preload("res://scripts/components/water_surface.gd")
const LIFE_SCENES: Dictionary = {
	"bird": "res://scenes/life/bird.tscn",
	"frog": "res://scenes/life/frog.tscn",
	"butterfly": "res://scenes/life/butterfly.tscn",
}
const PAINTED_BUILDER: GDScript = preload("res://scripts/tools/painted_layer_builder.gd")
const PIECE_MOTIONS: PackedStringArray = ["pendulum", "bob", "flicker"]
const FLOCK_SCENE: String = "res://scenes/life/flock.tscn"
const FRONT_PROPS_Z: int = 29  ## In front of Rey (z 0), behind the foreground layers (30 and up).
const WATER_Z: int = 1         ## Just in front of Rey, so he wades in it.
const LIFE_Z: int = -1         ## Just behind Rey.
const GLOW_SIZE: int = 256     ## Size of the soft round texture lights, smoke and mist use.
const BEAM_SIZE: int = 64
const SMOKE_COLOR: Color = Color(0.78, 0.74, 0.68)  ## Defaults when layers.json gives no colour.
const MOTE_COLOR: Color = Color(1.0, 0.8, 0.5)
const MIST_COLOR: Color = Color(0.95, 0.82, 0.62)
const MIST_ALPHA: float = 0.13
const BEAM_PHASE_STEP: float = 1.7  ## Offsets each light shaft's breathing from the last.
## Particle settings per effect. Ranges are Vector2(min, max); sizes are shares of GLOW_SIZE.
const SMOKE: Dictionary = {
	"amount": 16, "lifetime": 5.5, "preprocess": 6.0, "radius": 6.0, "direction": Vector2(0.15, -1.0),
	"spread": 12.0, "speed": Vector2(24.0, 40.0), "gravity": Vector2(10.0, -4.0), "damping": Vector2(2.0, 4.0),
	"size": Vector2(0.3, 0.45), "growth": Vector2(0.35, 1.4), "peak": 0.38,
}
const MOTES: Dictionary = {
	"amount": 30, "lifetime": 9.0, "direction": Vector2(0.3, -1.0), "spread": 180.0, "speed": Vector2(3.0, 9.0),
	"gravity": Vector2(2.0, -3.0), "size": Vector2(0.02, 0.04), "peak": 0.9,
}
const LEAVES: Dictionary = {
	"amount": 5, "lifetime": 7.0, "direction": Vector2(0.2, 1.0), "spread": 40.0, "speed": Vector2(6.0, 14.0),
	"gravity": Vector2(10.0, 26.0), "spin": Vector2(-90.0, 90.0), "size": Vector2(0.8, 1.1), "peak": 1.0,
}
const MIST_PATCH: Dictionary = {"width": 1.6, "height": 1.5, "speed": 6.0, "speed_step": 4.0}
const MOTIONS: Dictionary = {
	"sway": {"sway_px": 5.0, "push_px": 18.0},
	"hang": {"hanging": true, "sway_px": 8.0, "speed": 1.0, "push_px": 22.0},
	"rustle": {"sway_px": 2.5, "speed": 0.8, "push_px": 0.0, "rustle_px": 1.2},
}


## Adds the extras under art (a room's Art node, its layers already added); false on errors.
static func add_to(art: Node2D, manifest: Dictionary, folder: String) -> bool:
	var sprites: Dictionary = manifest.get("sprites", {})
	var materials: Dictionary = _motion_materials()
	var soft: GradientTexture2D = _soft_texture()
	var additive: CanvasItemMaterial = CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	var props: Array = manifest.get("props", [])
	for index: int in props.size():
		if not _add_prop(art, props[index], index, sprites, folder, materials):
			return false
	for light: Dictionary in manifest.get("lights", []):
		if not _add_light(art, light, soft, additive):
			return false
	var beams: Array = manifest.get("beams", [])
	for index: int in beams.size():
		if not _add_beam(art, beams[index], index):
			return false
	for emitter: Dictionary in manifest.get("emitters", []):
		if not _add_emitter(art, emitter, sprites, folder, soft, additive):
			return false
	var waters: Array = manifest.get("water", [])
	for index: int in waters.size():
		_add_water(art, waters[index], index)
	return _add_life(art, manifest)


static func _add_prop(art: Node2D, prop: Dictionary, index: int, sprites: Dictionary, folder: String,
		materials: Dictionary) -> bool:
	var sprite_name: String = str(prop.get("sprite", ""))
	if not sprites.has(sprite_name):
		push_error("A prop uses the sprite '%s', which %slayers.json does not list" % [sprite_name, folder])
		return false
	var sprite: Sprite2D = _sprite(folder, sprites[sprite_name])
	if sprite == null:
		return false
	var node: Node2D = sprite
	var motion: String = str(prop.get("motion", ""))
	if motion == "spin":
		node = Node2D.new()
		node.set_script(SPINNER)
		node.set("speed", float(prop.get("speed", 0.3)))
		node.add_child(sprite)
	elif PIECE_MOTIONS.has(motion):
		node = PAINTED_BUILDER.moving_piece(sprite, prop)
	elif materials.has(motion):
		sprite.material = materials[motion]
	node.name = "%s%d" % [sprite_name.to_pascal_case(), index]
	node.position = _tiles(prop, "x", "y")
	var size: float = float(prop.get("scale", 1.0))
	node.scale = Vector2(-size if bool(prop.get("flip", false)) else size, size)
	var parent: Node2D = _group(art, "FrontProps", FRONT_PROPS_Z) if bool(prop.get("front", false)) \
			else _layer(art, str(prop.get("layer", "gameplay")))
	if parent == null:
		node.free()
		return false
	parent.add_child(node)
	if bool(prop.get("behind", false)):
		parent.move_child(node, 0)
	return true


static func _add_light(art: Node2D, light: Dictionary, soft: GradientTexture2D, additive: CanvasItemMaterial) -> bool:
	var layer: Parallax2D = _layer(art, str(light.get("layer", "")))
	if layer == null:
		return false
	var glow: Sprite2D = Sprite2D.new()
	glow.name = "Light%d" % layer.get_child_count()
	glow.texture = soft
	glow.material = additive
	var color: Color = Color(str(light.get("color", "#ffb45a")))
	color.a = float(light.get("energy", 0.5))
	glow.modulate = color
	glow.scale = Vector2.ONE * float(light.get("radius", 1.0)) * TILE_SIZE * 2.0 / GLOW_SIZE
	glow.position = _tiles(light, "x", "y")
	var flicker: float = float(light.get("flicker", 0.0))
	if flicker > 0.0:
		glow.set_script(FLICKER)
		glow.set("amount", flicker)
	layer.add_child(glow)
	return true


static func _add_beam(art: Node2D, beam: Dictionary, index: int) -> bool:
	var layer: Parallax2D = _layer(art, str(beam.get("layer", "")))
	if layer == null:
		return false
	var shaft: Sprite2D = Sprite2D.new()
	shaft.name = "Beam%d" % index
	var plain: GradientTexture2D = GradientTexture2D.new()
	plain.width = BEAM_SIZE
	plain.height = BEAM_SIZE
	shaft.texture = plain
	shaft.centered = false
	shaft.offset = Vector2(-BEAM_SIZE / 2.0, 0.0)
	var material: ShaderMaterial = ShaderMaterial.new()
	material.shader = BEAM_SHADER
	for band: String in PAINTED_BUILDER.WHOLE_BAND:   # Shown everywhere until the world sets its band.
		material.set_shader_parameter(band, PAINTED_BUILDER.WHOLE_BAND[band])
	material.set_shader_parameter("energy", float(beam.get("energy", 0.1)))
	material.set_shader_parameter("phase", index * BEAM_PHASE_STEP)
	if beam.has("color"):
		material.set_shader_parameter("tint", Color(str(beam["color"])))
	shaft.material = material
	shaft.scale = Vector2(float(beam.get("width", 3.0)), float(beam.get("length", 20.0))) * TILE_SIZE / BEAM_SIZE
	shaft.rotation = deg_to_rad(float(beam.get("angle", 90.0)) - 90.0)
	shaft.position = _tiles(beam, "x", "y")
	layer.add_child(shaft)
	return true


static func _add_emitter(art: Node2D, emitter: Dictionary, sprites: Dictionary, folder: String,
		soft: GradientTexture2D, additive: CanvasItemMaterial) -> bool:
	var layer: Parallax2D = _layer(art, str(emitter.get("layer", "")))
	if layer == null:
		return false
	match str(emitter.get("kind", "")):
		"smoke":
			layer.add_child(_smoke(emitter, soft))
		"motes":
			layer.add_child(_motes(emitter, soft, additive), true)
		"leaves":
			var leaf: Sprite2D = _sprite(folder, sprites.get(str(emitter.get("texture", "leaf")), {}))
			if leaf == null:
				return false
			layer.add_child(_leaves(emitter, leaf.texture))
			leaf.free()
		"mist":
			for index: int in int(emitter.get("amount", 3)):
				layer.add_child(_mist(emitter, index, soft))
		_:
			push_error("Unknown emitter kind '%s'" % emitter.get("kind"))
			return false
	return true


static func _smoke(emitter: Dictionary, soft: GradientTexture2D) -> CPUParticles2D:
	var settings: Dictionary = SMOKE.duplicate()
	settings["peak"] = float(SMOKE["peak"]) * float(emitter.get("strength", 1.0))
	var smoke: CPUParticles2D = _particles("Smoke", settings, soft, _color(emitter, SMOKE_COLOR))
	smoke.position = _tiles(emitter, "x", "y")
	smoke.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
	smoke.emission_sphere_radius = float(SMOKE["radius"])
	smoke.preprocess = float(SMOKE["preprocess"])
	var damping: Vector2 = SMOKE["damping"]
	smoke.damping_min = damping.x
	smoke.damping_max = damping.y
	smoke.angle_min = -180.0
	smoke.angle_max = 180.0
	var growth: Vector2 = SMOKE["growth"]
	smoke.scale_amount_curve = _growth(growth.x, growth.y)
	smoke.local_coords = false
	return smoke


static func _motes(emitter: Dictionary, soft: GradientTexture2D, additive: CanvasItemMaterial) -> CPUParticles2D:
	var settings: Dictionary = MOTES.duplicate()
	settings["amount"] = int(emitter.get("amount", MOTES["amount"]))
	var size: Array = emitter.get("size", [])
	if size.size() == 2:
		settings["size"] = Vector2(float(size[0]), float(size[1]))
	var motes: CPUParticles2D = _particles("Motes", settings, soft, _color(emitter, MOTE_COLOR))
	_spread_over(motes, _rect(emitter))
	motes.material = additive
	return motes


static func _leaves(emitter: Dictionary, texture: Texture2D) -> CPUParticles2D:
	var settings: Dictionary = LEAVES.duplicate()
	settings["amount"] = int(emitter.get("amount", LEAVES["amount"]))
	var leaves: CPUParticles2D = _particles("FallingLeaves", settings, texture, Color.WHITE)
	_spread_over(leaves, _rect(emitter))
	var spin: Vector2 = LEAVES["spin"]
	leaves.angular_velocity_min = spin.x
	leaves.angular_velocity_max = spin.y
	leaves.angle_min = -180.0
	leaves.angle_max = 180.0
	leaves.local_coords = false
	return leaves


## Particles with the settings every effect shares, coloured and fading in and out.
static func _particles(node_name: String, settings: Dictionary, texture: Texture2D, color: Color) -> CPUParticles2D:
	var particles: CPUParticles2D = CPUParticles2D.new()
	particles.name = node_name
	particles.amount = int(settings["amount"])
	particles.lifetime = float(settings["lifetime"])
	particles.preprocess = float(settings["lifetime"])
	particles.texture = texture
	particles.direction = settings["direction"]
	particles.spread = float(settings["spread"])
	var speed: Vector2 = settings["speed"]
	particles.initial_velocity_min = speed.x
	particles.initial_velocity_max = speed.y
	particles.gravity = settings["gravity"]
	var size: Vector2 = settings["size"]
	particles.scale_amount_min = size.x
	particles.scale_amount_max = size.y
	particles.color_ramp = _fade(color, float(settings["peak"]))
	return particles


## Emits particles anywhere in area (pixels).
static func _spread_over(particles: CPUParticles2D, area: Rect2) -> void:
	particles.position = area.get_center()
	particles.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	particles.emission_rect_extents = area.size / 2.0


static func _mist(emitter: Dictionary, index: int, soft: GradientTexture2D) -> Sprite2D:
	var area: Rect2 = _rect(emitter)
	var count: int = maxi(1, int(emitter.get("amount", 3)))
	var patch: Sprite2D = Sprite2D.new()
	patch.name = "Mist%d" % index
	patch.texture = soft
	patch.modulate = Color(_color(emitter, MIST_COLOR), MIST_ALPHA)
	patch.scale = Vector2(area.size.x / count * float(MIST_PATCH["width"]),
			area.size.y * float(MIST_PATCH["height"])) / GLOW_SIZE
	patch.position = Vector2(area.position.x + area.size.x * (index + 0.5) / count, area.get_center().y)
	patch.set_script(MIST)
	var speed: float = float(MIST_PATCH["speed"]) + float(MIST_PATCH["speed_step"]) * (index % 3)
	patch.set("speed", speed * (1.0 if index % 2 == 0 else -1.0))
	patch.set("band_left", area.position.x)
	patch.set("band_right", area.end.x)
	return patch


## The emitter's "color" from layers.json (a hex string), or fallback.
static func _color(data: Dictionary, fallback: Color) -> Color:
	return Color(str(data["color"])) if data.has("color") else fallback


static func _add_water(art: Node2D, water: Dictionary, index: int) -> void:
	var node: Node2D = Node2D.new()
	node.name = "Water%d" % index
	node.set_script(WATER)
	node.set("area", _rect(water))
	node.set("is_painted", bool(water.get("painted", false)))
	if water.has("color"):
		node.set("surface_color", Color(str(water["color"])))
	node.z_index = WATER_Z
	art.add_child(node)


static func _add_life(art: Node2D, manifest: Dictionary) -> bool:
	for creature: Dictionary in manifest.get("life", []):
		var kind: String = str(creature.get("kind", ""))
		if not LIFE_SCENES.has(kind):
			push_error("Unknown animal '%s'" % kind)
			return false
		var animal: Node2D = (load(LIFE_SCENES[kind]) as PackedScene).instantiate() as Node2D
		animal.position = _tiles(creature, "x", "y")
		_group(art, "Life", LIFE_Z).add_child(animal, true)
	var widths: Dictionary = {}
	for layer: Dictionary in manifest.get("layers", []):
		widths[str(layer.get("name", ""))] = float((layer.get("size", [0.0]) as Array)[0])
	for flock_data: Dictionary in manifest.get("flocks", []):
		var layer_name: String = str(flock_data.get("layer", ""))
		var layer: Parallax2D = _layer(art, layer_name)
		if layer == null:
			return false
		var flock: Node2D = (load(FLOCK_SCENE) as PackedScene).instantiate() as Node2D
		flock.set("height", float(flock_data.get("y", 5.0)) * TILE_SIZE)
		flock.set("width", float(widths.get(layer_name, 2000.0)))
		flock.set("every", float(flock_data.get("every", 16.0)))
		flock.set("count", int(flock_data.get("count", 5)))
		layer.add_child(flock, true)
	return true


# --- Helpers ---------------------------------------------------------------

static func _motion_materials() -> Dictionary:
	var found: Dictionary = {}
	for motion: String in MOTIONS:
		var material: ShaderMaterial = ShaderMaterial.new()
		material.shader = SWAY_SHADER
		var settings: Dictionary = MOTIONS[motion]
		for parameter: String in settings:
			material.set_shader_parameter(parameter, settings[parameter])
		found[motion] = material
	return found


static func _sprite(folder: String, info: Dictionary) -> Sprite2D:
	var path: String = folder + str(info.get("file", ""))
	var texture: Texture2D = load(path) as Texture2D if ResourceLoader.exists(path) else null
	if texture == null:
		push_error("Could not load %s (import the project first)" % path)
		return null
	var origin: Array = info.get("origin", [0.0, 0.0])
	var sprite: Sprite2D = Sprite2D.new()
	sprite.name = path.get_file().get_basename().to_pascal_case()
	sprite.texture = texture
	sprite.centered = false
	sprite.offset = Vector2(float(origin[0]), float(origin[1])) * TILE_SIZE
	return sprite


static func _layer(art: Node2D, layer_name: String) -> Parallax2D:
	var layer: Parallax2D = art.get_node_or_null(NodePath(layer_name.to_pascal_case())) as Parallax2D
	if layer == null:
		push_error("The room's art has no '%s' layer" % layer_name)
	return layer


## A plain child group of art (made the first time it is asked for), drawn at z.
static func _group(art: Node2D, group_name: String, z: int) -> Node2D:
	var group: Node2D = art.get_node_or_null(NodePath(group_name)) as Node2D
	if group == null:
		group = Node2D.new()
		group.name = group_name
		group.z_index = z
		art.add_child(group)
	return group


static func _tiles(data: Dictionary, x_key: String, y_key: String) -> Vector2:
	return Vector2(float(data.get(x_key, 0.0)), float(data.get(y_key, 0.0))) * TILE_SIZE


static func _rect(data: Dictionary) -> Rect2:
	var rect: Array = data.get("rect", [0.0, 0.0, 1.0, 1.0])
	return Rect2(Vector2(float(rect[0]), float(rect[1])) * TILE_SIZE, Vector2(float(rect[2]), float(rect[3])) * TILE_SIZE)


static func _soft_texture() -> GradientTexture2D:
	var gradient: Gradient = Gradient.new()
	gradient.offsets = PackedFloat32Array([0.0, 0.25, 0.6, 1.0])
	gradient.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.55), Color(1, 1, 1, 0.15),
			Color(1, 1, 1, 0)])
	var texture: GradientTexture2D = GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	texture.width = GLOW_SIZE
	texture.height = GLOW_SIZE
	return texture


static func _growth(start: float, end: float) -> Curve:
	var curve: Curve = Curve.new()
	curve.max_value = maxf(start, end)
	curve.add_point(Vector2(0.0, start))
	curve.add_point(Vector2(1.0, end))
	return curve


static func _fade(color: Color, peak: float) -> Gradient:
	var gradient: Gradient = Gradient.new()
	gradient.offsets = PackedFloat32Array([0.0, 0.15, 0.7, 1.0])
	gradient.colors = PackedColorArray([Color(color, 0.0), Color(color, peak), Color(color, peak * 0.6),
			Color(color, 0.0)])
	return gradient
