class_name RoomArt
extends Node2D
## A room's painted layers: one Parallax2D per layer, each with its image (and its glow image).
##
## scripts/tools/room_builder.gd adds this node to every room that has art in assets/art/<room>/,
## rendered by blender/build_places.py. Each layer's image starts at the room's top-left when
## the camera's view does, wherever the room is placed in the world (alone in the game, or
## among the other rooms in the map explorer's demo world).
##
## The glow images are drawn brighter than white so they bloom: every scene that shows rooms needs
## the WorldEnvironment from make_glow(), or they show as flat white.

const TILE_SIZE: float = 48.0
const EDGE_TOLERANCE: float = 2.0   ## px: a picture this close to the room's edge reaches it.
const WHOLE_SHARE: float = 0.5      ## A background at least this share of the room's width is of all of it.
const EDGE_PAD: float = 120.0   ## Pictures that reach the room's top or bottom carry on this far (px) past it...
## ...and each background that spans the room (its picture starts at or left of the room's left
## edge), a whole mirrored copy to each side: rooms side by side never show past their art.
const EDGE_UNDER_Z: int = -40   ## The layers that move with the gameplay (in front of Rey too) carry on past
								## the top and bottom under every room's own art: a room above or below covers
								## it with its own (drawn over it, the Main House Hall's floor showed across the
								## Vault's ceiling).
const SEAM_WIDTH: float = 240.0   ## How far (px) a painting carries on past its edge into the next room...
const SEAM_INSET: float = 18.0    ## ...mirrored, leaving out its last this many px: a painting's edge is
								  ## often dark, and mirrored it would make a dark stripe.
const SEAM_BACK_Z: int = -2       ## The carried-on strips are drawn over the next room's layers: behind Rey...
const SEAM_FRONT_Z: int = 60      ## ...or, for layers in front of him, in front of the next room's.
const SEAM_GROUND_Z: int = 59     ## Below the ground line (where the room's front layers start), the
								  ## strips of its other layers are drawn over the next room's front layers too.
const SEAM_SHADER: Shader = preload("res://assets/shaders/seam_fade.gdshader")
const BACKGROUND_SHADER: Shader = preload("res://assets/shaders/room_background.gdshader")
const BACKGROUND_GLOW_SHADER: Shader = preload("res://assets/shaders/room_background_add.gdshader")
const HAIRLINE: float = 1.0   ## px: a "band" this narrow is a clean cut.
const WHOLE: Dictionary = {&"fade_in_from": -2.0e9, &"fade_in_to": -1.0e9, &"fade_out_from": 1.0e9,
		&"fade_out_to": 2.0e9}   ## The band settings that show a picture everywhere.
const SKY_LAYER: StringName = &"Sky"   ## The farthest background, which never fades out at the right.
const FOREST_LAYER: StringName = &"Forest"   ## The far forest, which a room can share with the one beside it.
const GLOW_INTENSITY: float = 1.1
const GLOW_THRESHOLD: float = 1.0  ## Only what is brighter than white blooms: the boosted glow images.
## How far (px) a room's painting is drawn above its floor. These paintings put the floor line on the
## far edge of their path, so Rey seemed to float behind it; lifted, his feet land on its middle. Only
## the layers that move with the gameplay are lifted: the floor, ledges, doors and enemies stay where
## they are, and so do the far backgrounds, which line up with the next room's.
const PATH_LIFT: Dictionary = {&"elderwood_edge": 7.0}   ## (The night rooms' are in their pictures.)

func _ready() -> void:
	_place_layers()
	_add_edges()


## How much of the backgrounds shows, from 0 (hidden) to 1: the world hides those of rooms out of view.
func set_background_alpha(alpha: float) -> void:
	for layer: Parallax2D in _layers():
		if layer.scroll_scale != Vector2.ONE:
			layer.visible = alpha > 0.0
			layer.modulate.a = alpha


