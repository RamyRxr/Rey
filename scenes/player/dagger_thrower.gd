class_name DaggerThrower
extends Node
## Rey's two throwing daggers: blue spirit copies of the Blue Dagger (the real one stays in his hand).
## Secondary throws one the way he faces while he has one in hand, running, jumping or standing; with
## both out, it calls them back. Each flies out and comes back on its own (ThrownDagger). They hurt,
## but fill no charge: only the Blue Dagger's own strikes and parries do. Nothing happens while he is
## dead or held still (a door's fade); moved far (a door, coming back to life), he has them back.

signal daggers_changed(in_hand: int, total: int)

const COUNT: int = 2
const HAND: Vector2 = Vector2(40.0, -84.0)   ## Where a dagger leaves him, facing right (px from his feet).
const THROW_STATES: Array[StringName] = [&"Idle", &"Run", &"Jump", &"Fall"]

var _player: Player
var _out: Array[ThrownDagger] = []


func setup(player: Player) -> void:
	_player = player


## How many daggers he has to throw.
func in_hand() -> int:
	return COUNT - _out.size()


func _physics_process(_delta: float) -> void:
	if _player == null or not _can_use() or not Input.is_action_just_pressed("secondary"):
		return
	if in_hand() == 0:
		call_back()
	elif THROW_STATES.has(_player.states.current.name):
		_throw()


## Not while he is dead, nor while he is held still (his own physics stopped: a door's fade).
func _can_use() -> bool:
	return _player.is_physics_processing() and not _player.states.is_in(&"Death")


## Calls every dagger out back to his hand.
func call_back() -> void:
	for dagger: ThrownDagger in _out:
		dagger.come_back()


## Puts them all back in his hand at once (he came back to life, or went through a door).
func gather() -> void:
	for dagger: ThrownDagger in _out:
		dagger.queue_free()
	_out.clear()
	daggers_changed.emit(in_hand(), COUNT)


func _throw() -> void:
	var dagger: ThrownDagger = ThrownDagger.new()
	dagger.setup(_player, _player.facing)
	_player.get_parent().add_child(dagger)
	dagger.global_position = _player.global_position + Vector2(HAND.x * _player.facing, HAND.y)
	dagger.caught.connect(_on_caught.bind(dagger))
	_out.append(dagger)
	_player.look.throw()
	daggers_changed.emit(in_hand(), COUNT)


func _on_caught(dagger: ThrownDagger) -> void:
	_out.erase(dagger)
	daggers_changed.emit(in_hand(), COUNT)
