extends "res://tests/game_test.gd"
## Kobo parried by Rey: mid-blow he recoils, his move cut short, and his hook flies back without
## catching Rey, and hangs on the chain he is drawn holding until he puts it away. A parry never takes
## Rey's moment away, though: stuck in an opening, Kobo stays stuck, and a phase change's reel and roar
## still play out.

const HOUSE: String = "main_house"
const FAR_AWAY: Vector2 = Vector2(500.0, 900.0)
const CLOSE: Vector2 = Vector2(1050.0, 900.0)
const KOBO_SEED: int = 1
const SMASH_FROM: float = 200.0   ## Rey stands this far (px) to Kobo's left, in reach of his smash...
const PARRY_EARLY: int = 6        ## ...and parries this many frames before it lands.
const AFTER_PARRY: int = 10       ## Frames to watch after a parry.
const HOOK_FROM: float = 450.0    ## For the hook Rey stands this far away...
const HOOK_NEAR: float = 160.0    ## ...and parries when it is this near (px).
const HOOK_POSES: Array[StringName] = [&"hook_throw", &"hook_pull"]   ## The poses he is drawn holding its chain in.
const ON_DRAWING: int = 6         ## px: a chain's end this close to his drawing is on it.
const SETTLE_FRAMES: int = 20     ## For Rey to land and stand, after he is put somewhere.
const WATCH_FRAMES: int = 300

var kobo: Kobo


func run() -> void:
	go(HOUSE, FAR_AWAY)
	await frames(30)
	kobo = find_in(HOUSE, func(node: Node) -> bool: return node is Kobo) as Kobo
	if kobo == null:
		check(false, "Kobo waits in the courtyard")
		return
	(kobo.get("_rng") as RandomNumberGenerator).seed = KOBO_SEED   # The same fight every run.
	put(HOUSE, CLOSE)
	await frames(20)
	check(kobo.phase == Kobo.Phase.ONE, "Kobo wakes as Rey comes close")
	rey.health.max_health = 999   # He mustn't die while the test watches.
	rey.health.refill()
	await _recoils_mid_blow()
	await _hook_flies_back()
	await _keeps_his_opening()
	await _keeps_a_phase_change()


func _recoils_mid_blow() -> void:
	await _face_off(SMASH_FROM)
	var health: int = rey.health.health
	kobo.call("_run", kobo.call("_move_steps", &"smash"))
	var windup: float = float((kobo.get("_step") as Object).get("seconds"))
	await frames(ceili(windup * FRAMES_PER_SECOND) - PARRY_EARLY)
	await tap("parry")
	await frames(AFTER_PARRY)
	check(rey.health.health == health and _pose() == &"hurt" and (kobo.get("_steps") as Array).is_empty(),
			"parried mid-blow, Kobo recoils, his move cut short (%s; health %d -> %d)" % [_pose(), health, rey.health.health])


func _hook_flies_back() -> void:
	await _face_off(HOOK_FROM)
	var health: int = rey.health.health
	kobo.call("_run", kobo.call("_move_steps", &"hook"))
	await _until_pose(HOOK_POSES[0])
	var hook: KoboHook = null
	for _frame: int in WATCH_FRAMES:
		await frames(1)
		hook = _hook()
		if hook != null and absf(hook.global_position.x - rey.global_position.x) <= HOOK_NEAR:
			break
	var is_thrown: bool = hook != null
	var is_joined: bool = is_thrown and _is_drawn_at(_chain_start(hook))
	await tap("parry")
	var is_turned: bool = false
	var without_hook: int = 0
	while _pose() in HOOK_POSES:
		if is_instance_valid(hook):
			is_turned = is_turned or bool(hook.get("_is_coming_back"))
			is_joined = is_joined and _is_drawn_at(_chain_start(hook))
		else:
			without_hook += 1
		await frames(1)
	check(is_thrown and is_turned and rey.health.health == health,
			"parried, his hook flies back to him without catching Rey (health %d -> %d)" % [health, rey.health.health])
	check(is_joined, "all the while its chain goes on from the one he is drawn holding")
	check(without_hook == 0, "back early, it hangs there until he puts the chain away (%d frames without it)" % without_hook)
	await frames(AFTER_PARRY)
	check(_hook() == null, "...and then it is gone")


