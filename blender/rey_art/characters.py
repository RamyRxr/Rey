"""The game's characters drawn frame by frame: their pose sheets, and the animations made from them.

blender/build_character.py cuts the sheets (in blender/characters/) into frames with
rey_art.sprite_sheet, and scripts/tools/sprite_builder.gd turns the frames into Godot animations.
"""
from __future__ import annotations

from dataclasses import dataclass

from .sprite_sheet import Pose, Sheet


@dataclass(frozen=True)
class Animation:
    """Frames (pose name, how many beats it is shown) played at fps beats a second."""

    name: str
    frames: tuple[tuple[str, float], ...]
    fps: float
    loops: bool = False


@dataclass(frozen=True)
class Character:
    key: str
    sheets: tuple[Sheet, ...]
    torso: tuple[float, float, float]   # The torso's colour, which sets where each pose is.
    standing: str                       # The pose whose height is the character's height...
    height: float                       # ...in the game, px.
    animations: tuple[Animation, ...]
    detail: float = 1.0                 # Its frames are this many times its size in the game, which shows
                                        # them that much smaller: sharp on screens bigger than 1080p.


def _single(name: str, pose: str = "") -> Animation:
    return Animation(name, ((pose or name, 1.0),), 1.0)


def _poses(name: str, steps: int, size: float = 1.0, **options: bool) -> tuple[Pose, ...]:
    """A move's drawings in a row of a sheet: name_1, name_2 and so on."""
    return _drawings(name, 1, steps, size, **options)


def _drawings(name: str, first: int, last: int, size: float = 1.0, **options: bool) -> tuple[Pose, ...]:
    """Drawings first to last of a move drawn over more than one sheet: name_first to name_last."""
    return tuple(Pose(f"{name}_{step}", size=size, **options) for step in range(first, last + 1))


def _in_order(name: str, poses: str, steps: int, fps: float, loops: bool = False) -> Animation:
    return Animation(name, tuple((f"{poses}_{step}", 1.0) for step in range(1, steps + 1)), fps, loops)


def _strike(name: str, beats: tuple[float, float, float, float]) -> Animation:
    """A strike's 4 drawings (wind-up, swing, slash, recover), each shown for its beats at 25 a second."""
    return Animation(name, tuple((f"{name}_{step}", beat) for step, beat in enumerate(beats, start=1)), 25.0)


AIR = {"is_grounded": False}
ON_PROPS = {"is_grounded": False, "has_props": True}
ON_LADDER = {"is_grounded": False, "has_props": True, "is_from_behind": True}   # Climbing it, seen from behind...
ON_CHAIN = {"is_grounded": False, "has_chain": True, "is_from_behind": True}    # ...and climbing a chain.
STEADY = {"is_steady": True}

