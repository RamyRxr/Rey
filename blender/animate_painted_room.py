"""Builds a painted room as an animated Blender scene, from assets/art/<room>/.

Run from the project folder, after build_painted_room.py:
    blender -b --factory-startup --python blender/animate_painted_room.py -- --room village_square [--video] [--still]

It saves blender/build/<room>.blend: open it in Blender, look through the camera (Numpad 0), switch
to the Rendered view and press Space to play. --video also renders the loop, with the camera
crossing the room, to blender/build/<room>.mp4. --still renders the whole room standing still to
blender/build/<room>_still.png, to compare with the painting.
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rey_art import painted_scene  # noqa: E402
from rey_art.painted_rooms import ROOMS  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
ART_DIR = PROJECT / "assets" / "art"
BUILD_DIR = PROJECT / "blender" / "build"

log = logging.getLogger("animate_painted_room")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--room", choices=sorted(ROOMS), required=True, help="the room to build")
    parser.add_argument("--video", action="store_true", help="render the animation")
    parser.add_argument("--still", action="store_true", help="render the whole room with nothing moving")
    options = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    folder = ART_DIR / options.room
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    if options.still:
        _render_still(folder, BUILD_DIR / f"{options.room}_still.png")
    room = painted_scene.build(folder)
    path = BUILD_DIR / f"{options.room}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile()
    log.info("Saved %s", path)
    if options.video:
        _render_video(room.scene, BUILD_DIR / f"{options.room}.mp4")


def _render_still(folder: Path, path: Path) -> None:
    scene = painted_scene.build(folder, strength=0.0, has_pan=False).scene
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    log.info("Rendered %s", path)


def _render_video(scene: bpy.types.Scene, path: Path) -> None:
    settings = scene.render.image_settings
    settings.media_type = "VIDEO"
    settings.file_format = "FFMPEG"
    ffmpeg = scene.render.ffmpeg
    ffmpeg.format = "MPEG4"
    ffmpeg.codec = "H264"
    ffmpeg.constant_rate_factor = "HIGH"
    ffmpeg.audio_codec = "NONE"
    scene.render.use_file_extension = False
    scene.render.filepath = str(path)
    bpy.ops.render.render(animation=True)
    log.info("Rendered %s", path)


if __name__ == "__main__":
    try:
        main()
    except Exception:  # Blender ignores a script's exit code unless it quits itself.
        logging.exception("The build failed")
        sys.exit(1)
