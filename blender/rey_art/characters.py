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


def _single(name: str, pose: str = "") -> Animation:
    return Animation(name, ((pose or name, 1.0),), 1.0)


AIR = {"is_grounded": False}

REY = Character(
    key="rey",
    sheets=(
        Sheet("rey_move.png", 3, 6, (
            Pose("idle"), Pose("idle_breath"),
            Pose("run_1"), Pose("run_2"), Pose("run_3"), Pose("run_4"), Pose("run_5"), Pose("run_6"),
            Pose("jump_takeoff"), Pose("jump_rise", **AIR), Pose("jump_top", **AIR), Pose("fall", **AIR),
            Pose("land"), Pose("dash", **AIR), Pose("wall_slide", is_grounded=False, has_props=True),
            Pose("wall_kick", **AIR), Pose("climb", is_grounded=False, has_props=True), Pose("look_up"),
        )),
        Sheet("rey_combat.png", 3, 5, (
            Pose("ready"), Pose("strike_1_windup"), Pose("strike_1"), Pose("strike_2_windup"), Pose("strike_2"),
            Pose("strike_3_windup"), Pose("strike_3"), Pose("strike_up", **AIR), Pose("strike_down", **AIR),
            Pose("bounce", **AIR),
            Pose("heal_start"), Pose("heal_glow"), Pose("hurt", **AIR), Pose("death_fall"), Pose("death"),
        )),
    ),
    torso=(0.81, 0.77, 0.71),   # His cream tunic.
    standing="idle",
    height=160.0,               # A little over his 144 px body, for his hair.
    animations=(
        Animation("idle", (("idle", 1.0), ("idle_breath", 1.0)), 1.6, loops=True),
        Animation("run", tuple((f"run_{step}", 1.0) for step in range(1, 7)), 12.0, loops=True),
        _single("takeoff", "jump_takeoff"), _single("rise", "jump_rise"), _single("apex", "jump_top"),
        _single("fall"), _single("land"), _single("dash"), _single("wall_slide"), _single("wall_kick"),
        _single("climb"), _single("look_up"), _single("ready"),
        # A strike hits 0.03 s after it starts: its wind-up only flashes, and its slash holds.
        Animation("strike_1", (("strike_1_windup", 1.0), ("strike_1", 8.0)), 25.0),
        Animation("strike_2", (("strike_2_windup", 1.0), ("strike_2", 8.0)), 25.0),
        Animation("strike_3", (("strike_3_windup", 2.0), ("strike_3", 10.0)), 25.0),
        _single("strike_up"), _single("strike_down"), _single("bounce"),
        Animation("heal", (("heal_start", 1.0), ("heal_glow", 1.0)), 5.0),
        _single("hurt"),
        Animation("death", (("death_fall", 1.0), ("death", 1.0)), 3.0),
    ),
)

KOBO = Character(
    key="kobo",
    sheets=(
        Sheet("kobo_move.png", 2, 4, (
            Pose("idle"), Pose("idle_breath"), Pose("walk_1"), Pose("walk_2"),
            Pose("walk_3"), Pose("walk_4"), Pose("charge_1"), Pose("charge_2"),
        )),
        Sheet("kobo_axe.png", 2, 4, (
            Pose("smash_windup"), Pose("smash"), Pose("sweep_windup"), Pose("sweep"),
            Pose("leap_crouch"), Pose("leap_rise", **AIR), Pose("leap_fall", **AIR), Pose("leap_land"),
        )),
        Sheet("kobo_hook.png", 2, 4, (
            Pose("roar"), Pose("hook_windup"), Pose("hook_throw"), Pose("hook_pull"),
            Pose("hurt", is_mirrored=True), Pose("stunned"), Pose("death_fall"), Pose("death"),
        )),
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

CHARACTERS: dict[str, Character] = {REY.key: REY, KOBO.key: KOBO}