## Shows its backgrounds (the layers that don't move with the gameplay, and all drawn in them:
## pictures, mist, glows, beams, sails, birds) only in the room's own stretch of the world, so rooms
## side by side blend their backgrounds at the line where they meet (instead of all at once, which
## showed what each painting hides behind its own buildings):
## - with a room to its left (has_left), they fade in over band px centred on its left edge;
## - with a room to its right (has_right), they fade out over band px centred on its right edge,
##   except the sky, which stays whole under the next room's fading in, so the band never darkens.
## A forest it shares with the room on that side (shares_left, shares_right: the same picture,
## lined up, so the same on both sides) is cut cleanly at the edge instead: each room draws it in
## its own stretch only, so it is never drawn twice (which would thicken its mist) nor over the
## other room's sails and lights.
## Beside a room painted apart from it (cuts_left, cuts_right: a night picture beside an older
## painting), all of them, the sky too, are cut cleanly at the edge: blended, the older painting's
## paler forest showed as a box over the night.
func set_background_bands(band: float, has_left: bool, has_right: bool, shares_left: bool = false,
		shares_right: bool = false, cuts_left: bool = false, cuts_right: bool = false) -> void:
	var left: float = global_position.x
	var right: float = left + float((get_parent().get_meta("size_tiles", Vector2i.ZERO) as Vector2i).x) * TILE_SIZE
	for layer: Parallax2D in _layers():
		if layer.scroll_scale == Vector2.ONE:
			continue
		var is_forest: bool = layer.name == FOREST_LAYER
		var settings: Dictionary = WHOLE.duplicate()
		if has_left:
			var width: float = HAIRLINE if cuts_left or (shares_left and is_forest) else band
			settings[&"fade_in_from"] = left - width / 2.0
			settings[&"fade_in_to"] = left + width / 2.0
		if has_right and (layer.name != SKY_LAYER or cuts_right):
			var width: float = HAIRLINE if cuts_right or (shares_right and is_forest) else band
			settings[&"fade_out_from"] = right - width / 2.0
			settings[&"fade_out_to"] = right + width / 2.0
		for item: Node in layer.find_children("*", "CanvasItem", true, false):
			var material: ShaderMaterial = _banded_material(item as CanvasItem)
			for setting: StringName in settings:
				if material != null:
					material.set_shader_parameter(setting, settings[setting])


## The material that shows a drawn item within a band: its own if its shader has one (wind,
## waterfall, beam), else a new band material (adding light for a glow); null for items that
## draw nothing themselves (groups) or have a shader without a band.
func _banded_material(item: CanvasItem) -> ShaderMaterial:
	if not (item is Sprite2D or item is AnimatedSprite2D):
		return null
	var own: ShaderMaterial = item.material as ShaderMaterial
	if own != null:
		return own if _has_band(own.shader) else null
	var glow: CanvasItemMaterial = item.material as CanvasItemMaterial
	var banded: ShaderMaterial = ShaderMaterial.new()
	var is_glow: bool = glow != null and glow.blend_mode == CanvasItemMaterial.BLEND_MODE_ADD
	banded.shader = BACKGROUND_GLOW_SHADER if is_glow else BACKGROUND_SHADER
	item.material = banded
	return banded


func _has_band(shader: Shader) -> bool:
	if shader == null:
		return false
	for uniform: Dictionary in shader.get_shader_uniform_list():
		if str(uniform.get("name", "")) == "fade_in_from":
			return true
	return false


## Shows or hides the layers that don't move with the gameplay (sky, far, mid...). The map explorer
## hides them in the rooms the camera isn't in, so neighbouring rooms' backgrounds don't overlap.
func set_backgrounds_visible(is_shown: bool) -> void:
	for layer: Parallax2D in _layers():
		if layer.scroll_scale != Vector2.ONE:
			layer.visible = is_shown
			layer.modulate.a = 1.0 if is_shown else 0.0


## A WorldEnvironment that makes the glow images bloom (2D glow needs one that shows the canvas,
## with HDR 2D on in the project). Add one to each scene that shows rooms.
static func make_glow() -> WorldEnvironment:
	var environment: Environment = Environment.new()
	environment.background_mode = Environment.BG_CANVAS
	environment.glow_enabled = true
	environment.glow_intensity = GLOW_INTENSITY
	environment.glow_hdr_threshold = GLOW_THRESHOLD
	environment.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	var world: WorldEnvironment = WorldEnvironment.new()
	world.name = "Glow"
	world.environment = environment
	return world


## A Parallax2D sits at scroll_offset + camera_top_left * (1 - scroll), relative to this node. This
## offset puts each image's corner on the room's corner when the camera's top-left is there (the
## layers that move with the gameplay, the room's PATH_LIFT higher).
func _place_layers() -> void:
	var lift: float = _lift()
	for layer: Parallax2D in _layers():
		layer.scroll_offset = -global_position * (Vector2.ONE - layer.scroll_scale)
		if layer.scroll_scale == Vector2.ONE:
			layer.scroll_offset.y -= lift


