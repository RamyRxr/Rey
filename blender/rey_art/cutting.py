"""Cuts a painting of a room into layers that can move apart, filling in what each one hid.

The painting's own background (sky and misty forest) is told apart by its colour: soft blues, with
no dark outlines. The rest is the room itself. Put back together with nothing moving, the layers
show the painting again.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import painted_home as home
from .patch_fill import FillOptions, fill_hidden, smooth_fill
from .raster import (Array, blur, dilate, distance_to, luminance, polygon_mask, polygons_mask, region_labels,
                     smoothstep, to_linear, to_srgb, touching, without_small_regions)

DARK = 0.115                 # Darker than this in the river is a weed or a post, not water.
SMALLEST_HOLE = 7            # Smaller gaps in the room are part of it.
LOOSE_REACH = 14             # Loose bits this close to the room belong to it.
PIECE_REACH = {"boat": 3, "swing": 2, "lantern": 1}  # How far past its outline a piece may reach, px.
EDGE_SOFTNESS = 0.6          # Blur of the cut edges, px.
FRONT_DARK = 0.26            # Darker than this in the corner is the leaves framing it.
FRONT_LIGHT = 0.06           # How light those leaves are.
LAMP_COLOR = np.array([1.0, 0.62, 0.32], np.float32)
SMOKE_COLOR = np.array([0.56, 0.63, 0.70], np.float32)
SMALLEST_SKY = 300           # Smaller bits of sky among the treetops are forest.
SUN_TIP = 0.13               # By the sun, this much darker than the sky around is a treetop.
SUN_SKY_RED = 0.62           # Low by the sun, the sky is at least this red.
GAP_LIGHT = 0.17             # Darker bits in the gaps between leaves are bits of leaf.
SKY_SPECK = 0.06             # Sky this far from its surroundings is a speck (a bird, a twig).


@dataclass(frozen=True)
class Masks:
    """What each pixel of the painting belongs to. The front leaves lie over part of the room (the willow's
    top, filled in behind them), and the smoke over the sky and the forest."""

    room: Array
    water: Array
    front: Array      # The blurred leaves framing the corner, with their soft edges.
    smoke: Array
    sky: Array
    forest: Array


@dataclass(frozen=True)
class Layers:
    """The painting's layers, back to front, as straight-alpha RGBA images at the painting's size."""

    sky: Array
    forest: Array
    sails: Array
    water: Array
    smoke: Array
    lamplight: Array
    boat: Array
    swing: Array
    lantern: Array
    room: Array
    front: Array

    def stack(self) -> tuple[tuple[str, Array], ...]:
        order = ("sky", "forest", "sails", "water", "smoke", "lamplight", "boat", "swing", "lantern", "room", "front")
        return tuple((name, getattr(self, name)) for name in order)


# --- Masks ---------------------------------------------------------------------------------------

def find_masks(painting: Array) -> Masks:
    shape = painting.shape[:2]
    light = luminance(painting)
    water = _find_water(light, shape)
    forced = _forced_background(painting, light, shape)
    smoke = polygon_mask(shape, home.SMOKE)
    background = _find_background(painting, light, forced | (smoke & (light > 0.2)), shape) | water
    front_zone = polygon_mask(shape, home.FRONT_LEAVES)
    willow_top = front_zone & polygon_mask(shape, home.WILLOW_BEHIND_LEAVES)
    room = _find_room(~background, front_zone & ~willow_top, forced | water, shape)
    front = front_zone & (light < FRONT_DARK) & (~room | (light < 0.11))
    smoke &= ~room
    open_air = ~room & ~front & ~water
    sky = _find_sky(painting, open_air, shape)
    return Masks(room, water & ~room, front, smoke, sky, open_air & ~sky)


def _find_water(light: Array, shape: tuple[int, int]) -> Array:
    inside = polygon_mask(shape, home.WATER)
    posts = polygons_mask(shape, home.JETTY_POSTS)
    dark = inside & (light < DARK)
    weeds = touching(dilate(dark, 1) & inside, polygon_mask(shape, home.NEAR_WEEDS) & dark)
    return inside & ~without_small_regions(weeds, 30) & ~posts


def _forced_background(painting: Array, light: Array, shape: tuple[int, int]) -> Array:
    """Background whose colour isn't blue: around the sun and the lantern."""
    red, blue = painting[..., 0], painting[..., 2]
    edge = polygon_mask(shape, home.SUN_EDGE) & (light > 0.4) & (blue > 0.36) & (red > painting[..., 1] * 0.9)
    zones = polygons_mask(shape, (home.SUN_ZONE, home.LAMP_GLOW)) | edge
    return zones & ~polygons_mask(shape, (home.LANTERN, home.LAMP_POLE))


