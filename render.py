"""Render 'THE WORLD IN ONE DAY — 26 November 2026' infographic to entry.png."""

from __future__ import annotations

import math
import os
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT_PATH = Path(__file__).resolve().parent / "entry.png"

# Palette
BG_CREAM = "#F7F3EA"
CARD_BG = "#FFFDF8"
CARD_BORDER = "#D4CBB8"
NAVY = "#14243E"
GOLD = "#E9A426"
TEXT_DARK = "#1A1E26"
TEXT_MUTED = "#4A5260"
MAP_SEA = "#173A56"
MAP_LAND = "#D8CDB4"
MAP_BORDER = "#D6C8A8"
MAP_COAST = "#817252"
MAP_GRID = "#4A6D85"

REGION_COLORS = {
    "Americas": "#E4572E",
    "Europe": "#2E6FB7",
    "Middle East": "#8C4A8C",
    "Asia": "#C8102E",
    "Africa": "#E9A426",
    "Oceania": "#1F8A70",
    "Global": "#5A6C7D",
}

REGION_ORDER = [
    "Americas",
    "Europe",
    "Middle East",
    "Asia",
    "Africa",
    "Oceania",
    "Global",
]


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    """Load the first existing font from candidates at given pixel size."""
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size=size)
    raise FileNotFoundError(f"None of font paths exist: {candidates}")


FONT_SERIF_BOLD_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
]
FONT_SANS_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]
FONT_SANS_BOLD_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: float,
    max_lines: int,
) -> list[str]:
    """Wrap text to max_width without shrinking font; trim trailing words if > max_lines."""
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    # Check if words remain or last line exceeds max_width
    joined = " ".join(lines)
    if len(joined.split()) < len(words):
        last = lines[-1]
        while last and draw.textlength(last + "...", font=font) > max_width:
            parts = last.split()
            if len(parts) <= 1:
                last = last[:-1]
            else:
                last = " ".join(parts[:-1])
        lines[-1] = (last + "...") if last else "..."
    # Guarantee every line fits max_width
    for i, ln in enumerate(lines):
        while ln and draw.textlength(ln, font=font) > max_width:
            ln = ln[:-1]
        lines[i] = ln
    return lines


def fit_single_line(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: float,
) -> str:
    """Ensure a single line fits within max_width, trimming words if needed."""
    if draw.textlength(text, font=font) <= max_width:
        return text
    words = text.split()
    while len(words) > 1 and draw.textlength(" ".join(words) + "...", font=font) > max_width:
        words.pop()
    res = " ".join(words) + "..."
    while res and draw.textlength(res, font=font) > max_width:
        res = res[:-1]
    return res


def draw_sky(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    colors: list[str],
) -> None:
    """Draw horizontal banded sky gradient inside box."""
    x0, y0, x1, y1 = box
    n = len(colors)
    h = y1 - y0
    for i, c in enumerate(colors):
        by0 = y0 + int(i * h / n)
        by1 = y0 + int((i + 1) * h / n)
        draw.rectangle([x0, by0, x1, by1], fill=c)


def draw_flames(
    draw: ImageDraw.ImageDraw, cx: int, cy: int, scale: float = 1.0
) -> None:
    """Draw layered orange/yellow flames."""
    s = scale
    draw.polygon(
        [
            (cx - int(12 * s), cy),
            (cx - int(7 * s), cy - int(18 * s)),
            (cx, cy - int(8 * s)),
            (cx + int(6 * s), cy - int(22 * s)),
            (cx + int(12 * s), cy),
        ],
        fill="#FF5A1F",
    )
    draw.polygon(
        [
            (cx - int(7 * s), cy),
            (cx - int(3 * s), cy - int(12 * s)),
            (cx + int(2 * s), cy - int(5 * s)),
            (cx + int(5 * s), cy - int(14 * s)),
            (cx + int(8 * s), cy),
        ],
        fill="#FFD147",
    )


def draw_smoke(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    dx: int,
    dy: int,
    count: int = 4,
    r0: int = 8,
    color: str = "#2A2E35",
) -> None:
    """Draw drifting smoke puffs."""
    for i in range(count):
        px = cx + int(dx * i / max(1, count - 1))
        py = cy + int(dy * i / max(1, count - 1))
        r = r0 + i * 2
        draw.ellipse([px - r, py - r, px + r, py + r], fill=color)


