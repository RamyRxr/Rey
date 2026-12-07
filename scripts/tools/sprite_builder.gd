extends SceneTree
## Builds each character's animations (a SpriteFrames resource) from the frames that
## blender/build_character.py cut from its pose sheets. Run it from the project folder after that:
## [codeblock]
## godot --headless --path . --import
## godot --headless --path . --script res://scripts/tools/sprite_builder.gd
## [/codeblock]
## For every assets/art/characters/<name>/frames.json it writes <name>_frames.tres beside it. Every
## frame shares one canvas with the character's feet at the same point; the resource's "offset"
## meta is how far to shift a centred AnimatedSprite2D so that point is at its origin, and its "scale"
## meta how much to shrink it (frames drawn bigger than the game shows them stay sharp on big
## screens). SpriteMotion.hold() uses both. Running it again replaces those files. It exits with code
## 1 if anything fails.

const CHARACTERS_DIR: String = "res://assets/art/characters/"
const MANIFEST: String = "frames.json"


func _initialize() -> void:
	var built: int = 0
	var failed: int = 0
	for folder: String in DirAccess.get_directories_at(CHARACTERS_DIR):
		var path: String = CHARACTERS_DIR + folder + "/"
		if not FileAccess.file_exists(path + MANIFEST):
			continue
		if _build(path, folder):
			built += 1
		else:
			failed += 1
	print("Built %d characters' animations, %d failed" % [built, failed])
	quit(1 if failed > 0 else 0)


func _build(folder: String, key: String) -> bool:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(folder + MANIFEST))
	if not parsed is Dictionary:
		push_error("Could not read %s%s" % [folder, MANIFEST])
		return false
	var data: Dictionary = parsed
	var frames: SpriteFrames = SpriteFrames.new()
	frames.remove_animation(&"default")
	for animation: Dictionary in data["animations"]:
		var name: StringName = StringName(str(animation["name"]))
		frames.add_animation(name)
		frames.set_animation_speed(name, float(animation["fps"]))
		frames.set_animation_loop(name, bool(animation["loops"]))
		for frame: Array in animation["frames"]:
			var texture: Texture2D = load(folder + str(frame[0])) as Texture2D
			if texture == null:
				push_error("%s: no frame %s (run godot --headless --path . --import)" % [key, frame[0]])
				return false
			frames.add_frame(name, texture, float(frame[1]))
	var canvas: Array = data["canvas"]
	var feet: Array = data["feet"]
	frames.set_meta(&"offset", Vector2(0.0, float(canvas[1]) / 2.0 - float(feet[1])))
	frames.set_meta(&"scale", float(data.get("scale", 1.0)))
	var target: String = folder + key + "_frames.tres"
	if ResourceSaver.save(frames, target) != OK:
		push_error("Could not save " + target)
		return false
	print("%s: %d animations" % [target, frames.get_animation_names().size()])
	return true
