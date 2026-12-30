"""Paint out what the cut left behind in the far forests: halves of the lanterns' glows, the outlines of
branches and posts, and specks of leaves. They hide behind the room's front layer in the painting, but
the forest slides more slowly than the room, so they came into view as Rey walked.

A tool for the Rey project, in tools/room_cutting/. Run it with Blender's built-in Python after the rooms
are cut (make_layers.py), then let Godot import the pictures again:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 clean_glows.py [output folder]

Each spot is an ellipse on the room's far forest (or sky) picture. It is painted in from patches of the forest
around it (never from another spot), its edge blending softly into what was there. Running it again only
repaints the same spots. The pictures are the game's own, assets/art/<room>/; with an output
folder, they are saved there instead, to look at first.
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from finish_joins import straight_rgba

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "blender"))

from rey_art.patch_fill import FillOptions, fill_hidden  # noqa: E402
from rey_art.raster import Array, load_image, save_image, smoothstep  # noqa: E402

ART = PROJECT / "assets/art"
WORKERS = 4
AROUND = 220          # The forest this far (px) round a spot is where its patches come from.
SOFT_EDGE = 0.18      # The outer share of a spot that blends into the old picture.
HEIGHT_WEIGHT = 2.0   # How much patches keep to their own height.


@dataclass(frozen=True)
class Spot:
    x: int
    y: int
    across: int   # Its radii (px).
    down: int


SPOTS: dict[tuple[str, str], tuple[Spot, ...]] = {   # By room and layer.
    ("village_lane", "forest_0"): (Spot(1351, 415, 80, 115), Spot(103, 682, 42, 58)),
    ("farmlands", "forest_0"): (Spot(136, 663, 62, 88), Spot(346, 663, 62, 88), Spot(78, 690, 25, 95)),
    ("farmlands_east", "forest_0"): (Spot(237, 699, 85, 135), Spot(2508, 629, 88, 92)),
    ("main_house", "forest_0"): (Spot(300, 440, 185, 200), Spot(353, 614, 100, 110),
            Spot(205, 540, 70, 130)),
    ("main_house", "sky_0"): (Spot(245, 400, 105, 105), Spot(715, 199, 20, 26), Spot(702, 90, 14, 14),
            Spot(611, 113, 10, 10), Spot(731, 98, 10, 12), Spot(728, 148, 10, 12), Spot(580, 272, 12, 12), Spot(657, 303, 12, 14)),
    ("reys_home", "forest_0"): (Spot(480, 725, 125, 112), Spot(1507, 852, 20, 24)),
}


def nearness(shape: tuple[int, int], spot: Spot) -> Array:
    """0 at the spot's middle, 1 at its edge, more outside."""
    rows, columns = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
    return np.hypot((columns - spot.x) / spot.across, (rows - spot.y) / spot.down)


def cleaned(forest: Array, spots: tuple[Spot, ...]) -> Array:
    """The RGBA forest (straight alpha) with its spots painted in."""
    solid = np.dstack([forest[..., :3] * forest[..., 3:], forest[..., 3]])   # Premultiplied, to mix.
    distances = [nearness(forest.shape[:2], spot) for spot in spots]
    is_spot = np.min(distances, axis=0) < 1.0
    result = solid.copy()
    for spot, distance in zip(spots, distances):
        window = (slice(max(spot.y - spot.down - AROUND, 0), spot.y + spot.down + AROUND),
                  slice(max(spot.x - spot.across - AROUND, 0), spot.x + spot.across + AROUND))
        painted = fill_hidden(solid[window], ~is_spot[window], FillOptions(height_weight=HEIGHT_WEIGHT))
        share = 1.0 - smoothstep(1.0 - SOFT_EDGE, 1.0, distance[window])[..., None]
        result[window] = result[window] * (1.0 - share) + painted * share
    alpha = result[..., 3:]
    colour = np.where(alpha > 0.0, result[..., :3] / np.maximum(alpha, 1e-4), forest[..., :3])
    return np.clip(np.dstack([colour, alpha]), 0.0, 1.0).astype(np.float32)


def clean(room: str, layer: str, output: Path) -> str:
    """Cleans one picture and saves it; says what it did."""
    source = ART / room / f"{layer}.webp"
    if layer.startswith("sky"):   # No alpha.
        sky = load_image(source)
        picture = cleaned(np.dstack([sky, np.ones(sky.shape[:2], np.float32)]), SPOTS[room, layer])[..., :3]
    else:
        picture = cleaned(straight_rgba(source), SPOTS[room, layer])
    save_image(output / room / f"{layer}.webp", picture)
    return f"Cleaned {room}'s {layer}: {len(SPOTS[room, layer])} spots"


def main() -> None:
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else ART
    with ProcessPoolExecutor(max_workers=WORKERS) as workers:   # Each picture on its own.
        jobs = [workers.submit(clean, room, layer, output) for room, layer in SPOTS]
        for job in jobs:
            print(job.result())


if __name__ == "__main__":
    main()
