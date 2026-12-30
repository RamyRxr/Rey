extends RefCounted
## Builds what a painted room (cut from its painting by the scripts in tools/room_cutting/) adds to the
## others: the materials that move its layers, its pieces that swing or float, and the ledges Rey
## can stand on. scripts/tools/room_builder.gd and room_life_builder.gd use it.

const TILE_SIZE: float = 48.0
const SHADERS: Dictionary = {
	"wind": preload("res://assets/shaders/painted_wind.gdshader"),
	"water": preload("res://assets/shaders/painted_water.gdshader"),
	"smoke": preload("res://assets/shaders/painted_smoke.gdshader"),
	"fall": preload("res://assets/shaders/painted_fall.gdshader"),
}
const PUSH_PX: float = 26.0
const PENDULUM: Script = preload("res://scripts/components/pendulum.gd")
const BOB: Script = preload("res://scripts/components/water_bob.gd")
const FLICKER: Script = preload("res://scripts/components/light_flicker.gd")
const PLATFORM_COLLISION_BIT: int = 8  ## Thin platforms, which Rey can drop through (room_builder.gd).
const LEDGE_THICKNESS: float = 14.0  ## Thick enough to stand on at falling speed, thin enough not to snag.
## The band settings (assets/shaders/room_band.gdshaderinc) that show a layer everywhere.
const WHOLE_BAND: Dictionary = {"fade_in_from": -2.0e9, "fade_in_to": -1.0e9, "fade_out_from": 1.0e9,
		"fade_out_to": 2.0e9}


## The material that moves one image of a layer, from the layer's "motion" in layers.json; null on errors.
static func material_for(motion: Dictionary, strip_origin: Vector2, folder: String) -> ShaderMaterial:
	var kind: String = str(motion.get("kind", ""))
	if not SHADERS.has(kind):
		push_error("Unknown layer motion '%s' in %s" % [kind, folder])
		return null
	var material: ShaderMaterial = ShaderMaterial.new()
	material.shader = SHADERS[kind]
	material.set_shader_parameter("strip_origin", strip_origin)
	for band: String in WHOLE_BAND:   # Shown everywhere until the world sets its band (RoomArt).
		material.set_shader_parameter(band, WHOLE_BAND[band])
	if kind == "wind":
		return material if _set_wind(material, motion, folder) else null
	material.set_shader_parameter("top", float(motion.get("top", 0.0)))
	material.set_shader_parameter("bottom", float(motion.get("bottom", 1.0)))
	return material


static func _set_wind(material: ShaderMaterial, motion: Dictionary, folder: String) -> bool:
	material.set_shader_parameter("push_px", PUSH_PX * float(motion.get("push", 0.0)))
	var map_name: String = str(motion.get("map", ""))
	if map_name.is_empty():
		material.set_shader_parameter("has_map", false)
		material.set_shader_parameter("base_weights", Vector3(float(motion.get("sway", 0.0)), float(motion.get("rustle", 0.0)), 0.0))
		return true
	var map: Texture2D = load(folder + map_name) as Texture2D if ResourceLoader.exists(folder + map_name) else null
	var rect: Array = motion.get("rect", [])
	if map == null or rect.size() != 4:
		push_error("A layer in %s needs its motion map '%s' and its rect (import the project first)" % [folder, map_name])
		return false
	material.set_shader_parameter("motion_map", map)
	material.set_shader_parameter("map_rect", Vector4(float(rect[0]), float(rect[1]), float(rect[2]), float(rect[3])))
	return true


## Wraps a piece's sprite in the node that moves it ("pendulum", "bob" or "flicker").
static func moving_piece(sprite: Sprite2D, prop: Dictionary) -> Node2D:
	match str(prop.get("motion", "")):
		"pendulum":
			var pendulum: Node2D = Node2D.new()
			pendulum.set_script(PENDULUM)
			pendulum.set("degrees", float(prop.get("degrees", 2.0)))
			pendulum.set("seconds", float(prop.get("seconds", 4.0)))
			pendulum.set("is_sheared", bool(prop.get("shear", false)))
			pendulum.add_child(sprite)
			return pendulum
		"bob":
			var bob: Node2D = Node2D.new()
			bob.set_script(BOB)
			bob.set("degrees", float(prop.get("degrees", 1.0)))
			bob.set("lift", float(prop.get("lift", 2.0)))
			bob.set("seconds", float(prop.get("seconds", 6.0)))
			bob.add_child(sprite)
			return bob
		"flicker":
			sprite.set_script(FLICKER)
			sprite.set("amount", float(prop.get("amount", 0.2)))
	return sprite


## One-way platforms along the manifest's "ledges" (lists of points in tiles); null on errors.
static func ledges(manifest: Dictionary, folder: String) -> StaticBody2D:
	var body: StaticBody2D = StaticBody2D.new()
	body.name = "Ledges"
	body.collision_layer = PLATFORM_COLLISION_BIT
	body.collision_mask = 0
	var count: int = 0
	for ledge: Array in manifest.get("ledges", []):
		if ledge.size() < 2:
			push_error("A ledge in %slayers.json needs at least two points" % folder)
			body.free()
			return null
		for index: int in ledge.size() - 1:
			var shape: CollisionPolygon2D = _ledge_shape(_point(ledge[index]), _point(ledge[index + 1]))
			shape.name = "Ledge%d" % count
			count += 1
			body.add_child(shape)
	return body


## The ladders and chains along the manifest's "ladders" and "chains" ([x, y, width, height] in
## tiles): areas Rey climbs in. A chain's area has the meta "is_chain": he climbs it hand over hand.
static func ladders(manifest: Dictionary) -> Node2D:
	var group: Node2D = Node2D.new()
	group.name = "Ladders"
	for kind: String in ["ladders", "chains"]:
		var rects: Array = manifest.get(kind, [])
		for index: int in rects.size():
			var area: Area2D = _climbable(rects[index])
			area.name = ("Ladder%d" if kind == "ladders" else "Chain%d") % index
			if kind == "chains":
				area.set_meta("is_chain", true)
			group.add_child(area)
	return group


static func _climbable(rect: Array) -> Area2D:
	var area: Area2D = Area2D.new()
	area.collision_layer = Layers.LADDER
	area.collision_mask = 0
	area.monitoring = false
	var corner: Vector2 = Vector2(float(rect[0]), float(rect[1])) * TILE_SIZE
	var size: Vector2 = Vector2(float(rect[2]), float(rect[3])) * TILE_SIZE
	var shape: CollisionShape2D = CollisionShape2D.new()
	shape.name = "Shape"
	var box: RectangleShape2D = RectangleShape2D.new()
	box.size = size
	shape.shape = box
	shape.position = corner + size / 2.0
	area.add_child(shape)
	return area


static func _ledge_shape(from: Vector2, to: Vector2) -> CollisionPolygon2D:
	var shape: CollisionPolygon2D = CollisionPolygon2D.new()
	var down: Vector2 = Vector2(0.0, LEDGE_THICKNESS)
	shape.polygon = PackedVector2Array([from, to, to + down, from + down])
	shape.one_way_collision = true
	return shape


static func _point(point: Array) -> Vector2:
	return Vector2(float(point[0]), float(point[1])) * TILE_SIZE
