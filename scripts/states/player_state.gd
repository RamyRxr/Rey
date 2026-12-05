class_name PlayerState
extends Node
## One of Rey's states (scripts/states/). Each moves him its own way every physics frame and says
## when to change to another state. What they share is here.

var player: Player
var machine: StateMachine


func enter(_previous: StringName) -> void:
	pass


func exit() -> void:
	pass


func physics_update(_delta: float) -> void:
	pass


## Dash, parry, climb, attack or heal, if asked for and possible: true if the state changed.
func try_actions(is_grounded: bool) -> bool:
	if player.wants_dash():
		machine.change(&"Dash")
		return true
	if player.wants_parry():
		machine.change(&"Parry")
		return true
	if player.wants_climb():
		machine.change(&"Climb")
		return true
	if player.wants_attack():
		machine.change(&"Attack")
		return true
	if is_grounded and player.can_heal() and Input.is_action_pressed("heal"):
		machine.change(&"Heal")
		return true
	return false


## The right state for where Rey is now, once a state is done.
func settle() -> void:
	if not player.is_on_floor():
		machine.change(&"Fall")
	elif not is_zero_approx(player.move_input()):
		machine.change(&"Run")
	else:
		machine.change(&"Idle")
