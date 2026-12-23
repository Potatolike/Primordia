#!/usr/bin/env python3
"""Primordia v4.0 — 5× A4-Heimdruckbögen (3×3, echte 63×88 mm @ 300 dpi) -> druck/heimdruck/."""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import CHARACTERS, GAME_META, GUARDIANS, PATHS, RESOURCES, resolve_font, resolve_serif_font
from scripts.design_tokens import CARD_H, CARD_W, MUTED, OLIVE

SHEET_W, SHEET_H = 2480, 3508
COLS, ROWS, GAP = 3, 3, 24
X0 = (SHEET_W - (COLS * CARD_W + (COLS - 1) * GAP)) // 2
Y0 = (SHEET_H - (ROWS * CARD_H + (ROWS - 1) * GAP)) // 2 + 24


def crop_marks(draw: ImageDraw.ImageDraw, count: int) -> None:
    clr, L, off = (60, 65, 55), 22, 6
    for i in range(count):
        r, c = divmod(i, COLS)
        x, y = X0 + c * (CARD_W + GAP), Y0 + r * (CARD_H + GAP)
        for px, py, dx, dy in [
            (x, y, -1, -1), (x + CARD_W, y, 1, -1),
            (x, y + CARD_H, -1, 1), (x + CARD_W, y + CARD_H, 1, 1),
        ]:
            draw.line([(px + dx * off, py), (px + dx * (off + L), py)], fill=clr, width=2)
            draw.line([(px, py + dy * off), (px, py + dy * (off + L))], fill=clr, width=2)


def main() -> None:
    out_dir = PATHS["print_home"]
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("Primordia_Sheet_*.png"):
        old.unlink()

    paths = [PATHS["cards_out"] / f"{it['file_slug']}.png" for it in (*CHARACTERS, *GUARDIANS, *RESOURCES)]
    per = COLS * ROWS
    total = math.ceil(len(paths) / per)
    for s in range(total):
        batch = paths[s * per : (s + 1) * per]
        sheet = Image.new("RGB", (SHEET_W, SHEET_H), (255, 255, 255))
        d = ImageDraw.Draw(sheet)
        d.text((X0, 36), f"PRIMORDIA v{GAME_META['version']} — Karten-Druckbogen {s+1}/{total}", font=resolve_serif_font("bold", 30), fill=OLIVE)
        d.text((X0, 74), "A4 @ 300 dpi · Kartenmaß 63×88 mm · Bitte in 100 % Originalgröße drucken", font=resolve_font("regular", 20), fill=MUTED)
        for i, p in enumerate(batch):
            r, c = divmod(i, COLS)
            im = Image.open(p).convert("RGB")
            if im.size != (CARD_W, CARD_H):
                im = im.resize((CARD_W, CARD_H), Image.Resampling.LANCZOS)
            sheet.paste(im, (X0 + c * (CARD_W + GAP), Y0 + r * (CARD_H + GAP)))
        crop_marks(d, len(batch))
        out = out_dir / f"Primordia_Sheet_{s+1:02d}.png"
        sheet.save(out, dpi=(300, 300))
        print(f"  OK {out.name} ({len(batch)} Karten)")


if __name__ == "__main__":
    main()
