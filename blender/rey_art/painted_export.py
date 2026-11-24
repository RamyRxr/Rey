"""Writes a cut painting as the room's layers: images at the game's size plus layers.json.

The painting is scaled to the room's width, then its top is cropped so the path meets the level
grid's ground line. Layers that scroll slower or faster than the gameplay are shifted so they line
up as painted when the camera is in the middle of the room.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import painted_home as home
from . import painted_motion as motion
from .cutting import Layers
from .layout import PIXELS_PER_TILE, RoomView
from .raster import Array, blur, dilate, polygon_mask, resized, save_image, sharpened, smoothstep

SKY_SCROLL = 0.86
FOREST_SCROLL = 0.92
FRONT_SCROLL = 1.08
FRONT_PAD = 60            # The corner's leaves are continued this far past the painting's edge, px.
SHARPEN = 0.35            # Makes up for the softness of scaling up.
SHARPEN_SIZE = 1.1
WATER_FRONT_ALPHA = 0.78
SWING_SECONDS = 4.0       # Each of these divides motion.LOOP_SECONDS, so the Blender loop is seamless.
LANTERN_SECONDS = 3.0
BOAT_SECONDS = 6.0
WARM = "#FFB45A"
COOL = "#A1F2FF"
MIST = "#7FA9C4"


@dataclass(frozen=True)
class Placement:
    """How painting pixels become room pixels."""

    scale: float
    top: float   # Scaled pixels cropped off the top.
    view: RoomView

    @staticmethod
    def for_room(view: RoomView) -> "Placement":
        scale = view.width * PIXELS_PER_TILE / home.PAINTING_SIZE[0]
        return Placement(scale, round(home.PATH_Y * scale - home.GROUND_ROW * PIXELS_PER_TILE), view)

    def point(self, x: float, y: float) -> tuple[float, float]:
        return x * self.scale, y * self.scale - self.top

    def tiles(self, x: float, y: float, scroll: float = 1.0) -> tuple[float, float]:
        """A painting point in tiles of a layer's own space."""
        room_x, room_y = self.point(x, y)
        shift_x, shift_y = self.shift(scroll)
        return (room_x + shift_x) / PIXELS_PER_TILE, (room_y + shift_y) / PIXELS_PER_TILE

    def shift(self, scroll: float) -> tuple[float, float]:
        """Where a layer's painting starts so it lines up when the camera is in mid-room, px."""
        travel_x, travel_y = self.view.travel()
        return (-travel_x * PIXELS_PER_TILE / 2.0 * (1.0 - scroll), -travel_y * PIXELS_PER_TILE / 2.0 * (1.0 - scroll))

    def scaled(self, length: float) -> float:
        return length * self.scale


@dataclass(frozen=True)
class Export:
    """Collects the manifest while the images are written."""

    folder: Path
    place: Placement
    entries: list[dict[str, object]] = field(default_factory=list)
    sprites: dict[str, dict[str, object]] = field(default_factory=dict)
    props: list[dict[str, object]] = field(default_factory=list)


def export(layers: Layers, view: RoomView, folder: Path, kept_sprites: dict[str, dict[str, object]]) \
        -> dict[str, object]:
    """Writes every image and returns the manifest for layers.json."""
    out = Export(folder, Placement.for_room(view), sprites=dict(kept_sprites))
    shape = layers.room.shape[:2]
    room_map = motion.motion_map(shape, motion.ROOM_ZONES, motion.ROOM_STILL)
    _save_map(out, "room", room_map)
    _save_map(out, "forest", motion.motion_map(shape, motion.FOREST_ZONES, motion.FOREST_STILL))
    _layer(out, "sky", layers.sky, SKY_SCROLL)
    _layer(out, "forest", layers.forest, FOREST_SCROLL, wind=("forest", 0.0))
    _layer(out, "river", layers.water, 1.0, effect=_water_effect(out.place))
    _layer(out, "air", layers.smoke, 1.0, effect=_smoke_effect(out.place))
    _layer(out, "gameplay", layers.room, 1.0, wind=("room", 1.0))
    _layer(out, "river_front", _river_front(layers.water), 1.0, effect=_water_effect(out.place), front=True)
    _layer(out, "shore", _faded(layers.room, polygon_mask(shape, home.SHORE_FRONT)), 1.0, wind=("room", 1.0), front=True)
    _front_layer(out, layers.front)
    _add_props(out, layers)
    return _manifest(out, view)