# Rey's pictures (prompts/characters/rey/big/, 2026-12-06) draw him big: 8 poses (2 rows of 4) or, for
# his wide moves, 4 (2 rows of 2) to a picture, each picture at its own size. A picture's size against
# his idle was measured by matching his idle head, at many sizes and tilts, in each of its poses (the
# middle value of its poses). His heal's glow fades out as drawn; the ladder and walls drawn with his
# climb and wall poses are cut away, and so is the chain where it shows above and below him. Of the
# pictures of 2026-12-07, the climb seen from behind is sized by its height against the side view's
# climb (the same moves; his head is seen from behind), the 16-drawing idle by lining its still parts
# up with his first idle's at many sizes.
REY = Character(
    key="rey",
    sheets=(
        Sheet("rey_idle_heal.png", 2, 4, (
            *_poses("idle", 4), *_poses("heal", 3, has_glow=True), Pose("look_up"),
        ), finds_cells=True, painted=((618, 761), (996, 686))),   # His fingers and his face, lit by the glow.
        # His idle in 16 drawings (2026-12-07), drawn bigger than his first idle (and the second picture's
        # rows at two sizes): only his cloak and hair move, so each is lined up with the first by the rest.
        Sheet("rey_idle_1.png", 2, 4, _drawings("breeze", 1, 8, 1.10, **STEADY), finds_cells=True,
              painted=((489, 820),)),   # A shine on his cloak.
        Sheet("rey_idle_2.png", 2, 4, (
            *_drawings("breeze", 9, 12, 1.16, **STEADY), *_drawings("breeze", 13, 16, 1.13, **STEADY),
        ), finds_cells=True),
        Sheet("rey_run.png", 2, 4, _poses("run", 8, 0.93), finds_cells=True),
        Sheet("rey_jump.png", 2, 4, (
            Pose("jump_1", size=1.02), *(Pose(f"jump_{step}", size=1.02, **AIR) for step in range(2, 8)),
            Pose("jump_8", size=1.02),
        ), finds_cells=True),
        Sheet("rey_climb_wall.png", 2, 4, (
            *_poses("side_climb", 4, 1.03, **ON_PROPS), *_poses("wall_slide", 2, 1.03, **ON_PROPS),
            Pose("wall_push", size=1.03, **ON_PROPS), Pose("wall_leap", size=1.03, **AIR),
        ), finds_cells=True, painted=((213, 762),)),   # His shirt.
        Sheet("rey_up_strike_hurt.png", 2, 4, (*_poses("strike_up", 4, 0.97), *_poses("hurt", 4, 0.97)),
              finds_cells=True, painted=((898, 803),)),   # His dagger's glint on his cloak.
        Sheet("rey_down_strike.png", 2, 2, (
            *_poses("strike_down", 2, 1.29, **AIR), *_poses("bounce", 2, 1.29, **AIR),
        ), finds_cells=True),
        Sheet("rey_death.png", 2, 2, _poses("death", 4, 1.14), finds_cells=True),
        Sheet("rey_dash.png", 2, 2, _poses("dash", 4, 1.21, **AIR), finds_cells=True),
        Sheet("rey_strike_1.png", 2, 2, _poses("strike_1", 4, 1.30), finds_cells=True),
        Sheet("rey_strike_2.png", 2, 2, _poses("strike_2", 4, 1.36), finds_cells=True),
        Sheet("rey_strike_3.png", 2, 2, _poses("strike_3", 4, 1.38), finds_cells=True),
        # Climbing seen from behind (2026-12-07), the way he faces a ladder or a chain: the storage
        # cellar's ladder, then the chain of the secret room's well (the side view's climb is unused).
        Sheet("rey_climb_back.png", 2, 4, (*_poses("climb", 4, 1.03, **ON_LADDER), *_poses("chain", 4, 1.03, **ON_CHAIN)),
              finds_cells=True, painted=((980, 606), (984, 625), (985, 637), (1364, 628))),   # His sleeves.
    ),
    torso=(0.73, 0.70, 0.67),   # His tunic (a little darker in his idle's picture than in the others).
    standing="idle_1",
    height=160.0,               # A little over his 144 px body, for his hair.
    detail=2.0,
    animations=(
        # A breeze lifts his cloak and hair and lets them fall, then a smaller gust: 16 drawings in 2.3 s.
        Animation("idle", tuple((f"breeze_{step}", 1.0) for step in range(1, 17)), 7.0, loops=True),
        _in_order("run", "run", 8, 16.0, loops=True),
        # His jump: pushing off, then a drawing for each speed up or down (picked by
        # scenes/player/player_look.gd, not played in time), then landing.
        _single("takeoff", "jump_1"),
        Animation("jump", tuple((f"jump_{step}", 1.0) for step in range(2, 8)), 1.0),
        _single("land", "jump_8"),
        _in_order("dash", "dash", 4, 20.0),   # As long as his dash: 0.2 s.
        _in_order("wall_slide", "wall_slide", 2, 4.0, loops=True),
        Animation("wall_kick", (("wall_push", 1.0), ("wall_leap", 3.0)), 20.0),   # Pushing off, then leaping.
        _in_order("climb", "climb", 4, 8.0, loops=True), _in_order("climb_chain", "chain", 4, 8.0, loops=True),
        _single("look_up"),
        # A strike hits 0.03 s after it starts: its wind-up only flashes, and its slash holds.
        _strike("strike_1", (1.0, 1.0, 3.0, 2.0)), _strike("strike_2", (1.0, 1.0, 3.0, 2.0)),
        _strike("strike_3", (1.0, 1.0, 5.0, 3.0)), _strike("strike_up", (1.0, 1.0, 3.0, 2.0)),
        Animation("strike_down", (("strike_down_1", 1.0), ("strike_down_2", 4.0)), 25.0),
        # Until they are drawn, a dagger throw shows strike 3's thrust and a parry strike 1's wind-up.
        Animation("throw", (("strike_3_2", 1.0), ("strike_3_3", 2.0)), 20.0), _single("parry", "strike_1_1"),
        Animation("bounce", (("bounce_1", 1.0), ("bounce_2", 1.0)), 6.0),   # Springing up, then rising.
        Animation("heal", (("heal_1", 1.0), ("heal_2", 1.0), ("heal_3", 1.0)), 5.0),   # Glowing while held.
        _in_order("hurt", "hurt", 4, 16.0),    # Flinching, knocked back, recovering: 0.25 s, as he is hurt.
        _in_order("death", "death", 4, 8.0),   # Falling as he fades.
    ),
)

