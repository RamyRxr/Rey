extends "res://tests/game_test.gd"
## Kobo's soldiers: where they stand, the sword soldier's charge, slash and shield, the crossbow
## soldier's bolt (which Rey's strike breaks), touching them, the dead staying dead until Rey dies,
## and the save point being safe from them. Their drawings, and Kobo's, are placed as their frames say.

const SQUARE: String = "village_square"
const FARM: String = "farmlands"
const HOUSE: String = "main_house"
const HOME: String = "reys_home"
const FAR: Vector2 = Vector2(300.0, 900.0)   ## Rey's Home: far from the square, which then unloads.
const BALE_LEFT: float = 1600.0    ## The big hay bale in the Farmlands, from here...
const BALE_RIGHT: float = 1750.0   ## ...to here (px from the room's left)...
const BALE_TOP: float = 700.8      ## ...its top this high (px from the room's top),
const BALE_NEAR: float = 20.0      ## give or take this much (it slopes down at its ends).
const LANDING: int = 30            ## Frames a soldier may take to land where he stands.

var rey_hits: int = 0


func has_enemies() -> bool:
	return true


func run() -> void:
	rey.health.max_health = 999
	rey.health.refill()
	rey.health.damaged.connect(func(_amount: int) -> void: rey_hits += 1)
	go(SQUARE, FAR)
	await frames(10)
	check(_count(SQUARE, SwordSoldier) == 3 and _count(SQUARE, CrossbowSoldier) == 2,
			"the square has 3 sword soldiers and 2 crossbowmen")
	go(FARM, FAR)
	await frames(10)
	check(_count(FARM, SwordSoldier) == 1 and _count(FARM, CrossbowSoldier) == 1 and _count(FARM, WalkerBug) == 0,
			"the farm's west field has a sword soldier and a crossbowman (its bugs are in the next field)")
	await _check_bale_crossbowman()
	go(HOUSE, Vector2(300.0, 900.0))
	await frames(10)
	_check_house()
	await _sword()
	await _crossbow()
	await _safe_save_point()
	await _dead_stay_dead()


## The farm's crossbowman stands on the big hay bale, above the path.
func _check_bale_crossbowman() -> void:
	await frames(LANDING)
	var bowmen: Array[Enemy] = _all(FARM, CrossbowSoldier)
	var bowman: Enemy = bowmen[0] if not bowmen.is_empty() else null
	var at: Vector2 = bowman.global_position - room(FARM).global_position if bowman != null else Vector2.ZERO
	check(bowman != null and bowman.is_on_floor() and at.x > BALE_LEFT and at.x < BALE_RIGHT
			and absf(at.y - BALE_TOP) < BALE_NEAR, "the farm's crossbowman stands on the big hay bale (%s)" % at.round())
	_check_drawing_placed(bowman, "a crossbowman")


## A drawing is placed as its frames say (SpriteMotion.hold()): its feet at the origin, at its size.
func _check_drawing_placed(character: Node2D, what: String) -> void:
	var sprite: AnimatedSprite2D = character.get("_sprite") as AnimatedSprite2D if character != null else null
	var frames: SpriteFrames = sprite.sprite_frames if sprite != null else null
	check(frames != null and sprite.offset == frames.get_meta(&"offset", Vector2.ZERO)
			and sprite.scale == Vector2.ONE * float(frames.get_meta(&"scale", 1.0)),
			"%s's drawing is placed as its frames say" % what)


func _check_house() -> void:
	var kobo: Kobo = find_in(HOUSE, func(node: Node) -> bool: return node is Kobo) as Kobo
	var soldiers: Array[Enemy] = _all(HOUSE, SwordSoldier)
	var wall: float = kobo.global_position.x + kobo.arena_to if kobo != null else INF
	check(soldiers.size() == 2 and soldiers.all(func(soldier: Enemy) -> bool:
			return soldier.global_position.x - soldier.leash > wall),
			"the house's 2 soldiers stand (and stay) outside Kobo's arena")
	_check_drawing_placed(kobo, "Kobo")


