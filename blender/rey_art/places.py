"""The look of each place in the demo: palette, lights, fog, sky or cave wall, and landmarks.

Colours come from docs/visual_plan.md (section 3, mood of each place) and the GDD's look of
each place. Directions are where the light travels: -y is toward the camera, so lights with a
negative y shine from behind the scene and outline every shape.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import palette
from .materials import BarkLook, FoliageLook, GroundLook
from .palette import Color, hex_color as h, mix, scaled
from .surfaces import MassLook, StoneLook

Direction = tuple[float, float, float]


@dataclass(frozen=True)
class Lighting:
    key_direction: Direction
    key_color: Color
    key_strength: float
    rim_direction: Direction
    rim_color: Color
    rim_strength: float
    fill_color: Color
    fill_strength: float
    ambient: Color


@dataclass(frozen=True)
class Fog:
    """The haze colour of each background layer, and of the low mist near the floor."""

    far: Color
    mid_far: Color
    mid: Color
    near: Color
    mist: Color
    mist_near: Color


@dataclass(frozen=True)
class SkyStyle:
    stops: tuple[tuple[float, Color], ...]
    sun: tuple[float, float]       # Where the sun or moon is, as a fraction of the sky's half size.
    sun_radius: float              # Its glow's radius, in tiles.
    sun_color: Color
    stars: float = 0.0


@dataclass(frozen=True)
class WallStyle:
    """The far wall that replaces the sky in caves and halls."""

    low: Color
    high: Color
    vein: Color
    glow: Color = palette.BLACK


@dataclass(frozen=True)
class Shafts:
    direction: Direction
    color: Color
    strength: float
    beams: tuple[float, ...] = ()  # Room x of single beams through a closed ceiling; empty: a leafy canopy.


@dataclass(frozen=True)
class Landmark:
    """A hand-placed feature, in room tiles: a house from left to right, a tree at left..."""

    kind: str
    left: float
    right: float = 0.0
    top: float = 0.0     # For houses and towers: the room y of the eave or top floor.


@dataclass(frozen=True)
class PlaceStyle:
    key: str
    family: str             # forest, canopy, open, cave, hall or cellar.
    lighting: Lighting
    fog: Fog
    ground: GroundLook
    bark: BarkLook
    leaves: MassLook        # Leafy masses: ceilings outdoors, crowns, bushes.
    grass: FoliageLook
    fern: FoliageLook
    moss: FoliageLook
    accent: Color           # Fungi, crystals, runes, lanterns.
    platform: str           # branch, plank, root or slab.
    ground_kind: str = "earth"      # earth, canopy, rock or stone.
    overhead_kind: str = "canopy"   # canopy, rock or stone.
    sky: SkyStyle | None = None
    wall: WallStyle | None = None
    stone: StoneLook | None = None
    shafts: Shafts | None = None
    landmarks: tuple[Landmark, ...] = ()
    far_crowns: bool = False        # Round crowns far away instead of firs (a forest by day).
    accent_second: Color | None = None
    fireflies: Color | None = None
    has_mushrooms: bool = True


_NIGHT_SKY = SkyStyle(((0.0, palette.MIST), (0.3, palette.PALE_HAZE), (0.65, palette.FAR_HAZE),
                       (1.0, palette.SHADOW_BLUE)), (0.55, 0.5), 9.0, palette.PALE_CYAN, 1.0)

HIDDEN_ROOM = PlaceStyle(
    key="hidden_room", family="cellar",
    lighting=Lighting((0.3, -0.3, -0.9), h("#FFC06A"), 2.0, (-0.6, -0.6, -0.3), h("#FFE0A0"), 1.6,
                      h("#4A3020"), 1.2, scaled(h("#1A100A"), 2.0)),
    fog=Fog(h("#4A3020"), h("#3E281A"), h("#302014"), h("#20140C"), h("#6A4A30"), h("#5A3E28")),
    ground=GroundLook(h("#0D0805"), h("#1A100A"), h("#2A1A10"), h("#3A2618"), h("#4A3420"), h("#4A3A28"),
                      h("#6A5A3A")),
    bark=BarkLook(h("#0D0805"), h("#1A100A"), h("#2A1A10"), h("#3A2618"), h("#4A3A28"), h("#6A5A3A")),
    leaves=MassLook(h("#0D0805"), h("#2A1A10"), h("#4A3A28")),
    grass=FoliageLook(h("#2A1A10"), h("#6A5A3A")),
    fern=FoliageLook(h("#1A100A"), h("#4A3A28")),
    moss=FoliageLook(h("#1A100A"), h("#4A3A28"), translucency=0.5),
    accent=h("#FFC06A"), accent_second=palette.PALE_GOLD, has_mushrooms=False, platform="slab",
    ground_kind="stone", overhead_kind="stone",
    wall=WallStyle(h("#2A1A10"), h("#1A100A"), h("#3A2618")),
    stone=StoneLook(h("#0D0805"), h("#2A1A10"), h("#4A3420")),
    shafts=Shafts((0.05, -0.1, -0.99), h("#FFD8A0"), 6.0, (16.0,)),
    landmarks=(Landmark("shelves", 7.0, 14.0), Landmark("shelves", 20.0, 24.0), Landmark("lantern", 20.0),
               Landmark("arches", 6.0, 34.0)),
)

PLACES: dict[str, PlaceStyle] = {style.key: style for style in (HIDDEN_ROOM,)}