func _keeps_his_opening() -> void:
	await _face_off(SMASH_FROM)
	kobo.call("_run", kobo.call("_move_steps", &"leap"))
	if not await _until_pose(&"stunned"):
		check(false, "Kobo lands from his leap, his axe stuck")
		return
	kobo.parried(rey)   # Rey parries his body while he is stuck.
	await frames(1)
	check(_pose() == &"stunned", "stuck in an opening, a parry leaves him stuck: Rey's moment is kept (%s)" % _pose())


func _keeps_a_phase_change() -> void:
	await _face_off(SMASH_FROM)
	kobo.call("_run", kobo.call("_move_steps", &"leap"))
	await _until_pose(&"leap_rise")
	kobo.call("_enter_phase", Kobo.Phase.TWO)   # As if struck mid-leap: the reel and roar wait for him to land.
	await _until_pose(&"leap_land")
	kobo.parried(rey)   # Rey parries his landing blow.
	check(await _until_pose(&"roar"), "parried while a phase change waits, he still reels and roars")


## Kobo back where he waited, idle, and Rey standing distance px to his left, facing him.
func _face_off(distance: float) -> void:
	_hold_kobo()
	kobo.global_position = kobo.get("_start")
	kobo.velocity = Vector2.ZERO
	kobo.call("_face", -1.0)
	place(kobo.global_position + Vector2(-distance, 0.0))
	rey.face(1.0)
	await frames(SETTLE_FRAMES)


func _hold_kobo() -> void:
	call_group(&"kobo_attacks", &"queue_free")
	kobo.set("_steps", [] as Array)
	kobo.set("_step", null)
	kobo.set("_rest", 99.0)
	(kobo.get("_attack") as HitboxComponent).set_on(false)   # As the end of a move would.
	kobo.hurtbox.is_invincible = false
	kobo.call("_set_body_height", 0.0)


## Waits (up to WATCH_FRAMES) for Kobo to strike pose: true if he does.
func _until_pose(pose: StringName) -> bool:
	for _frame: int in WATCH_FRAMES:
		if _pose() == pose:
			return true
		await frames(1)
	return false


## The pose of Kobo's step, or none.
func _pose() -> StringName:
	var step: Object = kobo.get("_step") as Object
	return step.get("animation") as StringName if step != null else &""


## Where the hook's own chain starts (px in the world).
func _chain_start(hook: KoboHook) -> Vector2:
	return (hook.get("_chain") as Line2D).points[0]


## Whether Kobo is drawn at a point of the world, or within ON_DRAWING of it.
func _is_drawn_at(point: Vector2) -> bool:
	var sprite: AnimatedSprite2D = kobo.get("_sprite") as AnimatedSprite2D
	var drawing: Image = sprite.sprite_frames.get_frame_texture(sprite.animation, sprite.frame).get_image()
	var from_middle: Vector2 = sprite.to_local(point) - sprite.offset
	if sprite.flip_h:
		from_middle.x = -from_middle.x
	var pixel: Vector2i = Vector2i(from_middle + Vector2(drawing.get_size()) / 2.0)
	var near: Rect2i = Rect2i(pixel, Vector2i.ONE).grow(ON_DRAWING).intersection(Rect2i(Vector2i.ZERO, drawing.get_size()))
	return near.has_area() and not drawing.get_region(near).is_invisible()


func _hook() -> KoboHook:
	for node: Node in get_nodes_in_group(&"kobo_attacks"):
		if node is KoboHook:
			return node
	return null
