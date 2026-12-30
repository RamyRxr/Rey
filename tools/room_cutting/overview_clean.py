"""Redraw an overview with only some words, from a find_objects.py results folder.

    HF_HOME=~/Desktop/Rey-tools/cache/hf ~/Desktop/Rey-tools/mlx_sam3/.venv/bin/python overview_clean.py PAINTING RESULTS_DIR NAME --words house moon
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from find_objects import COLOURS, Find, outlined


def finds_for(results: Path, row: dict) -> list[Find]:
    finds = []
    for number, info in enumerate(row["finds"], start=1):
        mask = np.asarray(Image.open(results / "masks" / f"{row['asked'].replace(' ', '_')}_{number:02d}.png")) > 127
        left, top, right, bottom = info["box"]
        finds.append(Find(asked=row["asked"], word=row["asked"], score=info["score"], left=left, top=top,
                          soft=mask[top:bottom, left:right].astype(np.float32),
                          from_square=info["from_square"], cut_off=info["cut_off"]))
    return finds


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("painting", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("name")
    parser.add_argument("--words", nargs="+", required=True)
    arguments = parser.parse_args()
    rows = {row["asked"]: row for row in json.loads((arguments.results / "report.json").read_text())["words"]}
    items = [(find, COLOURS[index % len(COLOURS)], f"{find.word} {find.score:.2f}")
             for index, word in enumerate(arguments.words) for find in finds_for(arguments.results, rows[word])]
    outlined(Image.open(arguments.painting).convert("RGB"), items).save(arguments.results / f"{arguments.name}.png")
    print(f"{arguments.name}.png: {len(items)} finds")


if __name__ == "__main__":
    main()
