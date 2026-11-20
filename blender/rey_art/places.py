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

DEEP_ELDERWOOD = PlaceStyle(
    key="deep_elderwood", family="forest",
    lighting=Lighting((-0.45, -0.5, -0.74), palette.MOONLIGHT, 5.0, (0.65, -0.65, -0.35),
                      mix(palette.SPIRIT_CYAN, palette.MOONLIGHT, 0.5), 2.5,
                      mix(palette.FAR_HAZE, palette.SHADOW_BLUE, 0.5), 0.8, scaled(palette.DEEP_NIGHT, 1.8)),
    fog=Fog(mix(palette.PALE_HAZE, palette.SPIRIT_CYAN, 0.12), mix(palette.FAR_HAZE, palette.TEAL_MID, 0.25),
            mix(palette.FAR_HAZE, palette.TEAL_MID, 0.55), mix(palette.TEAL_SHADOW, palette.FAR_HAZE, 0.3),
            mix(palette.MIST, palette.SPORE_PINK, 0.3), mix(palette.PALE_HAZE, palette.SPORE_PINK, 0.25)),
    ground=GroundLook(palette.ABYSS, palette.DEEP_NIGHT, palette.SHADOW_BLUE, palette.TEAL_SHADOW,
                      palette.TEAL_MID, palette.MOSS_TEAL, palette.SAGE, scaled(palette.SPIRIT_CYAN, 1.5)),
    bark=BarkLook(palette.ABYSS, palette.DEEP_NIGHT, palette.SHADOW_BLUE, palette.TEAL_SHADOW,
                  palette.TEAL_SHADOW, palette.MOSS_TEAL),
    leaves=MassLook(h("#06101A"), palette.DEEP_NIGHT, palette.TEAL_SHADOW),
    grass=FoliageLook(palette.TEAL_SHADOW, palette.SAGE, scaled(palette.SPIRIT_CYAN, 0.6)),
    fern=FoliageLook(palette.DEEP_NIGHT, palette.MOSS_TEAL),
    moss=FoliageLook(palette.DEEP_NIGHT, palette.MOSS_TEAL, translucency=0.5),
    accent=palette.SPIRIT_CYAN, accent_second=palette.SPORE_PINK, fireflies=palette.FIREFLY_GOLD,
    platform="branch", sky=_NIGHT_SKY,
    shafts=Shafts((-0.5, -0.1, -0.86), mix(palette.MOONLIGHT, palette.PALE_CYAN, 0.5), 14.0),
)

ELDERWOOD_EDGE = PlaceStyle(
    key="elderwood_edge", family="forest",
    lighting=Lighting((-0.45, -0.45, -0.77), palette.GOLD_LIGHT, 4.5, (0.6, -0.6, -0.4),
                      mix(palette.GOLD_LIGHT, palette.LEAF_GREEN, 0.4), 1.8, h("#4E8A9A"), 0.9,
                      scaled(palette.SHADOW_BLUE, 2.0)),
    fog=Fog(h("#C8DCC0"), h("#8FB8A8"), h("#5E9A88"), h("#2F5A55"), h("#F2E6C0"), h("#BFD8B0")),
    ground=GroundLook(h("#0D1A1A"), h("#1A2E28"), h("#2A3F35"), h("#3A5A48"), h("#3F6E50"), h("#5E9A5A"),
                      h("#9FC06A")),
    bark=BarkLook(h("#0F1412"), h("#1E2620"), h("#2E3A30"), h("#45503F"), h("#3F6E50"), h("#6F9A55")),
    leaves=MassLook(h("#0F2018"), h("#2F5A3A"), palette.LEAF_GREEN),
    grass=FoliageLook(h("#2F5A3A"), palette.WARM_GREEN_GOLD),
    fern=FoliageLook(h("#1E3A2A"), palette.LEAF_GREEN),
    moss=FoliageLook(h("#1E3A2A"), h("#6F9A55"), translucency=0.5),
    accent=palette.FIREFLY_GOLD, fireflies=palette.FIREFLY_GOLD, has_mushrooms=False,
    platform="branch", far_crowns=True,
    sky=SkyStyle(((0.0, h("#F6E7B8")), (0.35, h("#CFE3C0")), (0.7, h("#8FC0C8")), (1.0, h("#5E8FB0"))),
                 (0.5, 0.6), 10.0, h("#FFF1C0")),
    shafts=Shafts((-0.5, -0.1, -0.86), h("#FFE8A8"), 10.0),
)