## How far (px) this room's layers that move with the gameplay are drawn above its floor (PATH_LIFT).
func _lift() -> float:
	return float(PATH_LIFT.get(StringName(str(get_parent().get_meta(&"room_key", ""))), 0.0))


## Carries the room's paintings (its layers that move with the gameplay and reach its right edge) on
## past that edge, mirrored and fading out, over the room to its right: the two paintings blend there
## instead of meeting in a straight line. The world calls it for rooms with a room to their right.
## A room whose painting goes on in the next room's as painted (the night pictures, cut so the next
## one shows what this one leaves off: "joins_as_painted" in its layers.json) gets none: a mirrored
## strip of its edge would lay a ghost copy of whatever stands there over the next room's start.
func add_right_seam(room_width: float) -> void:
	if bool(get_parent().get_meta(&"joins_as_painted", false)):
		return
	var ground_top: float = _ground_top(room_width)
	for layer: Parallax2D in _layers():
		if layer.scroll_scale != Vector2.ONE:
			continue
		for child: Node in layer.get_children():
			var picture: Sprite2D = child as Sprite2D
			if picture == null or picture.texture == null or picture.region_enabled or picture.material is CanvasItemMaterial:
				continue
			var size: Vector2 = picture.texture.get_size()
			var right: float = picture.position.x + size.x * picture.scale.x
			if picture.position.x > EDGE_TOLERANCE or right < room_width - EDGE_TOLERANCE:
				continue   # Only a picture of the whole room (not a lamp's glow near its edge).
			if layer.z_index >= 0:
				layer.add_child(_seam_strip(picture, 0.0, size.y, SEAM_FRONT_Z))
				continue
			# Behind Rey above the ground line; below it, over the next room's ground in front, which
			# would otherwise start in a straight line where this room's ground is see-through.
			var ground_row: float = clampf((ground_top - picture.position.y) / picture.scale.y, 0.0, size.y)
			for part: Array in [[0.0, ground_row, SEAM_BACK_Z], [ground_row, size.y, SEAM_GROUND_Z]]:
				if float(part[1]) > float(part[0]):
					layer.add_child(_seam_strip(picture, float(part[0]), float(part[1]), int(part[2])))


## Where the room's front layers that rise from below start (its ground line, px from its top).
func _ground_top(room_width: float) -> float:
	var top: float = INF
	for layer: Parallax2D in _layers():
		if layer.z_index < 0 or layer.scroll_scale != Vector2.ONE:
			continue
		for child: Node in layer.get_children():
			var picture: Sprite2D = child as Sprite2D
			if picture == null or picture.texture == null or picture.region_enabled:
				continue
			var right: float = picture.position.x + picture.texture.get_size().x * picture.scale.x
			if picture.position.y > EDGE_TOLERANCE and picture.position.x <= EDGE_TOLERANCE \
					and right >= room_width - EDGE_TOLERANCE:
				top = minf(top, picture.position.y)
	return top


## A strip of a picture's rows from first_row to end_row (texture px), mirrored past its right edge.
func _seam_strip(picture: Sprite2D, first_row: float, end_row: float, z: int) -> Sprite2D:
	var size: Vector2 = picture.texture.get_size()
	var skipped: float = SEAM_INSET / picture.scale.x
	var columns: float = minf(SEAM_WIDTH / picture.scale.x, size.x - skipped)
	var from_x: float = size.x - skipped   # The strip mirrors the painting from here leftwards...
	var strip: Sprite2D = _copy(picture, Rect2(from_x - columns, first_row, columns, end_row - first_row))
	strip.name = "Seam"
	strip.scale = Vector2(-picture.scale.x, picture.scale.y)   # ...from the room's right edge on.
	strip.position = Vector2(picture.position.x + (size.x + columns) * picture.scale.x,
			picture.position.y + first_row * picture.scale.y)
	strip.z_as_relative = false
	strip.z_index = z
	var fade: ShaderMaterial = ShaderMaterial.new()
	fade.shader = SEAM_SHADER
	fade.set_shader_parameter("width", columns)
	strip.material = fade
	return strip


