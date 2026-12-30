"""Put the best cut-out of chosen words side by side, big enough to judge the edges.

    ~/Desktop/Rey-tools/mlx_sam3/.venv/bin/python closeups.py RESULTS_DIR --words barrel door

Small cut-outs are enlarged with hard pixels so their edges stay honest; big ones are shrunk.
Writes closeups.png into RESULTS_DIR.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CELL: int = 380
MAX_ENLARGE: float = 2.0
COLUMNS: int = 4
LABEL_SIZE: int = 16


def best_cutout(results: Path, word: str) -> tuple[Path, float] | None:
    rows = json.loads((results / "report.json").read_text())["words"]
    row = next((row for row in rows if row["asked"] == word), None)
    if row is None or not row["finds"]:
        return None
    number = max(range(len(row["finds"])), key=lambda index: row["finds"][index]["score"]) + 1
    return results / "cutouts" / f"{word.replace(' ', '_')}_{number:02d}.png", row["finds"][number - 1]["score"]


def on_checkerboard(piece: Image.Image) -> Image.Image:
    scale = min(MAX_ENLARGE, (CELL - 10) / max(piece.size))
    size = (max(round(piece.width * scale), 1), max(round(piece.height * scale), 1))
    shown = piece.resize(size, Image.Resampling.NEAREST if scale > 1 else Image.Resampling.LANCZOS)
    rows, columns = np.indices((CELL - 10, CELL - 10)) // 12
    board = Image.fromarray(np.where((rows + columns) % 2 == 0, 95, 140).astype(np.uint8), "L").convert("RGBA")
    board.alpha_composite(shown, ((board.width - shown.width) // 2, (board.height - shown.height) // 2))
    return board


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("results", type=Path)
    parser.add_argument("--words", nargs="+", required=True)
    arguments = parser.parse_args()
    chosen = [(word, best_cutout(arguments.results, word)) for word in arguments.words]
    chosen = [(word, found) for word, found in chosen if found is not None]
    rows = (len(chosen) + COLUMNS - 1) // COLUMNS
    sheet = Image.new("RGB", (COLUMNS * CELL, rows * (CELL + LABEL_SIZE + 6)), (18, 18, 18))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=LABEL_SIZE)
    for index, (word, (path, score)) in enumerate(chosen):
        x, y = (index % COLUMNS) * CELL, (index // COLUMNS) * (CELL + LABEL_SIZE + 6)
        sheet.paste(on_checkerboard(Image.open(path).convert("RGBA")).convert("RGB"), (x + 5, y + 5))
        draw.text((x + 6, y + CELL - 2), f"{word}  {score:.2f}", fill=(255, 255, 255), font=font)
    sheet.save(arguments.results / "closeups.png")
    print(f"closeups.png: {len(chosen)} cut-outs")


if __name__ == "__main__":
    main()
