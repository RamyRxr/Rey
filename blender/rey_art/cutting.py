"""Cuts a painting of a room into layers that can move apart, filling in what each one hid.

The painting's own background (sky and misty forest) is told apart by its colour: soft blues, with
no dark outlines. The rest is the room itself. Put back together with nothing moving, the layers
show the painting again.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .painted_room import Lamp, PaintedRoom, River, Sun
from .patch_fill import FillOptions, fill_hidden, smooth_fill
from .raster import (Array, blur, dilate, distance_to, erode, luminance, polygon_mask, polygons_mask, region_labels,
                     smoothstep, to_linear, to_srgb, touching, without_small_regions)

DARK = 0.115                 # Darker than this in the river is a weed or a post, not water.
SMALLEST_HOLE = 7            # Smaller gaps in the room are part of it.
OPEN_GAP = 2                 # Gaps in open woodwork are wider than twice this, px.
LOOSE_REACH = 14             # Loose bits this close to the room belong to it.
EDGE_SOFTNESS = 0.6          # Blur of the cut edges, px.
FRONT_LIGHT = 0.06           # How light those leaves are.
CORE_ALPHA = 0.95            # How solid a lantern's core of lit mist is.
SMOKE_COLOR = np.array([0.56, 0.63, 0.70], np.float32)
SMALLEST_SKY = 300           # Smaller bits of sky among the treetops are forest.
SUN_TIP = 0.13               # By the sun, this much darker than the sky around is a treetop.
SUN_REACH = 30               # The sun's sky blends into the rest over this many px.
GAP_LIGHT = 0.17             # Darker bits in the gaps between leaves are bits of leaf.
SKY_SPECK = 0.06             # Sky this far from its surroundings is a speck (a bird, a twig).
WALL_MARGIN = 40             # Indoors, the wall behind a hanging piece is filled in from this far around it, px.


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
    """The painting's layers, back to front, as straight-alpha RGBA images at the painting's size.

    Besides "sky", "forest" and "room" there are those the room has: "sails", "water", "front", "fall",
    "smoke" (and "smoke_1"...), each lamp's light and lantern, and each piece, under their names.
    """

    stack: tuple[tuple[str, Array], ...]

    def __getitem__(self, name: str) -> Array:
        for own, image in self.stack:
            if own == name:
                return image
        raise KeyError(f"The painting has no {name!r} layer")

    def has(self, name: str) -> bool:
        return any(own == name for own, _ in self.stack)


def fall_name(index: int) -> str:
    return f"fall_{index}" if index else "fall"


def smoke_name(index: int) -> str:
    return f"smoke_{index}" if index else "smoke"


# --- Masks ---------------------------------------------------------------------------------------

def find_masks(painting: Array, room: PaintedRoom) -> Masks:
    shape = painting.shape[:2]
    light = luminance(painting)
    water = _find_water(light, room.river) if room.river else np.zeros(shape, bool)
    forced = _forced_background(painting, light, room)
    smoke = polygons_mask(shape, [each.outline for each in room.smokes])
    background = _find_background(painting, light, forced | (smoke & (light > 0.2)), room) | water
    front_zone = polygons_mask(shape, (room.front_leaves,) if room.front_leaves else ())
    own_leaves = front_zone & polygon_mask(shape, room.behind_leaves) if room.behind_leaves else np.zeros(shape, bool)
    inside = _find_room(~background, front_zone & ~own_leaves, forced | water, room)
    front = front_zone & (light < room.front_dark) & (~inside | (light < 0.11))
    smoke &= ~inside
    open_air = ~inside & ~front & ~water
    sky = _find_sky(painting, open_air, room)
    return Masks(inside, water & ~inside, front, smoke, sky, open_air & ~sky)


def _find_water(light: Array, river: River) -> Array:
    shape = light.shape
    inside = polygon_mask(shape, river.outline)
    posts = polygons_mask(shape, river.posts)
    dark = inside & (light < DARK)
    near = polygon_mask(shape, river.near_weeds) if river.near_weeds else np.zeros(shape, bool)
    weeds = touching(dilate(dark, 1) & inside, near & dark)
    return inside & ~without_small_regions(weeds, 30) & ~posts


def _forced_background(painting: Array, light: Array, room: PaintedRoom) -> Array:
    """Background whose colour isn't blue: around the sun and the lanterns."""
    shape = light.shape
    red, blue = painting[..., 0], painting[..., 2]
    zones = polygons_mask(shape, [lamp.glow for lamp in room.lamps if lamp.glow])
    if room.sun:
        zones |= polygon_mask(shape, room.sun.zone)
    if room.sun and room.sun.edge:
        zones |= polygon_mask(shape, room.sun.edge) & (light > 0.4) & (blue > 0.36) & (red > painting[..., 1] * 0.9)
    solid = [outline for lamp in room.lamps for outline in (lamp.lantern, *lamp.solid)]
    return (zones & ~polygons_mask(shape, solid)) | polygons_mask(shape, room.misty)


