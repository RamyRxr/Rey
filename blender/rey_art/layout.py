"""Where each parallax layer goes: the layer settings and the screen they are rendered for.

Pure Python (no Blender), so it is unit tested on its own.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import palette
from .grid import Window
from .palette import Color

PIXELS_PER_TILE = 48


@dataclass(frozen=True)
class LayerSpec:
    """One parallax layer: how it scrolls in Godot and how it is rendered."""

    name: str
    scroll: float                 # Parallax2D scroll_scale: 1 moves with the gameplay.
    haze: float = 0.0             # How far the layer fades into its fog colour.
    mist: float = 0.0             # Extra fog near the ground.
    fog_color: Color = palette.PALE_HAZE
    mist_color: Color | None = None  # The fog's colour down at the mist floor (fog_color if None).
    has_glow: bool = False        # Also render <name>_glow.png.
    painterly: float = 0.0        # Kuwahara brush size in px (0 is off).
    blur: float = 0.0             # Blur in px, for depth of field (0 is off).
    is_opaque: bool = False       # The sky: no transparency.
    is_additive: bool = False     # Light shafts: light on black, added in Godot.
    is_front: bool = False        # Drawn in front of Rey and the enemies.
    # Y range of the layer's fog volume. EEVEE only draws volumes through a perspective camera,
    # so these layers use a far-away telephoto camera, which looks almost orthographic.
    volume_depth: tuple[float, float] | None = None


@dataclass(frozen=True)
class ScreenView:
    """The screen being rendered (in room tiles) and how far each layer reaches past it.

    A layer that scrolls at s needs s times the gameplay margin, so the camera can pan by up
    to the margin without showing a layer's edge.
    """

    window: Window
    margin_x: int   # Gameplay margin in px, on each side.
    margin_y: int

    def margin_px(self, scroll: float) -> tuple[int, int]:
        """The layer's margin in px on each side: the gameplay margin scaled by its scroll."""
        return round(self.margin_x * scroll), round(self.margin_y * scroll)

    def size_px(self, scroll: float) -> tuple[int, int]:
        """The layer image's size in px: the screen plus its margin on both sides."""
        margin_x, margin_y = self.margin_px(scroll)
        return (round(self.window.width * PIXELS_PER_TILE) + 2 * margin_x,
                round(self.window.height * PIXELS_PER_TILE) + 2 * margin_y)

    def top_left_px(self, scroll: float) -> tuple[float, float]:
        """Where the layer's top-left corner is, in room pixels, when the view starts at the window."""
        margin_x, margin_y = self.margin_px(scroll)
        return (self.window.left * PIXELS_PER_TILE - margin_x, self.window.top * PIXELS_PER_TILE - margin_y)

    def reach(self, scroll: float) -> Window:
        """The part of the layer's own space that its image covers, in tiles."""
        margin_x, margin_y = self.margin_px(scroll)
        return self.window.grown(margin_x / PIXELS_PER_TILE, margin_y / PIXELS_PER_TILE)
