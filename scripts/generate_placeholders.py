#!/usr/bin/env python3
"""
Primordia v4.0 — Generiert stilvolle Dextrous-Botanik-Platzhalter für fehlende Charakter-Illustrationen.
- Überschreibt NIEMALS vorhandene Artworks (außer mit --force).
- Alle 9 bereits fertigen Haeckel×Ghibli-Illustrationen + vorhandene Dateien bleiben unberührt.
- Safe-Zone (y = 290..800), damit im Karten-Crop (708×514, centering=(0.5, 0.45))
  nichts vom Kostenkreis, Cyan-Reiter oder HP-Herz verdeckt wird!
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import CHARACTERS, PATHS, resolve_font, resolve_serif_font

# Sanfte Aquarell-Tönung pro Fraktion auf warmem Pergament (#F6F2E8)
FACTION_TINT = {
    "Pilze":     {"bg": (244, 236, 222), "wash": (218, 184, 138), "ring": (122, 82, 42), "accent": (156, 106, 56)},
    "Pflanzen":  {"bg": (239, 244, 232), "wash": (176, 208, 166), "ring": (54, 110, 56), "accent": (89, 105, 24)},
    "Bakterien": {"bg": (235, 241, 246), "wash": (154, 194, 220), "ring": (34, 88, 138), "accent": (33, 142, 200)},
}

OLIVE = (89, 105, 24)
OLIVE_DARK = (47, 59, 12)
GOLD = (194, 152, 52)
INK = (34, 38, 28)
MUTED = (96, 100, 86)


def _draw_leaf_ornament(d: ImageDraw.ImageDraw, cx: int, cy: int, angle_deg: float, size: int, color) -> None:
    rad = math.radians(angle_deg)
    tip_x = cx + math.cos(rad) * size
    tip_y = cy + math.sin(rad) * size
    perp_x = -math.sin(rad) * (size * 0.34)
    perp_y = math.cos(rad) * (size * 0.34)
    mid_x = cx + math.cos(rad) * (size * 0.48)
    mid_y = cy + math.sin(rad) * (size * 0.48)
    pts = [(cx, cy), (mid_x + perp_x, mid_y + perp_y), (tip_x, tip_y), (mid_x - perp_x, mid_y - perp_y)]
    d.polygon(pts, fill=color)


def _circle_icon(path: Path, size: int) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    im = ImageOps.fit(im, (size, size), method=Image.Resampling.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([(0, 0), (size - 1, size - 1)], fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def make_placeholder(c: dict, size: int = 1024) -> Image.Image:
    fac = c["faction"]
    pal = FACTION_TINT[fac]
    img = Image.new("RGBA", (size, size), (*pal["bg"], 255))

    # Sanfter radialer Aquarell-Lichtschein in der Mitte (Haeckel-Buchseite)
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx, cy = size // 2, 505
    for step in range(28, 0, -1):
        frac = step / 28.0
        r = int(490 * frac)
        alpha = int(12 * (1.0 - frac * 0.65))
        gd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*pal["wash"], alpha))
    img = Image.alpha_composite(img, glow)

    # Feine botanische Konstruktionsringe & Dezente Eck-Ornaments
    orn = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    od = ImageDraw.Draw(orn)
    for r, w, a in [(365, 2, 65), (345, 1, 45), (210, 2, 55)]:
        od.ellipse((cx - r, 462 - r, cx + r, 462 + r), outline=(*pal["ring"], a), width=w)

    # Feine botanische Zweigstriche links/rechts vom Medaillon (rein vektoriell, keine Emojis)
    for side in (-1, 1):
        base_a = 0 if side == 1 else 180
        for da, dist, sz in [(-30, 165, 34), (0, 180, 40), (30, 165, 34)]:
            ang = math.radians(base_a + da)
            lx = int(cx + math.cos(ang) * dist)
            ly = int(462 + math.sin(ang) * dist)
            _draw_leaf_ornament(od, lx, ly, base_a + da, sz, (*pal["wash"], 130))

    # Zarte Punkte-Sprenkel (wie vergoldete Lichtmotes)
    for idx in range(24):
        ang = math.radians(idx * 15 + 7)
        dist = 240 + (idx % 3) * 58
        px = int(cx + math.cos(ang) * dist)
        py = int(462 + math.sin(ang) * dist)
        pr = 3 + (idx % 3) * 2
        od.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(*GOLD, 70 + (idx % 4) * 18))

    # Dünner Innenrahmen in der Safe-Zone (außerhalb der Karten-Badges)
    od.rounded_rectangle((70, 270, size - 70, 828), radius=28, outline=(*pal["ring"], 58), width=2)
    img = Image.alpha_composite(img, orn)

    # Zentrales Medaillon (Safe-Zone oben: y=344..580)
    mx, my, mr = 512, 462, 112
    d = ImageDraw.Draw(img)
    d.ellipse((mx - mr - 12, my - mr - 12, mx + mr + 12, my + mr + 12), fill=(250, 246, 236, 255), outline=(*GOLD, 235), width=5)
    d.ellipse((mx - mr - 4, my - mr - 4, mx + mr + 4, my + mr + 4), outline=(*pal["ring"], 210), width=3)

    icon_path = PATHS["icons_art"] / c["res_icon"]
    if icon_path.exists():
        ic = _circle_icon(icon_path, mr * 2 - 12)
        img.paste(ic, (mx - mr + 6, my - mr + 6), ic)

    # Feines Pergament-Schleier-Finish auf dem Icon, damit es klar als Platzhalter erkennbar bleibt
    tint = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(tint).ellipse((mx - mr + 6, my - mr + 6, mx + mr - 6, my + mr - 6), fill=(*pal["bg"], 42))
    img = Image.alpha_composite(img, tint)

    d = ImageDraw.Draw(img)
    # Name (Cambria Bold, auto-skaliert)
    name = c["name"]
    nf = resolve_serif_font("bold", 54)
    while (d.textbbox((0, 0), name, font=nf)[2] - d.textbbox((0, 0), name, font=nf)[0]) > 810 and nf.size > 32:
        nf = resolve_serif_font("bold", nf.size - 2)
    d.text((512, 632), name, font=nf, fill=OLIVE_DARK, anchor="mm")

    # Wissenschaftlicher Name (Cambria Italic)
    sf = resolve_serif_font("italic", 30)
    sci = c["scientific_name"]
    while (d.textbbox((0, 0), sci, font=sf)[2] - d.textbbox((0, 0), sci, font=sf)[0]) > 780 and sf.size > 20:
        sf = resolve_serif_font("italic", sf.size - 1)
    d.text((512, 686), sci, font=sf, fill=MUTED, anchor="mm")

    # Stilvolle Platzhalter-Plakette unten in der Safe-Zone (y=738..792)
    pill_txt = f"PLATZHALTER  ·  {c['code']}  ·  ILLUSTRATION FOLGT"
    pf = resolve_font("bold", 20)
    pw = max(500, d.textbbox((0, 0), pill_txt, font=pf)[2] + 58)
    px0, px1 = 512 - pw // 2, 512 + pw // 2
    d.rounded_rectangle((px0, 738, px1, 792), radius=27, fill=(252, 249, 240, 240), outline=(*pal["ring"], 220), width=3)
    d.text((512, 765), pill_txt, font=pf, fill=pal["ring"], anchor="mm")

    return img.convert("RGB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="Überschreibe auch vorhandene Bilder (nur mit Vorsicht!)")
    args = ap.parse_args()

    PATHS["characters_art"].mkdir(parents=True, exist_ok=True)
    kept, created = 0, 0
    for c in CHARACTERS:
        dst = PATHS["characters_art"] / c["art_file"]
        if dst.exists() and not args.force:
            kept += 1
            continue
        make_placeholder(c).save(dst, "PNG")
        created += 1
        print(f"  [PLATZHALTER] {c['code']} {c['name']:<26} -> {dst.name}")
    print(f"Fertig: {kept} vorhandene Illustrationen erhalten, {created} Platzhalter erstellt (Gesamt: {kept + created}/30).")


if __name__ == "__main__":
    main()