# --- Images --------------------------------------------------------------------------------------

def scaled_up(image: Array, place: Placement) -> Array:
    """A layer at the room's size (straight alpha), cropped to the room's height."""
    height, width = image.shape[:2]
    big_width, big_height = round(width * place.scale), round(height * place.scale)
    alpha = image[..., 3:]
    held = np.concatenate([image[..., :3] * alpha, alpha], axis=-1)
    big = resized(held, big_width, big_height)
    solid = resized(image[..., :3], big_width, big_height)
    share = big[..., 3:]
    color = np.where(share > 0.02, big[..., :3] / np.maximum(share, 0.02), solid)
    color = sharpened(np.clip(color, 0.0, 1.0), SHARPEN, SHARPEN_SIZE)
    whole = np.concatenate([color, share], axis=-1)
    room_height = round(place.view.height * PIXELS_PER_TILE)
    top = round(place.top)
    missing = max(0, top + room_height - whole.shape[0])
    padded = np.pad(whole, ((0, missing), (0, 0), (0, 0)), mode="edge")
    return padded[top:top + room_height]


def _visible_box(image: Array, margin: int = 16) -> tuple[int, int, int, int]:
    """Left, top, right, bottom of the part that is not transparent, with room to sway into."""
    rows, columns = np.nonzero(image[..., 3] > 0.004)
    if rows.size == 0:
        raise ValueError("The layer is empty")
    height, width = image.shape[:2]
    return (max(0, int(columns.min()) - margin), max(0, int(rows.min()) - margin),
            min(width, int(columns.max()) + 1 + margin), min(height, int(rows.max()) + 1 + margin))


def _layer(out: Export, name: str, image: Array, scroll: float, wind: tuple[str, float] | None = None,
           effect: dict[str, object] | None = None, front: bool = False) -> None:
    big = scaled_up(image, out.place)
    left, top, right, bottom = _visible_box(big)
    shift_x, shift_y = out.place.shift(scroll)
    _add_entry(out, name, big[top:bottom, left:right], (left + shift_x, top + shift_y), scroll, wind, effect, front,
               (shift_x, shift_y))


def _add_entry(out: Export, name: str, image: Array, at: tuple[float, float], scroll: float,
               wind: tuple[str, float] | None, effect: dict[str, object] | None, front: bool,
               map_at: tuple[float, float]) -> None:
    file = f"{name}_0.webp"
    opaque = bool((image[..., 3] > 0.999).all())
    save_image(out.folder / file, image[..., :3] if opaque else image)
    entry: dict[str, object] = {
        "name": name, "scroll": scroll, "scale": 1.0, "additive": False, "front": front,
        "size": [round(value * PIXELS_PER_TILE) for value in out.place.view.extent(scroll)],
        "color": [{"file": file, "x": round(at[0], 2), "y": round(at[1], 2)}],
    }
    if wind is not None:
        map_name, push = wind
        width, height = home.PAINTING_SIZE
        entry["motion"] = {
            "kind": "wind", "map": f"motion_{map_name}.png", "push": push,
            "rect": [map_at[0], map_at[1] - out.place.top, width * out.place.scale, height * out.place.scale]}
    elif effect is not None:
        entry["motion"] = effect
    out.entries.append(entry)