def _find_background(painting: Array, light: Array, forced: Array, room: PaintedRoom) -> Array:
    shape = light.shape
    red, green, blue = (painting[..., channel] for channel in range(3))
    misty = (blue > green) & (green > red) & (light > room.misty_light) & (blue - red > 0.12) & (blue - green < 0.2) \
        & (blue - green > 0.02)
    detail = blur(np.abs(light - blur(light, 2.0)), 1.2)
    misty &= ~polygons_mask(shape, room.strict_zones) | ((blue - green > 0.085) & (detail < 0.03))
    regions = region_labels(misty)
    holes = polygons_mask(shape, room.background_holes)
    kept = np.bincount(regions[holes].ravel(), minlength=int(regions.max()) + 1) > 6
    for x, y in room.background_seeds:
        kept[regions[int(y), int(x)]] = True
    if room.open_zones:
        wide = erode(misty, OPEN_GAP) & polygons_mask(shape, room.open_zones)
        kept |= np.bincount(regions[wide].ravel(), minlength=kept.size) > 0
    kept[0] = False
    background = (kept[regions] | forced) & ~polygons_mask(shape, room.room_solid)
    background &= ~(polygons_mask(shape, room.room_dark) & (light < 0.2))
    background[room.background_bottom:] = False
    background[room.path_bottom:, (room.river.right - 5 if room.river else 0):] = False
    return background


def _find_room(solid: Array, sky_leaves: Array, not_room: Array, room: PaintedRoom) -> Array:
    shape = solid.shape
    seeds = np.zeros(shape, bool)
    for x, y in room.room_seeds:
        seeds[int(y) - 2:int(y) + 3, int(x) - 2:int(x) + 3] = True
    own = solid & ~sky_leaves
    loose = polygons_mask(shape, room.loose_zones)
    body = touching(own, seeds) | (own & touching(own, loose & own))
    nearby = own & (distance_to(body, LOOSE_REACH + 2) < LOOSE_REACH) & ~not_room
    return ~without_small_regions(~(body | nearby), SMALLEST_HOLE) & ~sky_leaves


def _find_sky(painting: Array, open_air: Array, room: PaintedRoom) -> Array:
    shape = open_air.shape
    sure = polygon_mask(shape, room.sky_above)
    low = polygon_mask(shape, room.forest_below)
    known = sure & open_air
    expected = blur(smooth_fill(painting * known[..., None], known), 14.0)
    darker = luminance(expected) - luminance(painting)
    like_sky = (darker < 0.04) & (np.abs(painting - expected).max(-1) < room.sky_difference)
    sky = open_air & (sure | (~low & like_sky))
    near_sun = polygon_mask(shape, room.sun.tree_zone) if room.sun else np.zeros(shape, bool)
    if room.sun:
        sky = _sky_by_sun(painting, sky, open_air, expected, room.sun)
    sky &= luminance(painting) > GAP_LIGHT
    return without_small_regions(sky, SMALLEST_SKY) | (sky & sure & ~near_sun)


