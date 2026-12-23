#!/usr/bin/env python3
"""
Primordia v4.0 — Gemeinsames Design-System (Dextrous-Botanik-Stil).
Einheitliche Farben, Schriften (Cambria + Noto Sans), Vektor-Icons, Cover-Crops,
Alpha-Compositing und gespiegelter 3-mm-Beschnitt für alle grafischen Generatoren.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import (
    FACTION_COLORS,
    GAME_META,
    PATHS,
    resolve_font,
    resolve_serif_font,
)

# ── Dextrous-Botanik-Farbpalette ─────────────────────────────────────────────
OLIVE = (89, 105, 24)             # #596918 Primärfarbe
OLIVE_LIGHT = (142, 162, 62)      # #8EA23E
OLIVE_DARK = (46, 55, 13)         # #2E370D
OLIVE_GLASS = (89, 105, 24, 214)  # Halbtransparente Textzone (wie Dextrous 0.7–0.84)
OLIVE_DEEP = (46, 55, 13, 224)    # Kontrastreiches Panel

PARCHMENT = (246, 242, 232)       # #F6F2E8 Warmes Papier
PARCHMENT_DARK = (232, 225, 206)  # #E8E1CE Abgesetzte Box
WHITE = (255, 255, 255)           # #FFFFFF Hüter-Rahmen & Namensbanner
BLACK = (0, 0, 0)                 # #000000 Charakter-Rahmen
CYAN = (33, 142, 200)             # #218EC8 Soforteffekt, Evo-Akzente, Banner-Glow
CYAN_SOFT = (33, 142, 200, 145)
CRIMSON = (193, 2, 12)            # #C1020C HP-Herz
GOLD = (212, 166, 52)             # #D4A634 Rare & Evolutions-Stern
INK = (31, 36, 27)                # #1F241B Fließtext
MUTED = (94, 100, 86)             # #5E6456 Nebentext
LINE_LIGHT = (206, 198, 178)      # Dezente Trennlinie

FACTION_HEX = {
    "Pilze": (122, 78, 45),
    "Pflanzen": (45, 110, 53),
    "Bakterien": (28, 92, 158),
    "Alle": OLIVE,
}
FACTION_ACCENT = {
    "Pilze": (198, 139, 89),
    "Pflanzen": (107, 180, 111),
    "Bakterien": (96, 169, 232),
    "Alle": CYAN,
}

# ── Kartengeometrie (63 × 88 mm @ 300 dpi) ───────────────────────────────────
CARD_W = GAME_META["card_w_300"]      # 744
CARD_H = GAME_META["card_h_300"]      # 1040
BLEED = GAME_META["bleed_px"]         # 36
FINAL_W = GAME_META["final_w_300"]    # 816
FINAL_H = GAME_META["final_h_300"]    # 1112
THUMB_W, THUMB_H = 320, 448


# ── Bild-Helper ──────────────────────────────────────────────────────────────
def load_cover(path: Path, w: int, h: int, brightness: float = 1.0, centering=(0.5, 0.5)) -> Image.Image:
    im = Image.open(path).convert("RGB")
    fitted = ImageOps.fit(im, (w, h), method=Image.Resampling.LANCZOS, centering=centering)
    if brightness != 1.0:
        fitted = ImageEnhance.Brightness(fitted).enhance(brightness)
    return fitted.convert("RGBA")


def load_circle_icon(path: Path, size: int) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    fitted = ImageOps.fit(im, (size, size), method=Image.Resampling.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([(0, 0), (size - 1, size - 1)], fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(fitted, (0, 0), mask)
    return out


def paste_rounded(base: Image.Image, overlay_img: Image.Image, xy: Tuple[int, int], radius: int, corners=None) -> None:
    w, h = overlay_img.size
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    if corners is not None:
        md.rounded_rectangle([(0, 0), (w - 1, h - 1)], radius=radius, fill=255, corners=corners)
    else:
        md.rounded_rectangle([(0, 0), (w - 1, h - 1)], radius=radius, fill=255)
    base.paste(overlay_img, xy, mask)


def composite_rounded_rect(
    base: Image.Image,
    xy: Tuple[int, int, int, int],
    radius: int,
    fill=None,
    outline=None,
    width: int = 2,
    corners=None,
) -> Image.Image:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if corners is not None:
        d.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width, corners=corners)
    else:
        d.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)
    return Image.alpha_composite(base, layer)


def composite_glow_pill(
    base: Image.Image,
    xy: Tuple[int, int, int, int],
    radius: int,
    fill=(255, 255, 255, 248),
    glow=(33, 142, 200, 145),
    corners=(False, True, True, False),
) -> Image.Image:
    """Signature Dextrous-Namensbanner: weiß, rechts abgerundet, dezenter Cyan-Glow."""
    x1, y1, x2, y2 = xy
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((x1 - 2, y1 - 3, x2 + 4, y2 + 4), radius=radius + 2, fill=(*glow[:3], 85), corners=corners)
    d.rounded_rectangle((x1, y1, x2, y2), radius=radius, fill=fill, outline=(*glow[:3], 220), width=3, corners=corners)
    return Image.alpha_composite(base, layer)


def add_bleed_mirror(card_rgba: Image.Image, bleed: int = BLEED) -> Image.Image:
    rgb = card_rgba.convert("RGB")
    w, h = rgb.size
    out = Image.new("RGB", (w + 2 * bleed, h + 2 * bleed))
    out.paste(rgb, (bleed, bleed))
    top = ImageOps.flip(rgb.crop((0, 0, w, bleed)))
    bot = ImageOps.flip(rgb.crop((0, h - bleed, w, h)))
    out.paste(top, (bleed, 0))
    out.paste(bot, (bleed, h + bleed))
    left = ImageOps.mirror(out.crop((bleed, 0, 2 * bleed, h + 2 * bleed)))
    right = ImageOps.mirror(out.crop((w, 0, w + bleed, h + 2 * bleed)))
    out.paste(left, (0, 0))
    out.paste(right, (w + bleed, 0))
    return out


# ── Text-Helper ──────────────────────────────────────────────────────────────
def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font, max_w: int) -> List[str]:
    lines: List[str] = []
    for para in text.split("\n"):
        if not para.strip():
            lines.append("")
            continue
        cur = ""
        for word in para.split():
            cand = f"{cur} {word}" if cur else word
            bbox = draw.textbbox((0, 0), cand, font=font)
            if bbox[2] - bbox[0] <= max_w:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def fit_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font_fn,
    weight: str,
    start_size: int,
    min_size: int,
    max_w: int,
    max_h: int,
    line_mult: float = 1.22,
):
    for sz in range(start_size, min_size - 1, -1):
        font = font_fn(weight, sz)
        lines = wrap_lines(draw, text, font, max_w)
        lh = int(sz * line_mult)
        if len(lines) * lh <= max_h:
            return font, lines, lh
    font = font_fn(weight, min_size)
    return font, wrap_lines(draw, text, font, max_w), int(min_size * line_mult)


# ── Vektor-Icons (0 % Emoji-Abhängigkeit) ────────────────────────────────────
def draw_heart(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, fill=(*CRIMSON, 255), outline=(255, 255, 255, 245), width: int = 4) -> None:
    pts = []
    for i in range(44):
        t = 2 * math.pi * i / 44
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 17.5, cy + y * size / 17.5))
    draw.polygon(pts, fill=fill, outline=outline, width=width)


def draw_lightning(draw: ImageDraw.ImageDraw, cx: float, cy: float, h: float, fill=(255, 255, 255, 255)) -> None:
    w = h * 0.56
    pts = [
        (cx + w * 0.12, cy - h * 0.48),
        (cx - w * 0.44, cy + h * 0.05),
        (cx - w * 0.02, cy + h * 0.05),
        (cx - w * 0.16, cy + h * 0.48),
        (cx + w * 0.44, cy - h * 0.07),
        (cx + w * 0.04, cy - h * 0.07),
    ]
    draw.polygon(pts, fill=fill)


def draw_star(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_outer: float, fill=(255, 214, 72, 255), outline=None) -> None:
    r_inner = r_outer * 0.44
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=fill, outline=outline)


def draw_diamond(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill, outline=None) -> None:
    draw.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=fill, outline=outline)


def draw_spore_icon(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill=(246, 232, 210, 255)) -> None:
    """Kleines Pilz-/Sporen-Symbol (für Marker & Legende)."""
    draw.ellipse((cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45), fill=fill)
    for ang_deg in range(0, 360, 60):
        ang = math.radians(ang_deg)
        sx, sy = cx + math.cos(ang) * r * 0.78, cy + math.sin(ang) * r * 0.78
        draw.ellipse((sx - r * 0.18, sy - r * 0.18, sx + r * 0.18, sy + r * 0.18), fill=fill)


def draw_shield_icon(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill=(240, 255, 240, 255)) -> None:
    pts = [
        (cx, cy - r * 0.9),
        (cx + r * 0.76, cy - r * 0.55),
        (cx + r * 0.62, cy + r * 0.25),
        (cx, cy + r * 0.95),
        (cx - r * 0.62, cy + r * 0.25),
        (cx - r * 0.76, cy - r * 0.55),
    ]
    draw.polygon(pts, fill=fill)


def draw_bio_icon(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill=(235, 246, 255, 255)) -> None:
    """Kleines Bakterien-/Infektions-Symbol."""
    draw.ellipse((cx - r * 0.52, cy - r * 0.52, cx + r * 0.52, cy + r * 0.52), outline=fill, width=max(2, int(r * 0.16)))
    for ang_deg in range(0, 360, 45):
        ang = math.radians(ang_deg)
        x1, y1 = cx + math.cos(ang) * r * 0.52, cy + math.sin(ang) * r * 0.52
        x2, y2 = cx + math.cos(ang) * r * 0.92, cy + math.sin(ang) * r * 0.92
        draw.line([(x1, y1), (x2, y2)], fill=fill, width=max(2, int(r * 0.12)))
        draw.ellipse((x2 - r * 0.11, y2 - r * 0.11, x2 + r * 0.11, y2 + r * 0.11), fill=fill)


def draw_droplet_icon(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill=(230, 255, 248, 255)) -> None:
    pts = [
        (cx, cy - r * 0.95),
        (cx + r * 0.68, cy + r * 0.18),
        (cx + r * 0.45, cy + r * 0.78),
        (cx, cy + r * 0.95),
        (cx - r * 0.45, cy + r * 0.78),
        (cx - r * 0.68, cy + r * 0.18),
    ]
    draw.polygon(pts, fill=fill)


def draw_pause_icon(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill=(248, 238, 255, 255)) -> None:
    bw = r * 0.28
    bh = r * 0.72
    draw.rounded_rectangle((cx - r * 0.48, cy - bh, cx - r * 0.48 + bw, cy + bh), radius=4, fill=fill)
    draw.rounded_rectangle((cx + r * 0.48 - bw, cy - bh, cx + r * 0.48, cy + bh), radius=4, fill=fill)
