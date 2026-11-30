"""What has to be known about a painting of a room to cut it into moving layers.

Every position is in the painting's own pixels (x right, y down). One PaintedRoom describes one
painting: each has its own file (painted_home.py, painted_lane.py...), and painted_rooms.py lists them.
Outlines only need to be roughly right: the cut itself follows the painting's colours.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

Point = tuple[float, float]
Outline = Sequence[Point]
Light = tuple[float, float, float, float]                # x, y, radius and strength.
Beam = tuple[float, float, float, float, float]          # x, y, angle (degrees), length and width.
Animal = tuple[str, float, float]                        # Kind, x and y.
Rect = tuple[float, float, float, float]                 # Left, top, right and bottom.


def box(left: float, top: float, right: float, bottom: float) -> Outline:
    return ((left, top), (right, top), (right, bottom), (left, bottom))


@dataclass(frozen=True)
class Zone:
    """Part of a layer that moves. Its sway grows from 0 at anchor_y to full at free_y."""

    outline: Outline
    sway: float = 0.0
    rustle: float = 0.0
    push: float = 0.0
    anchor_y: float | None = None   # None: the same all over.
    free_y: float = 0.0
    power: float = 1.0


@dataclass(frozen=True)
class Piece:
    """Something cut out whole that moves on its own (a swing, a sign, a windmill's sails)."""

    name: str
    outlines: Sequence[Outline]
    anchor: Point
    motion: Mapping[str, object]    # What scripts/tools/room_life_builder.gd is told.
    reach: int = 2                  # How far past its outline it may reach, px.


@dataclass(frozen=True)
class Lamp:
    """Something that lights the mist around it, as a layer of its own. A lantern hangs and swings."""

    name: str                       # Added to "lantern" and "lamplight" ("" if there is only one).
    light: Point
    reach: float                    # How far its light reaches, px.
    glow: Outline                   # Mist the light colours, so it isn't misty blue. May be empty.
    lantern: Outline
    pivot: Point | None             # Where it hangs from. None: it stands still, part of the room (a crystal).
    solid: Sequence[Outline] = ()   # Parts of the room inside the glow.
    core: float = 0.0               # Share of the reach where the lit mist stays with the lantern as painted.
    strength: float = 0.22
    radius: float = 46.0
    piece_reach: int = 1
    color: tuple[float, float, float] = (1.0, 0.62, 0.32)   # Its light's sRGB colour...
    channel: int = 0                # ...and the colour channel that light shows in most.
    tint: str = "#FFB45A"           # Its glow in Godot.
    flicker: float = 0.8

    @property
    def hangs(self) -> bool:
        return self.pivot is not None

    def label(self, kind: str) -> str:
        return f"{kind}_{self.name}" if self.name else kind


@dataclass(frozen=True)
class Smoke:
    outline: Outline
    bottom: Point                   # The chimney's mouth.
    top_y: float


@dataclass(frozen=True)
class Fall:
    """A far waterfall: part of the forest whose strokes slide down."""

    outline: Outline
    top_y: float
    bottom_y: float


@dataclass(frozen=True)
class Sun:
    """A low sun or its afterglow: sky that isn't blue."""

    zone: Outline                   # All background, whatever its colour.
    sky: Outline
    window: tuple[int, int, int, int]   # Left, top, right, bottom: filled on its own.
    tree_zone: Outline              # Where treetops are told from the bright sky more carefully.
    trees_y: float                  # Below this, bluish spots are far trees, not clouds.
    light: Light
    sky_light: float = 0.45         # Sky in the sky outline is at least this light...
    sky_red: float = 0.42           # ...and this red.
    low_sky_red: float = 0.62       # Below trees_y it is at least this red.
    dark: float = 0.3               # Darker than this is a treetop.
    edge: Outline | None = None
    lit_leaves: Sequence[Outline] = ()
    disc: tuple[float, float, float] | None = None   # Its middle and radius, if it is in view.


@dataclass(frozen=True)
class River:
    outline: Outline
    shore_y: int                    # Where the far bank meets the water.
    bottom_y: float                 # Its near edge.
    plate: tuple[int, int]          # Left and right of the water painted in under everything.
    right: int                      # Right of it everything below the path is ground.
    wading: tuple[float, float]     # Left and right of the water Rey can wade in.
    waterline_y: float              # Wading, the water covers Rey below this.
    bed_y: float
    posts: Sequence[Outline] = ()
    near_weeds: Outline | None = None


@dataclass(frozen=True)
class PaintedRoom:
    key: str
    size: tuple[int, int]
    path_y: float                   # Where Rey's feet are on the path: the level grid's ground line.
    ground_row: int                 # The level grid's first row of ground.
    background_bottom: int          # No sky or forest below this...
    path_bottom: int                # ...nor, right of the river, below this.
    background_seeds: Outline
    room_seeds: Outline             # One in each piece of the room; whatever is joined to one belongs to it.
    shore_front: Outline            # What is drawn in front of Rey: the ground's leafy lip.
    sky_above: Outline              # All sky above this line...
    forest_below: Outline           # ...and all forest below this one; in between, colours decide.
    ledges: Sequence[Outline]
    air: Rect                       # Where fireflies drift.
    crown: Rect                     # Where leaves fall from.
    mist_band: Rect
    front_leaves: Outline = ()                 # The corner's blurred leaves, if any, are all inside this.
    background_holes: Sequence[Outline] = ()   # Closed-in spots where the background shows through.
    open_zones: Sequence[Outline] = ()         # Open woodwork: its gaps show the background, its thin rims don't.
    strict_zones: Sequence[Outline] = ()       # Where leaf edges are nearly the sky's colour.
    room_solid: Sequence[Outline] = ()         # Parts of the room the colour test would lose.
    room_dark: Sequence[Outline] = ()          # Where only the dark pixels are the room's.
    misty: Sequence[Outline] = ()              # Background the colour test would take for the room.
    dont_copy: Sequence[Outline] = ()          # Never copied into hidden places.
    sky_only: Sequence[Outline] = ()           # Sky never copied into the forest's hidden places (a pale glow).
    loose_zones: Sequence[Outline] = ()        # Loose bits that belong to the room.
    behind_leaves: Outline | None = None       # Part of the room behind the corner's leaves...
    behind_window: tuple[int, int, int, int] | None = None   # ...and where it is filled in from.
    sun: Sun | None = None
    river: River | None = None
    lamps: Sequence[Lamp] = ()
    smokes: Sequence[Smoke] = ()
    falls: Sequence[Fall] = ()
    sails: Piece | None = None
    pieces: Sequence[Piece] = ()
    room_zones: Sequence[Zone] = ()
    room_still: Sequence[Outline] = ()         # Nothing inside these moves, whatever zone it is in.
    forest_zones: Sequence[Zone] = ()
    forest_still: Sequence[Outline] = ()
    window_lights: Sequence[Light] = ()
    cool_lights: Sequence[Light] = ()          # Teal magic glows (a secret door, a crystal key).
    ladders: Sequence[Rect] = ()               # Ladders Rey climbs; a top above 0 goes on up out of the room.
    embers: Sequence[Rect] = ()                # Where sparks rise from a fire.
    village_lights: Sequence[Light] = ()
    beams: Sequence[Beam] = ()
    animals: Sequence[Animal] = ()
    rim: int = 1                               # How far the room's pale rims reach into the mist round it, px.
    misty_light: float = 0.18                  # The background is at least this light.
    front_dark: float = 0.26                   # Darker than this in the corner is the leaves framing it.
    sky_difference: float = 0.11               # How far the sky's colour may be from the sky above it.
    flock_y: float | None = 4.2                # In tiles.
    indoors: bool = False                      # Inside a building: no mist, leaves, fireflies or birds, and
                                               # what hangs in front of its walls has the wall painted in behind.

    @property
    def shape(self) -> tuple[int, int]:
        return self.size[1], self.size[0]