KOBO_HOLE = 6   # Kobo is big and dark: background seen through a gap this small (px: a rip in his tabard, a
                # link of his belt's chain) would show as a white dot.

KOBO = Character(
    key="kobo",
    sheets=(
        Sheet("kobo_move.png", 2, 4, (
            Pose("idle"), Pose("idle_breath"), Pose("walk_1"), Pose("walk_2"),
            Pose("walk_3"), Pose("walk_4"), Pose("charge_1"), Pose("charge_2"),
        ), smallest_hole=KOBO_HOLE),
        Sheet("kobo_axe.png", 2, 4, (
            Pose("smash_windup"), Pose("smash"), Pose("sweep_windup"), Pose("sweep"),
            Pose("leap_crouch"), Pose("leap_rise", **AIR), Pose("leap_fall", **AIR), Pose("leap_land"),
        ), smallest_hole=KOBO_HOLE, painted=((1439, 141), (1474, 237), (1495, 220), (1515, 192))),   # His axe's streaks.
        # The hook he throws and pulls back is the game's own (scenes/boss/kobo_hook.gd): the two drawn
        # apart from him where he pulls it (the one he throws hangs over into that cell) are taken out.
        Sheet("kobo_hook.png", 2, 4, (
            Pose("roar"), Pose("hook_windup"), Pose("hook_throw"), Pose("hook_pull", has_marks=True),
            Pose("hurt", is_mirrored=True), Pose("stunned"), Pose("death_fall"), Pose("death"),
        ), smallest_hole=KOBO_HOLE, painted=((822, 287),)),   # A shine on his arm.
    ),
    torso=(0.35, 0.15, 0.18),   # His crimson tabard.
    standing="idle",
    height=350.0,               # With his axe on his shoulder: his body is about twice Rey's.
    animations=(
        Animation("idle", (("idle", 1.0), ("idle_breath", 1.0)), 1.5, loops=True),
        Animation("walk", tuple((f"walk_{step}", 1.0) for step in range(1, 5)), 6.0, loops=True),
        Animation("charge", (("charge_1", 1.0), ("charge_2", 1.0)), 8.0, loops=True),
        # Each attack is its wind-up (the warning) then the blow: the fight holds each as long as it needs.
        _single("smash_windup"), _single("smash"), _single("sweep_windup"), _single("sweep"),
        _single("leap_crouch"), _single("leap_rise"), _single("leap_fall"), _single("leap_land"),
        _single("roar"), _single("hook_windup"), _single("hook_throw"), _single("hook_pull"),
        _single("hurt"), _single("stunned"),
        Animation("death", (("death_fall", 1.0), ("death", 1.0)), 2.5),
    ),
)

MARKS = {"has_marks": True}
AIR_MARKS = {"is_grounded": False, "has_marks": True}


def _cycle(name: str, steps: int, fps: float) -> Animation:
    return Animation(name, tuple((f"{name}_{step}", 1.0) for step in range(1, steps + 1)), fps, loops=True)


SOLDIER = Character(
    key="soldier",
    sheets=(
        Sheet("soldier_move.png", 2, 4, (
            Pose("idle"), Pose("walk_1"), Pose("walk_2"), Pose("walk_3"),
            Pose("walk_4"), Pose("alert", **MARKS), Pose("charge_1"), Pose("charge_2"),
        )),
        Sheet("soldier_fight.png", 2, 4, (
            Pose("slash_windup"), Pose("slash", **MARKS), Pose("recover"), Pose("block"),
            Pose("hurt", **MARKS), Pose("stagger"), Pose("death_fall", **MARKS), Pose("death"),
        ), painted=((1333, 855),)),   # A shine on his tabard.
    ),
    torso=(0.41, 0.13, 0.18),   # His crimson tabard.
    standing="idle",
    height=175.0,               # A little taller than Rey, with his helmet.
    animations=(
        _single("idle"), _cycle("walk", 4, 7.0), _single("alert"), _cycle("charge", 2, 9.0),
        _single("slash_windup"), _single("slash"), _single("recover"), _single("block"), _single("hurt"),
        Animation("death", (("stagger", 1.0), ("death_fall", 1.0), ("death", 1.0)), 5.0),
    ),
)

