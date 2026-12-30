"""Find objects in a painting with SAM 3 (the MLX version) and save what it found.

A test tool for the Rey project, in tools/room_cutting/. Run it with the mlx_sam3 environment:

    HF_HOME=~/Desktop/Rey-tools/cache/hf ~/Desktop/Rey-tools/mlx_sam3/.venv/bin/python find_objects.py PAINTING OUT_DIR --words crate barrel

SAM 3 sees every picture as a 1008x1008 square, so a wide painting is also searched in overlapping
squares as tall as it, which keeps small things sharp. For each word it saves full-size masks,
cut-outs made of the painting's own pixels (edges softened), a preview, an overview, a sheet of all
cut-outs and a report with scores and timings. The painting is only read.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from sam3 import build_sam3_image_model
from sam3.model.sam3_image_processor import Sam3Processor

MIN_SCORE: float = 0.5          # The tool's default confidence threshold.
SQUARE_STEP: float = 0.55       # Squares advance by at most this fraction of their side.
CUT_MARGIN: int = 3             # A find this close to an inner square edge was cut off by it.
SAME_OBJECT_IOU: float = 0.5    # Two finds overlapping this much are one object.
INSIDE_FRACTION: float = 0.8    # A find mostly inside a kept one is the same object.
CUTOUT_PADDING: int = 4         # Pixels kept round each find for its soft edge.
SOFT_EDGE: float = 1.0          # Blur radius that softens the cut-out edges.
DIM: float = 0.4                # How bright the painting stays outside the found objects.
OUTLINE: int = 2                # Outline width in pixels.
LABEL_SIZE: int = 15
SHEET_CELL: int = 200
SHEET_COLUMNS: int = 7
ALTERNATES: dict[str, tuple[str, ...]] = {
    "crate": ("wooden crate", "wooden box"),
    "barrel": ("wooden barrel", "keg"),
    "cart": ("wooden cart", "wagon"),
    "stone well": ("well", "water well"),
    "fence": ("wooden fence", "railing"),
    "door": ("wooden door", "doorway"),
    "lantern": ("hanging lantern", "lamp"),
    "branch": ("tree branch", "bough"),
    "boat": ("rowing boat", "wooden boat"),
    "wooden pier": ("dock", "jetty"),
    "swing": ("tree swing", "rope swing"),
    "moon": ("full moon", "glowing moon"),
    "sky": ("night sky", "clouds"),
    "willow tree": ("weeping willow", "tree"),
    "tree": ("big tree", "oak tree"),
    "house": ("cottage", "wooden house"),
    "water": ("lake", "river"),
    "watchtower": ("wooden tower", "lookout tower"),
    "forest": ("pine trees", "woods"),
}
COLOURS: tuple[tuple[int, int, int], ...] = (
    (255, 80, 80), (80, 200, 255), (255, 210, 40), (120, 255, 120), (255, 120, 255),
    (255, 150, 60), (170, 150, 255), (60, 255, 220), (255, 255, 255), (200, 255, 80),
    (255, 90, 160), (110, 170, 255), (230, 230, 120), (150, 255, 200), (255, 185, 185),
    (190, 120, 60), (120, 200, 170), (240, 140, 220), (160, 160, 160),
)

Box = tuple[int, int, int, int]


@dataclass(frozen=True, eq=False)
class Find:
    """One object SAM 3 found: its soft mask, cropped to its box, and where it came from."""
    asked: str          # The word on the list.
    word: str           # The word that found it: the asked one or an alternate.
    score: float
    left: int           # Where `soft` sits in the painting.
    top: int
    soft: np.ndarray    # Mask probabilities from 0 to 1.
    from_square: bool
    cut_off: bool

    @property
    def mask(self) -> np.ndarray:
        return self.soft > 0.5

    @property
    def box(self) -> Box:
        height, width = self.soft.shape
        return self.left, self.top, self.left + width, self.top + height


def slug(word: str) -> str:
    return word.replace(" ", "_")


def search_areas(width: int, height: int) -> list[tuple[Box, bool]]:
    """The whole painting, then overlapping squares as tall as it from left to right."""
    areas: list[tuple[Box, bool]] = [((0, 0, width, height), False)]
    side = min(width, height)
    if width <= side:
        return areas
    count = math.ceil((width - side) / (side * SQUARE_STEP)) + 1
    for index in range(count):
        left = round(index * (width - side) / (count - 1))
        areas.append(((left, 0, left + side, side), True))
    return areas


def make_find(soft: np.ndarray, score: float, asked: str, word: str, area: Box, is_square: bool,
              painting_width: int) -> Find | None:
    """The find for one mask of a search area, in painting coordinates (None if the mask is empty)."""
    mask = soft > 0.5
    if not mask.any():
        return None
    rows = np.flatnonzero(mask.any(axis=1))
    columns = np.flatnonzero(mask.any(axis=0))
    height, width = soft.shape
    top = max(int(rows[0]) - CUTOUT_PADDING, 0)
    bottom = min(int(rows[-1]) + CUTOUT_PADDING + 1, height)
    left = max(int(columns[0]) - CUTOUT_PADDING, 0)
    right = min(int(columns[-1]) + CUTOUT_PADDING + 1, width)
    area_left, area_top, area_right, _ = area
    touches_left = area_left > 0 and columns[0] <= CUT_MARGIN
    touches_right = area_right < painting_width and columns[-1] >= width - 1 - CUT_MARGIN
    return Find(asked=asked, word=word, score=score, left=area_left + left, top=area_top + top,
                soft=soft[top:bottom, left:right].copy(), from_square=is_square,
                cut_off=is_square and bool(touches_left or touches_right))


def finds_in_state(state: dict, asked: str, word: str, area: Box, is_square: bool,
                   painting_width: int) -> list[Find]:
    scores = np.array(state["scores"], dtype=np.float32).reshape(-1)
    if scores.size == 0:
        return []
    height, width = area[3] - area[1], area[2] - area[0]
    soft = np.array(state["mask_logits"], dtype=np.float32)
    if soft.size != scores.size * height * width:
        raise ValueError(f"Unexpected mask shape {soft.shape} for {scores.size} finds in {width}x{height}")
    soft = soft.reshape(scores.size, height, width)
    finds = (make_find(soft[index], float(scores[index]), asked, word, area, is_square, painting_width)
             for index in range(scores.size))
    return [find for find in finds if find is not None]


def search(processor: Sam3Processor, painting: Image.Image,
           words: list[tuple[str, str]]) -> tuple[list[Find], list[dict]]:
    """Every find for the (asked, word) pairs in every search area, and how long each area took."""
    finds: list[Find] = []
    timings: list[dict] = []
    for area, is_square in search_areas(*painting.size):
        start = time.perf_counter()
        state = processor.set_image(painting.crop(area))
        image_seconds = time.perf_counter() - start
        for asked, word in words:
            processor.reset_all_prompts(state)
            state = processor.set_text_prompt(word, state)
            finds.extend(finds_in_state(state, asked, word, area, is_square, painting.width))
        timings.append({"area": list(area), "words": [word for _, word in words],
                        "image_seconds": round(image_seconds, 2),
                        "total_seconds": round(time.perf_counter() - start, 2)})
    return finds, timings


def overlap(first: Find, second: Find) -> tuple[float, float]:
    """Intersection over union, and how much of the smaller find lies inside the other."""
    x0, y0 = max(first.left, second.left), max(first.top, second.top)
    x1, y1 = min(first.box[2], second.box[2]), min(first.box[3], second.box[3])
    if x0 >= x1 or y0 >= y1:
        return 0.0, 0.0
    part_one = first.mask[y0 - first.top:y1 - first.top, x0 - first.left:x1 - first.left]
    part_two = second.mask[y0 - second.top:y1 - second.top, x0 - second.left:x1 - second.left]
    shared = int(np.count_nonzero(part_one & part_two))
    area_one, area_two = int(np.count_nonzero(first.mask)), int(np.count_nonzero(second.mask))
    return shared / (area_one + area_two - shared), shared / min(area_one, area_two)


def is_same_object(first: Find, second: Find) -> bool:
    union_part, inside_part = overlap(first, second)
    return union_part >= SAME_OBJECT_IOU or inside_part >= INSIDE_FRACTION


def merged(finds: list[Find]) -> list[Find]:
    """One find per object: whole finds from squares first (sharpest), then the whole painting's."""
    ordered = sorted(finds, key=lambda find: (not find.cut_off, find.from_square, find.score), reverse=True)
    kept: list[Find] = []
    for find in ordered:
        if not any(is_same_object(find, other) for other in kept):
            kept.append(find)
    return sorted(kept, key=lambda find: (find.left, find.top))