def _find_background(painting: Array, light: Array, forced: Array, shape: tuple[int, int]) -> Array:
    red, green, blue = (painting[..., channel] for channel in range(3))
    misty = (blue > green) & (green > red) & (light > 0.18) & (blue - red > 0.12) & (blue - green < 0.2) \
        & (blue - green > 0.02)
    detail = blur(np.abs(light - blur(light, 2.0)), 1.2)
    misty &= ~polygons_mask(shape, home.STRICT_ZONES) | ((blue - green > 0.085) & (detail < 0.03))
    regions = region_labels(misty)
    holes = polygons_mask(shape, home.BACKGROUND_HOLES)
    kept = np.bincount(regions[holes].ravel(), minlength=int(regions.max()) + 1) > 6
    for x, y in home.BACKGROUND_SEEDS:
        kept[regions[int(y), int(x)]] = True
    kept[0] = False
    background = (kept[regions] | forced) & ~polygons_mask(shape, home.ROOM_SOLID)
    background &= ~(polygons_mask(shape, home.ROOM_DARK) & (light < 0.2))
    background[home.SHORE_Y:] = False
    background[home.PATH_BOTTOM_Y:, home.RIVER_RIGHT - 5:] = False
    return background


def _find_room(solid: Array, sky_leaves: Array, not_room: Array, shape: tuple[int, int]) -> Array:
    seeds = np.zeros(shape, bool)
    for x, y in home.ROOM_SEEDS:
        seeds[int(y) - 2:int(y) + 3, int(x) - 2:int(x) + 3] = True
    own = solid & ~sky_leaves
    loose = polygons_mask(shape, home.LOOSE_ZONES)
    body = touching(own, seeds) | (own & touching(own, loose & own))
    nearby = own & (distance_to(body, LOOSE_REACH + 2) < LOOSE_REACH) & ~not_room
    return ~without_small_regions(~(body | nearby), SMALLEST_HOLE) & ~sky_leaves


def _find_sky(painting: Array, open_air: Array, shape: tuple[int, int]) -> Array:
    sure = polygon_mask(shape, home.SKY_ABOVE)
    low = polygon_mask(shape, home.FOREST_BELOW)
    known = sure & open_air
    expected = blur(smooth_fill(painting * known[..., None], known), 14.0)
    darker = luminance(expected) - luminance(painting)
    like_sky = (darker < 0.04) & (np.abs(painting - expected).max(-1) < 0.11)
    sun = polygon_mask(shape, home.SUN_SKY) & (luminance(painting) > 0.45) & (painting[..., 0] > 0.42)
    sky = open_air & (sure | sun | (~low & like_sky))
    # By the sun the firs' lit edges look like sky, and their dark tips stick into the sure sky.
    near_sun = polygon_mask(shape, home.SUN_WINDOW_ZONE)
    tips = near_sun & ((luminance(painting) < luminance(expected) - SUN_TIP) | (luminance(painting) < 0.3))
    red, green, blue = (painting[..., channel] for channel in range(3))
    lit_leaves = polygons_mask(shape, home.SUNLIT_LEAVES) & (green > red - 0.03) & (green > blue + 0.04)
    far_trees = near_sun & ((blue > red) | (red < SUN_SKY_RED)) & (np.arange(shape[0])[:, None] > home.SUN_TREES_Y)
    sky &= (luminance(painting) > GAP_LIGHT) & ~(tips | dilate(lit_leaves, 1) | far_trees)
    return without_small_regions(sky, SMALLEST_SKY) | (sky & sure & ~near_sun)