TREETOP_PATH = PlaceStyle(
    key="treetop_path", family="canopy",
    lighting=Lighting((-0.7, -0.45, -0.3), h("#FF9A5A"), 4.5, (0.6, -0.6, -0.35), palette.FIREFLY_GOLD, 2.0,
                      h("#5A5068"), 0.8, scaled(h("#2A1A3A"), 2.0)),
    fog=Fog(h("#E8A080"), h("#B07A80"), h("#7A5A70"), h("#3A2A45"), h("#FFC090"), h("#C08080")),
    ground=GroundLook(h("#140C12"), h("#2A1A22"), h("#3D2830"), h("#5A3A3A"), h("#5A4A3A"), h("#7A7A4A"),
                      h("#C8A060")),
    bark=BarkLook(h("#140C12"), h("#2A1A22"), h("#3D2830"), h("#5A3A3A"), h("#4A5A3A"), h("#7A8A4A")),
    leaves=MassLook(h("#1A1020"), h("#4A3A3A"), h("#B08A50")),
    grass=FoliageLook(h("#3A2A30"), h("#D8A060")),
    fern=FoliageLook(h("#2A1A22"), h("#8A6A4A")),
    moss=FoliageLook(h("#2A1A22"), h("#7A6A4A"), translucency=0.5),
    accent=palette.FIREFLY_GOLD, fireflies=palette.FIREFLY_GOLD, has_mushrooms=False,
    platform="branch", ground_kind="canopy",
    sky=SkyStyle(((0.0, h("#FFB070")), (0.3, h("#FF9A5A")), (0.6, h("#C86A7A")), (0.85, h("#6A4A7A")),
                  (1.0, h("#2A1A3A"))), (0.6, -0.15), 12.0, h("#FFD2A0"), 0.3),
    shafts=Shafts((-0.75, -0.1, -0.65), h("#FFB080"), 10.0),
)

WEST_VILLAGE = PlaceStyle(
    key="west_village", family="open",
    lighting=Lighting((0.7, -0.45, -0.3), h("#FFB86B"), 4.0, (-0.6, -0.6, -0.35), h("#FFD27A"), 1.6,
                      h("#4A4A6A"), 0.8, scaled(h("#1A2236"), 2.0)),
    fog=Fog(h("#D8A0A0"), h("#A07A8A"), h("#6A5A7A"), h("#2A2A40"), h("#FFD0A0"), h("#B08A8A")),
    ground=GroundLook(h("#120E10"), h("#2A2020"), h("#3A2C28"), h("#4A3A30"), h("#4A4A30"), h("#5A6A3A"),
                      h("#8A9A4A")),
    bark=BarkLook(h("#140E0C"), h("#2A1E18"), h("#3E2C22"), h("#5A4030"), h("#3A4A2A"), h("#5A6A3A")),
    leaves=MassLook(h("#141A1A"), h("#2E3A2A"), h("#7A7A4A")),
    grass=FoliageLook(h("#3A4A2A"), h("#B8B06A")),
    fern=FoliageLook(h("#2A3A2A"), h("#6A7A4A")),
    moss=FoliageLook(h("#2A3A2A"), h("#5A6A3A"), translucency=0.5),
    accent=h("#FFD27A"), fireflies=palette.FIREFLY_GOLD, has_mushrooms=False, platform="plank",
    sky=SkyStyle(((0.0, h("#FFC890")), (0.25, h("#FFB86B")), (0.55, h("#B86A7A")), (0.8, h("#4A3A6A")),
                  (1.0, h("#1A2236"))), (-0.55, -0.25), 11.0, h("#FFD8A0"), 0.6),
    shafts=Shafts((0.75, -0.1, -0.65), h("#FFC080"), 8.0),
    landmarks=(Landmark("house", 5.5, 22.5, 19.0), Landmark("big_tree", 44.5), Landmark("house", 54.0, 66.0, 22.0),
               Landmark("house", 75.5, 98.5, 20.0), Landmark("tower", 105.0, 117.0, 15.0)),
)