func _sword() -> void:
	go(SQUARE, FAR)
	await frames(10)
	var soldier: SwordSoldier = _only(SQUARE, SwordSoldier) as SwordSoldier
	place(soldier.global_position + Vector2(-500.0, 0.0))
	rey_hits = 0
	var states: Array[StringName] = []
	for _frame: int in 240:
		await frames(1)
		if not states.has(soldier.state):
			states.append(soldier.state)
	check(states.has(&"alert") and states.has(&"chase") and states.has(&"windup") and states.has(&"slash"),
			"he sees Rey, charges and slashes (%s)" % [states])
	check(rey_hits > 0, "his slash (or touching him) hurts Rey")
	await _shield(soldier)


## Two quick strikes from the front raise his shield; the next from the front bounces off, one
## from behind lands.
func _shield(soldier: SwordSoldier) -> void:
	await _calm(soldier)
	soldier.face(-1.0)
	place(soldier.global_position + Vector2(-120.0, 0.0))   # In front of him.
	rey.strike.direction = Vector2.RIGHT
	await frames(2)
	soldier.hurtbox.receive_hit(rey.strike)
	await frames(3)
	soldier.hurtbox.receive_hit(rey.strike)
	await frames(3)
	check(soldier.state == &"block", "two quick strikes from the front: up goes his shield")
	var health: int = soldier.health.health
	var was_blocked: bool = soldier.hurtbox.blocks(rey.strike)
	check(was_blocked and soldier.health.health == health, "while it is up, a strike from the front bounces off")
	place(soldier.global_position + Vector2(120.0, 0.0))
	await frames(2)
	check(not soldier.hurtbox.blocks(rey.strike), "...but one from behind lands")
	await _leash(soldier)


## Pushed past his leash, he can still walk back, but no farther away.
func _leash(soldier: SwordSoldier) -> void:
	var start: Vector2 = soldier.get("_start")
	soldier.global_position.x = start.x + soldier.leash + 40.0
	await frames(2)
	check(soldier.can_go(-1.0) and not soldier.can_go(1.0), "past his leash, he can go back but not farther")
	soldier.global_position = start
	await frames(2)


func _crossbow() -> void:
	await _fresh(SQUARE)
	var save: Node2D = room(SQUARE).get_node("Markers/SavePoint") as Node2D
	var bowmen: Array[Enemy] = _all(SQUARE, CrossbowSoldier)
	bowmen.sort_custom(func(a: Enemy, b: Enemy) -> bool:   # The one far from the save crystal, where
		return absf(a.global_position.x - save.global_position.x) > absf(b.global_position.x - save.global_position.x))
	for other: Enemy in _all(SQUARE, Enemy):   # Rey isn't safe from him.
		if other != bowmen[0]:
			other.queue_free()
	var bowman: CrossbowSoldier = bowmen[0] as CrossbowSoldier
	place(bowman.global_position + Vector2(600.0, 0.0))   # On his far side from the crystal.
	rey_hits = 0
	rey.set("_invincible_timer", 0.0)
	rey.hurtbox.is_invincible = false
	var bolt: CrossbowBolt = null
	for _frame: int in 180:
		await frames(1)
		bolt = _bolt(SQUARE) if bolt == null else bolt
		if rey_hits > 0:
			break
	check(bolt != null, "the crossbowman aims and shoots a bolt")
	check(rey_hits > 0, "his bolt hits Rey standing in its way")
	await _calm(bowman)
	var flying: CrossbowBolt = CrossbowBolt.new()
	flying.position = room(SQUARE).to_local(rey.global_position + Vector2(-400.0, -100.0))
	room(SQUARE).add_child(flying)
	await frames(2)
	var hurtbox: HurtboxComponent = flying.find_children("*", "HurtboxComponent", false, false)[0] as HurtboxComponent
	hurtbox.receive_hit(rey.strike)
	await frames(2)
	check(not is_instance_valid(flying), "Rey's strike breaks a bolt in the air")


