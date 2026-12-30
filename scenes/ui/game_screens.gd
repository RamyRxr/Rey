class_name GameScreens
extends Node
## The screens over the game, one at a time (MenuScreen): the start screen it opens on, the pause menu,
## and the end screen, a moment after Rey takes the first Heart key: the demo ends there for now. While
## one is open the HUD is hidden and the game waits. Behind the start screen only Rey stands still, and
## his home goes on round him; the others stop everything (get_tree().paused). The game opens from black,
## and fades to it before it starts over. scenes/main.gd makes it.

const START_SCREEN: PackedScene = preload("res://scenes/ui/start_screen.tscn")
const PAUSE_MENU: PackedScene = preload("res://scenes/ui/pause_menu.tscn")
const END_SCREEN: PackedScene = preload("res://scenes/ui/end_screen.tscn")
const PAUSE: StringName = &"pause"
const END_FLAG: String = "has_heart_key"   ## The end screen comes when this GameState flag goes on...
const END_DELAY: float = 2.5               ## ...this long after (s): the key's name has risen and faded.
const CURTAIN_LAYER: int = 30              ## The black goes over the screens too...
const CURTAIN_SECONDS: float = 0.4         ## ...and fades in or out in this long.
const GAME_STATE: NodePath = ^"/root/GameState"

static var has_start: bool = true   ## The tests and the capture tool turn it off, to begin in the game.

var _player: Player
var _hud: CanvasLayer
var _shown: MenuScreen   ## The screen that is open, or null in the game.
var _end_timer: Timer
var _curtain: ColorRect   ## The black over everything.


static func make(player: Player, hud: CanvasLayer) -> GameScreens:
	var screens: GameScreens = GameScreens.new()
	screens.name = "Screens"
	screens._player = player
	screens._hud = hud
	screens.process_mode = Node.PROCESS_MODE_ALWAYS   # It goes on while it has stopped the game.
	return screens


func _ready() -> void:
	_end_timer = Timer.new()
	_end_timer.one_shot = true
	_end_timer.process_mode = Node.PROCESS_MODE_PAUSABLE   # The pause menu holds it back too.
	_end_timer.timeout.connect(_open.bind(END_SCREEN))
	add_child(_end_timer)
	_add_curtain()
	var game: Node = get_node_or_null(GAME_STATE)
	if game != null:
		game.connect("items_changed", _on_items_changed)
	if has_start:
		_open(START_SCREEN)
		_player.set_physics_process(false)
		_fade_curtain(0.0)


func _process(_delta: float) -> void:
	if not Input.is_action_just_pressed(PAUSE):
		return
	if _shown == null:
		_open(PAUSE_MENU)
	elif _shown.can_close_now():
		_close()


## The screen that is open, or null in the game.
func shown() -> MenuScreen:
	return _shown


func _open(scene: PackedScene) -> void:
	_shown = scene.instantiate() as MenuScreen
	_shown.chosen.connect(_on_chosen)
	_shown.closed.connect(_on_closed)
	add_child(_shown)
	_hud.hide()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().paused = scene != START_SCREEN


## The game goes on where it was.
func _close() -> void:
	_shown.close()
	_shown = null
	Input.mouse_mode = Input.MOUSE_MODE_HIDDEN
	get_tree().paused = false


## The HUD comes back once the screen has faded out, unless another has opened since.
func _on_closed() -> void:
	_hud.visible = _shown == null


## What the choices do, by their buttons' names in the screens' scenes.
func _on_chosen(choice: StringName) -> void:
	match choice:
		&"Play":
			_close()
			_player.feel_floor()   # He stands on it at once, instead of falling for a frame.
			_player.set_physics_process(true)
		&"Continue", &"KeepExploring":
			_close()
		&"StartOver":
			set_process(false)   # Pausing does nothing any more.
			_fade_curtain(1.0).tween_callback(_start_over)
		&"Quit":
			get_tree().quit()
		_:
			push_error("No screen knows the choice %s" % choice)


func _start_over() -> void:
	get_tree().paused = false
	get_node(GAME_STATE).call("start_over")
	get_tree().reload_current_scene()


func _add_curtain() -> void:
	var layer: CanvasLayer = CanvasLayer.new()
	layer.name = "Curtain"
	layer.layer = CURTAIN_LAYER
	_curtain = ColorRect.new()
	_curtain.color = Color(Color.BLACK, 1.0 if has_start else 0.0)
	_curtain.mouse_filter = Control.MOUSE_FILTER_IGNORE   # The mouse goes through it, to the choices.
	_curtain.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layer.add_child(_curtain)
	add_child(layer)


func _fade_curtain(alpha: float) -> Tween:
	var fade: Tween = create_tween().set_ignore_time_scale()   # A hit may have stopped the game's time.
	fade.tween_property(_curtain, "color:a", alpha, CURTAIN_SECONDS)
	return fade


func _on_items_changed() -> void:
	var game: Node = get_node(GAME_STATE)
	if bool(game.get(END_FLAG)):
		game.disconnect("items_changed", _on_items_changed)   # Once a game.
		_end_timer.start(END_DELAY)