# --- Layers --------------------------------------------------------------------------------------

def cut(painting: Array, masks: Masks) -> Layers:
    shape = painting.shape[:2]
    light_share = _lamp_light_share(painting, masks)
    unlit = _without_lamp_light(painting, light_share, masks)
    sky = _sky_plate(painting, masks)
    sails_mask = polygons_mask(shape, home.SAILS)
    forest = _forest_plate(unlit, masks, sails_mask)
    sails = _piece(painting, np.where(forest[..., 3:] > 0.5, forest[..., :3], sky), sails_mask)
    behind = _over(sky, forest)
    water = _water_plate(painting, masks)
    behind = _over(behind, water)
    smoke = _smoke_piece(painting, behind, masks.smoke)
    lamplight = _lamp_light(light_share)
    room_fill = _room_plate(painting, masks)
    own = {name: dilate(polygon_mask(shape, outline), PIECE_REACH[name]) & masks.room
           for name, outline in (("boat", home.BOAT), ("swing", home.SWING), ("lantern", home.LANTERN))}
    taken = own["swing"] | own["lantern"] | own["boat"]
    pieces = {name: _piece(painting, behind, mask) for name, mask in own.items()}
    room_mask = masks.room & ~taken
    room = _piece(room_fill, behind, room_mask)
    shown = _over(_over(behind, smoke), lamplight)
    for name in ("boat", "swing", "lantern"):
        shown = _over(shown, pieces[name])
    front = _front_piece(painting, _over(shown, room), masks.front)
    return Layers(_opaque(sky), forest, sails, water, smoke, lamplight, pieces["boat"], pieces["swing"], pieces["lantern"],
                  room, front)


def recomposed(layers: Layers) -> Array:
    """The layers put back together with nothing moving."""
    image = layers.sky[..., :3]
    for _, layer in layers.stack()[1:]:
        image = _over(image, layer)
    return image


def _sky_plate(painting: Array, masks: Masks) -> Array:
    known = masks.sky & ~dilate(masks.smoke | masks.front, 3) & ~dilate(masks.room | masks.forest, 3)
    known &= ~_specks(painting, masks.sky)
    top = home.SHORE_Y
    usable = ~polygons_mask(painting.shape[:2], home.DONT_COPY)
    start = _with_whole_sun(painting, known)
    near_sun = distance_to(polygon_mask(painting.shape[:2], home.SUN_SKY), 30)
    share = smoothstep(0.0, 1.0, 1.0 - near_sun / 29.0)
    filled = fill_hidden(start[:top], (known | (share > 0.0))[:top], FillOptions(height_weight=10.0, seed=3),
                         usable[:top])
    below = smooth_fill(np.where(known[..., None], painting, 0.0), known)
    plate = np.concatenate([filled, below[top:]])
    own = masks.sky & ~dilate(masks.forest | masks.room | masks.smoke | masks.front, 1) & ~_specks(painting, masks.sky)
    return np.where(own[..., None], painting, plate)


def _with_whole_sun(painting: Array, known: Array) -> Array:
    """The painting with the sky by the sun painted in behind the treetops, and the sun's disc completed."""
    left, top, right, bottom = home.SUN_WINDOW
    window = (slice(top, bottom), slice(left, right))
    sun_x, sun_y, radius = home.SUN_DISC
    rows, columns = np.mgrid[:painting.shape[0], :painting.shape[1]].astype(np.float32)
    distance = np.hypot(columns - sun_x, rows - sun_y)
    around = known & (distance > radius + 3.0)
    filled = painting.copy()
    filled[window] = fill_hidden(painting[window], around[window], FillOptions(height_weight=8.0, seed=3))
    disc = known & (distance < radius - 3.0)
    share = smoothstep(radius + 1.0, radius - 1.0, distance)[..., None]
    whole = filled * (1.0 - share) + painting[disc].mean(0) * share
    return np.where(known[..., None], painting, whole)


