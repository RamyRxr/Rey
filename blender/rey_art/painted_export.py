"""Writes a cut painting as the room's layers: images at the game's size plus layers.json.

The painting is scaled to the room's width, then its top is cropped so the path meets the level
grid's ground line. Layers that scroll slower or faster than the gameplay are shifted so they line
up as painted when the camera is in the middle of the room.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import painted_motion as motion
from .cutting import Layers, fall_name, smoke_name
from .layout import PIXELS_PER_TILE, RoomView
from .painted_room import Fall, Lamp, Light, PaintedRoom, Rect, River, Smoke
from .raster import Array, blur, dilate, polygon_mask, resized, save_image, sharpened, smoothstep

SKY_SCROLL = 0.86
FOREST_SCROLL = 0.92
FRONT_SCROLL = 1.08
FRONT_PAD = 60            # The corner's leaves are continued this far past the painting's edge, px.
SHARPEN = 0.35            # Makes up for the softness of scaling up.
SHARPEN_SIZE = 1.1
WATER_FRONT_ALPHA = 0.78
LANTERN_SECONDS = (3.0, 4.0)  # Divide motion.LOOP_SECONDS, so the Blender loop is seamless.
LANTERN_DEGREES = 3.0
LAMP_FLICKER = 0.12
WARM = "#FFB45A"
COOL = "#A1F2FF"
MIST = "#7FA9C4"
EMBER = "#FF9A3C"
SECRET_GLOW = "#57E6FF"   # Teal magic: a secret door, a crystal key.
EMBERS = 14
INDOOR_DUST = 24     # Specks of dust drifting in a room indoors...
DUST = "#F2C98A"     # ...lit warm by its lamps.


@dataclass(frozen=True)
class Placement:
    """How painting pixels become room pixels."""

    scale: float
    top: float   # Scaled pixels cropped off the top.
    view: RoomView

    @staticmethod
    def for_room(room: PaintedRoom, view: RoomView) -> "Placement":
        scale = view.width * PIXELS_PER_TILE / room.size[0]
        return Placement(scale, round(room.path_y * scale - room.ground_row * PIXELS_PER_TILE), view)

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

    room: PaintedRoom
    folder: Path
    place: Placement
    entries: list[dict[str, object]] = field(default_factory=list)
    sprites: dict[str, dict[str, object]] = field(default_factory=dict)
    props: list[dict[str, object]] = field(default_factory=list)


def export(layers: Layers, room: PaintedRoom, view: RoomView, folder: Path,
           kept_sprites: dict[str, dict[str, object]]) -> dict[str, object]:
    """Writes every image and returns the manifest for layers.json."""
    out = Export(room, folder, Placement.for_room(room, view), sprites=dict(kept_sprites))
    _save_map(out, "room", motion.motion_map(room.shape, room.room_zones, room.room_still))
    if not room.indoors:
        _save_map(out, "forest", motion.motion_map(room.shape, room.forest_zones, room.forest_still))
    _layer(out, "sky", layers["sky"], SKY_SCROLL)
    if not room.indoors:  # Indoors, the night through the windows is all in the sky.
        _layer(out, "forest", layers["forest"], FOREST_SCROLL, wind=("forest", 0.0))
    for index, fall in enumerate(room.falls):
        _layer(out, fall_name(index), layers[fall_name(index)], FOREST_SCROLL, effect=_fall_effect(out.place, fall))
    if room.river:
        _layer(out, "river", layers["water"], 1.0, effect=_water_effect(out.place, room.river))
    for index, smoke in enumerate(room.smokes):
        _layer(out, _air_name(index), layers[smoke_name(index)], 1.0, effect=_smoke_effect(out.place, smoke))
    _layer(out, "gameplay", layers["room"], 1.0, wind=("room", 1.0))
    if room.river:
        _layer(out, "river_front", _river_front(layers["water"], room.river), 1.0,
               effect=_water_effect(out.place, room.river), front=True)
    shore = _faded(layers["room"], polygon_mask(room.shape, room.shore_front))
    _layer(out, "shore", shore, 1.0, wind=("room", 1.0), front=True)
    if layers.has("front"):
        _front_layer(out, layers["front"])
    _add_props(out, layers)
    return _manifest(out, view)


def _air_name(index: int) -> str:
    """The layer a chimney's smoke is in."""
    return f"air_{index}" if index else "air"