def _front_layer(out: Export, image: Array) -> None:
    """The leaves framing the corner, continued past the painting's edge for when the camera gets there."""
    padded = np.pad(image, ((FRONT_PAD, 0), (FRONT_PAD, 0), (0, 0)), mode="reflect")
    place = out.place
    height, width = padded.shape[:2]
    big_width, big_height = round(width * place.scale), round(height * place.scale)
    alpha = resized(padded[..., 3], big_width, big_height)
    color = resized(padded[..., :3], big_width, big_height)
    big = np.concatenate([color, alpha[..., None]], axis=-1)
    left, top, right, bottom = _visible_box(big)
    shift_x, shift_y = place.shift(FRONT_SCROLL)
    pad = FRONT_PAD * place.scale
    at = (left - pad + shift_x, top - pad - place.top + shift_y)
    effect: dict[str, object] = {"kind": "wind", "map": "", "push": 0.0, "sway": motion.FRONT_SWAY,
                                 "rustle": motion.FRONT_RUSTLE,
                                 "rect": [0.0, 0.0, 1.0, 1.0]}
    _add_entry(out, "foreground", big[top:bottom, left:right], at, FRONT_SCROLL, None, effect, True, (0.0, 0.0))


def _save_map(out: Export, name: str, image: Array) -> None:
    save_image(out.folder / f"motion_{name}.png", image)


def _river_front(water: Array) -> Array:
    """The river again, drawn over Rey's legs while he wades."""
    shape = water.shape[:2]
    rows, columns = np.mgrid[:shape[0], :shape[1]].astype(np.float32)
    left, right = home.WADING
    inside = blur(polygon_mask(shape, home.WATER).astype(np.float32), 2.0)
    fade = smoothstep(home.WATERLINE_Y - 3.0, home.WATERLINE_Y + 3.0, rows) * ((columns > left) & (columns < right))
    return np.concatenate([water[..., :3], (inside * fade * WATER_FRONT_ALPHA)[..., None]], axis=-1).astype(np.float32)


def _faded(image: Array, mask: Array) -> Array:
    share = blur(mask.astype(np.float32), 1.2) * dilate(mask, 2)
    return np.concatenate([image[..., :3], image[..., 3:] * share[..., None]], axis=-1)


def _water_effect(place: Placement) -> dict[str, object]:
    return {"kind": "water", "top": round(place.point(0.0, home.SHORE_Y)[1], 2),
            "bottom": round(place.point(0.0, home.WATER_BOTTOM_Y)[1], 2)}


def _smoke_effect(place: Placement) -> dict[str, object]:
    return {"kind": "smoke", "top": round(place.point(0.0, home.SMOKE_TOP_Y)[1], 2),
            "bottom": round(place.point(0.0, home.SMOKE_BOTTOM[1])[1], 2)}


# --- Pieces that move on their own ----------------------------------------------------------------

def _add_props(out: Export, layers: Layers) -> None:
    _prop(out, "lamplight", layers.lamplight, home.LAMP_LIGHT, "air", {"motion": "flicker", "amount": 0.12})
    _prop(out, "boat", layers.boat, home.BOAT_ANCHOR, "air",
          {"motion": "bob", "degrees": 0.7, "lift": 3.0, "seconds": BOAT_SECONDS})
    _prop(out, "swing", layers.swing, home.SWING_PIVOT, "air",
          {"motion": "pendulum", "degrees": 2.2, "seconds": SWING_SECONDS, "shear": True})
    _prop(out, "lantern", layers.lantern, home.LANTERN_PIVOT, "air",
          {"motion": "pendulum", "degrees": 3.0, "seconds": LANTERN_SECONDS})
    _prop(out, "sails", layers.sails, home.SAIL_HUB, "forest", {"motion": "spin", "speed": 0.28}, FOREST_SCROLL)


def _prop(out: Export, name: str, image: Array, anchor: tuple[float, float], layer: str, move: dict[str, object],
          scroll: float = 1.0) -> None:
    big = scaled_up(image, out.place)
    left, top, right, bottom = _visible_box(big)
    anchor_x, anchor_y = out.place.point(*anchor)
    file = f"sprites/{name}.webp"
    save_image(out.folder / file, big[top:bottom, left:right])
    out.sprites[name] = {"file": file, "size": [right - left, bottom - top],
                         "origin": [(left - anchor_x) / PIXELS_PER_TILE, (top - anchor_y) / PIXELS_PER_TILE]}
    x, y = out.place.tiles(*anchor, scroll)
    out.props.append({"sprite": name, "layer": layer, "x": x, "y": y, **move})