def _specks(painting: Array, sky: Array) -> Array:
    """Small things in the open sky that should not drift with the clouds."""
    light = luminance(painting)
    weight = blur(sky.astype(np.float32), 8.0)
    around = blur(np.where(sky, light, 0.0), 8.0) / np.maximum(weight, 1e-3)
    sun = polygon_mask(painting.shape[:2], home.SUN_ZONE)
    return dilate(sky & ~sun & (np.abs(light - around) > SKY_SPECK), 2)


def _forest_plate(painting: Array, masks: Masks, sails: Array) -> Array:
    """The misty forest and village. Where the room hides it, the fill also decides where its skyline is."""
    shape = painting.shape[:2]
    open_air = masks.sky | masks.forest
    known = open_air & ~dilate(masks.front, 3) & ~dilate(masks.room, 2) & ~dilate(sails, 1) \
        & ~dilate(masks.smoke, 2)
    coverage = blur(masks.forest.astype(np.float32), 0.8)
    stacked = np.concatenate([painting, coverage[..., None]], axis=-1)
    top = home.SHORE_Y + 3
    usable = ~polygons_mask(shape, home.DONT_COPY)
    filled = fill_hidden(stacked[:top], known[:top], FillOptions(height_weight=14.0, seed=11), usable[:top])
    rest = np.repeat(filled[-1:], shape[0] - top, axis=0)
    whole = np.concatenate([filled, rest])
    own = masks.forest & ~dilate(masks.room | masks.front | sails, 1)
    whole = np.where(own[..., None], stacked, whole)
    gaps = _closed_in(masks.forest, known) & (luminance(painting) > GAP_LIGHT)  # Small gaps between leaves keep their own pixels.
    whole = np.where(gaps[..., None], stacked, whole)
    low = polygon_mask(shape, home.FOREST_BELOW)
    alpha = np.where(low, 1.0, smoothstep(0.25, 0.75, whole[..., 3]))
    alpha = np.where(polygon_mask(shape, home.SKY_ABOVE) & ~known, 0.0, alpha)
    alpha = np.where(sails & ~low, 0.0, alpha)
    return np.concatenate([whole[..., :3], blur(alpha.astype(np.float32), 0.5)[..., None]], axis=-1)


def _closed_in(mask: Array, known: Array) -> Array:
    """The mask's regions that hold no known pixel."""
    return mask & ~touching(mask, known)


def _lamp_distance(shape: tuple[int, int]) -> Array:
    """How far each pixel is from the lantern's flame, as a share of its light's reach."""
    rows, columns = np.mgrid[:shape[0], :shape[1]].astype(np.float32)
    x, y = home.LAMP_LIGHT
    return np.hypot(columns - x, rows - y) / home.LAMP_LIGHT_REACH


def _lamp_light_share(painting: Array, masks: Masks) -> Array:
    """How strongly the lantern lights the mist, from the average colour of rings around it."""
    distance = _lamp_distance(painting.shape[:2])
    edges = np.linspace(0.3, 1.0, 11)
    open_air = masks.forest | masks.sky
    rings = [open_air & (distance >= low) & (distance < high) for low, high in zip(edges[:-1], edges[1:])]
    reds = np.array([to_linear(painting[ring][:, 0]).mean() for ring in rings])
    shares = np.maximum.accumulate(np.clip((reds - reds[-1]) / (to_linear(LAMP_COLOR)[0] - reds[-1]), 0.0, 1.0)[::-1])[::-1]
    centers = (edges[:-1] + edges[1:]) / 2.0
    return np.interp(distance, [*centers, 1.0], [*shares, 0.0]).astype(np.float32)


def _without_lamp_light(painting: Array, share: Array, masks: Masks) -> Array:
    weight = share[..., None]
    light = (to_linear(painting) - weight * to_linear(LAMP_COLOR)) / np.maximum(1.0 - weight, 0.2)
    unlit = to_srgb(np.clip(light, 0.0, 1.0))
    return np.where((masks.forest & (share > 0.0))[..., None], unlit, painting)


