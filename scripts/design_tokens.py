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
DAMAGE_BLACK = (24, 20, 22)       # #181416 Geschwärztes Schadens-Emblem
GOLD = (212, 166, 52)             # #D4A634 Rare & Evolutions-Stern
EVO_BLUE = (24, 114, 178)         # #1872B2 Einheitlicher EK-DNA-Ring
INK = (31, 36, 27)                # #1F241B Fließtext
MUTED = (94, 100, 86)             # #5E6456 Nebentext
LINE_LIGHT = (206, 198, 178)      # Dezente Trennlinie

FACTION_HEX = {
    "Pilze": (152, 88, 38),       # Warmes Kastanienbraun
    "Pflanzen": (34, 132, 58),    # Frisches Smaragdgrün
    "Bakterien": (26, 102, 182),  # Kräftiges Kobaltblau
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


def load_ek_inner_icon(size: int) -> Image.Image:
    """Lädt das innere DNA-Medaillon von EK.png ohne die beiden eingebrannten Außenringe."""
    im = Image.open(PATHS["icons_art"] / "EK.png").convert("RGBA")
    cropped = im.crop((76, 79, 436, 439))
    fitted = cropped.resize((size, size), Image.Resampling.LANCZOS)
    ss = 2
    mask = Image.new("L", (size * ss, size * ss), 0)
    ImageDraw.Draw(mask).ellipse([(0, 0), (size * ss - 1, size * ss - 1)], fill=255)
    mask = mask.resize((size, size), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(fitted, (0, 0), mask)
    return out


def load_damage_icon(size: int) -> Image.Image:
    """Geschwärzte Variante des HP-Blutkörperchens für Schadensmarkierungen."""
    im = Image.open(PATHS["icons_art"] / "HP.png").convert("RGB")
    rgb = ImageOps.fit(im, (size, size), method=Image.Resampling.LANCZOS)
    rgb = ImageEnhance.Color(rgb).enhance(0.22)
    rgb = ImageEnhance.Brightness(rgb).enhance(0.42)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.55)
    ss = 2
    mask = Image.new("L", (size * ss, size * ss), 0)
    ImageDraw.Draw(mask).ellipse([(0, 0), (size * ss - 1, size * ss - 1)], fill=255)
    mask = mask.resize((size, size), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(rgb, (0, 0), mask)
    return out


def draw_evo_emblem(
    img: Image.Image,
    cx: int,
    cy: int,
    r: int,
    ring_w: int | None = None,
    white_w: int | None = None,
) -> Image.Image:
    """Einheitliches Evolutionsemblem mit genau einem 2x-AA Außenring."""
    if ring_w is None:
        ring_w = max(4, round(r * 0.13))
    if white_w is None:
        white_w = max(2, round(r * 0.065))
    outline = (*WHITE, 248) if white_w > 0 else None
    img = draw_aa_circle_ring(img, cx, cy, r, fill=(*EVO_BLUE, 255), outline=outline, width=white_w)
    inner_r = max(4, r - ring_w)
    inner_im = load_ek_inner_icon(inner_r * 2)
    img.paste(inner_im, (cx - inner_r, cy - inner_r), inner_im)
    return img


def paste_rounded(base: Image.Image, overlay_img: Image.Image, xy: Tuple[int, int], radius: int, corners=None) -> None:
    w, h = overlay_img.size
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    if corners is not None:
        md.rounded_rectangle([(0, 0), (w - 1, h - 1)], radius=radius, fill=255, corners=corners)
    else:
        md.rounded_rectangle([(0, 0), (w - 1, h - 1)], radius=radius, fill=255)
    base.paste(overlay_img, xy, mask)


def rounded_mask(w: int, h: int, radius: int, ss: int = 2) -> Image.Image:
    """Anti-aliased abgerundete Rechteck-Maske (2x Supersampling)."""
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle(
        [(0, 0), (w * ss - 1, h * ss - 1)], radius=radius * ss, fill=255
    )
    return m.resize((w, h), Image.Resampling.LANCZOS)


def apply_card_frame(
    img: Image.Image,
    border_color: Tuple[int, int, int],
    wall: int = 18,
    inner_r: int = 26,
    outer_r: int = 36,
    round_outer: bool = True,
) -> Image.Image:
    """Einheitlicher 18-px-Kartenrahmen mit 2x-AA gerundeten Innen- (r=26) & Außenecken (r=36)."""
    w, h = img.size
    inner_w, inner_h = w - 2 * wall, h - 2 * wall
    inner_m = rounded_mask(inner_w, inner_h, radius=inner_r, ss=2)
    full_m = Image.new("L", (w, h), 0)
    full_m.paste(inner_m, (wall, wall))
    framed = Image.new("RGBA", (w, h), (*border_color[:3], 255))
    framed.paste(img.convert("RGBA"), (0, 0), full_m)
    if round_outer:
        framed.putalpha(rounded_mask(w, h, radius=outer_r, ss=2))
    return framed


def draw_aa_circle_ring(
    img: Image.Image,
    cx: int,
    cy: int,
    r: int,
    fill,
    outline=None,
    width: int = 0,
    ss: int = 2,
) -> Image.Image:
    """Anti-aliased Kreisring (2x Supersampling) um Embleme & HP/Kosten-Kreise."""
    pad = width + 8
    size = (r + pad) * 2
    layer = Image.new("RGBA", (size * ss, size * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = (r + pad) * ss
    sr = r * ss
    d.ellipse([(c - sr, c - sr), (c + sr, c + sr)], fill=fill, outline=outline, width=width * ss)
    smooth = layer.resize((size, size), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(smooth, (cx - r - pad, cy - r - pad))
    return Image.alpha_composite(img, out)


def composite_rounded_rect(
    base: Image.Image,
    xy: Tuple[int, int, int, int],
    radius: int,
    fill=None,
    outline=None,
    width: int = 2,
    corners=None,
    ss: int = 2,
) -> Image.Image:
    """2x-supersampled abgerundetes Rechteck für glatte Kanten auf allen 35 Karten."""
    x1, y1, x2, y2 = xy
    if radius <= 0 and not outline:
        layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).rectangle(xy, fill=fill)
        return Image.alpha_composite(base, layer)
    pad = max(4, width + 2)
    bx1, by1 = max(0, x1 - pad), max(0, y1 - pad)
    bx2, by2 = min(base.width, x2 + pad), min(base.height, y2 + pad)
    bw, bh = bx2 - bx1, by2 - by1
    if bw <= 0 or bh <= 0:
        return base
    hi = Image.new("RGBA", (bw * ss, bh * ss), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hi)
    sxy = ((x1 - bx1) * ss, (y1 - by1) * ss, (x2 - bx1) * ss, (y2 - by1) * ss)
    if corners is not None:
        hd.rounded_rectangle(sxy, radius=radius * ss, fill=fill, outline=outline, width=width * ss, corners=corners)
    else:
        hd.rounded_rectangle(sxy, radius=radius * ss, fill=fill, outline=outline, width=width * ss)
    smooth = hi.resize((bw, bh), Image.Resampling.LANCZOS)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.paste(smooth, (bx1, by1))
    return Image.alpha_composite(base, layer)


def composite_glow_pill(
    base: Image.Image,
    xy: Tuple[int, int, int, int],
    radius: int,
    fill=(255, 255, 255, 248),
    glow=(33, 142, 200, 145),
    corners=(False, True, True, False),
    ss: int = 2,
) -> Image.Image:
    """Signature Dextrous-Namensbanner: 2x-AA weiß, rechts abgerundet, dezenter Cyan-Glow."""
    x1, y1, x2, y2 = xy
    pad = 10
    bx1, by1 = max(0, x1 - pad), max(0, y1 - pad)
    bx2, by2 = min(base.width, x2 + pad), min(base.height, y2 + pad)
    bw, bh = bx2 - bx1, by2 - by1
    hi = Image.new("RGBA", (bw * ss, bh * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(hi)
    gxy = ((x1 - 2 - bx1) * ss, (y1 - 3 - by1) * ss, (x2 + 4 - bx1) * ss, (y2 + 4 - by1) * ss)
    pxy = ((x1 - bx1) * ss, (y1 - by1) * ss, (x2 - bx1) * ss, (y2 - by1) * ss)
    d.rounded_rectangle(gxy, radius=(radius + 2) * ss, fill=(*glow[:3], 105), corners=corners)
    d.rounded_rectangle(pxy, radius=radius * ss, fill=fill, outline=(*glow[:3], 245), width=4 * ss, corners=corners)
    smooth = hi.resize((bw, bh), Image.Resampling.LANCZOS)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.paste(smooth, (bx1, by1))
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
