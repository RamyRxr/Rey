"""Remove found objects from a copy of a painting and fill the holes with the project's patch_fill.

A test tool for the Rey project, in tools/room_cutting/. It runs with Blender's built-in Python,
which has the picture library the project's image code needs. No Blender window opens:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 fill_holes.py \
        PAINTING RESULTS_DIR --words crate barrel door

RESULTS_DIR is a find_objects.py output folder; its masks/ are read. The painting and the
project's code are only read. Writes filled.png, holes.png and before_after.png into RESULTS_DIR.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np

PROJECT_BLENDER_FOLDER = Path(__file__).resolve().parents[2] / "blender"
sys.path.insert(0, str(PROJECT_BLENDER_FOLDER))

from rey_art.patch_fill import fill_hidden  # noqa: E402  (needs the path above)
from rey_art.raster import Array, dilate, load_image, save_image  # noqa: E402

GROW: int = 4                               # Pixels added round each object so no outline is left.
GAP: int = 12                               # Pixels between the before and after pictures.
HOLE_COLOUR: tuple[float, float, float] = (1.0, 0.0, 1.0)


def hole_mask(masks_folder: Path, words: list[str], shape: tuple[int, int]) -> tuple[Array, list[str]]:
    """Every mask of the given words joined into one, and the mask files used."""
    holes = np.zeros(shape, bool)
    used: list[str] = []
    for word in words:
        for path in sorted(masks_folder.glob(f"{word.replace(' ', '_')}_*.png")):
            holes = holes | (load_image(path, channels=1)[..., 0] > 0.5)
            used.append(path.name)
    return holes, used


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("painting", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("--words", nargs="+", required=True)
    arguments = parser.parse_args()

    painting = load_image(arguments.painting)
    holes, used = hole_mask(arguments.results / "masks", arguments.words, painting.shape[:2])
    if not used:
        print("No masks for these words: nothing to remove.")
        return
    grown = dilate(holes, GROW)
    start = time.perf_counter()
    filled = fill_hidden(painting, ~grown)
    seconds = time.perf_counter() - start

    shown = painting.copy()
    shown[grown] = HOLE_COLOUR
    gap = np.ones((GAP, painting.shape[1], 3), np.float32)
    save_image(arguments.results / "filled.png", filled)
    save_image(arguments.results / "holes.png", shown)
    save_image(arguments.results / "before_after.png", np.concatenate([painting, gap, filled], axis=0))
    print(f"Removed {len(used)} objects ({int(grown.sum())} pixels) and filled them in {seconds:.1f} s")


if __name__ == "__main__":
    main()