def _sky_by_sun(painting: Array, sky: Array, open_air: Array, expected: Array, sun: Sun) -> Array:
    """By the sun the firs' lit edges look like sky, and their dark tips stick into the sure sky."""
    shape = sky.shape
    light = luminance(painting)
    red, green, blue = (painting[..., channel] for channel in range(3))
    bright = polygon_mask(shape, sun.sky) & (light > sun.sky_light) & (red > sun.sky_red)
    near_sun = polygon_mask(shape, sun.tree_zone)
    tips = near_sun & ((light < luminance(expected) - SUN_TIP) | (light < sun.dark))
    lit_leaves = polygons_mask(shape, sun.lit_leaves) & (green > red - 0.03) & (green > blue + 0.04)
    low = np.arange(shape[0])[:, None] > sun.trees_y
    far_trees = near_sun & ((blue > red) | (red < sun.low_sky_red)) & low
    return (sky | (open_air & bright)) & ~(tips | dilate(lit_leaves, 1) | far_trees)


# --- Layers --------------------------------------------------------------------------------------

def cut(painting: Array, masks: Masks, room: PaintedRoom) -> Layers:
    shape = painting.shape[:2]
    shares = [_lamp_light_share(painting, masks, lamp) for lamp in room.lamps]
    unlit = painting
    for lamp, share in zip(room.lamps, shares):
        unlit = _without_lamp_light(unlit, share, masks, lamp)
    cores = np.max([_core(shape, lamp) for lamp in room.lamps], axis=0) if room.lamps else np.zeros(shape, np.float32)
    sails_mask = polygons_mask(shape, room.sails.outlines if room.sails else ())
    sails_reach = dilate(sails_mask, room.sails.reach) if room.sails else sails_mask
    sky = _sky_plate(painting, masks, sails_reach, room)
    forest = _forest_plate(unlit, masks, sails_mask, cores > 0.0, room)
    stack: list[tuple[str, Array]] = [("sky", _opaque(sky)), ("forest", forest)]
    if room.sails:
        stack.append(("sails", _piece(painting, np.where(forest[..., 3:] > 0.5, forest[..., :3], sky), sails_mask)))
    behind = _over(sky, forest)
    for index, fall in enumerate(room.falls):
        stack.append((fall_name(index), _fall_piece(painting, masks.forest & polygon_mask(shape, fall.outline))))
    if room.river:
        stack.append(("water", _water_plate(painting, masks, room.river)))
        behind = _over(behind, stack[-1][1])
    shown = behind
    for index, smoke in enumerate(room.smokes):
        image = _smoke_piece(painting, behind, masks.smoke & polygon_mask(shape, smoke.outline))
        stack.append((smoke_name(index), image))
        shown = _over(shown, image)
    for lamp, share in zip(room.lamps, shares):
        mist = masks.forest | masks.sky
        stack.append((lamp.label("lamplight"), _lamp_light(painting, behind, share, lamp, mist)))
        shown = _over(shown, stack[-1][1])
    own = [(piece.name, dilate(polygons_mask(shape, piece.outlines), piece.reach) & masks.room)
           for piece in room.pieces]
    own += [(lamp.label("lantern"), dilate(polygon_mask(shape, lamp.lantern), lamp.piece_reach) & masks.room)
            for lamp in room.lamps if lamp.hangs]
    entries, room_layer, shown = _stack_room(painting, masks, room, own, behind, shown)
    stack += entries
    if masks.front.any():
        stack.append(("front", _front_piece(painting, shown, masks.front)))
    return Layers(tuple(stack))


