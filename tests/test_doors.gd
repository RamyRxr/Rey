extends "res://tests/game_test.gd"
## The Main House's door: up takes Rey into the hall and interact brings him back out, standing on
## the floor each time.

const HOUSE: String = "main_house"
const HALL: String = "main_house_hall"
const AT_THE_DOOR: Vector2 = Vector2(2832.0, 860.0)   ## In front of the painted door.


func run() -> void:
	go(HOUSE, AT_THE_DOOR)
	await frames(40)
	check(current() == HOUSE and rey.is_on_floor(), "Rey stands at the Main House's door")
	await tap("up")
	await frames(56)
	check(current() == HALL and rey.is_on_floor(), "up takes him into the hall (%s)" % current())
	check(rooms().has("vault"), "the vault below the hall is loaded with it")
	await tap("interact")
	await frames(56)
	check(current() == HOUSE and rey.is_on_floor() and spot(HOUSE).distance_to(AT_THE_DOOR) < 120.0,
			"interact takes him back out by the door (%s at %s)" % [current(), spot(HOUSE).round()])