FARMLANDS = PlaceStyle(
    key="farmlands", family="open",
    lighting=Lighting((0.6, -0.5, -0.6), palette.GOLD_LIGHT, 4.5, (-0.6, -0.6, -0.4), h("#FFE0A0"), 1.8,
                      h("#4A6A6A"), 0.9, scaled(h("#2A3A3A"), 1.8)),
    fog=Fog(h("#F0D8A8"), h("#D0C090"), h("#A0A070"), h("#4A5A40"), h("#FFF0C8"), h("#E0D0A0")),
    ground=GroundLook(h("#1A1610"), h("#3A2E20"), h("#4A3A28"), h("#5A4A30"), h("#6A6A38"), h("#8A9A48"),
                      palette.WARM_GREEN_GOLD),
    bark=BarkLook(h("#1A140E"), h("#2E2418"), h("#42342A"), h("#5E4A38"), h("#5A6A30"), h("#8A9A48")),
    leaves=MassLook(h("#1E2A18"), h("#4A6A30"), palette.WARM_GREEN_GOLD),
    grass=FoliageLook(h("#5A6A30"), palette.GOLD_LIGHT),
    fern=FoliageLook(h("#3A4A28"), h("#8A9A48")),
    moss=FoliageLook(h("#3A4A28"), h("#8A9A48"), translucency=0.5),
    accent=palette.FIREFLY_GOLD, fireflies=palette.PALE_GOLD, has_mushrooms=False, platform="plank",
    sky=SkyStyle(((0.0, palette.PALE_GOLD), (0.3, palette.GOLD_LIGHT), (0.6, h("#E8B87A")), (0.85, h("#8AA8C0")),
                  (1.0, h("#5A80A8"))), (-0.25, 0.05), 12.0, h("#FFF0C0")),
    shafts=Shafts((0.75, -0.1, -0.65), h("#FFE8B0"), 8.0),
    landmarks=(Landmark("windmill", 66.0), Landmark("haystack", 42.0), Landmark("fence", 2.0, 9.0),
               Landmark("fence", 70.0, 78.0)),
)

BUG_NEST = PlaceStyle(
    key="bug_nest", family="cave",
    lighting=Lighting((0.0, -0.3, -0.95), h("#C86AD0"), 3.0, (0.6, -0.6, -0.3), palette.SPORE_PINK, 3.0,
                      h("#4A2A5A"), 1.4, scaled(h("#140B1F"), 2.5)),
    fog=Fog(h("#3A2050"), h("#2E1A40"), h("#241434"), h("#180C24"), h("#6A3A7A"), h("#4A2A5A")),
    ground=GroundLook(h("#07040A"), h("#140B1F"), h("#22132E"), h("#2E1A3E"), h("#5A3470"), h("#4A2A5A"),
                      h("#6A3A6A"), scaled(palette.SPORE_PINK, 1.2), 0.8),
    bark=BarkLook(h("#0A0610"), h("#1A0E24"), h("#2A1838"), h("#3A2448"), h("#4A2A5A"), h("#6A3A6A")),
    leaves=MassLook(h("#0A0610"), h("#22132E"), h("#4A2A5A")),
    grass=FoliageLook(h("#2A1838"), h("#C86AD0"), scaled(palette.SPORE_PINK, 0.6)),
    fern=FoliageLook(h("#1A0E24"), h("#4A2A5A")),
    moss=FoliageLook(h("#1A0E24"), h("#6A3A6A"), translucency=0.5),
    accent=palette.SPORE_PINK, accent_second=h("#C86AD0"), platform="root", ground_kind="rock",
    overhead_kind="rock",
    wall=WallStyle(h("#1A0E24"), h("#0A0610"), h("#2A1838"), palette.SPORE_PINK),
    shafts=Shafts((-0.15, -0.1, -0.98), h("#C8A0E0"), 8.0, (22.0,)),
)

OLD_SHRINE = PlaceStyle(
    key="old_shrine", family="hall",
    lighting=Lighting((0.1, -0.3, -0.95), palette.RUNE_BLUE, 3.0, (0.6, -0.6, -0.3), palette.SPIRIT_CYAN, 2.4,
                      h("#2A3A6A"), 1.5, scaled(h("#0B1028"), 2.5)),
    fog=Fog(h("#2A3A6A"), h("#23305A"), h("#1A244A"), h("#10183A"), h("#4A5A9A"), h("#34407A")),
    ground=GroundLook(h("#070A18"), h("#0B1028"), h("#141A3A"), h("#1E2A50"), h("#2A3460"), h("#2F4A5A"),
                      h("#4A6A7A")),
    bark=BarkLook(h("#070A18"), h("#0B1028"), h("#141A3A"), h("#1E2A50"), h("#2F4A5A"), h("#4A6A7A")),
    leaves=MassLook(h("#070A18"), h("#141A3A"), h("#2F4A5A")),
    grass=FoliageLook(h("#141A3A"), h("#4A6A7A")),
    fern=FoliageLook(h("#0B1028"), h("#2F4A5A")),
    moss=FoliageLook(h("#0B1028"), h("#2F4A5A"), translucency=0.5),
    accent=palette.RUNE_BLUE, accent_second=palette.GOLD_LIGHT, has_mushrooms=False, platform="slab",
    ground_kind="stone", overhead_kind="stone",
    wall=WallStyle(h("#141A3A"), h("#0B1028"), h("#1E2A50"), palette.RUNE_BLUE),
    stone=StoneLook(h("#05070F"), h("#121834"), h("#2A3460"), h("#2F4A5A")),
    shafts=Shafts((-0.1, -0.1, -0.99), h("#CFE8FF"), 12.0, (64.5,)),
    landmarks=(Landmark("arches", 0.0, 80.0),),
)

