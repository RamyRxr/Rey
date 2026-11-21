extends SceneTree
## Registers the global shader parameters the art shaders read (Project Settings > Shader Globals).
## Run it once, with the editor closed:
##     godot --headless --path . --script res://scripts/tools/setup_shader_globals.gd

## Far off-screen until the player sets it, so nothing leans away at start-up.
const GLOBALS: Dictionary = {
	"player_position": {"type": "vec2", "value": Vector2(-100000.0, -100000.0)},
}


func _initialize() -> void:
	for global_name: String in GLOBALS:
		ProjectSettings.set_setting("shader_globals/" + global_name, GLOBALS[global_name])
	var error: Error = ProjectSettings.save()
	if error != OK:
		push_error("Could not save the project settings (error %d)" % error)
		quit(1)
		return
	print("Saved the shader globals: %s" % ", ".join(GLOBALS.keys()))
	quit()