def _lamp_light(share: Array) -> Array:
    """The lantern's light on the mist, as its own layer (so it stays with the lantern)."""
    color = np.broadcast_to(LAMP_COLOR, (*share.shape, 3))
    return np.concatenate([color, share[..., None]], axis=-1).astype(np.float32)


def _water_plate(painting: Array, masks: Masks) -> Array:
    """The river, continued under the boat, the posts and the banks."""
    shape = painting.shape[:2]
    top, left, right = home.SHORE_Y, 120, 720
    area = np.zeros(shape, bool)
    area[top:, left:right] = True
    known = masks.water & ~dilate(masks.room, 1)
    window = (slice(top - 12, shape[0]), slice(left, right))
    filled = fill_hidden(painting[window], known[window], FillOptions(height_weight=4.0, seed=5))
    image = painting.copy()
    image[window] = filled
    alpha = blur(area.astype(np.float32), 0.5) * area
    return np.concatenate([image, alpha[..., None]], axis=-1)


def _room_plate(painting: Array, masks: Masks) -> Array:
    """The room's own colours, with the willow's top painted in behind the corner's leaves."""
    hidden = masks.front & masks.room
    if not hidden.any():
        return painting
    window = (slice(60, 330), slice(0, 330))
    known = (masks.room & ~dilate(masks.front, 2))[window]
    filled = fill_hidden(painting[window], known, FillOptions(height_weight=2.0, seed=9))
    image = painting.copy()
    image[window] = np.where(dilate(hidden, 2)[window][..., None], filled, painting[window])
    return image


def _smoke_piece(painting: Array, behind: Array, mask: Array) -> Array:
    """The chimney smoke: how far each pixel is from the sky behind it toward the smoke's colour."""
    light, behind_light = to_linear(painting), to_linear(behind)
    toward = to_linear(SMOKE_COLOR) - behind_light
    share = ((light - behind_light) * toward).sum(-1) / np.maximum((toward * toward).sum(-1), 1e-4)
    alpha = np.clip(share * 1.05, 0.0, 1.0) * blur(mask.astype(np.float32), 2.0) * mask
    return _solved(painting, behind, alpha.astype(np.float32))


def _front_piece(painting: Array, behind: Array, mask: Array) -> Array:
    behind_light = luminance(behind)
    share = (behind_light - luminance(painting)) / np.maximum(behind_light - FRONT_LIGHT, 0.05)
    reach = blur(dilate(mask, 3).astype(np.float32), 1.5)
    alpha = smoothstep(0.05, 0.9, np.clip(share, 0.0, 1.0)) * reach
    return _solved(painting, behind, alpha.astype(np.float32))


def _piece(painting: Array, behind: Array, mask: Array) -> Array:
    """The painting's pixels under the mask, with a softened edge."""
    alpha = np.maximum(blur(mask.astype(np.float32), EDGE_SOFTNESS) * dilate(mask, 1), 0.0)
    return _solved(painting, behind, alpha)


def _solved(painting: Array, behind: Array, alpha: Array) -> Array:
    """The layer colour that gives the painting when drawn over behind with this alpha."""
    share = np.maximum(alpha, 0.05)[..., None]
    light = (to_linear(painting) - (1.0 - share) * to_linear(behind)) / share
    color = to_srgb(np.clip(light, 0.0, 1.0))
    visible = alpha > 0.004
    spread = smooth_fill(np.where(visible[..., None], color, 0.0), visible) if visible.any() else color
    return np.concatenate([np.where(visible[..., None], color, spread), alpha[..., None]], axis=-1).astype(np.float32)


def _over(behind: Array, layer: Array) -> Array:
    alpha = layer[..., 3:]
    return to_srgb(to_linear(behind[..., :3]) * (1.0 - alpha) + to_linear(layer[..., :3]) * alpha)


def _opaque(image: Array) -> Array:
    return np.concatenate([image, np.ones((*image.shape[:2], 1), np.float32)], axis=-1)