def find_all(processor: Sam3Processor, painting: Image.Image,
             words: list[str]) -> tuple[dict[str, list[Find]], list[dict]]:
    """The objects for each word; a word that finds nothing is retried with up to two alternates."""
    finds, timings = search(processor, painting, [(word, word) for word in words])
    by_word = {word: merged([find for find in finds if find.asked == word]) for word in words}
    for attempt in range(2):
        retries = [(word, ALTERNATES[word][attempt]) for word in words
                   if not by_word[word] and attempt < len(ALTERNATES.get(word, ()))]
        if not retries:
            break
        more, more_timings = search(processor, painting, retries)
        timings.extend(more_timings)
        for asked, word in retries:
            by_word = {**by_word, asked: merged([find for find in more if find.word == word])}
    return by_word, timings


def full_mask(find: Find, size: tuple[int, int]) -> Image.Image:
    canvas = np.zeros((size[1], size[0]), np.uint8)
    left, top, right, bottom = find.box
    canvas[top:bottom, left:right] = np.where(find.mask, 255, 0)
    return Image.fromarray(canvas, "L")


def cutout(find: Find, painting: Image.Image) -> Image.Image:
    """The painting's own pixels inside the find, with a softened edge."""
    alpha = Image.fromarray(np.where(find.mask, 255, 0).astype(np.uint8), "L")
    piece = painting.crop(find.box).convert("RGBA")
    piece.putalpha(alpha.filter(ImageFilter.GaussianBlur(SOFT_EDGE)))
    return piece