## Mirrored edges, so a layer never ends in mid-view: every picture is carried on a little above
## and below, and each background's picture a whole width to each side.
func _add_edges() -> void:
	var room_size: Vector2 = Vector2(get_parent().get_meta("size_tiles", Vector2i.ZERO) as Vector2i) * TILE_SIZE
	var lift: float = _lift()
	for layer: Parallax2D in _layers():
		var pictures: Array[Sprite2D] = []
		for child: Node in layer.get_children():
			var picture: Sprite2D = child as Sprite2D
			if picture != null and picture.texture != null and not picture.region_enabled:
				pictures.append(picture)
		for picture: Sprite2D in pictures:
			var copies: Array[Sprite2D] = [picture]
			var width: float = picture.texture.get_size().x * picture.scale.x
			var is_whole: bool = picture.position.x <= EDGE_TOLERANCE and width >= room_size.x * WHOLE_SHARE
			var reaches: Array[bool] = [picture.position.x <= EDGE_TOLERANCE,   # (A background drawn for a
					is_whole or picture.position.x + width >= room_size.x - EDGE_TOLERANCE]   # slower scroll is narrower.)
			for index: int in 2:   # A background is mirrored on past each room edge it reaches.
				if layer.scroll_scale == Vector2.ONE or not reaches[index]:
					continue
				var copy: Sprite2D = _copy(picture, Rect2(Vector2.ZERO, picture.texture.get_size()))
				copy.flip_h = not picture.flip_h
				copy.position.x += (-1.0 if index == 0 else 1.0) * width
				layer.add_child(copy)
				copies.append(copy)
			for each: Sprite2D in copies:
				_add_vertical_edges(layer, each, room_size.y, lift if layer.scroll_scale == Vector2.ONE else 0.0)


## Mirrored strips above and below a picture that reaches the room's top or bottom edge. A layer that
## moves with the gameplay draws them under every room's own art (EDGE_UNDER_Z), but for the rows its
## lift leaves bare at the room's bottom: inside the room, those stay with their layer.
func _add_vertical_edges(layer: Parallax2D, picture: Sprite2D, room_height: float, lift: float) -> void:
	var size: Vector2 = picture.texture.get_size() if not picture.region_enabled else picture.region_rect.size
	var bottom: float = picture.position.y + size.y * picture.scale.y
	for is_top: bool in [true, false]:
		if (is_top and picture.position.y > EDGE_TOLERANCE) or \
				(not is_top and (room_height <= 0.0 or bottom < room_height - EDGE_TOLERANCE)):
			continue
		var strip: Sprite2D = _mirrored_rows(picture, size, EDGE_PAD, is_top)
		if layer.scroll_scale == Vector2.ONE:
			strip.z_as_relative = false
			strip.z_index = EDGE_UNDER_Z
			if not is_top and lift > 0.0:
				layer.add_child(_mirrored_rows(picture, size, lift, false))
		layer.add_child(strip)


## A picture's rows mirrored on past its top or bottom, as far as reach (px).
func _mirrored_rows(picture: Sprite2D, size: Vector2, reach: float, is_top: bool) -> Sprite2D:
	var rows: float = minf(reach / picture.scale.y, size.y)
	var copy: Sprite2D = _copy(picture, Rect2(0.0, 0.0 if is_top else size.y - rows, size.x, rows))
	copy.flip_v = true
	copy.flip_h = picture.flip_h
	copy.position = Vector2(picture.position.x, picture.position.y - rows * picture.scale.y if is_top
			else picture.position.y + size.y * picture.scale.y)
	return copy


## A still copy of a picture (its motion shader left off), showing only part of it.
func _copy(picture: Sprite2D, part: Rect2) -> Sprite2D:
	var copy: Sprite2D = Sprite2D.new()
	copy.texture = picture.texture
	copy.centered = false
	copy.region_enabled = true
	copy.region_rect = part
	copy.scale = picture.scale
	copy.position = picture.position
	copy.self_modulate = picture.self_modulate
	# Additive glow keeps its blending; a moving picture (wind, waterfall) moves as the picture does:
	# its shaders find their place in the painting from the texture, so a copy matches.
	copy.material = picture.material
	return copy


func _layers() -> Array[Parallax2D]:
	var layers: Array[Parallax2D] = []
	for child: Node in get_children():
		if child is Parallax2D:
			layers.append(child as Parallax2D)
	return layers