## Resting at the save crystal, Rey is left alone, and no soldier comes near it; a step away, they
## come for him again.
func _safe_save_point() -> void:
	await _fresh(SQUARE)
	var save: Node2D = room(SQUARE).get_node("Markers/SavePoint") as Node2D
	place(save.global_position)
	rey_hits = 0
	var closest: float = INF
	var soldiers: Array[Enemy] = _all(SQUARE, SwordSoldier)
	for _frame: int in 300:
		await frames(1)
		for soldier: Enemy in soldiers:
			closest = minf(closest, absf(soldier.global_position.x - save.global_position.x))
	check(rey_hits == 0 and soldiers.all(func(soldier: Enemy) -> bool: return soldier.state == &"patrol"),
			"resting at the save crystal, Rey is left alone (%d hits)" % rey_hits)
	check(closest >= soldiers[0].save_distance - 10.0, "no soldier comes near the save crystal (closest %d px)" % closest)
	var nearest: Enemy = soldiers[0]
	for soldier: Enemy in soldiers:
		if absf(soldier.global_position.x - save.global_position.x) < absf(nearest.global_position.x - save.global_position.x):
			nearest = soldier
	place(nearest.global_position + Vector2(signf(save.global_position.x - nearest.global_position.x) * -300.0, 0.0))
	var has_noticed: bool = false
	for _frame: int in 120:
		await frames(1)
		has_noticed = has_noticed or nearest.state != &"patrol"
	check(has_noticed, "away from the crystal, they see him again")


## A killed soldier stays dead when Rey leaves and comes back, until Rey dies.
func _dead_stay_dead() -> void:
	await _fresh(SQUARE)
	var soldier: SwordSoldier = _all(SQUARE, SwordSoldier)[0] as SwordSoldier
	var id: String = soldier.id
	soldier.health.take_damage(soldier.health.health)
	await frames(5)
	check(soldier.state == &"dead" and (game.get("killed_enemies") as PackedStringArray).has(id),
			"he dies, and GameState remembers it")
	go(HOME, FAR)
	await frames(10)
	check(not rooms().has(SQUARE), "(from Rey's Home, the square is unloaded)")
	go(SQUARE, FAR)
	await frames(10)
	check(_count(SQUARE, SwordSoldier) == 2, "coming back, the dead soldier stays dead")
	rey.health.take_damage(rey.health.health)
	rey.call("_get_hurt", 1.0)   # As a blow would: hurt, then dying.
	for _frame: int in 600:   # His death plays out, then the game brings him back.
		await frames(1)
		if (game.get("killed_enemies") as PackedStringArray).is_empty() and not rey.health.is_dead():
			break
	await frames(10)
	go(SQUARE, FAR)
	await frames(10)
	check(_count(SQUARE, SwordSoldier) == 3, "once Rey dies, every soldier is back")


## The room unloaded and loaded again: all its enemies back where they started.
func _fresh(key: String) -> void:
	go(HOME, FAR)
	await frames(10)
	go(key, FAR)
	await frames(10)


## Keeps the enemy from doing anything for now, as if it had just started patrolling far away.
func _calm(enemy: Enemy) -> void:
	enemy.stop_attack()
	enemy.velocity = Vector2.ZERO
	enemy.set("_state_time", 0.0)
	enemy.set("state", &"patrol")
	place(enemy.global_position + Vector2(0.0, -2000.0))   # Out of sight.
	await frames(2)


func _bolt(key: String) -> CrossbowBolt:
	return find_in(key, func(node: Node) -> bool: return node is CrossbowBolt) as CrossbowBolt


func _all(key: String, kind: Script) -> Array[Enemy]:
	var found: Array[Enemy] = []
	for child: Node in room(key).get_children():
		if child is Enemy and is_instance_of(child, kind) and (child as Enemy).state != &"dead":
			found.append(child as Enemy)
	return found


func _count(key: String, kind: Script) -> int:
	return _all(key, kind).size()


## The room's first enemy of that kind; every other enemy in the room is taken away.
func _only(key: String, kind: Script) -> Enemy:
	var kept: Enemy = _all(key, kind)[0]
	for child: Node in room(key).get_children():
		if child is Enemy and child != kept:
			child.queue_free()
	return kept