def _pieces_layer(room: PaintedRoom) -> tuple[str, bool]:
    """The layer the hanging pieces go in (one that scrolls with the room), and whether they go behind it."""
    if room.indoors:  # In front of the room's walls, which are painted in behind them.
        return "gameplay", False
    if room.smokes:
        return _air_name(0), False
    if room.river:
        return "river", False
    return "gameplay", True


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
    padded = np.pad(whole, ((0, missing), (0, 0), (0, 0)), mode="reflect")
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
        width, height = out.room.size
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


def _river_front(water: Array, river: River) -> Array:
    """The river again, drawn over Rey's legs while he wades."""
    shape = water.shape[:2]
    rows, columns = np.mgrid[:shape[0], :shape[1]].astype(np.float32)
    left, right = river.wading
    inside = blur(polygon_mask(shape, river.outline).astype(np.float32), 2.0)
    fade = smoothstep(river.waterline_y - 3.0, river.waterline_y + 3.0, rows) * ((columns > left) & (columns < right))
    return np.concatenate([water[..., :3], (inside * fade * WATER_FRONT_ALPHA)[..., None]], axis=-1).astype(np.float32)


def _faded(image: Array, mask: Array) -> Array:
    share = blur(mask.astype(np.float32), 1.2) * dilate(mask, 2)
    return np.concatenate([image[..., :3], image[..., 3:] * share[..., None]], axis=-1)


def _water_effect(place: Placement, river: River) -> dict[str, object]:
    return {"kind": "water", "top": round(place.point(0.0, river.shore_y)[1], 2),
            "bottom": round(place.point(0.0, river.bottom_y)[1], 2)}


def _fall_effect(place: Placement, fall: Fall) -> dict[str, object]:
    shift_y = place.shift(FOREST_SCROLL)[1]
    return {"kind": "fall", "top": round(place.point(0.0, fall.top_y)[1] + shift_y, 2),
            "bottom": round(place.point(0.0, fall.bottom_y)[1] + shift_y, 2)}


def _smoke_effect(place: Placement, smoke: Smoke) -> dict[str, object]:
    return {"kind": "smoke", "top": round(place.point(0.0, smoke.top_y)[1], 2),
            "bottom": round(place.point(0.0, smoke.bottom[1])[1], 2)}


# --- Pieces that move on their own ----------------------------------------------------------------

def _add_props(out: Export, layers: Layers) -> None:
    room = out.room
    layer, is_behind = _pieces_layer(room)
    for lamp in room.lamps:
        _prop(out, lamp.label("lamplight"), layers, lamp.light, layer, {"motion": "flicker", "amount": LAMP_FLICKER})
    for piece in room.pieces:
        _prop(out, piece.name, layers, piece.anchor, layer, dict(piece.motion))
    for index, lamp in enumerate(lamp for lamp in room.lamps if lamp.hangs):
        assert lamp.pivot is not None
        seconds = LANTERN_SECONDS[index % len(LANTERN_SECONDS)]  # So they don't all swing together.
        _prop(out, lamp.label("lantern"), layers, lamp.pivot, layer,
              {"motion": "pendulum", "degrees": LANTERN_DEGREES, "seconds": seconds})
    if is_behind:  # Each is moved behind the last, so the one in front comes first.
        out.props[:] = [{**prop, "behind": True} for prop in reversed(out.props)]
    if room.sails:
        _prop(out, room.sails.name, layers, room.sails.anchor, "forest", dict(room.sails.motion), FOREST_SCROLL)


def _prop(out: Export, name: str, layers: Layers, anchor: tuple[float, float], layer: str, move: dict[str, object],
          scroll: float = 1.0) -> None:
    big = scaled_up(layers[name], out.place)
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
    place, room = out.place, out.room
    return {
        "room": room.key, "painted": True, "indoors": room.indoors, "pixels_per_tile": PIXELS_PER_TILE, "room_tiles": [view.width, view.height],
        "screen_tiles": list(view.screen), "layers": out.entries, "sprites": out.sprites, "props": out.props,
        "lights": _lights(place, room), "beams": _beams(place, room), "emitters": _emitters(place, room),
        "water": [_wading(place, room.river)] if room.river else [],
        "life": [{"kind": kind, "x": place.tiles(x, y)[0], "y": place.tiles(x, y)[1]} for kind, x, y in room.animals],
        "flocks": [{"layer": "sky", "y": room.flock_y, "every": 18.0, "count": 5}]
        if room.flock_y and not room.indoors else [],
        "ledges": [[list(place.tiles(x, y)) for x, y in ledge] for ledge in room.ledges],
        "ladders": [_rect(place, area) for area in room.ladders],
    }


