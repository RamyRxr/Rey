"""The palette of docs/visual_plan.md (section 3), as linear RGBA colours for Blender.

Blender's colour inputs are scene-linear, so every hex value is converted from sRGB.
"""
from __future__ import annotations

Color = tuple[float, float, float, float]

_SRGB_LINEAR_KNEE = 0.04045
_SRGB_LINEAR_SLOPE = 12.92
_SRGB_OFFSET = 0.055
_SRGB_GAMMA = 2.4
_HEX_DIGITS = 6
_BYTE = 255.0


def _to_linear(value: float) -> float:
    if value <= _SRGB_LINEAR_KNEE:
        return value / _SRGB_LINEAR_SLOPE
    return ((value + _SRGB_OFFSET) / (1.0 + _SRGB_OFFSET)) ** _SRGB_GAMMA


def hex_color(value: str, alpha: float = 1.0) -> Color:
    """A linear RGBA colour from an sRGB hex string such as "#7FF3FF"."""
    digits = value.removeprefix("#")
    if len(digits) != _HEX_DIGITS:
        raise ValueError(f"Expected a colour like #7FF3FF, got {value}")
    red, green, blue = (_to_linear(int(digits[i:i + 2], 16) / _BYTE) for i in (0, 2, 4))
    return (red, green, blue, alpha)


def mix(first: Color, second: Color, amount: float) -> Color:
    """A colour part of the way from first to second."""
    red, green, blue, alpha = (a + (b - a) * amount for a, b in zip(first, second))
    return (red, green, blue, alpha)


def scaled(color: Color, factor: float) -> Color:
    """A colour made brighter (factor > 1) or darker (factor < 1), keeping its alpha."""
    return (color[0] * factor, color[1] * factor, color[2] * factor, color[3])


# Main ramp, from shadow to light.
ABYSS = hex_color("#070B14")
DEEP_NIGHT = hex_color("#0D1A2B")
SHADOW_BLUE = hex_color("#14283D")
TEAL_SHADOW = hex_color("#1A3A47")
TEAL_MID = hex_color("#23545A")
MOSS_TEAL = hex_color("#2F6E66")
SAGE = hex_color("#4E8A72")
LEAF_GREEN = hex_color("#7FAE6A")
WARM_GREEN_GOLD = hex_color("#B8C76A")
GOLD_LIGHT = hex_color("#F2D27A")
PALE_GOLD = hex_color("#FBE9B0")

# Atmosphere of the far layers.
FAR_HAZE = hex_color("#5E7FA0")
PALE_HAZE = hex_color("#9DB8CF")
MIST = hex_color("#CFE0EA")

# Glow accents.
SPIRIT_CYAN = hex_color("#7FF3FF")
PALE_CYAN = hex_color("#C8FBFF")
FIREFLY_GOLD = hex_color("#FFD86B")
SPORE_PINK = hex_color("#FF8FD1")
RUNE_BLUE = hex_color("#6FB8FF")

# Deep Elderwood key light.
MOONLIGHT = hex_color("#9DE6FF")
BLACK = (0.0, 0.0, 0.0, 1.0)