def _stack_room(painting: Array, masks: Masks, room: PaintedRoom, own: list[tuple[str, Array]], behind: Array,
                shown: Array) -> tuple[list[tuple[str, Array]], Array, Array]:
    """The room's layer and its loose pieces, back to front, the room's layer, and all of it over shown.

    Outdoors the pieces are behind the room, which has holes where they are. Indoors they hang in front
    of the room's own wall, which is painted in behind them.
    """
    plate = _room_plate(painting, masks, room)
    if room.indoors:
        room_layer = _piece(_wall_behind(plate, masks.room, [mask for _, mask in own]), behind, masks.room)
        wall = _over(behind, room_layer)
        entries = [("room", room_layer), *((name, _piece(painting, wall, mask)) for name, mask in own)]
    else:
        taken = np.zeros(masks.room.shape, bool)
        for _, mask in own:
            taken |= mask
        entries = [*((name, _piece(painting, behind, mask)) for name, mask in own)]
        room_layer = _piece(plate, behind, masks.room & ~taken)
        entries.append(("room", room_layer))
    for _, layer in entries:
        shown = _over(shown, layer)
    return entries, room_layer, shown


def recomposed(layers: Layers) -> Array:
    """The layers put back together with nothing moving."""
    image = layers["sky"][..., :3]
    for _, layer in layers.stack[1:]:
        image = _over(image, layer)
    return image


def _sky_plate(painting: Array, masks: Masks, sails: Array, room: PaintedRoom) -> Array:
    shape = painting.shape[:2]
    if room.indoors:
        return _night_plate(painting, masks)
    known = masks.sky & ~dilate(masks.smoke | masks.front, 3) & ~dilate(masks.room | masks.forest, 3)
    specks = _specks(painting, masks.sky, room.sun)
    known &= ~(specks | sails)
    top = room.background_bottom
    usable = ~polygons_mask(shape, room.dont_copy)
    start, share = painting, np.zeros(shape, np.float32)
    if room.sun:
        start = _with_whole_sun(painting, known, room.sun)
        near_sun = distance_to(polygon_mask(shape, room.sun.sky), SUN_REACH)
        share = smoothstep(0.0, 1.0, 1.0 - near_sun / (SUN_REACH - 1.0))
    filled = fill_hidden(start[:top], (known | (share > 0.0))[:top], FillOptions(height_weight=10.0, seed=3),
                         usable[:top])
    below = smooth_fill(np.where(known[..., None], painting, 0.0), known)
    plate = np.concatenate([filled, below[top:]])
    own = masks.sky & ~dilate(masks.room, room.rim) & ~dilate(masks.forest | masks.smoke | masks.front, 1) & ~(specks | sails)
    return np.where(own[..., None], painting, plate)


def _night_plate(painting: Array, masks: Masks) -> Array:
    """Indoors: the night seen through the windows, spread smoothly behind the walls. With no window,
    the room covers it all, and the painting itself is kept behind it."""
    known = masks.sky | masks.forest
    if not known.any():
        return painting.copy()
    return np.where(known[..., None], painting, smooth_fill(np.where(known[..., None], painting, 0.0), known))


def _with_whole_sun(painting: Array, known: Array, sun: Sun) -> Array:
    """The painting with the sky by the sun painted in behind the treetops, and the sun's disc completed."""
    left, top, right, bottom = sun.window
    window = (slice(top, bottom), slice(left, right))
    filled = painting.copy()
    if sun.disc is None:
        filled[window] = fill_hidden(painting[window], known[window], FillOptions(height_weight=8.0, seed=3))
        return filled
    sun_x, sun_y, radius = sun.disc
    rows, columns = np.mgrid[:painting.shape[0], :painting.shape[1]].astype(np.float32)
    distance = np.hypot(columns - sun_x, rows - sun_y)
    around = known & (distance > radius + 3.0)
    filled[window] = fill_hidden(painting[window], around[window], FillOptions(height_weight=8.0, seed=3))
    disc = known & (distance < radius - 3.0)
    share = smoothstep(radius + 1.0, radius - 1.0, distance)[..., None]
    whole = filled * (1.0 - share) + painting[disc].mean(0) * share
    return np.where(known[..., None], painting, whole)


