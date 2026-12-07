"""Cuts a character's pose sheets into animation frames for Godot.

Run from the project folder with Blender's own Python (it needs no Blender scene):
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 blender/build_character.py --character rey

It reads the sheets from blender/characters/ and writes one PNG per pose and frames.json into
assets/art/characters/<character>/, which only it fills: any other PNG there is deleted (with its
Godot import file). A character with more detail (Rey's 2) has its frames that many times its size in
the game, and frames.json says how much the game shrinks them (its scale). Then
scripts/tools/sprite_builder.gd builds the animations:
    godot --headless --path . --import
    godot --headless --path . --script res://scripts/tools/sprite_builder.gd
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rey_art import raster  # noqa: E402
from rey_art.characters import CHARACTERS, Character  # noqa: E402
from rey_art.raster import Array  # noqa: E402
from rey_art.sprite_sheet import Frames, cut_sheet, in_game, on_canvas  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
SHEETS_DIR = PROJECT / "blender" / "characters"
ART_DIR = PROJECT / "assets" / "art" / "characters"
MARGIN = 4   # Empty px around the frames.

log = logging.getLogger("build_character")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--character", choices=sorted(CHARACTERS), required=True)
    character = CHARACTERS[parser.parse_args().character]
    frames, alone = build(character)
    folder = ART_DIR / character.key
    write(character, frames, folder)
    for name, image in alone:
        raster.save_image(folder / f"{name}.png", image)
        log.info("Wrote %s alone (%d x %d)", name, image.shape[1], image.shape[0])
    remove_stale(folder, {name for name, _image in frames.images} | {name for name, _image in alone})


def build(character: Character) -> tuple[Frames, tuple[tuple[str, Array], ...]]:
    """The character's frames on their shared canvas (only the poses its animations show), and its
    things drawn alone (cropped)."""
    cut = []
    for sheet in character.sheets:
        image = raster.load_image(SHEETS_DIR / sheet.file, channels=3)
        cut.append((sheet, cut_sheet(image, sheet, character.torso)))
        log.info("Cut %d poses from %s", len(sheet.poses), sheet.file)
    used = {pose for animation in character.animations for pose, _beats in animation.frames}
    placed, alone = in_game(cut, character.standing, character.height * character.detail, used)
    return on_canvas(placed, MARGIN), tuple(alone)


def remove_stale(folder: Path, kept: set[str]) -> None:
    """Deletes the frames written by an earlier build that no animation shows any more, and Godot's
    import files of frames that are gone (as the Godot editor does when it deletes a file)."""
    for path in sorted(folder.glob("*.png")):
        if path.stem not in kept:
            path.unlink()
            log.info("Removed %s: no animation shows it any more", path.name)
    for path in sorted(folder.glob("*.png.import")):
        if not path.with_suffix("").exists():
            path.unlink()
            log.info("Removed %s: its frame is gone", path.name)


def write(character: Character, frames: Frames, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    names = {name for name, _image in frames.images}
    for name, image in frames.images:
        raster.save_image(folder / f"{name}.png", image)
    animations = []
    for animation in character.animations:
        missing = [pose for pose, _beats in animation.frames if pose not in names]
        if missing:
            raise ValueError(f"{animation.name} uses poses that aren't drawn: {missing}")
        animations.append({"name": animation.name, "fps": animation.fps, "loops": animation.loops,
                           "frames": [[f"{pose}.png", beats] for pose, beats in animation.frames]})
    data = {"canvas": list(frames.size), "feet": list(frames.feet), "scale": 1.0 / character.detail,
            "animations": animations}
    (folder / "frames.json").write_text(json.dumps(data, indent=1) + "\n")
    shown = folder.relative_to(PROJECT) if folder.is_relative_to(PROJECT) else folder
    log.info("Wrote %d frames (%d x %d) and %d animations to %s", len(frames.images), *frames.size,
             len(animations), shown)


if __name__ == "__main__":
    main()