THE_CLIFF = PlaceStyle(
    key="the_cliff", family="cave",
    lighting=Lighting((-0.2, -0.4, -0.9), palette.PALE_HAZE, 3.0, (0.6, -0.6, -0.35), palette.SPIRIT_CYAN, 2.6,
                      h("#2F5070"), 1.5, scaled(palette.DEEP_NIGHT, 2.2)),
    fog=Fog(h("#3A5A7A"), h("#2E4A68"), h("#22384F"), h("#142838"), h("#6A8AA8"), h("#4A6A88")),
    ground=GroundLook(h("#070D14"), palette.DEEP_NIGHT, palette.SHADOW_BLUE, h("#1E3A50"), h("#2A4A60"),
                      h("#2F5A66"), h("#4A7A80"), scaled(palette.SPIRIT_CYAN, 1.0)),
    bark=BarkLook(h("#070D14"), palette.DEEP_NIGHT, palette.SHADOW_BLUE, h("#1E3A50"), h("#2F5A66"),
                  h("#4A7A80")),
    leaves=MassLook(h("#070D14"), palette.SHADOW_BLUE, h("#2F5A66")),
    grass=FoliageLook(palette.SHADOW_BLUE, h("#4A7A80"), scaled(palette.SPIRIT_CYAN, 0.5)),
    fern=FoliageLook(palette.DEEP_NIGHT, h("#2F5A66")),
    moss=FoliageLook(palette.DEEP_NIGHT, h("#2F5A66"), translucency=0.5),
    accent=palette.SPIRIT_CYAN, has_mushrooms=False, platform="slab", ground_kind="rock", overhead_kind="rock",
    wall=WallStyle(palette.SHADOW_BLUE, h("#0A1420"), h("#23405A"), palette.SPIRIT_CYAN),
)

SECRET_ROOM = PlaceStyle(
    key="secret_room", family="cave",
    lighting=Lighting((0.0, -0.4, -0.9), h("#8AFFC0"), 2.4, (0.6, -0.6, -0.3), palette.PALE_CYAN, 2.4,
                      h("#1E4A3A"), 1.4, scaled(h("#071A14"), 2.5)),
    fog=Fog(h("#1E4A3A"), h("#18402F"), h("#123326"), h("#0A2219"), h("#3A7A5A"), h("#2A5A44")),
    ground=GroundLook(h("#030A07"), h("#071A14"), h("#0E2A20"), h("#16382A"), h("#1E4A38"), h("#2A6A4A"),
                      h("#4A9A6A"), scaled(h("#8AFFC0"), 1.2)),
    bark=BarkLook(h("#030A07"), h("#071A14"), h("#0E2A20"), h("#16382A"), h("#2A6A4A"), h("#4A9A6A")),
    leaves=MassLook(h("#030A07"), h("#0E2A20"), h("#2A6A4A")),
    grass=FoliageLook(h("#0E2A20"), h("#4A9A6A"), scaled(h("#8AFFC0"), 0.5)),
    fern=FoliageLook(h("#071A14"), h("#2A6A4A")),
    moss=FoliageLook(h("#071A14"), h("#2A6A4A"), translucency=0.5),
    accent=h("#8AFFC0"), accent_second=palette.PALE_CYAN, has_mushrooms=False, platform="slab",
    ground_kind="rock", overhead_kind="rock",
    wall=WallStyle(h("#0E2A20"), h("#071A14"), h("#1A3A2E"), h("#8AFFC0")),
)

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

PLACES: dict[str, PlaceStyle] = {style.key: style for style in (
    WEST_VILLAGE, FARMLANDS, ELDERWOOD_EDGE, DEEP_ELDERWOOD, BUG_NEST, OLD_SHRINE, THE_CLIFF, TREETOP_PATH,
    SECRET_ROOM, HIDDEN_ROOM)}