def outlined(painting: Image.Image, items: list[tuple[Find, tuple[int, int, int], str]]) -> Image.Image:
    """The painting darkened, with each find kept bright, outlined in its colour and labelled."""
    source = np.asarray(painting)
    shown = (source * DIM).astype(np.uint8)
    for find, colour, _ in items:
        left, top, right, bottom = find.box
        mask = find.mask
        inner = np.asarray(Image.fromarray(mask).filter(ImageFilter.MinFilter(2 * OUTLINE + 1))) > 0
        region = shown[top:bottom, left:right]
        region[mask] = source[top:bottom, left:right][mask]
        region[mask & ~inner] = colour
    image = Image.fromarray(shown)
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=LABEL_SIZE)
    for find, colour, label in items:
        x, y = find.box[0], max(find.box[1] - LABEL_SIZE - 4, 0)
        text_box = draw.textbbox((x, y), label, font=font)
        draw.rectangle(text_box, fill=(0, 0, 0))
        draw.text((x, y), label, fill=colour, font=font)
    return image


def checkerboard(width: int, height: int, square: int = 10) -> Image.Image:
    rows, columns = np.indices((height, width)) // square
    values = np.where((rows + columns) % 2 == 0, 90, 130).astype(np.uint8)
    return Image.fromarray(values, "L").convert("RGBA")