# --- layers.json ---------------------------------------------------------------------------------

def _manifest(out: Export, view: RoomView) -> dict[str, object]:
    place = out.place
    return {
        "room": home.ROOM_KEY, "painted": True, "pixels_per_tile": PIXELS_PER_TILE, "room_tiles": [view.width, view.height],
        "screen_tiles": list(view.screen), "layers": out.entries, "sprites": out.sprites, "props": out.props,
        "lights": _lights(place), "beams": _beams(place), "emitters": _emitters(place),
        "water": [{"layer": "river", "painted": True, "color": "#9FD4E6", "rect": _rect(
            place, home.WADING[0], home.WATERLINE_Y, home.WADING[1], home.RIVER_BED_Y)}],
        "life": [{"kind": kind, "x": place.tiles(x, y)[0], "y": place.tiles(x, y)[1]} for kind, x, y in home.ANIMALS],
        "flocks": [{"layer": "sky", "y": 4.2, "every": 18.0, "count": 5}],
        "ledges": [[list(place.tiles(x, y)) for x, y in ledge] for ledge in home.LEDGES],
    }


def _light(place: Placement, layer: str, scroll: float, light: tuple[float, float, float, float], color: str,
           flicker: float) -> dict[str, object]:
    x, y, radius, energy = light
    tile_x, tile_y = place.tiles(x, y, scroll)
    return {"layer": layer, "x": tile_x, "y": tile_y, "radius": place.scaled(radius) / PIXELS_PER_TILE,
            "energy": energy, "flicker": flicker, "color": color}


def _lights(place: Placement) -> list[dict[str, object]]:
    return [_light(place, "sky", SKY_SCROLL, home.SUN_LIGHT, "#FFD58A", 0.0),
            *(_light(place, "forest", FOREST_SCROLL, light, WARM, 0.6) for light in home.VILLAGE_LIGHTS),
            *(_light(place, "gameplay", 1.0, light, WARM, 0.7) for light in home.HUT_LIGHTS),
            _light(place, "gameplay", 1.0, home.LANTERN_LIGHT, WARM, 0.8)]


def _beams(place: Placement) -> list[dict[str, object]]:
    found: list[dict[str, object]] = []
    for x, y, angle, length, width in home.BEAMS:
        tile_x, tile_y = place.tiles(x, y, FOREST_SCROLL)
        found.append({"layer": "forest", "x": tile_x, "y": tile_y, "angle": angle, "energy": 0.05, "color": COOL,
                      "length": place.scaled(length) / PIXELS_PER_TILE, "width": place.scaled(width) / PIXELS_PER_TILE})
    return found


def _rect(place: Placement, left: float, top: float, right: float, bottom: float) -> list[float]:
    (x0, y0), (x1, y1) = place.tiles(left, top), place.tiles(right, bottom)
    return [x0, y0, x1 - x0, y1 - y0]


def _emitters(place: Placement) -> list[dict[str, object]]:
    smoke_x, smoke_y = place.tiles(*home.SMOKE_BOTTOM)
    air = _rect(place, *home.AIR)
    return [
        {"kind": "mist", "layer": "forest", "rect": _rect(place, *home.MIST_BAND), "amount": 5,
         "color": MIST},
        {"kind": "smoke", "layer": "air", "x": smoke_x, "y": smoke_y, "color": "#8FA3B4", "strength": 0.35},
        {"kind": "leaves", "layer": "gameplay", "texture": "leaf", "rect": _rect(place, *home.CROWN), "amount": 6},
        {"kind": "motes", "layer": "gameplay", "rect": air, "amount": 60, "size": [0.015, 0.03], "color": "#CFEFA0"},
        {"kind": "motes", "layer": "gameplay", "rect": air, "amount": 14, "size": [0.04, 0.07], "color": "#E8E58A"},
    ]
