"""Draws the demo's world map from docs/maps/rooms/world.json into docs/maps/world_map.svg.

Run from the project folder, with any Python 3 (it needs nothing else):
    python3 blender/draw_world_map.py

Each room is a box where it sits in the world, named and numbered; exits between rooms are short
bars on their shared edges, and doors (a house's door) are dashed lines between the two rooms.
"""
from __future__ import annotations

import json
import logging
from collections.abc import Callable
from pathlib import Path
from xml.sax.saxutils import escape

PROJECT = Path(__file__).resolve().parents[1]
WORLD = PROJECT / "docs" / "maps" / "rooms" / "world.json"
OUTPUT = PROJECT / "docs" / "maps" / "world_map.svg"
SCALE = 6.0          # px per tile on the map.
MARGIN = 40.0        # px round the map.
TITLE_HEIGHT = 40.0
EXIT_WIDTH = 4.0
FONT = "font-family='Helvetica, Arial, sans-serif'"
BACKGROUND = "#151a21"
INK = "#e8e1cf"
EXIT_COLOR = "#f2c14e"
DOOR_COLOR = "#7fd6e8"

Mapper = Callable[[float, float], tuple[float, float]]   # World tiles to map px.

log = logging.getLogger("draw_world_map")


def draw(world: dict[str, object]) -> str:
    rooms: list[dict[str, object]] = world["rooms"]   # type: ignore[assignment]
    left = min(float(room["world_x"]) for room in rooms)
    top = min(float(room["world_y"]) for room in rooms)
    right = max(float(room["world_x"]) + float(room["width"]) for room in rooms)
    bottom = max(float(room["world_y"]) + float(room["height"]) for room in rooms)

    def at(x: float, y: float) -> tuple[float, float]:
        return MARGIN + (x - left) * SCALE, MARGIN + TITLE_HEIGHT + (y - top) * SCALE

    width = (right - left) * SCALE + MARGIN * 2.0
    height = (bottom - top) * SCALE + MARGIN * 2.0 + TITLE_HEIGHT
    parts = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {width:.0f} {height:.0f}'>",
             f"<rect width='100%' height='100%' fill='{BACKGROUND}'/>",
             f"<text x='{MARGIN}' y='{MARGIN + 8}' fill='{INK}' font-size='22' {FONT}>Rey: the demo's world map</text>"]
    by_key = {str(room["key"]): room for room in rooms}
    for room in rooms:
        parts += _room(room, at)
    for room in rooms:
        for door in room.get("doors", []):   # type: ignore[union-attr]
            parts.append(_door(room, by_key[str(door["target"])], at))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _room(room: dict[str, object], at: Mapper) -> list[str]:
    x, y = at(float(room["world_x"]), float(room["world_y"]))
    w, h = float(room["width"]) * SCALE, float(room["height"]) * SCALE
    label = escape(f"{room['number']}. {room['name']}")
    parts = [f"<rect x='{x:.1f}' y='{y:.1f}' width='{w:.1f}' height='{h:.1f}' fill='{room['color']}' "
             f"stroke='{INK}' stroke-width='1.5' rx='3'/>",
             f"<text x='{x + w / 2:.1f}' y='{y + h / 2 + 5:.1f}' fill='{INK}' font-size='13' text-anchor='middle' "
             f"{FONT}>{label}</text>"]
    for exit_ in room["exits"]:   # type: ignore[union-attr]
        parts.append(_exit(room, exit_, at))
    return parts


def _exit(room: dict[str, object], exit_: dict[str, object], at: Mapper) -> str:
    first, last = float(exit_["from"]), float(exit_["to"]) + 1.0
    side = str(exit_["side"])
    rx, ry = float(room["world_x"]), float(room["world_y"])
    if side in ("west", "east"):
        edge = rx if side == "west" else rx + float(room["width"])
        (x1, y1), (x2, y2) = at(edge, ry + first), at(edge, ry + last)
    else:
        edge = ry if side == "top" else ry + float(room["height"])
        (x1, y1), (x2, y2) = at(rx + first, edge), at(rx + last, edge)
    return (f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='{EXIT_COLOR}' "
            f"stroke-width='{EXIT_WIDTH}'/>")


def _door(room: dict[str, object], target: dict[str, object], at: Mapper) -> str:
    def middle(one: dict[str, object]) -> tuple[float, float]:
        return at(float(one["world_x"]) + float(one["width"]) / 2.0, float(one["world_y"]) + float(one["height"]) / 2.0)

    (x1, y1), (x2, y2) = middle(room), middle(target)
    return (f"<line x1='{x1:.1f}' y1='{y1 + 12:.1f}' x2='{x2:.1f}' y2='{y2 - 12:.1f}' stroke='{DOOR_COLOR}' "
            f"stroke-width='2' stroke-dasharray='6 5'/>")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    OUTPUT.write_text(draw(json.loads(WORLD.read_text(encoding="utf-8"))), encoding="utf-8")
    log.info("Wrote %s", OUTPUT)


if __name__ == "__main__":
    main()