def draw_scene_lead_1(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    """Thanksgiving nor'easter: dark storm sky, flooded coast, bent trees, downed wire, grounded balloon."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw_sky(draw, (x0, y0, x1, y0 + int(h * 0.68)), ["#121D2E", "#1D2F4A", "#2B4468", "#3B577D"])
    # Storm clouds
    for cx, cy, rx, ry in [(x0 + 55, y0 + 20, 48, 16), (x0 + 165, y0 + 16, 62, 18), (x0 + 270, y0 + 24, 50, 15)]:
        draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill="#192538")
    # Lightning bolt
    draw.polygon(
        [(x0 + 242, y0 + 22), (x0 + 230, y0 + 46), (x0 + 240, y0 + 46), (x0 + 226, y0 + 70), (x0 + 248, y0 + 42), (x0 + 238, y0 + 42)],
        fill="#FFE066",
    )
    # Distant NYC skyline silhouettes
    sky_y = y0 + int(h * 0.66)
    for bx, bw, bh in [(18, 16, 36), (38, 14, 48), (56, 20, 32), (82, 15, 56), (102, 18, 38), (126, 22, 28)]:
        draw.rectangle([x0 + bx, sky_y - bh, x0 + bx + bw, sky_y], fill="#152133")
    # Flooded coastal street
    draw.rectangle([x0, sky_y, x1, y1], fill="#244B6E")
    for ry in range(sky_y + 8, y1, 10):
        draw.line([(x0 + 10, ry), (x0 + 95, ry)], fill="#4C82AD", width=2)
        draw.line([(x0 + 170, ry + 3), (x0 + 290, ry + 3)], fill="#4C82AD", width=2)
    # Sidewalk & wet asphalt
    draw.polygon([(x0 + 110, y1), (x0 + 138, sky_y + 8), (x1, sky_y + 8), (x1, y1)], fill="#2D3542")
    # Grounded Macy's parade balloon: long horizontal striped capsule with loose ropes on wet street
    bx0, by0, bx1, by1 = x0 + 132, sky_y + 10, x0 + 246, y1 - 8
    # Tail fins of parade balloon
    draw.polygon([(bx0 - 10, by0 + 4), (bx0 + 6, by0 + 10), (bx0 + 6, by1 - 10), (bx0 - 10, by1 - 4)], fill="#D63B1A", outline="#8F2D12")
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=14, fill="#E4572E", outline="#8F2D12", width=2)
    # Bold vertical parade stripes along capsule
    for sx in [bx0 + 22, bx0 + 50, bx0 + 78]:
        draw.rectangle([sx, by0 + 2, sx + 12, by1 - 2], fill="#F7B32B")
    draw.rectangle([bx0 + 36, by0 + 2, bx0 + 46, by1 - 2], fill="#FFFDF8")
    draw.rectangle([bx0 + 64, by0 + 2, bx0 + 74, by1 - 2], fill="#FFFDF8")
    # Nose cone & eye detail so it reads as a grounded character balloon
    draw.ellipse([bx1 - 22, by0 + 7, bx1 - 14, by0 + 15], fill="#FFFDF8")
    draw.ellipse([bx1 - 20, by0 + 9, bx1 - 16, by0 + 13], fill="#14243E")
    # Loose tether ropes & ballast sandbags on pavement
    for rx_top, rx_bot in [(bx0 + 18, bx0 + 4), (bx0 + 56, bx0 + 42), (bx1 - 16, bx1 + 2)]:
        draw.line([(rx_top, by1 - 2), (rx_top - 4, y1 - 4), (rx_bot, y1 - 2)], fill="#EAE4D3", width=2)
        draw.rectangle([rx_bot - 4, y1 - 5, rx_bot + 4, y1 - 1], fill="#5A6270")
    # Tilted utility pole & sparking downed power line
    draw.line([(x0 + 275, y1 - 4), (x0 + 292, y0 + 32)], fill="#5C4433", width=5)
    draw.line([(x0 + 280, y0 + 44), (x0 + 302, y0 + 40)], fill="#5C4433", width=3)
    draw.line([(x0 + 284, y0 + 43), (x0 + 255, y1 - 10)], fill="#1A1E26", width=2)
    draw.ellipse([x0 + 249, y1 - 16, x0 + 261, y1 - 4], fill="#FFD147")
    draw.ellipse([x0 + 252, y1 - 13, x0 + 258, y1 - 7], fill="#FFFFFF")
    # Wind-bent tree on left
    draw.line([(x0 + 28, y1 - 6), (x0 + 42, y0 + 58)], fill="#4B3728", width=4)
    draw.ellipse([x0 + 26, y0 + 42, x0 + 76, y0 + 72], fill="#1D5C43")
    # Driving rain streaks
    for rx in range(x0 + 12, x1 - 10, 26):
        draw.line([(rx, y0 + 12), (rx - 14, y0 + 48)], fill="#7AA3C7", width=1)
        draw.line([(rx + 10, y0 + 54), (rx - 4, y0 + 90)], fill="#7AA3C7", width=1)


def draw_scene_lead_2(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    """Brussels EU summit: circular table, EU flags, leaders facing off over €45B budget dossiers."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw_sky(draw, (x0, y0, x1, y1), ["#193257", "#234678", "#2E5B9A", "#1C2E4A"])
    # Glass skylight roof beams
    for sx in range(x0 + 20, x1, 48):
        draw.line([(sx, y0), (x0 + w // 2, y0 + 34)], fill="#5D8AC4", width=2)
    draw.polygon([(x0 + 70, y0), (x0 + 258, y0), (x0 + 220, y0 + 36), (x0 + 108, y0 + 36)], fill="#6EA0DC")
    # Blue EU backdrop with gold star ring
    cx, cy = x0 + w // 2, y0 + 52
    draw.rectangle([x0 + 98, y0 + 32, x0 + 230, y0 + 78], fill="#153E7E", outline="#E9A426", width=1)
    for k in range(12):
        ang = k * math.pi / 6
        sx = cx + int(16 * math.cos(ang))
        sy = cy + int(16 * math.sin(ang))
        draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill="#F7C948")
    # Floor
    draw.rectangle([x0, y0 + int(h * 0.65), x1, y1], fill="#C7BDA8")
    # Circular summit table
    tx0, ty0, tx1, ty1 = x0 + 52, y0 + 68, x1 - 52, y1 - 8
    draw.ellipse([tx0, ty0, tx1, ty1], fill="#6D4B32", outline="#3F2A1A", width=3)
    draw.ellipse([tx0 + 28, ty0 + 12, tx1 - 28, ty1 - 12], fill="#244B82")
    # Budget dossiers & flags on table
    draw.rectangle([cx - 24, ty0 + 18, cx - 2, ty0 + 34], fill="#F7F3EA")
    draw.rectangle([cx + 4, ty0 + 18, cx + 26, ty0 + 34], fill="#E4572E")
    # Leader silhouettes seated around table
    seats = [
        (x0 + 44, y0 + 74, "#1C2430"),
        (x0 + 82, y0 + 62, "#28384D"),
        (x0 + 246, y0 + 62, "#1C2430"),
        (x0 + 284, y0 + 74, "#28384D"),
        (x0 + 66, y1 - 24, "#182230"),
        (x0 + 164, y1 - 18, "#1F2B3D"),
        (x0 + 262, y1 - 24, "#182230"),
    ]
    for lx, ly, col in seats:
        draw.ellipse([lx - 7, ly - 16, lx + 7, ly - 2], fill="#D9B08C")
        draw.chord([lx - 13, ly - 2, lx + 13, ly + 18], 180, 360, fill=col)


def draw_scene_lead_3(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    """Gaza overnight strikes: dark smoke-filled dawn sky, shattered residential block, rescuers with flashlights."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw_sky(draw, (x0, y0, x1, y1), ["#1A1226", "#311C3D", "#592A48", "#8B4138"])
    # Heavy smoke plume
    draw_smoke(draw, x0 + 180, y0 + 54, 48, -32, count=5, r0=16, color="#251F2B")
    # Shattered multi-story residential building
    bx0, by0, bx1, by1 = x0 + 68, y0 + 34, x0 + 225, y1 - 16
    draw.polygon(
        [(bx0, by1), (bx0, by0 + 10), (bx0 + 64, by0), (bx0 + 96, by0 + 28), (bx1 - 20, by0 + 18), (bx1, by0 + 42), (bx1, by1)],
        fill="#7C7772",
        outline="#4A4541",
        width=2,
    )
    # Dark blown-out apartment windows
    for row in range(3):
        for col in range(4):
            wx = bx0 + 14 + col * 34
            wy = by0 + 28 + row * 20
            if wx + 18 < bx1 - 6 and wy + 12 < by1 - 10:
                fill_w = "#E86A28" if (row == 1 and col == 2) else "#231E26"
                draw.rectangle([wx, wy, wx + 18, wy + 12], fill=fill_w)
    # Rubble mound
    draw.polygon(
        [(x0 + 25, y1), (x0 + 85, y1 - 30), (x0 + 175, y1 - 36), (x0 + 275, y1 - 22), (x1 - 12, y1)],
        fill="#59534D",
    )
    draw.polygon([(x0 + 110, y1), (x0 + 145, y1 - 24), (x0 + 205, y1 - 18), (x0 + 235, y1)], fill="#918A82")
    # Flashlight beams & orange-vested rescue workers
    for rx, dir_x in [(x0 + 54, 1), (x0 + 266, -1)]:
        ry = y1 - 28
        draw.polygon([(rx + dir_x * 6, ry + 2), (rx + dir_x * 78, ry - 14), (rx + dir_x * 78, ry + 14)], fill="#FFE484")
        draw.ellipse([rx - 5, ry - 12, rx + 5, ry - 2], fill="#E0B48C")
        draw.rectangle([rx - 6, ry - 2, rx + 6, ry + 14], fill="#E4572E")
        draw.arc([rx - 6, ry - 14, rx + 6, ry - 5], 180, 360, fill="#FFFFFF", width=3)


def draw_tile_scene(draw: ImageDraw.ImageDraw, idx: int, box: tuple[int, int, int, int]) -> None:
    """Draw concrete mini-scene for tile idx (4..17) inside box."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if idx == 4:  # Strait of Hormuz burning tankers
        draw_sky(draw, (x0, y0, x1, y0 + 30), ["#1F1A2E", "#4A2545", "#8B3B3A"])
        draw.polygon([(x1 - 38, y0 + 30), (x1 - 22, y0 + 12), (x1, y0 + 18), (x1, y0 + 30)], fill="#4E3B30")
        draw.rectangle([x0, y0 + 30, x1, y1], fill="#143B5C")
        # Tanker hull & deckhouse
        draw.polygon([(x0 + 18, y0 + 34), (x0 + 96, y0 + 34), (x0 + 88, y0 + 44), (x0 + 24, y0 + 44)], fill="#A82020")
        draw.rectangle([x0 + 22, y0 + 26, x0 + 36, y0 + 34], fill="#F0ECE1")
        draw_smoke(draw, x0 + 58, y0 + 22, 18, -14, count=4, r0=5, color="#1D1F24")
        draw_flames(draw, x0 + 58, y0 + 34, scale=0.65)
    elif idx == 5:  # Bangkok Bangchak refinery blast
        draw_sky(draw, (x0, y0, x1, y0 + 38), ["#232236", "#3D2B3D", "#63383B"])
        draw.rectangle([x0, y0 + 38, x1, y1], fill="#2C3038")
        for tx in [x0 + 26, x0 + 46, x0 + 88]:
            draw.rectangle([tx, y0 + 16, tx + 10, y0 + 40], fill="#7C8594")
        draw.ellipse([x0 + 52, y0 + 6, x0 + 78, y0 + 28], fill="#1B1D22")
        draw_flames(draw, x0 + 65, y0 + 38, scale=0.85)
        draw.rectangle([x0 + 98, y0 + 38, x0 + 122, y0 + 47], fill="#D62828")
        draw.line([(x0 + 98, y0 + 40), (x0 + 74, y0 + 28)], fill="#7CD4F8", width=2)
    elif idx == 6:  # Kharkiv & Nevinnomyssk night drone strikes
        draw_sky(draw, (x0, y0, x1, y1), ["#0D1526", "#16243D", "#213252"])
        draw.rectangle([x0 + 18, y0 + 10, x0 + 52, y1], fill="#384457")
        for ry in range(y0 + 15, y1 - 6, 8):
            for rx in [x0 + 24, x0 + 38]:
                c = "#FF7A2F" if ry in (y0 + 15, y0 + 23) else "#94A8C4"
                draw.rectangle([rx, ry, rx + 7, ry + 4], fill=c)
        draw_flames(draw, x0 + 34, y0 + 18, scale=0.5)
        # Distant power plant & drones
        draw.rectangle([x0 + 82, y0 + 28, x0 + 124, y1], fill="#242C38")
        draw.rectangle([x0 + 90, y0 + 16, x0 + 96, y0 + 28], fill="#465063")
        draw.rectangle([x0 + 108, y0 + 16, x0 + 114, y0 + 28], fill="#465063")
        draw.ellipse([x0 + 89, y0 + 12, x0 + 99, y0 + 20], fill="#FFB703")
        draw.polygon([(x0 + 66, y0 + 12), (x0 + 78, y0 + 15), (x0 + 68, y0 + 18)], fill="#10141C")
    elif idx == 7:  # Beijing tariff briefing & shipping containers
        draw_sky(draw, (x0, y0, x1, y0 + 34), ["#6C8EAD", "#92B0C9"])
        # Container port right half
        draw.rectangle([x0 + 66, y0 + 34, x1, y1], fill="#3A4454")
        draw.rectangle([x0 + 72, y0 + 24, x0 + 96, y0 + 34], fill="#C8102E")
        draw.rectangle([x0 + 98, y0 + 24, x0 + 122, y0 + 34], fill="#2E6FB7")
        draw.rectangle([x0 + 82, y0 + 14, x0 + 106, y0 + 24], fill="#E9A426")
        draw.line([(x0 + 124, y0 + 8), (x0 + 124, y0 + 34)], fill="#1E2633", width=3)
        draw.line([(x0 + 84, y0 + 10), (x0 + 132, y0 + 10)], fill="#1E2633", width=2)
        # Press podium left half
        draw.rectangle([x0, y0, x0 + 66, y1], fill="#7E1722")
        draw.rectangle([x0 + 18, y0 + 28, x0 + 48, y1], fill="#593B24")
        draw.ellipse([x0 + 27, y0 + 12, x0 + 39, y0 + 24], fill="#E0B899")
        for mx in [x0 + 26, x0 + 33, x0 + 40]:
            draw.line([(mx, y0 + 28), (mx, y0 + 22)], fill="#1A1E26", width=2)
    elif idx == 8:  # UK post-Brexit reset treaties
        draw_sky(draw, (x0, y0, x1, y0 + 34), ["#6CA6D9", "#A8CEE8"])
        draw.rectangle([x0, y0 + 34, x1, y1], fill="#4F6375")
        # Westminster Big Ben silhouette
        draw.rectangle([x0 + 16, y0 + 12, x0 + 32, y0 + 38], fill="#8A7657")
        draw.polygon([(x0 + 16, y0 + 12), (x0 + 24, y0 + 2), (x0 + 32, y0 + 12)], fill="#4A4E5A")
        draw.ellipse([x0 + 20, y0 + 15, x0 + 28, y0 + 23], fill="#FFFDF8")
        # Port truck
        draw.rectangle([x0 + 88, y0 + 25, x0 + 122, y0 + 36], fill="#2E6FB7")
        draw.rectangle([x0 + 122, y0 + 29, x0 + 130, y0 + 36], fill="#F7F3EA")
        # Treaty book with red ribbon
        draw.rectangle([x0 + 44, y0 + 28, x0 + 82, y0 + 46], fill="#14243E", outline="#E9A426", width=1)
        draw.line([(x0 + 63, y0 + 28), (x0 + 63, y0 + 46)], fill="#C8102E", width=3)
    elif idx == 9:  # Sudan 3 power stations hit + consulates closed
        draw_sky(draw, (x0, y0, x1, y0 + 36), ["#111728", "#202A42"])
        draw.rectangle([x0, y0 + 36, x1, y1], fill="#2A2622")
        # Power station + transmission pylon
        draw.rectangle([x0 + 14, y0 + 24, x0 + 52, y0 + 42], fill="#495366")
        draw.polygon([(x0 + 66, y0 + 42), (x0 + 76, y0 + 12), (x0 + 86, y0 + 42)], outline="#94A3B8", width=2)
        draw.ellipse([x0 + 28, y0 + 16, x0 + 42, y0 + 28], fill="#FFB703")
        draw.line([(x0 + 35, y0 + 20), (x0 + 46, y0 + 13), (x0 + 41, y0 + 24)], fill="#FFE066", width=2)
        draw_smoke(draw, x0 + 38, y0 + 15, 14, -10, count=3, r0=4, color="#2D323B")
        # Two crisp drone silhouettes in night sky
        for dx, dy in [(x0 + 24, y0 + 8), (x0 + 58, y0 + 6)]:
            draw.polygon([(dx - 8, dy), (dx + 8, dy + 2), (dx, dy + 5)], fill="#E9A426")
        # Shuttered consulate gate on right
        draw.rectangle([x0 + 96, y0 + 22, x0 + 126, y0 + 42], fill="#8A7657")
        draw.line([(x0 + 98, y0 + 24), (x0 + 124, y0 + 40)], fill="#C8102E", width=2)
        draw.line([(x0 + 124, y0 + 24), (x0 + 98, y0 + 40)], fill="#C8102E", width=2)
    elif idx == 10:  # DR Congo Ebola outbreak > 12,000
        draw_sky(draw, (x0, y0, x1, y0 + 30), ["#3B404E", "#636A78"])
        draw.rectangle([x0, y0 + 30, x1, y1], fill="#8E6242")
        # White clinic tent with red cross
        draw.polygon([(x0 + 14, y0 + 38), (x0 + 36, y0 + 18), (x0 + 60, y0 + 38)], fill="#F5F3EE")
        draw.rectangle([x0 + 16, y0 + 38, x0 + 58, y0 + 47], fill="#E3DED4")
        draw.rectangle([x0 + 34, y0 + 26, x0 + 38, y0 + 36], fill="#C8102E")
        draw.rectangle([x0 + 31, y0 + 29, x0 + 41, y0 + 33], fill="#C8102E")
        # Ambulance & yellow hazmat workers
        draw.rectangle([x0 + 82, y0 + 27, x0 + 124, y0 + 44], fill="#FFFFFF", outline="#2E6FB7", width=1)
        draw.rectangle([x0 + 82, y0 + 34, x0 + 124, y0 + 37], fill="#C8102E")
        draw.ellipse([x0 + 87, y0 + 41, x0 + 95, y0 + 49], fill="#1A1E26")
        draw.ellipse([x0 + 111, y0 + 41, x0 + 119, y0 + 49], fill="#1A1E26")
        draw.rectangle([x0 + 64, y0 + 30, x0 + 72, y0 + 44], fill="#F7C948")
    elif idx == 11:  # Bogor flooded gold mine
        draw_sky(draw, (x0, y0, x1, y0 + 24), ["#2D3A45", "#4D5E6B"])
        draw.polygon([(x0, y0 + 24), (x0 + 80, y0 + 14), (x1, y0 + 28), (x1, y1), (x0, y1)], fill="#3E5C3A")
        # Muddy overflowing river
        draw.polygon([(x0, y0 + 36), (x1, y0 + 30), (x1, y1), (x0, y1)], fill="#8C5B32")
        # Timber mine shaft opening
        draw.rectangle([x0 + 46, y0 + 20, x0 + 82, y0 + 40], fill="#1A1614", outline="#6B4423", width=3)
        # Orange rescuers
        for rx in [x0 + 22, x0 + 94, x0 + 110]:
            draw.rectangle([rx, y0 + 28, rx + 8, y0 + 42], fill="#FF6B1A")
            draw.ellipse([rx + 1, y0 + 22, rx + 7, y0 + 28], fill="#FFD147")
        for rx in range(x0 + 12, x1 - 8, 18):
            draw.line([(rx, y0 + 4), (rx - 6, y0 + 18)], fill="#9BB5C9", width=1)
    elif idx == 12:  # Brazil mid-month inflation cools
        draw_sky(draw, (x0, y0, x1, y0 + 34), ["#4895EF", "#90E0EF"])
        draw.rectangle([x0, y0 + 34, x1, y1], fill="#E6DEC8")
        # Supermarket produce stall on left
        for i in range(4):
            c = "#E4572E" if i % 2 == 0 else "#FFFDF8"
            draw.rectangle([x0 + 10 + i * 13, y0 + 16, x0 + 23 + i * 13, y0 + 24], fill=c)
        draw.rectangle([x0 + 12, y0 + 26, x0 + 34, y0 + 42], fill="#C8102E")
        draw.rectangle([x0 + 36, y0 + 26, x0 + 58, y0 + 42], fill="#2A9D8F")
        # Fuel pump & ascending jet
        draw.rectangle([x0 + 78, y0 + 24, x0 + 94, y0 + 44], fill="#1F8A70")
        draw.rectangle([x0 + 81, y0 + 27, x0 + 91, y0 + 33], fill="#E9F5DB")
        draw.polygon([(x0 + 92, y0 + 18), (x0 + 122, y0 + 8), (x0 + 110, y0 + 18)], fill="#FFFFFF")
    elif idx == 13:  # Melbourne Aus Open Jannik Sinner out
        draw_sky(draw, (x0, y0, x1, y0 + 22), ["#1E5F8E", "#4EA5D9"])
        # Stadium floodlight towers
        for fx in [x0 + 12, x0 + 114]:
            draw.line([(fx, y0 + 4), (fx, y0 + 22)], fill="#394B5E", width=2)
            draw.rectangle([fx - 5, y0 + 2, fx + 5, y0 + 7], fill="#FFFDF8")
        # Vivid blue Melbourne hardcourt & white lines
        draw.rectangle([x0, y0 + 22, x1, y1], fill="#1B6CA8")
        draw.rectangle([x0 + 14, y0 + 25, x1 - 14, y1 - 3], fill="#2B8CBE", outline="#FFFFFF", width=1)
        draw.line([(x0 + 66, y0 + 25), (x0 + 66, y1 - 3)], fill="#FFFFFF", width=1)
        # Clear net posts and net across center
        draw.line([(x0 + 14, y0 + 35), (x1 - 14, y0 + 35)], fill="#FFFFFF", width=2)
        for nx in range(x0 + 20, x1 - 14, 7):
            draw.line([(nx, y0 + 35), (nx, y0 + 39)], fill="#DDE8F2", width=1)
        draw.line([(x0 + 13, y0 + 31), (x0 + 13, y0 + 41)], fill="#14243E", width=3)
        draw.line([(x1 - 13, y0 + 31), (x1 - 13, y0 + 41)], fill="#14243E", width=3)
        # Serving player silhouette on left with raised arm + racket
        px, py = x0 + 40, y0 + 33
        draw.line([(px - 3, py + 5), (px - 6, py + 15)], fill="#14243E", width=3)
        draw.line([(px + 3, py + 5), (px + 6, py + 15)], fill="#14243E", width=3)
        draw.rectangle([px - 4, py - 8, px + 4, py + 6], fill="#14243E")
        draw.ellipse([px - 3, py - 15, px + 3, py - 9], fill="#E0B899")
        # Raised serving arm + racket
        draw.line([(px + 3, py - 6), (px + 10, py - 18)], fill="#E0B899", width=2)
        draw.line([(px + 10, py - 18), (px + 14, py - 24)], fill="#1A1E26", width=2)
        draw.ellipse([px + 11, py - 31, px + 21, py - 21], outline="#E4572E", width=2)
        # Bright tennis ball in the air
        draw.ellipse([x0 + 68, y0 + 5, x0 + 75, y0 + 12], fill="#D8FF2A", outline="#1A1E26", width=1)
        # Player bench on right
        draw.rectangle([x0 + 92, y0 + 29, x0 + 118, y0 + 35], fill="#D9822B")
    elif idx == 14:  # Virgin Australia airport strike
        draw_sky(draw, (x0, y0, x1, y0 + 28), ["#70B5E6", "#BCE0F7"])
        draw.rectangle([x0, y0 + 28, x1, y1], fill="#DDE3EA")
        # Plane tail on tarmac outside window
        draw.polygon([(x0 + 88, y0 + 26), (x0 + 102, y0 + 8), (x0 + 108, y0 + 26)], fill="#C8102E")
        draw.rectangle([x0 + 84, y0 + 23, x0 + 128, y0 + 28], fill="#FFFFFF")
        # Check-in counter & pickets
        draw.rectangle([x0 + 12, y0 + 32, x0 + 56, y0 + 46], fill="#1F8A70")
        for px in [x0 + 64, x0 + 82, x0 + 100]:
            draw.rectangle([px, y0 + 30, px + 8, y0 + 46], fill="#14243E")
            draw.ellipse([px + 1, y0 + 23, px + 7, y0 + 29], fill="#E0B899")
            draw.rectangle([px - 2, y0 + 12, px + 10, y0 + 21], fill="#F7C948")
    elif idx == 15:  # Seoul Bank of Korea rate hike
        draw_sky(draw, (x0, y0, x1, y0 + 34), ["#275DAD", "#6DA2E8"])
        draw.rectangle([x0, y0 + 34, x1, y1], fill="#394454")
        # Glass bank tower + apartment skyline
        draw.rectangle([x0 + 14, y0 + 16, x0 + 34, y0 + 42], fill="#5E6E82")
        draw.rectangle([x0 + 48, y0 + 6, x0 + 84, y0 + 42], fill="#8AB8EB", outline="#14243E", width=1)
        draw.rectangle([x0 + 96, y0 + 18, x0 + 122, y0 + 42], fill="#4C5B6E")
        for cx in range(x0 + 54, x0 + 82, 7):
            draw.line([(cx, y0 + 30), (cx, y0 + 42)], fill="#F7F3EA", width=2)
        draw.line([(x0 + 10, y0 + 45), (x0 + 55, y0 + 45), (x0 + 70, y0 + 39), (x1 - 10, y0 + 39)], fill="#FFD147", width=2)
    elif idx == 16:  # London Duran Duran Andy Taylor tribute
        draw_sky(draw, (x0, y0, x1, y1), ["#12131F", "#1F2033"])
        # Warm stage floor & spotlight cone
        draw.polygon([(x0 + 68, y0), (x0 + 34, y1), (x0 + 104, y1)], fill="#4A3822")
        draw.rectangle([x0, y0 + 38, x1, y1], fill="#2B2118")
        # Lone electric guitar on stand
        draw.ellipse([x0 + 58, y0 + 26, x0 + 78, y0 + 42], fill="#C8102E", outline="#FFD147", width=1)
        draw.line([(x0 + 68, y0 + 10), (x0 + 68, y0 + 30)], fill="#E9D8A6", width=3)
        draw.line([(x0 + 62, y0 + 45), (x0 + 74, y0 + 45)], fill="#94A3B8", width=2)
        draw.rectangle([x0 + 92, y0 + 26, x0 + 114, y0 + 42], fill="#1A1E26", outline="#5A6C7D", width=1)
    elif idx == 17:  # Geneva World Chess Game 3
        draw_sky(draw, (x0, y0, x1, y0 + 34), ["#263248", "#3B4B66"])
        draw.rectangle([x0, y0 + 34, x1, y1], fill="#6D4B32")
        # Two players seated
        for px, col in [(x0 + 24, "#14243E"), (x0 + 112, "#2E6FB7")]:
            draw.ellipse([px - 6, y0 + 12, px + 6, y0 + 24], fill="#D9B08C")
            draw.chord([px - 12, y0 + 24, px + 12, y0 + 42], 180, 360, fill=col)
        # Chessboard & pieces
        draw.rectangle([x0 + 42, y0 + 30, x0 + 94, y0 + 42], fill="#E6D5B8", outline="#3D2616", width=1)
        for bx in range(x0 + 44, x0 + 92, 6):
            draw.rectangle([bx, y0 + 30, bx + 3, y0 + 36], fill="#5C3B22")
        for px, col in [(x0 + 48, "#FFFDF8"), (x0 + 58, "#FFFDF8"), (x0 + 78, "#1A1E26"), (x0 + 88, "#1A1E26")]:
            draw.rectangle([px - 2, y0 + 23, px + 2, y0 + 30], fill=col)
            draw.ellipse([px - 2, y0 + 19, px + 2, y0 + 23], fill=col)
        draw.rectangle([x0 + 64, y0 + 24, x0 + 74, y0 + 30], fill="#1A1E26")


# Simplified equirectangular continent polygons (lon, lat)
CONTINENTS: list[list[tuple[float, float]]] = [
    # North & Central America
    [
        (-168, 65), (-162, 55), (-145, 60), (-130, 54), (-124, 48), (-124, 40),
        (-117, 32), (-105, 20), (-92, 15), (-83, 9), (-78, 8), (-82, 14),
        (-87, 21), (-97, 26), (-90, 29), (-82, 25), (-80, 31), (-75, 36),
        (-74, 41), (-67, 45), (-56, 51), (-64, 59), (-78, 62), (-92, 68),
        (-125, 71), (-156, 71),
    ],
    # Greenland
    [(-52, 60), (-42, 60), (-22, 71), (-20, 81), (-48, 82), (-68, 76)],
    # South America
    [
        (-78, 9), (-70, 12), (-60, 8), (-50, 1), (-35, -6), (-38, -14),
        (-41, -22), (-48, -28), (-54, -34), (-64, -42), (-68, -54), (-74, -52),
        (-75, -42), (-71, -30), (-70, -18), (-81, -5), (-79, 2),
    ],
    # UK & Ireland
    [(-6, 50), (1.7, 51.2), (1.5, 53), (-1.5, 55.5), (-5.5, 58.5), (-6.5, 55.5), (-5.5, 51.5)],
    [(-10.2, 51.8), (-6.2, 52.2), (-6.0, 55.0), (-9.8, 54.4)],
    # Continental Europe
    [
        (-9.5, 37), (-9, 43), (-2, 43.5), (-4.5, 48.2), (2, 51), (8, 54),
        (8.5, 57), (5, 61), (14, 68), (28, 71), (42, 68), (58, 68),
        (58, 50), (46, 44), (38, 45), (30, 46), (29, 41), (24, 38),
        (19, 40), (16, 38), (12, 42), (9, 44), (4, 43), (0, 39), (-5.5, 36),
    ],
    # Africa
    [
        (-17, 15), (-13, 28), (-6, 35.8), (10, 37), (12, 33), (25, 32),
        (33, 31), (40, 18), (43, 12), (51, 12), (46, 3), (40, -6),
        (40, -16), (35, -24), (28, -33), (18, -34.5), (14, -22), (12, -6),
        (9, 4), (3, 6), (-8, 4.5), (-16, 11),
    ],
    # Madagascar
    [(44, -25), (47, -25), (50, -13), (47, -15)],
    # Middle East & Asia
    [
        (26, 41), (36, 37), (35, 31), (35, 28), (43, 13), (54, 17),
        (59, 22), (56, 26.5), (50, 29), (56, 27), (66, 25), (72, 20),
        (77, 8), (81, 14), (89, 22), (96, 16), (100, 13), (104, 1.5),
        (104, 10), (109, 13), (108, 21), (118, 24), (122, 31), (120, 37),
        (124, 40), (129, 35), (129, 40), (136, 44), (142, 54), (162, 60),
        (178, 66), (165, 70), (120, 73), (85, 73), (58, 68), (58, 50), (46, 44),
    ],
    # Japan
    [(130, 31), (136, 34), (141, 37), (145, 44), (140, 44), (137, 37), (131, 34)],
    # Indonesia / Sumatra / Java / Borneo / Sulawesi / PNG
    [(95.5, 5.5), (104, -1), (106, -6), (104, -6.5), (97, 2)],
    [(105.5, -6.2), (114.5, -7.8), (114, -8.5), (106, -7.2)],
    [(109, 2), (118, 5), (117, -3), (110, -3)],
    [(141, -2), (150, -9), (144, -9), (136, -4)],
    # Australia
    [
        (114, -22), (122, -17), (130, -12), (136, -12), (137, -16), (142, -11),
        (146, -18), (153, -26), (150, -37), (144, -38.5), (137, -35), (129, -32),
        (116, -34), (114, -27),
    ],
    # New Zealand
    [(167, -46), (173, -41), (178, -37), (174, -35), (172, -42), (166, -46)],
]


def proj_map(lon: float, lat: float, box: tuple[int, int, int, int]) -> tuple[int, int]:
    """Equirectangular projection inside box (lon -175..180, lat -58..82)."""
    x0, y0, x1, y1 = box
    px = x0 + (lon + 175.0) / 355.0 * (x1 - x0)
    py = y0 + (82.0 - lat) / 140.0 * (y1 - y0)
    return int(round(px)), int(round(py))


def render() -> None:
    """Build and save entry.png."""
    img = Image.new("RGB", (W, H), BG_CREAM)
    draw = ImageDraw.Draw(img)

    f_serif_title = load_font(FONT_SERIF_BOLD_PATHS, 42)
    f_serif_lead = load_font(FONT_SERIF_BOLD_PATHS, 15)
    f_date = load_font(FONT_SANS_BOLD_PATHS, 17)
    f_lead_sub = load_font(FONT_SANS_PATHS, 12)
    f_num_big = load_font(FONT_SANS_BOLD_PATHS, 26)
    f_num_lbl = load_font(FONT_SANS_PATHS, 9.5)
    f_body = load_font(FONT_SANS_PATHS, 11.5)
    f_sec_hdr = load_font(FONT_SANS_BOLD_PATHS, 10.5)
    f_tile_hdr = load_font(FONT_SANS_BOLD_PATHS, 10)
    f_tile_body = load_font(FONT_SANS_PATHS, 9)
    f_tag = load_font(FONT_SANS_BOLD_PATHS, 8)
    f_also = load_font(FONT_SANS_PATHS, 9)
    f_footer = load_font(FONT_SANS_PATHS, 9.5)
    f_footer_sm = load_font(FONT_SANS_PATHS, 8.8)
    f_footer_b = load_font(FONT_SANS_BOLD_PATHS, 9.2)
    f_badge = load_font(FONT_SANS_BOLD_PATHS, 9)
    f_dot = load_font(FONT_SANS_BOLD_PATHS, 8)
    f_map_dot = load_font(FONT_SANS_BOLD_PATHS, 10)

    # 1. MASTHEAD (0..96)
    draw.rectangle([0, 0, W, 96], fill=NAVY)
    title = "THE WORLD IN ONE DAY"
    tw = draw.textlength(title, font=f_serif_title)
    draw.text(((W - tw) / 2, 7), title, font=f_serif_title, fill=BG_CREAM)

    date_txt = "THURSDAY 26 NOVEMBER 2026"
    dw = draw.textlength(date_txt, font=f_date)
    draw.text(((W - dw) / 2, 53), date_txt, font=f_date, fill=GOLD)

    lead_line = "Nor'easter batters the US East Coast — EU summit opens in Brussels — overnight strikes kill 8 in Gaza"
    lead_line = fit_single_line(draw, lead_line, f_lead_sub, W - 32)
    lw = draw.textlength(lead_line, font=f_lead_sub)
    draw.text(((W - lw) / 2, 75), lead_line, font=f_lead_sub, fill="#DDE5F0")

    # 2. REGION STRIP (96..104)
    for i, reg in enumerate(REGION_ORDER):
        rx0 = int(i * W / len(REGION_ORDER))
        rx1 = int((i + 1) * W / len(REGION_ORDER))
        draw.rectangle([rx0, 96, rx1, 104], fill=REGION_COLORS[reg])

    # 3. KEY-NUMBER STRIP (104..170)
    draw.rectangle([0, 104, W, 170], fill="#F1ECE0")
    draw.line([(0, 169), (W, 169)], fill=CARD_BORDER, width=1)
    key_nums = [
        ("250M", "in path of US", "nor'easter (Lead 1)", "Americas"),
        ("€45B", "2027 Ukraine loan", "EU summit (Lead 2)", "Europe"),
        ("74,746+", "Gaza cumulative", "death toll (Lead 3)", "Middle East"),
        ("12,021", "DR Congo Ebola", "cases (Tile 10)", "Africa"),
        ("~$95", "Brent crude / bbl", "Hormuz risk (Tile 4)", "Middle East"),
        ("3.25%", "Bank of Korea rate", "after hike (Tile 15)", "Asia"),
    ]
    col_w = W / 6.0
    for i, (fig, l1, l2, reg) in enumerate(key_nums):
        cx0 = int(i * col_w)
        cx1 = int((i + 1) * col_w)
        if i > 0:
            draw.line([(cx0, 112), (cx0, 162)], fill=CARD_BORDER, width=1)
        mid_x = (cx0 + cx1) / 2
        fw = draw.textlength(fig, font=f_num_big)
        draw.text((mid_x - fw / 2, 109), fig, font=f_num_big, fill=REGION_COLORS[reg])
        w1 = draw.textlength(l1, font=f_num_lbl)
        w2 = draw.textlength(l2, font=f_num_lbl)
        draw.text((mid_x - w1 / 2, 141), l1, font=f_num_lbl, fill=TEXT_DARK)
        draw.text((mid_x - w2 / 2, 153), l2, font=f_num_lbl, fill=TEXT_MUTED)

    # 4. TOP 3 STORIES (170..414)
    leads = [
        {
            "num": "1",
            "region": "Americas",
            "loc": "AMERICAS | US EAST COAST",
            "headline": "Thanksgiving nor'easter batters US East Coast",
            "body": "About 250M people face 50-70 mph gusts, 2-3 ft coastal floods, 260k-440k outages, 6,000+ flight delays; Macy's 100th parade delayed to Sat.",
            "status": "CONFIRMED",
            "sources": "AP, CNN, ABC, AccuWeather",
            "draw_fn": draw_scene_lead_1,
        },
        {
            "num": "2",
            "region": "Europe",
            "loc": "EUROPE | BRUSSELS",
            "headline": "EU summit opens on €2T budget & €45B Ukraine loan",
            "body": "All 27 leaders meet 26-27 Nov on 2028-2034 spending and 2027 Kyiv aid; Chancellor Merz warns of veto without full backing. No decision today.",
            "status": "CONFIRMED/OFFICIAL",
            "sources": "Reuters, dpa, Politico",
            "draw_fn": draw_scene_lead_2,
        },
        {
            "num": "3",
            "region": "Middle East",
            "loc": "MIDDLE EAST | GAZA STRIP",
            "headline": "Overnight Israeli strikes kill 8 in Gaza",
            "body": "Pre-dawn strikes in Deir al-Balah, Gaza City and Shati camp kill 8, including Hamas official Khaled Abu Nada (56); Gaza toll hits 74,746+.",
            "status": "REPORTED/CONFIRMED",
            "sources": "AP, Xinhua",
            "draw_fn": draw_scene_lead_3,
        },
    ]
    card_w = 328
    gap_l = 8
    margin_l = 12
    for i, ld in enumerate(leads):
        cx0 = margin_l + i * (card_w + gap_l)
        cy0, cx1, cy1 = 172, cx0 + card_w, 412
        col = REGION_COLORS[ld["region"]]
        draw.rectangle([cx0, cy0, cx1, cy1], fill=CARD_BG, outline=CARD_BORDER, width=1)
        draw.rectangle([cx0, cy0, cx1, cy0 + 4], fill=col)
        # Scene illustration: 132px tall (> 54% of 240px card)
        ill_box = (cx0 + 4, cy0 + 6, cx1 - 4, cy0 + 138)
        ld["draw_fn"](draw, ill_box)
        # Number + location pill overlay
        draw.rectangle([cx0 + 8, cy0 + 10, cx0 + 26, cy0 + 26], fill=col)
        draw.text((cx0 + 13, cy0 + 11), ld["num"], font=f_tile_hdr, fill="#FFFFFF")
        loc_w = draw.textlength(ld["loc"], font=f_tag)
        draw.rectangle([cx0 + 30, cy0 + 10, cx0 + 38 + loc_w, cy0 + 26], fill=NAVY)
        draw.text((cx0 + 34, cy0 + 12), ld["loc"], font=f_tag, fill="#FFFFFF")

        # Headline (max 2 lines)
        h_lines = wrap_text(draw, ld["headline"], f_serif_lead, card_w - 16, 2)
        hy = cy0 + 143
        for hl in h_lines:
            draw.text((cx0 + 8, hy), hl, font=f_serif_lead, fill=TEXT_DARK)
            hy += 17

        # Body (max 4 lines)
        b_lines = wrap_text(draw, ld["body"], f_body, card_w - 16, 4)
        by = cy0 + 178
        for bl in b_lines:
            draw.text((cx0 + 8, by), bl, font=f_body, fill=TEXT_MUTED)
            by += 13

        # Status chip & sources
        st_w = draw.textlength(ld["status"], font=f_tag) + 10
        draw.rectangle([cx0 + 8, cy1 - 19, cx0 + 8 + st_w, cy1 - 5], fill=col)
        draw.text((cx0 + 13, cy1 - 17), ld["status"], font=f_tag, fill="#FFFFFF")
        src_str = fit_single_line(draw, ld["sources"], f_tag, card_w - st_w - 22)
        sw = draw.textlength(src_str, font=f_tag)
        draw.text((cx1 - 8 - sw, cy1 - 17), src_str, font=f_tag, fill=TEXT_MUTED)

    # 5. TILES HEADER (414..430)
    draw.text((12, 416), "THE DAY IN BRIEF", font=f_sec_hdr, fill=NAVY)
    lx = 1012
    for reg in reversed(REGION_ORDER):
        rw = draw.textlength(reg, font=f_tag)
        lx -= int(rw)
        draw.text((lx, 417), reg, font=f_tag, fill=TEXT_DARK)
        lx -= 11
        draw.ellipse([lx, 418, lx + 7, 425], fill=REGION_COLORS[reg])
        lx -= 10

    # 6. 14 SMALL NUMBERED TILES (430..690)
    tiles = [
        (4, "Middle East", "Hormuz", "Two tankers hit mines", "IRGC says two tankers, one with 2M+ bbl, burned off Khasab.", "CLAIM"),
        (5, "Asia", "Bangkok", "Bangchak refinery blast", "Fire at ~14:45 injures 9 and shuts all units for ~30 min.", "CONFIRMED"),
        (6, "Europe", "Kharkiv", "Two-way drone strikes", "Strikes kill 2 in Kharkiv block; Kyiv drones hit Nevinnomyssk.", "REPORTED"),
        (7, "Asia", "Beijing", "China blasts US tariffs", "Beijing calls US tariffs unilateralism and warns of retaliation.", "OFFICIAL"),
        (8, "Europe", "London", "Reset treaty texts out", "UK publishes EU agrifood, ETS & 100k youth-mobility texts.", "OFFICIAL"),
        (9, "Africa", "Sudan", "Power grid drone hits", "Drones hit 3 stations as Sudan and Ethiopia shut consulates.", "REPORTED"),
        (10, "Africa", "DR Congo", "Ebola tops 12,000 cases", "12,021 confirmed cases and 5,904 dead, 2nd-largest on record.", "REPORTED"),
        (11, "Asia", "Bogor", "13 dead in flooded mine", "River floods 100m illegal gold shafts; 13 remain missing.", "CONFIRMED"),
        (12, "Americas", "Brasilia", "Mid-month inflation 0.22%", "IBGE shows cooling below 0.34% view; food prices jump 1.51%.", "OFFICIAL"),
        (13, "Oceania", "Melbourne", "Sinner out of Aus Open", "Two-time champion to miss Jan 2027 event after knee surgery.", "CONFIRMED"),
        (14, "Oceania", "Australia", "Virgin staff walk out", "Airport staff stage 2-4 hr pay strikes at 4 major hubs.", "CONFIRMED"),
        (15, "Asia", "Seoul", "BoK hikes rate to 3.25%", "25 bps rise to 2-year high on inflation and housing costs.", "OFFICIAL"),
        (16, "Europe", "London", "Andy Taylor dies at 65", "Duran Duran guitarist dies aged 65 after prostate cancer.", "CONFIRMED"),
        (17, "Global", "Geneva", "Chess Game 3 starts 1-1", "Sindarov plays white vs champion Gukesh at 15:00 CET.", "PREVIEW"),
    ]
    t_margin = 11
    t_gap = 6
    t_w = 138  # 11 + 7*138 + 6*6 + 11 = 1024 exact
    t_h = 126
    for idx_t, (num, reg, loc, head, sent, status) in enumerate(tiles):
        r = idx_t // 7
        c = idx_t % 7
        tx0 = t_margin + c * (t_w + t_gap)
        ty0 = 432 + r * (t_h + t_gap)
        tx1 = tx0 + t_w
        ty1 = ty0 + t_h
        col = REGION_COLORS[reg]

        draw.rectangle([tx0, ty0, tx1, ty1], fill=CARD_BG, outline=CARD_BORDER, width=1)
        draw.rectangle([tx0, ty0, tx1, ty0 + 3], fill=col)

        # Mini scene: 51px tall (> 40.4% of 126px tile)
        scene_box = (tx0 + 3, ty0 + 4, tx1 - 3, ty0 + 55)
        draw_tile_scene(draw, num, scene_box)

        # Number badge
        nb_w = 15 if num < 10 else 19
        draw.rectangle([tx0 + 4, ty0 + 5, tx0 + 4 + nb_w, ty0 + 18], fill=col)
        draw.text((tx0 + 7, ty0 + 5), str(num), font=f_badge, fill="#FFFFFF")

        # Headline (max 2 lines)
        h_lines = wrap_text(draw, head, f_tile_hdr, t_w - 10, 2)
        hy = ty0 + 56
        for hl in h_lines:
            draw.text((tx0 + 5, hy), hl, font=f_tile_hdr, fill=TEXT_DARK)
            hy += 10.5

        # One sentence (max 3 lines if headline is 2 lines, up to 4 if 1 line)
        max_b_lines = 3 if len(h_lines) == 2 else 4
        b_lines = wrap_text(draw, sent, f_tile_body, t_w - 10, max_b_lines)
        by = hy + 1
        for bl in b_lines:
            draw.text((tx0 + 5, by), bl, font=f_tile_body, fill=TEXT_MUTED)
            by += 9.5

        # Bottom location & status tag
        draw.text((tx0 + 5, ty1 - 12), loc, font=f_tag, fill=col)
        sw = draw.textlength(status, font=f_tag) + 6
        draw.rectangle([tx1 - 4 - sw, ty1 - 13, tx1 - 4, ty1 - 3], fill=col)
        draw.text((tx1 - 1 - sw, ty1 - 12), status, font=f_tag, fill="#FFFFFF")

    # 7. BOTTOM SPLIT (690..950)
    # LEFT: WHERE IT HAPPENED world map and region counts (x 12..594, y 692..946)
    draw.text((12, 693), "WHERE IT HAPPENED (PINS 1-17)", font=f_sec_hdr, fill=NAVY)
    map_count_label = "47 STORIES · 7 REGIONS"
    map_count_label_w = draw.textlength(map_count_label, font=f_tag)
    draw.text((594 - map_count_label_w, 695), map_count_label, font=f_tag, fill=NAVY)
    map_box = (12, 730, 594, 946)
    draw.rectangle(map_box, fill=MAP_SEA, outline=MAP_BORDER, width=1)
    # Faint graticule
    for lon in range(-150, 180, 30):
        gx, _ = proj_map(lon, 0, map_box)
        draw.line([(gx, map_box[1]), (gx, map_box[3])], fill=MAP_GRID, width=1)
    for lat in range(-40, 80, 20):
        _, gy = proj_map(0, lat, map_box)
        draw.line([(map_box[0], gy), (map_box[2], gy)], fill=MAP_GRID, width=1)
    # Continents
    for poly in CONTINENTS:
        pts = [proj_map(lon, lat, map_box) for lon, lat in poly]
        draw.polygon(pts, fill=MAP_LAND, outline=MAP_COAST)

    # Numbered pins 1-17
    pins = [
        (1, -75.0, 40.0, "Americas"),
        (2, 4.4, 50.8, "Europe"),
        (3, 34.5, 31.5, "Middle East"),
        (4, 56.5, 26.5, "Middle East"),
        (5, 100.5, 13.8, "Asia"),
        (6, 36.2, 50.0, "Europe"),
        (7, 116.4, 39.9, "Asia"),
        (8, -0.1, 51.5, "Europe"),
        (9, 34.0, 15.5, "Africa"),
        (10, 29.0, 1.5, "Africa"),
        (11, 106.8, -6.6, "Asia"),
        (12, -47.9, -15.8, "Americas"),
        (13, 145.0, -37.8, "Oceania"),
        (14, 151.2, -33.9, "Oceania"),
        (15, 127.0, 37.5, "Asia"),
        (16, -3.5, 52.5, "Europe"),
        (17, 6.1, 46.2, "Global"),
    ]
    # Tiny deterministic display nudges ONLY in pixel space where pins < 12px apart so digits don't collide
    pixel_nudges = {
        # Separate nearby Europe and East Asia pins so the larger markers stay legible.
        16: (-17, 14),
        8: (-12, -13),
        2: (12, -14),
        17: (15, 14),
        7: (-8, -5),
        15: (8, 5),
        13: (-5, 3),
        14: (6, -3),
    }
    for num, lon, lat, reg in pins:
        px, py = proj_map(lon, lat, map_box)
        anchor = (px, py)
        dx, dy = pixel_nudges.get(num, (0, 0))
        px += dx
        py += dy
        if dx or dy:
            draw.line([anchor, (px, py)], fill="#576777", width=1)
        r = 10
        draw.ellipse([px - r - 1, py - r - 1, px + r + 1, py + r + 1], fill="#FFFFFF")
        draw.ellipse([px - r, py - r, px + r, py + r], fill=REGION_COLORS[reg])
        s_num = str(num)
        nw = draw.textlength(s_num, font=f_map_dot)
        draw.text((px - nw / 2, py - 5.5), s_num, font=f_map_dot, fill="#FFFFFF")

    # Small Europe zoom inset in empty South Pacific (x 18..134, y 842..940) for crystal phone readability
    inset = (18, 842, 134, 940)
    draw.rectangle(inset, fill=MAP_SEA, outline=MAP_BORDER, width=1)
    draw.rectangle([inset[0], inset[1], inset[2], inset[1] + 13], fill=NAVY)
    draw.text((inset[0] + 4, inset[1] + 2), "EUROPE DETAIL", font=f_tag, fill="#FFFFFF")
    eur_box = (inset[0], inset[1] + 13, inset[2], inset[3])
    for poly in CONTINENTS[3:5]:
        epts = [
            (
                int(eur_box[0] + (lon + 10) / 22 * (eur_box[2] - eur_box[0])),
                int(eur_box[1] + (59 - lat) / 16 * (eur_box[3] - eur_box[1])),
            )
            for lon, lat in poly
        ]
        draw.polygon(epts, fill=MAP_LAND, outline=MAP_COAST)
    for num, lon, lat, reg in [(16, -3.5, 52.5, "Europe"), (8, -0.1, 51.5, "Europe"), (2, 4.4, 50.8, "Europe"), (17, 6.1, 46.2, "Global")]:
        ex = int(eur_box[0] + (lon + 10) / 22 * (eur_box[2] - eur_box[0]))
        ey = int(eur_box[1] + (59 - lat) / 16 * (eur_box[3] - eur_box[1]))
        if num == 8:
            ex += 3
            ey += 2
        if num == 16:
            ex -= 4
            ey -= 2
        r = 6
        draw.ellipse([ex - r - 1, ey - r - 1, ex + r + 1, ey + r + 1], fill="#FFFFFF")
        draw.ellipse([ex - r, ey - r, ex + r, ey + r], fill=REGION_COLORS[reg])
        nw = draw.textlength(str(num), font=f_dot)
        draw.text((ex - nw / 2, ey - 4.5), str(num), font=f_dot, fill="#FFFFFF")

    # RIGHT: ALSO ON 26 NOVEMBER (x 604..1016, y 692..946)
    draw.text((604, 693), "ALSO ON 26 NOVEMBER", font=f_sec_hdr, fill=NAVY)
    draw.line([(604, 707), (1014, 707)], fill=NAVY, width=1)
    also_items = [
        ("Americas", "1. AAA: 81.5M US travelers; streak ends."),
        ("Americas", "2. NFL tripleheader preview (after cutoff)."),
        ("Americas", "3. US stock & bond markets closed."),
        ("Americas", "4. American waives fees at 9 NE airports."),
        ("Asia", "5. Asia up: Nikkei +0.9%, Taiex +2.5%."),
        ("Global", "6. Gold $3,601; BTC $60.8k; Brent $95."),
        ("Americas", "7. NFL Wed: Rams beat Packers 26-13."),
        ("Asia", "8. India marks 77th Constitution Day."),
        ("Asia", "9. Indonesia names PT BSJ in AML probe."),
        ("Asia", "10. BMKG: heavy rain in 12 ID regions."),
        ("Global", "11. Gordon Ramsay to host Top Gear."),
        ("Global", "12. Libertadores: Palmeiras-Estudiantes."),
        ("Africa", "13. Amnesty urges Tigray shooting probe."),
        ("Africa", "14. Kenya targets 20,000 bpd oil output."),
        ("Americas", "15. FAA: 417k flights, 16-year high."),
        ("Americas", "16. NBC airs 2025 parade replay today."),
        ("Europe", "17. Ukraine: 167 battles; 2,319 RU losses."),
        ("Africa", "18. Sudan rejects Ethiopia peace talks."),
        ("Asia", "19. China extends rare-earth curb pause."),
        ("Europe", "20. EU summit: no deal expected today."),
        ("Americas", "21. Macy's: 1st weather delay in 100 yrs."),
        ("Americas", "22. US outages hit 260k-440k customers."),
        ("Middle East", "23. Gaza cumulative toll hits 74,746+."),
        ("Africa", "24. Congo Ebola: 5,904 dead of 12,021."),
        ("Asia", "25. Bangchak: 120k bpd refinery all shut."),
        ("Americas", "26. Brazil food +1.51%; tomatoes +38.9%."),
        ("Oceania", "27. Sinner: knee op; 3-month recovery."),
        ("Oceania", "28. Virgin offered 17-28.9% 3-yr pay rise."),
        ("Asia", "29. Bank of Korea's 3rd rate hike of 2026."),
        ("Global", "30. Chess: 1-1; Game 3 starts at cutoff."),
    ]
    story_region_counts = Counter(ld["region"] for ld in leads)
    story_region_counts.update(tile[1] for tile in tiles)
    story_region_counts.update(reg for reg, _ in also_items)
    story_total = len(leads) + len(tiles) + len(also_items)
    expected_region_counts = {
        "Americas": 12,
        "Europe": 6,
        "Middle East": 3,
        "Asia": 11,
        "Africa": 6,
        "Oceania": 4,
        "Global": 5,
    }
    if story_total != 47 or story_region_counts != expected_region_counts:
        raise ValueError("Story total or regional breakdown does not match the verified data.")

    strip_box = (12, 710, 594, 727)
    draw.rectangle(strip_box, fill="#F1ECE0", outline=CARD_BORDER, width=1)
    segment_w = (strip_box[2] - strip_box[0]) / len(REGION_ORDER)
    for i, reg in enumerate(REGION_ORDER):
        sx0 = strip_box[0] + i * segment_w
        sx1 = strip_box[0] + (i + 1) * segment_w
        if i:
            draw.line([(int(sx0), strip_box[1] + 2), (int(sx0), strip_box[3] - 2)], fill=CARD_BORDER, width=1)
        label = fit_single_line(draw, f"{reg.upper()} {story_region_counts[reg]}", f_tag, segment_w - 4)
        label_w = draw.textlength(label, font=f_tag)
        draw.text(((sx0 + sx1 - label_w) / 2, 714), label, font=f_tag, fill=REGION_COLORS[reg])

    col1_x, col2_x = 604, 812
    col_max_w = 202
    for idx_a, (_, txt) in enumerate(also_items):
        ax = col1_x if idx_a < 15 else col2_x
        ay = 711 + (idx_a % 15) * 15.5
        clean = fit_single_line(draw, txt, f_also, col_max_w)
        draw.text((ax, int(ay)), clean, font=f_also, fill=TEXT_DARK)

    # 8. FOOTER (950..1024)
    draw.rectangle([12, 952, W - 12, 984], fill="#ECE5D4", outline="#BFB49B", width=1)
    dc1 = "LEFT OUT — FIRST REPORTED 25 NOV: Macy's postponement announced; US tariff plan for 14 partners; FCC approves 1M SpaceX satellites;"
    dc2 = "AI selloff; Cairo fire, 31 killed. Houthi claim on Ras Tanura refinery also 25 Nov."
    draw.text((18, 955), fit_single_line(draw, dc1, f_footer, W - 36), font=f_footer, fill=TEXT_DARK)
    draw.text((18, 969), fit_single_line(draw, dc2, f_footer, W - 36), font=f_footer, fill=TEXT_DARK)

    src_line = "Sources: Reuters, AP, AFP, BBC, Al Jazeera, Xinhua, IBGE, FIDE, Tennis Australia, Bank of Korea."
    draw.text((12, 988), src_line, font=f_footer_sm, fill=TEXT_MUTED)

    draw.rectangle([0, 1003, W, H], fill=NAVY)
    cut_line = "WIRES READ UP TO 22:00 WITA, 26 NOV 2026 (14:00 UTC) — EVENING EDITION  •  US MARKETS CLOSED (THANKSGIVING)"
    cw = draw.textlength(cut_line, font=f_footer_b)
    draw.text(((W - cw) / 2, 1008), cut_line, font=f_footer_b, fill=GOLD)

    img.save(OUT_PATH, format="PNG", optimize=True)


if __name__ == "__main__":
    render()
