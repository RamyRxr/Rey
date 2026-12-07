extends "res://tests/game_test.gd"
## The HUD's pictures (scenes/ui/hud.gd): the charge vessel's glass fills with its light as Rey's
## charge grows, and the whole vessel glows when he has all of it; a gem cracks, breaks and goes dark
## when he loses a mask, and shines again when he heals; a throwing dagger goes dark while it is out.

const SQUARE: String = "village_square"
const SQUARE_FLOOR: Vector2 = Vector2(1500.0, 912.0)
const FPS: float = 60.0         ## The tests' frame rate (--fixed-fps).
const SOME_CHARGE: int = 50
const NEAR: float = 0.001
const BACK_FRAMES: int = 150    ## A thrown dagger is back in his hand within this many frames.

var hud: Hud


func run() -> void:
	hud = main.get_node("HUD/Bar") as Hud
	go(SQUARE, SQUARE_FLOOR)
	await frames(10)
	await _vessel()
	await _gems()
	await _daggers()


func _vessel() -> void:
	check(hud.glass().size.x > 0.0 and Rect2(Vector2.ZERO, Hud.VESSEL_EMPTY.get_size()).encloses(hud.glass()),
			"the vessel's glass is found in its picture (%s)" % hud.glass())
	rey.call("_set_charge", 0)
	check(hud.light_share() == 0.0 and hud.vessel_picture() == Hud.VESSEL_EMPTY, "no charge: the vessel is empty")
	rey.call("_set_charge", SOME_CHARGE)
	var share: float = float(SOME_CHARGE) / float(rey.charge_max)
	check(absf(hud.light_share() - share) < NEAR and hud.vessel_picture() == Hud.VESSEL_EMPTY,
			"some charge: its light fills that share of the glass (%.2f)" % hud.light_share())
	rey.call("_set_charge", rey.charge_max)
	check(hud.vessel_picture() == Hud.VESSEL_FULL, "all of it: the whole vessel glows")
	rey.call("_set_charge", 0)


func _gems() -> void:
	var last: int = rey.health.max_health - 1
	check(range(rey.health.max_health).all(func(index: int) -> bool: return hud.gem_picture(index) == Hud.GEM_FULL),
			"full health: every gem shines")
	rey.health.take_damage(1)
	await frames(1)
	check(hud.gem_picture(last) == Hud.GEM_CRACKING and hud.gem_picture(last - 1) == Hud.GEM_FULL,
			"a mask lost: its gem cracks, the others still shine")
	await frames(ceili(Hud.CRACK_TIME * FPS) + 1)
	check(hud.gem_picture(last) == Hud.GEM_BREAKING, "...then breaks...")
	await frames(ceili(Hud.BREAK_TIME * FPS) + 1)
	check(hud.gem_picture(last) == Hud.GEM_EMPTY, "...then is dark")
	rey.health.heal(1)
	check(hud.gem_picture(last) == Hud.GEM_FULL, "healed: it shines again")
	await frames(60)
	rey.health.take_damage(2)
	await frames(1)
	check(hud.gem_picture(last) == Hud.GEM_CRACKING and hud.gem_picture(last - 1) == Hud.GEM_CRACKING,
			"two masks lost at once: both gems crack")
	rey.health.refill()
	await frames(60)


func _daggers() -> void:
	check(hud.dagger_picture(0) == Hud.DAGGER_GLOWING and hud.dagger_picture(1) == Hud.DAGGER_GLOWING,
			"both daggers in his hand: both glow")
	rey.face(1.0)
	await tap("secondary")
	check(hud.dagger_picture(0) == Hud.DAGGER_GLOWING and hud.dagger_picture(1) == Hud.DAGGER_GONE,
			"one thrown: it is dark while it is out")
	await frames(BACK_FRAMES)
	check(hud.dagger_picture(1) == Hud.DAGGER_GLOWING, "back in his hand: it glows again")