def _wading(place: Placement, river: River) -> dict[str, object]:
    left, right = river.wading
    return {"layer": "river", "painted": True, "color": "#9FD4E6",
            "rect": _rect(place, (left, river.waterline_y, right, river.bed_y))}


def _light(place: Placement, layer: str, scroll: float, light: Light, color: str,
           flicker: float) -> dict[str, object]:
    x, y, radius, energy = light
    tile_x, tile_y = place.tiles(x, y, scroll)
    return {"layer": layer, "x": tile_x, "y": tile_y, "radius": place.scaled(radius) / PIXELS_PER_TILE,
            "energy": energy, "flicker": flicker, "color": color}


def _lights(place: Placement, room: PaintedRoom) -> list[dict[str, object]]:
    sun = [_light(place, "sky", SKY_SCROLL, room.sun.light, "#FFD58A", 0.0)] if room.sun else []
    return [*sun,
            *(_light(place, "forest", FOREST_SCROLL, light, WARM, 0.6) for light in room.village_lights),
            *(_light(place, "gameplay", 1.0, light, WARM, 0.7) for light in room.window_lights),
            *(_light(place, "gameplay", 1.0, light, SECRET_GLOW, 0.35) for light in room.cool_lights),
            *(_light(place, "gameplay", 1.0, _lamp_glow(lamp), lamp.tint, lamp.flicker) for lamp in room.lamps)]


def _lamp_glow(lamp: Lamp) -> Light:
    return lamp.light[0], lamp.light[1], lamp.radius, lamp.strength


def _beams(place: Placement, room: PaintedRoom) -> list[dict[str, object]]:
    found: list[dict[str, object]] = []
    for x, y, angle, length, width in room.beams:
        tile_x, tile_y = place.tiles(x, y, FOREST_SCROLL)
        found.append({"layer": "forest", "x": tile_x, "y": tile_y, "angle": angle, "energy": 0.05, "color": COOL,
                      "length": place.scaled(length) / PIXELS_PER_TILE, "width": place.scaled(width) / PIXELS_PER_TILE})
    return found


def _rect(place: Placement, area: Rect) -> list[float]:
    left, top, right, bottom = area
    (x0, y0), (x1, y1) = place.tiles(left, top), place.tiles(right, bottom)
    return [x0, y0, x1 - x0, y1 - y0]


def _emitters(place: Placement, room: PaintedRoom) -> list[dict[str, object]]:
    air = _rect(place, room.air)
    smokes: list[dict[str, object]] = []
    for smoke in room.smokes:
        x, y = place.tiles(*smoke.bottom)
        smokes.append({"kind": "smoke", "layer": "air", "x": x, "y": y, "color": "#8FA3B4", "strength": 0.35})
    embers = [{"kind": "motes", "layer": "gameplay", "rect": _rect(place, area), "amount": EMBERS,
               "size": [0.015, 0.035], "color": EMBER} for area in room.embers]
    if room.indoors:  # Only warm dust drifting in the lamplight.
        return [*smokes, *embers, {"kind": "motes", "layer": "gameplay", "rect": air, "amount": INDOOR_DUST,
                                   "size": [0.01, 0.02], "color": DUST}]
    return [
        {"kind": "mist", "layer": "forest", "rect": _rect(place, room.mist_band), "amount": 5, "color": MIST},
        *smokes, *embers,
        {"kind": "leaves", "layer": "gameplay", "texture": "leaf", "rect": _rect(place, room.crown), "amount": 6},
        {"kind": "motes", "layer": "gameplay", "rect": air, "amount": 60, "size": [0.015, 0.03], "color": "#CFEFA0"},
        {"kind": "motes", "layer": "gameplay", "rect": air, "amount": 14, "size": [0.04, 0.07], "color": "#E8E58A"},
    ]
