"""Before and after crops round every removed object, to judge the fill.

    ~/Desktop/Rey-tools/mlx_sam3/.venv/bin/python fill_closeups.py PAINTING RESULTS_DIR --words barrel door
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

PADDING: int = 30
GAP: int = 8
COLUMNS: int = 2


def pair(before: Image.Image, after: Image.Image, mask_path: Path) -> Image.Image:
    rows, columns = np.nonzero(np.asarray(Image.open(mask_path)) > 127)
    box = (max(int(columns.min()) - PADDING, 0), max(int(rows.min()) - PADDING, 0),
           min(int(columns.max()) + PADDING, before.width), min(int(rows.max()) + PADDING, before.height))
    left, right = before.crop(box), after.crop(box)
    joined = Image.new("RGB", (left.width * 2 + GAP, left.height), (255, 255, 255))
    joined.paste(left, (0, 0))
    joined.paste(right, (left.width + GAP, 0))
    return joined


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("painting", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("--words", nargs="+", required=True)
    arguments = parser.parse_args()
    before = Image.open(arguments.painting).convert("RGB")
    after = Image.open(arguments.results / "filled.png").convert("RGB")
    masks = [path for word in arguments.words
             for path in sorted((arguments.results / "masks").glob(f"{word.replace(' ', '_')}_*.png"))]
    pairs = [pair(before, after, path) for path in masks]
    width = max(p.width for p in pairs)
    rows = [pairs[index:index + COLUMNS] for index in range(0, len(pairs), COLUMNS)]
    heights = [max(p.height for p in row) for row in rows]
    sheet = Image.new("RGB", (COLUMNS * (width + 3 * GAP), sum(heights) + GAP * (len(rows) + 1)), (18, 18, 18))
    y = GAP
    for row, height in zip(rows, heights):
        for index, item in enumerate(row):
            sheet.paste(item, (GAP + index * (width + 3 * GAP), y))
        y += height + GAP
    sheet.save(arguments.results / "fill_closeups.png")
    print(f"fill_closeups.png: {len(pairs)} objects")


if __name__ == "__main__":
    main()