def _specks(painting: Array, sky: Array, sun: Sun | None) -> Array:
    """Small things in the open sky that should not drift with the clouds."""
    light = luminance(painting)
    weight = blur(sky.astype(np.float32), 8.0)
    around = blur(np.where(sky, light, 0.0), 8.0) / np.maximum(weight, 1e-3)
    by_sun = polygon_mask(sky.shape, sun.zone) if sun else np.zeros(sky.shape, bool)
    return dilate(sky & ~by_sun & (np.abs(light - around) > SKY_SPECK), 2)


def _forest_plate(painting: Array, masks: Masks, sails: Array, cores: Array, room: PaintedRoom) -> Array:
    """The misty forest and village. Where the room hides it, the fill also decides where its skyline is."""
    shape = painting.shape[:2]
    if room.indoors:  # The night through the windows is all in the sky's plate.
        return np.zeros((*shape, 4), np.float32)
    open_air = masks.sky | masks.forest
    known = open_air & ~dilate(masks.front, 3) & ~dilate(masks.room, room.rim + 1) & ~dilate(sails, 1) \
        & ~dilate(masks.smoke, 2) & ~cores
    coverage = blur(masks.forest.astype(np.float32), 0.8)
    stacked = np.concatenate([painting, coverage[..., None]], axis=-1)
    top = room.background_bottom + 3
    usable = ~polygons_mask(shape, (*room.dont_copy, *room.sky_only))
    filled = fill_hidden(stacked[:top], known[:top], FillOptions(height_weight=14.0, seed=11), usable[:top])
    rest = np.repeat(filled[-1:], shape[0] - top, axis=0)
    whole = np.concatenate([filled, rest])
    own = masks.forest & ~dilate(masks.room, room.rim) & ~dilate(masks.front | sails | masks.smoke, 1) & ~cores
    whole = np.where(own[..., None], stacked, whole)
    # Small gaps between leaves keep their own pixels.
    gaps = _closed_in(masks.forest & ~cores, known) & (luminance(painting) > GAP_LIGHT)
    whole = np.where(gaps[..., None], stacked, whole)
    low = polygon_mask(shape, room.forest_below)
    alpha = np.where(low, 1.0, smoothstep(0.25, 0.75, whole[..., 3]))
    alpha = np.where(polygon_mask(shape, room.sky_above) & ~known, 0.0, alpha)
    alpha = np.where(sails & ~low, 0.0, alpha)
    return np.concatenate([whole[..., :3], blur(alpha.astype(np.float32), 0.5)[..., None]], axis=-1)


def _closed_in(mask: Array, known: Array) -> Array:
    """The mask's regions that hold no known pixel."""
    return mask & ~touching(mask, known)


def _lamp_distance(shape: tuple[int, int], lamp: Lamp) -> Array:
    """How far each pixel is from the lantern's flame, as a share of its light's reach."""
    rows, columns = np.mgrid[:shape[0], :shape[1]].astype(np.float32)
    x, y = lamp.light
    return np.hypot(columns - x, rows - y) / lamp.reach


def _lamp_light_share(painting: Array, masks: Masks, lamp: Lamp) -> Array:
    """How strongly the lantern lights the mist, from the average colour of rings around it."""
    distance = _lamp_distance(painting.shape[:2], lamp)
    edges = np.linspace(0.3, 1.0, 11)
    open_air = masks.forest | masks.sky
    rings = [open_air & (distance >= low) & (distance < high) for low, high in zip(edges[:-1], edges[1:])]
    channel = lamp.channel  # The lit mist's brightest channel, ring by ring.
    levels = np.array([to_linear(painting[ring][:, channel]).mean() for ring in rings])
    full = to_linear(np.array(lamp.color, np.float32))[channel]
    shares = np.maximum.accumulate(np.clip((levels - levels[-1]) / (full - levels[-1]), 0.0, 1.0)[::-1])[::-1]
    centers = (edges[:-1] + edges[1:]) / 2.0
    return np.interp(distance, [*centers, 1.0], [*shares, 0.0]).astype(np.float32)


