extends "res://tests/game_test.gd"
## The game draws at the screen's own resolution (stretch mode canvas_items): the view still holds
## 1920 x 1080 px of the world, but on a bigger screen the drawings are drawn bigger, not stretched.
## Drawings made bigger than they are shown (Rey's frames, the HUD's pictures, made at twice their
## size) are then filtered by how big the screen shows them (Sharpness): sharp from 70% of their
## pixels' size, smooth below it (a 1080p screen shows them at half).

const BASE: Vector2 = Vector2(1920.0, 1080.0)
const SCREEN_1080P: Vector2i = Vector2i(1920, 1080)
const BIG_SCREEN: Vector2i = Vector2i(2880, 1620)   ## 2880 px wide: it shows the game 1.5 times bigger.

var hud: Hud


func run() -> void:
	hud = main.get_node("HUD/Bar") as Hud
	check(root.content_scale_mode == Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
			and Vector2(root.content_scale_size) == BASE and root.get_visible_rect().size == BASE,
			"the game is drawn at the screen's resolution, its view still 1920 x 1080 px of the world")
	var window: Vector2i = root.size   # Headless, the window is tiny: these tests give it real screens' sizes.
	root.size = SCREEN_1080P
	await frames(2)
	check(_rey_filter() == CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
			and hud.texture_filter == CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS,
			"on a 1080p screen, Rey and the HUD (shown at half their pictures' size) are smoothed")
	root.size = BIG_SCREEN
	await frames(2)
	check(root.get_visible_rect().size == BASE and _rey_filter() == CanvasItem.TEXTURE_FILTER_LINEAR
			and hud.texture_filter == CanvasItem.TEXTURE_FILTER_LINEAR,
			"on a screen 2880 px wide, the view is the same and they are drawn sharp")
	root.size = SCREEN_1080P
	await frames(2)
	check(_rey_filter() == CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS, "back on a 1080p screen, smoothed again")
	root.size = window


func _rey_filter() -> CanvasItem.TextureFilter:
	return (rey.look.get("_sprite") as AnimatedSprite2D).texture_filter
