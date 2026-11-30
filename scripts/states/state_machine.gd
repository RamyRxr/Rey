class_name StateMachine
extends Node
## Runs one of its child states at a time (each a PlayerState). The first child is where it starts.

signal state_changed(previous: StringName, current: StringName)

var current: PlayerState
var _states: Dictionary = {}   ## Name -> PlayerState.


func setup(player: Player) -> void:
	for child: Node in get_children():
		var state: PlayerState = child as PlayerState
		if state == null:
			continue
		state.player = player
		state.machine = self
		_states[child.name] = state
	current = get_child(0) as PlayerState
	current.enter(&"")


func physics_update(delta: float) -> void:
	if current != null:
		current.physics_update(delta)


func change(state_name: StringName) -> void:
	var next: PlayerState = _states.get(state_name) as PlayerState
	if next == null:
		push_error("The player has no state '%s'" % state_name)
		return
	var previous: StringName = current.name
	current.exit()
	current = next
	current.enter(previous)
	state_changed.emit(previous, state_name)


func is_in(state_name: StringName) -> bool:
	return current != null and current.name == state_name
