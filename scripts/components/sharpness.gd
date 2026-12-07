class_name Sharpness
## How to filter a drawing made bigger than it is shown (Rey's frames and the HUD's pictures are made
## at twice their size in the game). The game is drawn at the screen's own resolution, so a big
## screen shows them bigger: shown at least SHARP_SCALE of their pixels' size, they skip their
## smaller copies (mipmaps) and stay sharp. Shown smaller (half, on a 1080p screen), they blend
## them, or their fine lines would shimmer as they move.

const SHARP_SCALE: float = 0.7


## The filter for a drawing shown at this share of its pixels' size in the game, in this viewport.
static func filter_for(shown: float, viewport: Viewport) -> CanvasItem.TextureFilter:
	var on_screen: float = absf(shown) * viewport.get_stretch_transform().get_scale().x
	if on_screen >= SHARP_SCALE:
		return CanvasItem.TEXTURE_FILTER_LINEAR
	return CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
