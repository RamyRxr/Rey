class_name KoboKey
extends Pickup
## The key Kobo drops when he dies: blackened iron with red cracks. It pops up where he fell, then
## floats there as any Pickup until Rey takes it (GameState.has_kobo_key).

const POP_HEIGHT: float = 110.0      ## It pops up this high...
const POP_SECONDS: float = 0.45      ## ...this fast.


func _init() -> void:
	item = Item.KOBO_KEY


func _ready() -> void:
	super()
	create_tween().tween_property(self, "position:y", position.y - POP_HEIGHT, POP_SECONDS) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