def cutout_sheet(pieces: list[tuple[Image.Image, str]]) -> Image.Image:
    """All cut-outs on a checkerboard, shrunk to fit their cells, each with its label."""
    rows = max(math.ceil(len(pieces) / SHEET_COLUMNS), 1)
    cell_height = SHEET_CELL + LABEL_SIZE + 8
    sheet = Image.new("RGBA", (SHEET_COLUMNS * SHEET_CELL, rows * cell_height), (20, 20, 20, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=LABEL_SIZE)
    for index, (piece, label) in enumerate(pieces):
        x, y = (index % SHEET_COLUMNS) * SHEET_CELL, (index // SHEET_COLUMNS) * cell_height
        cell = checkerboard(SHEET_CELL - 6, SHEET_CELL - 6)
        thumb = piece.copy()
        thumb.thumbnail((SHEET_CELL - 6, SHEET_CELL - 6))
        cell.alpha_composite(thumb, ((cell.width - thumb.width) // 2, (cell.height - thumb.height) // 2))
        sheet.paste(cell, (x + 3, y + 3))
        draw.text((x + 4, y + SHEET_CELL), label, fill=(255, 255, 255), font=font)
    return sheet.convert("RGB")


def save_results(painting: Image.Image, by_word: dict[str, list[Find]], out_dir: Path) -> list[dict]:
    """Writes masks, cut-outs, previews, the overview and the sheet; returns the report rows."""
    for folder in ("masks", "cutouts", "previews"):
        (out_dir / folder).mkdir(parents=True, exist_ok=True)
    everything: list[tuple[Find, tuple[int, int, int], str]] = []
    pieces: list[tuple[Image.Image, str]] = []
    rows: list[dict] = []
    for index, (asked, finds) in enumerate(by_word.items()):
        colour = COLOURS[index % len(COLOURS)]
        items = [(find, colour, f"{find.word} {find.score:.2f}") for find in finds]
        everything.extend(items)
        outlined(painting, items).save(out_dir / "previews" / f"{slug(asked)}.png")
        for number, find in enumerate(finds, start=1):
            name = f"{slug(asked)}_{number:02d}"
            full_mask(find, painting.size).save(out_dir / "masks" / f"{name}.png")
            piece = cutout(find, painting)
            piece.save(out_dir / "cutouts" / f"{name}.png")
            pieces.append((piece, f"{name} {find.score:.2f}"))
        rows.append({"asked": asked, "found_with": sorted({find.word for find in finds}),
                     "count": len(finds),
                     "finds": [{"score": round(find.score, 3), "box": list(find.box),
                                "pixels": int(np.count_nonzero(find.mask)),
                                "from_square": find.from_square, "cut_off": find.cut_off}
                               for find in finds]})
    outlined(painting, everything).save(out_dir / "overview.png")
    cutout_sheet(pieces).save(out_dir / "cutouts_sheet.png")
    return rows


def score_text(row: dict) -> str:
    scores = [f"{find['score']:.2f}" for find in row["finds"]]
    return " ".join(scores) or "-"


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("painting", type=Path)
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--words", nargs="+", required=True)
    return parser.parse_args()


def main() -> None:
    arguments = parse_arguments()
    painting = Image.open(arguments.painting).convert("RGB")
    start = time.perf_counter()
    processor = Sam3Processor(build_sam3_image_model(), confidence_threshold=MIN_SCORE)
    load_seconds = time.perf_counter() - start
    by_word, timings = find_all(processor, painting, arguments.words)
    search_seconds = time.perf_counter() - start - load_seconds
    rows = save_results(painting, by_word, arguments.out_dir)
    report = {"painting": str(arguments.painting), "size": list(painting.size),
              "model_load_seconds": round(load_seconds, 1), "search_seconds": round(search_seconds, 1),
              "areas": timings, "words": rows}
    (arguments.out_dir / "report.json").write_text(json.dumps(report, indent=2))
    lines = [f"{row['asked']:<12} {row['count']:>3} found"
             f"  (with: {', '.join(row['found_with']) or '-'})"
             f"  scores: {score_text(row)}"
             for row in rows]
    summary = [f"{painting.width}x{painting.height}: model loaded in {load_seconds:.1f} s,"
               f" search took {search_seconds:.1f} s over {len(timings)} passes", *lines]
    (arguments.out_dir / "report.txt").write_text("\n".join(summary) + "\n")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
