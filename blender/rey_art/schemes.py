"""Colour schemes: the same room recoloured as a cool teal dusk (the game's) or a golden afternoon.

A scheme maps each sRGB hex colour of the art to its own: "golden" keeps them as painted, and
"teal" turns warm hues (browns, ambers) to teal-blue, pale warm ones to pale cyan and greens to
teal-green, keeping each colour's lightness so the values (the darks and lights) stay the same.
Lamp and window light is not passed through a scheme: it stays warm in both.

Pure Python (no Blender), so it can be unit tested.
"""
from __future__ import annotations

import colorsys

SCHEMES = ("golden", "teal")
DEFAULT_SCHEME = "teal"     # Chosen for the West Village on 2026-11-21.
WARM_HUES = (330.0, 70.0)   # Hues (degrees) counted as warm: from reds round through ambers.
GREEN_LIMIT = 175.0         # Hues from WARM_HUES[1] up to here count as greens.
WARM_TARGET = 205.0         # Where warm hues go in the teal scheme: a teal-blue.
PALE_TARGET = 188.0         # Where pale warm colours (edges, haze near the sun) go: a pale cyan.
GREEN_TARGET = 165.0        # Where greens go: a teal-green.
PALE_VALUE = 0.7            # A colour this bright...
PALE_SATURATION = 0.55      # ...and at most this saturated counts as pale.
SATURATION_BOOST = 1.08
_BYTE = 255


def recolor_hex(code: str, scheme: str) -> str:
    """The sRGB hex colour code ("#RRGGBB") in a scheme's colours."""
    if scheme not in SCHEMES:
        raise ValueError(f"Unknown colour scheme {scheme!r}; use one of {', '.join(SCHEMES)}")
    digits = code.removeprefix("#")
    if len(digits) != 6:
        raise ValueError(f"Expected a colour like #7FF3FF, got {code}")
    if scheme == "golden":
        return "#" + digits.upper()
    red, green, blue = (int(digits[index:index + 2], 16) / _BYTE for index in (0, 2, 4))
    hue, saturation, value = colorsys.rgb_to_hsv(red, green, blue)
    degrees = hue * 360.0
    if degrees >= WARM_HUES[0] or degrees < WARM_HUES[1]:
        target = PALE_TARGET if value > PALE_VALUE and saturation < PALE_SATURATION else WARM_TARGET
    elif degrees < GREEN_LIMIT:
        target = GREEN_TARGET
    else:
        return "#" + digits.upper()
    turned = colorsys.hsv_to_rgb(target / 360.0, min(1.0, saturation * SATURATION_BOOST), value)
    return "#" + "".join(f"{round(channel * _BYTE):02X}" for channel in turned)