def _without_lamp_light(painting: Array, share: Array, masks: Masks, lamp: Lamp) -> Array:
    weight = share[..., None]
    light = (to_linear(painting) - weight * to_linear(np.array(lamp.color, np.float32))) / np.maximum(1.0 - weight, 0.2)
    unlit = to_srgb(np.clip(light, 0.0, 1.0))
    return np.where((masks.forest & (share > 0.0))[..., None], unlit, painting)


def _core(shape: tuple[int, int], lamp: Lamp) -> Array:
    """1 by the lantern, down to 0 at the edge of its core."""
    if lamp.core <= 0.0:
        return np.zeros(shape, np.float32)
    return smoothstep(lamp.core, lamp.core * 0.6, _lamp_distance(shape, lamp)).astype(np.float32)


def _lamp_light(painting: Array, behind: Array, share: Array, lamp: Lamp, mist: Array) -> Array:
    """The lantern's light on the mist, as its own layer (so it stays with the lantern)."""
    color = np.broadcast_to(np.array(lamp.color, np.float32), painting.shape)
    core = _core(share.shape, lamp)
    alpha = np.maximum(share, core * CORE_ALPHA)
    if not (core > 0.0).any():
        return np.concatenate([color, share[..., None]], axis=-1).astype(np.float32)
    lit = mist & (core > 0.0)
    solved = _solved(painting, behind, np.where(lit, alpha, 0.0).astype(np.float32))[..., :3]
    color = np.where((core > 0.0)[..., None], solved, color)
    return np.concatenate([color, alpha[..., None]], axis=-1).astype(np.float32)


def _water_plate(painting: Array, masks: Masks, river: River) -> Array:
    """The river, continued under the boat, the posts and the banks."""
    shape = painting.shape[:2]
    top, (left, right) = river.shore_y, river.plate
    area = np.zeros(shape, bool)
    area[top:, left:right] = True
    known = masks.water & ~dilate(masks.room, 1)
    window = (slice(top - 12, shape[0]), slice(left, right))
    filled = fill_hidden(painting[window], known[window], FillOptions(height_weight=4.0, seed=5))
    image = painting.copy()
    image[window] = filled
    alpha = blur(area.astype(np.float32), 0.5) * area
    return np.concatenate([image, alpha[..., None]], axis=-1)


def _room_plate(painting: Array, masks: Masks, room: PaintedRoom) -> Array:
    """The room's own colours, with what is behind the corner's leaves painted in."""
    hidden = masks.front & masks.room
    if room.behind_window is None or not hidden.any():
        return painting
    left, top, right, bottom = room.behind_window
    window = (slice(top, bottom), slice(left, right))
    known = (masks.room & ~dilate(masks.front, 2))[window]
    filled = fill_hidden(painting[window], known, FillOptions(height_weight=2.0, seed=9))
    image = painting.copy()
    image[window] = np.where(dilate(hidden, 2)[window][..., None], filled, painting[window])
    return image


def _wall_behind(plate: Array, room: Array, pieces: list[Array]) -> Array:
    """The room's colours with the wall behind each hanging piece painted in, from the wall round it."""
    image = plate.copy()
    height, width = room.shape
    for mask in pieces:
        hidden = dilate(mask, 2) & room
        if not hidden.any():
            continue
        rows, columns = np.nonzero(hidden)
        window = (slice(max(int(rows.min()) - WALL_MARGIN, 0), min(int(rows.max()) + WALL_MARGIN + 1, height)),
                  slice(max(int(columns.min()) - WALL_MARGIN, 0), min(int(columns.max()) + WALL_MARGIN + 1, width)))
        known = (room & ~hidden)[window]
        filled = fill_hidden(image[window], known, FillOptions(height_weight=2.0, seed=11))
        image[window] = np.where(hidden[window][..., None], filled, image[window])
    return image


def _fall_piece(painting: Array, mask: Array) -> Array:
    """A waterfall's own pixels, fading out toward its edges."""
    alpha = smoothstep(0.35, 0.8, blur(mask.astype(np.float32), 2.0)) * mask
    return np.concatenate([painting, alpha[..., None]], axis=-1).astype(np.float32)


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
