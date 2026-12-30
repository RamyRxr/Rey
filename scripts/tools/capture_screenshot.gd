extends SceneTree
## Debug tool: runs a scene, waits a few frames, and saves what the game shows to a PNG.
##
## It renders, so run it without --headless. Arguments go after "--":
## [codeblock]
## godot --path . --script res://scripts/tools/capture_screenshot.gd -- \
##     --scene=res://scenes/tools/map_explorer.tscn --out=/tmp/shot.png \
##     --camera=4912,1312 --zoom=1 --frames=30
## [/codeblock]
## --camera (world pixels) and --zoom move the scene's current camera, or a new one, before
## the capture. --player=X,Y puts the node in group "player" there (world pixels, its feet), and
## --hold=ACTION keeps an input action pressed for the whole run (move_right, say). Every argument
## is optional, but an unknown or malformed one stops the run.
## It exits with code 1 if anything fails.

const DEFAULT_SCENE: String = "res://scenes/main.tscn"
const DEFAULT_OUT: String = "user://screenshot.png"
const DEFAULT_FRAMES: int = 30
## The first frame places the camera and the next one draws it, so fewer than 2 is blank.
const MIN_FRAMES: int = 2
const ARGUMENT_PREFIX: String = "--"
const KNOWN_OPTIONS: PackedStringArray = ["scene", "out", "camera", "zoom", "frames", "player", "hold"]
const EXIT_FAILURE: int = 1

var _out_path: String = DEFAULT_OUT
var _frames_left: int = DEFAULT_FRAMES
var _options: Dictionary = {}
var _is_camera_placed: bool = false
var _has_failed: bool = false
var _frames_total: int = DEFAULT_FRAMES
## FPS is timed over the second half of the frames, after start-up stalls.
var _measure_start_usec: int = -1
var _measured_frames: int = 0


func _initialize() -> void:
	_options = _parse_arguments(OS.get_cmdline_user_args())
	if _has_failed:
		return
	var scene_path: String = str(_options.get("scene", DEFAULT_SCENE))
	_out_path = str(_options.get("out", DEFAULT_OUT))
	var packed: PackedScene = load(scene_path) as PackedScene
	if packed == null:
		_fail("Could not load the scene %s" % scene_path)
		return
	GameScreens.has_start = false   # The game itself, not its start screen.
	root.add_child(packed.instantiate())


func _process(_delta: float) -> bool:
	if _has_failed:
		return true
	# The scene's _ready() has run by the first frame, so its camera exists now.
	if not _is_camera_placed:
		_is_camera_placed = true
		if not _place_player(_options) or not _place_camera(_options):
			return true
	_frames_left -= 1
	_time_frame()
	if _frames_left > 0:
		return false
	_save_capture()
	return _has_failed


func _time_frame() -> void:
	if _frames_left > _frames_total / 2:
		return
	if _measure_start_usec < 0:
		_measure_start_usec = Time.get_ticks_usec()
	else:
		_measured_frames += 1


func _measured_fps() -> float:
	var seconds: float = (Time.get_ticks_usec() - _measure_start_usec) / 1000000.0
	return _measured_frames / seconds if _measured_frames > 0 and seconds > 0.0 else 0.0


func _save_capture() -> void:
	var image: Image = root.get_texture().get_image()
	if image == null or image.is_empty():
		_fail("Nothing was rendered. Run the capture without --headless.")
		return
	var base: Vector2i = _base_resolution()
	if image.get_size() != base:  # High-DPI screens render more pixels than the game's base size.
		image.resize(base.x, base.y, Image.INTERPOLATE_LANCZOS)
	image = _to_srgb_8bit(image)
	var error: Error = image.save_png(_out_path)
	if error != OK:
		_fail("Could not save %s (error %d)" % [_out_path, error])
		return
	var size: Vector2i = image.get_size()
	var path: String = ProjectSettings.globalize_path(_out_path)
	print("Saved %s (%dx%d, %.0f FPS)" % [path, size.x, size.y, _measured_fps()])
	quit()


