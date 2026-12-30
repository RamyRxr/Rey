class_name ControlsList
extends GridContainer
## What Rey can do, with the key and the gamepad button for each, read from the Input Map: change a key
## there, and it changes here. The keys are named as on the player's own keyboard (a French one has
## Q where an English one has A; an Arabic one's keys go by their Latin letters), and the gamepad's as
## on an Xbox one.

const ROWS: Dictionary = {   ## What Rey does -> its actions.
	"Move": ["move_left", "move_right"],
	"Climb, go through doors": ["up", "down"],
	"Jump (again in the air)": ["jump"],
	"Strike": ["attack"],
	"Dash": ["roll"],
	"Parry": ["parry"],
	"Throw the daggers": ["secondary"],
	"Heal (hold)": ["heal"],
	"Pause": ["pause"],
}
const PAD_BUTTONS: Dictionary = {
	JOY_BUTTON_A: "A", JOY_BUTTON_B: "B", JOY_BUTTON_X: "X", JOY_BUTTON_Y: "Y",
	JOY_BUTTON_LEFT_SHOULDER: "LB", JOY_BUTTON_RIGHT_SHOULDER: "RB", JOY_BUTTON_START: "Start", JOY_BUTTON_BACK: "Back",
	JOY_BUTTON_DPAD_UP: "D-pad", JOY_BUTTON_DPAD_DOWN: "D-pad", JOY_BUTTON_DPAD_LEFT: "D-pad", JOY_BUTTON_DPAD_RIGHT: "D-pad",
}
const PAD_AXES: Dictionary = {
	JOY_AXIS_LEFT_X: "Left stick", JOY_AXIS_LEFT_Y: "Left stick",
	JOY_AXIS_TRIGGER_LEFT: "LT", JOY_AXIS_TRIGGER_RIGHT: "RT",
}
const SHORT_KEYS: Dictionary = {KEY_ESCAPE: "Esc"}   ## The names Godot gives that are too long for a key's cap.
const HEADINGS: PackedStringArray = ["", "Keyboard", "Gamepad"]   ## Over its three columns.
const HEADING: StringName = &"ColumnHeading"   ## Their look, a key's and a button's: Label variations in menu_theme.tres.
const KEY_CAP: StringName = &"KeyCap"
const PAD_CAP: StringName = &"PadCap"
const NO_DISPLAY: String = "headless"  ## The tests' display: it has no keyboard to ask.


func _ready() -> void:
	columns = HEADINGS.size()
	for heading: String in HEADINGS:
		add_child(_words(heading, HEADING))
	for what: String in ROWS:
		add_child(_words(what))
		add_child(_caps(key_names(ROWS[what]), KEY_CAP))
		add_child(_caps(pad_names(ROWS[what]), PAD_CAP))


## The keys for these actions: every one of a lone action, or the first of each of several.
static func key_names(actions: Array) -> PackedStringArray:
	return _names(actions, func(event: InputEvent) -> String:
		return _key_name(event as InputEventKey) if event is InputEventKey else "")


## The gamepad's buttons or sticks for these actions, in the same way.
static func pad_names(actions: Array) -> PackedStringArray:
	return _names(actions, func(event: InputEvent) -> String:
		if event is InputEventJoypadButton:
			return str(PAD_BUTTONS.get((event as InputEventJoypadButton).button_index, ""))
		if event is InputEventJoypadMotion:
			return str(PAD_AXES.get((event as InputEventJoypadMotion).axis, ""))
		return "")


static func _names(actions: Array, name_of: Callable) -> PackedStringArray:
	var names: PackedStringArray = []
	for action: String in actions:
		for event: InputEvent in InputMap.action_get_events(action):
			var its_name: String = name_of.call(event)
			if its_name.is_empty():
				continue
			if not names.has(its_name):   # Left and right are the same stick.
				names.append(its_name)
			if actions.size() > 1:
				break
	return names


static func _key_name(event: InputEventKey) -> String:
	var key: Key = event.keycode
	if event.physical_keycode != KEY_NONE:   # Where the key is; the player's keyboard says which one it is there.
		key = event.physical_keycode if DisplayServer.get_name() == NO_DISPLAY \
				else DisplayServer.keyboard_get_keycode_from_physical(event.physical_keycode)
	return str(SHORT_KEYS.get(key, OS.get_keycode_string(key)))


func _words(text: String, look: StringName = &"") -> Label:
	var label: Label = Label.new()
	label.text = text
	label.theme_type_variation = look
	label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return label


func _caps(names: PackedStringArray, look: StringName) -> HBoxContainer:
	var caps: HBoxContainer = HBoxContainer.new()
	for text: String in names:
		var cap: Label = _words(text, look)
		cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		caps.add_child(cap)
	return caps
