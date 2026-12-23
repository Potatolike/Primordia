#!/usr/bin/env python3
"""Primordia v4.0 — CMYK-TIFFs (40) & A3-Impositionsbögen (3×4 = 12/Bogen, 0 Schnittverlust) -> druck/druckerei/."""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import GAME_META, PATHS

A3_W, A3_H = 3508, 4961
CARD_W, CARD_H = GAME_META["final_w_300"], GAME_META["final_h_300"]  # 816 × 1112
COLS, ROWS, GAP = 3, 4, 12
PER_SHEET = COLS * ROWS
MARGIN_X = (A3_W - (COLS * CARD_W + (COLS - 1) * GAP)) // 2
MARGIN_Y = (A3_H - (ROWS * CARD_H + (ROWS - 1) * GAP)) // 2


def main() -> None:
    PATHS["pod_cmyk"].mkdir(parents=True, exist_ok=True)
    PATHS["pod_a3"].mkdir(parents=True, exist_ok=True)
    for d in (PATHS["pod_cmyk"], PATHS["pod_a3"]):
        for old in d.glob("*.tif"):
            old.unlink()

    pngs = sorted(PATHS["cards_bleed"].glob("*.png"))
    for fp in pngs:
        im = Image.open(fp).convert("RGBA")
        rgb = Image.new("RGB", im.size, (255, 255, 255))
        rgb.paste(im, mask=im.split()[3])
        rgb.convert("CMYK").save(PATHS["pod_cmyk"] / f"{fp.stem}.tif", format="TIFF", compression="tiff_deflate", dpi=(300, 300))
    print(f"CMYK-TIFFs erstellt: {len(pngs)} -> {PATHS['pod_cmyk']}")

    fronts = sorted(p for p in PATHS["pod_cmyk"].glob("*.tif") if "BACK" not in p.stem)
    n_sheets = math.ceil(len(fronts) / PER_SHEET)
    for s in range(n_sheets):
        batch = fronts[s * PER_SHEET : (s + 1) * PER_SHEET]
        sheet = Image.new("CMYK", (A3_W, A3_H), (0, 0, 0, 0))
        for i, cp in enumerate(batch):
            r, c = divmod(i, COLS)
            sheet.paste(Image.open(cp), (MARGIN_X + c * (CARD_W + GAP), MARGIN_Y + r * (CARD_H + GAP)))
        out = PATHS["pod_a3"] / f"front_sheet_{s+1:02d}.tif"
        sheet.save(out, format="TIFF", compression="tiff_deflate", dpi=(300, 300))
        print(f"  OK {out.name} ({len(batch)} Karten)")

    back = PATHS["pod_cmyk"] / "PRM-BACK-Character.tif"
    if back.exists():
        bim = Image.open(back)
        sheet = Image.new("CMYK", (A3_W, A3_H), (0, 0, 0, 0))
        for r in range(ROWS):
            for c in range(COLS):
                sheet.paste(bim, (MARGIN_X + c * (CARD_W + GAP), MARGIN_Y + r * (CARD_H + GAP)))
        sheet.save(PATHS["pod_a3"] / "back_sheet.tif", format="TIFF", compression="tiff_deflate", dpi=(300, 300))
        print("  OK back_sheet.tif (12× Character-Rückseite)")


if __name__ == "__main__":
    main()