## HDR viewports return float images in linear colour (they are converted only when drawn to
## the screen). Converts those pixel by pixel, keeping dark detail; 8-bit images are already sRGB.
func _to_srgb_8bit(image: Image) -> Image:
	var format: Image.Format = image.get_format()
	if format == Image.FORMAT_RGBA8 or format == Image.FORMAT_RGB8:
		return image
	var srgb: Image = Image.create_empty(image.get_width(), image.get_height(), false, Image.FORMAT_RGBA8)
	for y: int in image.get_height():
		for x: int in image.get_width():
			srgb.set_pixel(x, y, image.get_pixel(x, y).linear_to_srgb())
	return srgb


## Reads "--key=value" arguments. Anything else, an unknown key or a bad frame count fails.
func _parse_arguments(arguments: PackedStringArray) -> Dictionary:
	var options: Dictionary = {}
	for argument: String in arguments:
		var separator: int = argument.find("=")
		if not argument.begins_with(ARGUMENT_PREFIX) or separator <= ARGUMENT_PREFIX.length():
			_fail("Arguments must look like --key=value, got %s" % argument)
			return options
		var key: String = argument.substr(ARGUMENT_PREFIX.length(), separator - ARGUMENT_PREFIX.length())
		if not KNOWN_OPTIONS.has(key):
			_fail("Unknown option --%s (known: %s)" % [key, ", ".join(KNOWN_OPTIONS)])
			return options
		options[key] = argument.substr(separator + 1)
	var frames_text: String = str(options.get("frames", str(DEFAULT_FRAMES)))
	if not frames_text.is_valid_int():
		_fail("--frames must be a whole number, got %s" % frames_text)
		return options
	_frames_left = maxi(MIN_FRAMES, frames_text.to_int())
	_frames_total = _frames_left
	return options


## Puts the player at --player and presses --hold. False if they are invalid.
func _place_player(options: Dictionary) -> bool:
	if options.has("hold"):
		var action: String = str(options["hold"])
		if not InputMap.has_action(action):
			_fail("--hold needs an input action, got %s" % action)
			return false
		Input.action_press(action)
	if not options.has("player"):
		return true
	var parts: PackedStringArray = str(options["player"]).split(",")
	var player: Node2D = get_first_node_in_group("player") as Node2D
	if parts.size() != 2 or not parts[0].is_valid_float() or not parts[1].is_valid_float() or player == null:
		_fail("--player must look like 400,860 and the scene needs a node in group player")
		return false
	player.global_position = Vector2(parts[0].to_float(), parts[1].to_float())
	for child: Node in player.get_children():
		if child is Camera2D:
			(child as Camera2D).reset_smoothing()
	return true


## Moves the current camera (or a new one) to --camera and --zoom. False if they are invalid.
func _place_camera(options: Dictionary) -> bool:
	if not options.has("camera") and not options.has("zoom"):
		return true
	var camera: Camera2D = root.get_camera_2d()
	if camera == null:
		camera = Camera2D.new()
		root.add_child(camera)
		camera.make_current()
	if options.has("camera"):
		var parts: PackedStringArray = str(options["camera"]).split(",")
		if parts.size() != 2 or not parts[0].is_valid_float() or not parts[1].is_valid_float():
			_fail("--camera must look like 4912,1312, got %s" % options["camera"])
			return false
		camera.position = Vector2(parts[0].to_float(), parts[1].to_float())
	if options.has("zoom"):
		var zoom_text: String = str(options["zoom"])
		if not zoom_text.is_valid_float() or zoom_text.to_float() <= 0.0:
			_fail("--zoom must be a positive number, got %s" % zoom_text)
			return false
		camera.zoom = Vector2.ONE * zoom_text.to_float()
	camera.reset_smoothing()
	return true


## The game's base resolution from the project settings (1920x1080).
func _base_resolution() -> Vector2i:
	return Vector2i(
		int(ProjectSettings.get_setting("display/window/size/viewport_width")),
		int(ProjectSettings.get_setting("display/window/size/viewport_height")))


func _fail(message: String) -> void:
	push_error(message)
	_has_failed = true
	quit(EXIT_FAILURE)