CROSSBOW = Character(
    key="crossbow",
    sheets=(
        Sheet("crossbow_move.png", 2, 4, (
            Pose("idle"), Pose("walk_1"), Pose("walk_2"), Pose("walk_3"),
            Pose("walk_4"), Pose("alert", **MARKS), Pose("step_back"), Pose("aim"),
        )),
        Sheet("crossbow_fight.png", 2, 4, (
            Pose("shoot", **MARKS), Pose("reload_1"), Pose("reload_2"), Pose("hurt"),
            Pose("stagger"), Pose("death_fall"), Pose("death"), Pose("bolt", is_alone=True),
        ), painted=((55, 729),)),   # A shine on his arm.
    ),
    torso=(0.41, 0.14, 0.18),   # His crimson hood and tabard.
    standing="idle",
    height=165.0,               # About Rey's height, with his hood.
    animations=(
        _single("idle"), _cycle("walk", 4, 7.0), _single("alert"), _single("step_back"), _single("aim"),
        _single("shoot"), Animation("reload", (("reload_1", 1.0), ("reload_2", 1.0)), 1.5),
        _single("hurt"),
        Animation("death", (("stagger", 1.0), ("death_fall", 1.0), ("death", 1.0)), 5.0),
    ),
)

MOTH = Character(
    key="moth",
    sheets=(
        Sheet("moth_fly.png", 2, 4, (
            Pose("hover_1", **AIR), Pose("hover_2", **AIR), Pose("hover_3", **AIR), Pose("hover_4", **AIR),
            Pose("fly_1", **AIR), Pose("fly_2", **AIR), Pose("notice", **AIR), Pose("rise", **AIR),
        )),
        Sheet("moth_fight.png", 2, 4, (
            Pose("windup", **AIR), Pose("dive_1", **AIR), Pose("dive_2", **AIR_MARKS), Pose("sting", **AIR_MARKS),
            Pose("hurt", **AIR_MARKS), Pose("stunned", **AIR_MARKS), Pose("death_fall", **AIR), Pose("death"),
        )),
    ),
    torso=(0.41, 0.74, 0.73),   # Its glowing abdomen.
    standing="hover_1",
    height=130.0,               # Wings up: its body is about the size of Rey's chest.
    animations=(
        _cycle("hover", 4, 14.0), _cycle("fly", 2, 12.0), _single("notice"), _single("rise"),
        _single("windup"), Animation("dive", (("dive_1", 1.0), ("dive_2", 1.0)), 10.0),
        _single("sting"), _single("hurt"), _single("stunned"),
        Animation("death", (("death_fall", 1.0), ("death", 1.0)), 3.0),
    ),
)

BUG = Character(
    key="bug",
    sheets=(
        Sheet("bug_move.png", 2, 4, (
            Pose("idle"), Pose("crawl_1"), Pose("crawl_2"), Pose("crawl_3"),
            Pose("crawl_4"), Pose("notice"), Pose("scuttle_1"), Pose("scuttle_2"),
        )),
        Sheet("bug_fight.png", 2, 4, (
            Pose("windup"), Pose("lunge", **AIR), Pose("stuck", **MARKS), Pose("guard"),
            Pose("hurt", **MARKS), Pose("flipped"), Pose("death_fall"), Pose("death"),
        )),
    ),
    torso=(0.41, 0.49, 0.18),   # The moss on its shell.
    standing="idle",
    height=105.0,               # Up to Rey's hip, with the mushrooms on its shell.
    animations=(
        _single("idle"), _cycle("crawl", 4, 8.0), _single("notice"), _cycle("scuttle", 2, 12.0),
        _single("windup"), _single("lunge"), _single("stuck"), _single("guard"), _single("hurt"),
        _single("flipped"), Animation("death", (("death_fall", 1.0), ("death", 1.0)), 3.0),
    ),
)

CHARACTERS: dict[str, Character] = {
    character.key: character for character in (REY, KOBO, SOLDIER, CROSSBOW, MOTH, BUG)
}
