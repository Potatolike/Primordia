#!/usr/bin/env python3
"""Primordia v7.1 — Verpackungs-Generator (Dextrous-Botanik-Stil) -> druck/druckerei/verpackung/."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import GAME_META, GUARDIANS, PATHS, resolve_font, resolve_serif_font
from scripts.design_tokens import CYAN, FACTION_HEX, GOLD, INK, OLIVE, OLIVE_DARK, PARCHMENT, WHITE

BW, BH = 1063, 1488
DW, DH = 3544, 2362


def barcode(d, cx, y, w=360, h=124, label="EAN-13 PLATZHALTER"):
    d.rectangle([cx - w // 2, y, cx + w // 2, y + h], fill=WHITE, outline=(40, 40, 40), width=2)
    ws = [4, 8, 4, 12, 4, 6, 10, 4, 8, 4, 12, 6, 4, 8, 6, 4, 10, 4, 6, 8, 4, 8]
    bx = cx - (sum(ws) + (len(ws) - 1) * 3) // 2
    for bw in ws:
        d.rectangle([bx, y + 16, bx + bw, y + h - 28], fill=(0, 0, 0))
        bx += bw + 3
    d.text((cx, y + h - 14), label, font=resolve_font("regular", 16), fill=(0, 0, 0), anchor="mm")


def make_front() -> Image.Image:
    bp = PATHS["backgrounds_art"] / "bg.webp"
    if bp.exists():
        tex = ImageOps.fit(Image.open(bp).convert("RGB"), (BW, BH), Image.Resampling.LANCZOS)
        img = Image.alpha_composite(tex.convert("RGBA"), Image.new("RGBA", (BW, BH), (*OLIVE_DARK, 165))).convert("RGB")
    else:
        img = Image.new("RGB", (BW, BH), OLIVE_DARK)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, BW, 86], fill=OLIVE); d.rectangle([0, 86, BW, 94], fill=CYAN)
    d.rectangle([0, BH - 86, BW, BH], fill=OLIVE); d.rectangle([0, BH - 94, BW, BH - 86], fill=CYAN)
    d.text((BW // 2, 43), f"SET v{GAME_META['version']}  ·  {GAME_META['card_count_total']} KARTEN", font=resolve_font("bold", 26), fill=WHITE, anchor="mm")
    d.text((BW // 2, 198), "PRIMORDIA", font=resolve_serif_font("bold", 126), fill=WHITE, anchor="mm")
    d.text((BW // 2, 282), "Das Evolutions-Kartenspiel", font=resolve_serif_font("italic", 39), fill=(248, 224, 132), anchor="mm")

    pw, ph, gp = 286, 460, 26
    x0 = (BW - (3 * pw + 2 * gp)) // 2
    for i, g in enumerate(GUARDIANS[:3]):
        gx = x0 + i * (pw + gp)
        d.rounded_rectangle([gx - 5, 363, gx + pw + 5, 368 + ph + 5], radius=18, fill=WHITE, outline=FACTION_HEX[g["faction"]], width=4)
        ap = PATHS["guardian_art"] / g["art_file"]
        if ap.exists():
            art = ImageOps.fit(Image.open(ap).convert("RGB"), (pw, ph - 52), Image.Resampling.LANCZOS, centering=(0.5, 0.2))
            mk = Image.new("L", art.size, 0)
            ImageDraw.Draw(mk).rounded_rectangle([0, 0, art.width - 1, art.height - 1], radius=14, fill=255)
            img.paste(art, (gx, 368), mk)
            d = ImageDraw.Draw(img)
        d.text((gx + pw // 2, 368 + ph - 26), g["faction"].upper(), font=resolve_serif_font("bold", 22), fill=FACTION_HEX[g["faction"]], anchor="mm")

    d.rounded_rectangle([130, 888, BW - 130, 1082], radius=24, fill=WHITE, outline=CYAN, width=5)
    d.text((BW // 2, 946), "BOOSTER PACK", font=resolve_serif_font("bold", 50), fill=OLIVE_DARK, anchor="mm")
    d.text((BW // 2, 1004), "10 ZUFÄLLIGE KARTEN", font=resolve_font("bold", 30), fill=CYAN, anchor="mm")
    d.text((BW // 2, 1048), "4 Common · 2 Uncommon · 1 Rare/Hüter · 2 Ress. + 1 EK", font=resolve_font("regular", 20), fill=INK, anchor="mm")

    bx0 = (BW - (3 * 220 + 68)) // 2
    for i, (lbl, val) in enumerate([("AB", "12+"), ("SPIELER", "2"), ("UVP", "€1,99")]):
        bx = bx0 + i * 254
        d.rounded_rectangle([bx, 1148, bx + 220, 1264], radius=18, fill=OLIVE, outline=WHITE, width=3)
        d.text((bx + 110, 1182), lbl, font=resolve_font("bold", 20), fill=(252, 232, 148), anchor="mm")
        d.text((bx + 110, 1226), val, font=resolve_serif_font("bold", 44), fill=WHITE, anchor="mm")

    d.text((BW // 2, 1326), "Pilze  ·  Pflanzen  ·  Bakterien", font=resolve_serif_font("bold", 30), fill=PARCHMENT, anchor="mm")
    d.text((BW // 2, BH - 43), "Umweltfreundlicher Papier-Wrapper  ·  Deutsch", font=resolve_font("bold", 21), fill=WHITE, anchor="mm")
    return img


def make_back() -> Image.Image:
    img = Image.new("RGB", (BW, BH), PARCHMENT)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, BW, 86], fill=OLIVE); d.rectangle([0, 86, BW, 94], fill=CYAN)
    d.rectangle([0, BH - 86, BW, BH], fill=OLIVE); d.rectangle([0, BH - 94, BW, BH - 86], fill=CYAN)
    d.text((BW // 2, 152), "PRIMORDIA — BOOSTER-INHALT", font=resolve_serif_font("bold", 42), fill=OLIVE_DARK, anchor="mm")
    d.text((BW // 2, 206), "Ein 2-Spieler-Evolutions-Kartenspiel (30–45 Min)", font=resolve_serif_font("italic", 25), fill=(90, 96, 82), anchor="mm")

    d.rounded_rectangle([76, 260, BW - 76, 608], radius=20, fill=WHITE, outline=OLIVE, width=4)
    ry = 298
    for qty, nm, nt in [("4×", "Common-Charakter", "(Pool: 15 Karten, 5 je Fraktion)"), ("2×", "Uncommon-Charakter", "(Pool: 12 Karten, 4 je Fraktion)"), ("1×", "Rare (2/3) oder Hüter (1/3)", "(12 Rares / 6 Hüter — 2 EK!)"), ("3×", "Ressourcen / EK", "(2× 3-Zonen-Ressource + 1× EK)")]:
        d.text((124, ry + 18), qty, font=resolve_serif_font("bold", 36), fill=CYAN, anchor="lm")
        d.text((204, ry + 18), nm, font=resolve_font("bold", 26), fill=INK, anchor="lm")
        d.text((204, ry + 50), nt, font=resolve_font("regular", 21), fill=(94, 100, 86), anchor="lm")
        ry += 78

    d.rounded_rectangle([76, 646, BW - 76, 916], radius=20, fill=OLIVE_DARK, outline=GOLD, width=3)
    d.text((BW // 2, 692), "SPIELMODI & GARANTIEN", font=resolve_serif_font("bold", 30), fill=GOLD, anchor="mm")
    ly = 738
    for ln in ["• Keine doppelten Karten im selben Booster.", "• Mindestens 2 Fraktionen pro Booster.", "• 24 Booster = Komplettset (47/47).", "• 60 Booster = Playset (alle 39 Char. mind. 3×).", "• Sealed-Deck: 6 Booster pro Spieler = 24er Deck!"]:
        d.text((116, ly), ln, font=resolve_font("regular", 23), fill=WHITE); ly += 34

    d.rounded_rectangle([76, 956, BW - 76, 1086], radius=16, fill=WHITE, outline=(193, 2, 12), width=3)
    d.text((BW // 2, 994), "EMPFEHLUNG: AB 12 JAHREN", font=resolve_serif_font("bold", 28), fill=(193, 2, 12), anchor="mm")
    d.text((BW // 2, 1038), "Enthält biologisch reale Fakten zu Wirkstoffen, Toxinen und Erregern.", font=resolve_font("regular", 20), fill=INK, anchor="mm")
    barcode(d, BW // 2, 1140, w=380, h=140, label="4 000000 000000  (PLATZHALTER)")
    d.text((BW // 2, 1344), "Primordia © 2026  ·  63 × 88 mm  ·  [Hersteller/GPSR-Adresse vor Druck ergänzen]", font=resolve_font("regular", 18), fill=(94, 100, 86), anchor="mm")
    d.text((BW // 2, BH - 43), "Sammeln  ·  Kombinieren  ·  Evolvieren", font=resolve_serif_font("bold", 24), fill=WHITE, anchor="mm")
    return img


def make_box() -> Image.Image:
    img = Image.new("RGB", (DW, DH), PARCHMENT)
    d = ImageDraw.Draw(img)
    d.text((120, 66), f"PRIMORDIA v{GAME_META['version']} — DISPLAY-BOX (24 BOOSTER = 240 KARTEN)", font=resolve_serif_font("bold", 50), fill=OLIVE_DARK)
    d.text((120, 128), "Stanzvorlage (auf 600×400 mm skalieren) · Durchgezogen = Schnitt · Gestrichelt = Falz", font=resolve_font("regular", 26), fill=(94, 100, 86))
    bx, by, bw, bh, fh, sw = 880, 740, 1784, 880, 460, 620
    d.rectangle([bx, by - fh, bx + bw, by], fill=OLIVE_DARK, outline=GOLD, width=4)
    d.text((bx + bw // 2, by - fh // 2 - 44), "PRIMORDIA", font=resolve_serif_font("bold", 122), fill=WHITE, anchor="mm")
    d.text((bx + bw // 2, by - fh // 2 + 54), "DISPLAY · 24 BOOSTER (240 KARTEN)", font=resolve_font("bold", 34), fill=GOLD, anchor="mm")
    d.text((bx + bw // 2, by - fh // 2 + 112), f"Set: {GAME_META['card_count_total']} Karten · UVP €39,99 · Ab 12 Jahren", font=resolve_font("regular", 26), fill=PARCHMENT, anchor="mm")

    d.rectangle([bx, by, bx + bw, by + bh], fill=OLIVE, outline=WHITE, width=4)
    d.text((bx + bw // 2, by + 180), "PRIMORDIA — DAS EVOLUTIONS-KARTENSPIEL", font=resolve_serif_font("bold", 50), fill=WHITE, anchor="mm")
    d.text((bx + bw // 2, by + 270), "2 Spieler · 30–45 Minuten · Ab 12 Jahren", font=resolve_font("bold", 34), fill=(252, 232, 148), anchor="mm")
    d.text((bx + bw // 2, by + 390), "Pilze (MP)  |  Pflanzen (WP)  |  Bakterien (ATP)", font=resolve_serif_font("bold", 34), fill=WHITE, anchor="mm")
    d.text((bx + bw // 2, by + 480), "10 Karten/Booster · 0 Duplikate · mind. 2 Fraktionen", font=resolve_font("regular", 28), fill=PARCHMENT, anchor="mm")
    d.text((bx + bw // 2, by + 560), "Sealed-Deck-Modus mit 6 Boostern pro Spieler!", font=resolve_font("bold", 28), fill=(182, 236, 255), anchor="mm")
    barcode(d, bx + bw // 2, by + 650, w=420, h=150, label="DISPLAY EAN-13 PLATZHALTER")

    d.rectangle([bx, by + bh, bx + bw, by + bh + fh], fill=WHITE, outline=CYAN, width=5)
    d.text((bx + bw // 2, by + bh + 150), "PRIMORDIA", font=resolve_serif_font("bold", 112), fill=OLIVE_DARK, anchor="mm")
    d.text((bx + bw // 2, by + bh + 260), "24 × 10 Karten · €1,99 / Pack · Display €39,99", font=resolve_font("bold", 34), fill=CYAN, anchor="mm")
    d.text((bx + bw // 2, by + bh + 340), "24 Booster = Komplettset (47/47) · 60 Booster = Playset", font=resolve_font("regular", 26), fill=INK, anchor="mm")

    for sx, lbl, col in [(bx - sw, "PILZE · PFLANZEN", FACTION_HEX["Pilze"]), (bx + bw, "BAKTERIEN · EVOLUTION", FACTION_HEX["Bakterien"])]:
        d.rectangle([sx, by, sx + sw, by + bh], fill=col, outline=WHITE, width=4)
        d.text((sx + sw // 2, by + bh // 2 - 40), "PRIMORDIA", font=resolve_serif_font("bold", 68), fill=WHITE, anchor="mm")
        d.text((sx + sw // 2, by + bh // 2 + 40), lbl, font=resolve_font("bold", 28), fill=PARCHMENT, anchor="mm")
        d.text((sx + sw // 2, by + bh // 2 + 100), "24 Booster · 240 Karten", font=resolve_font("regular", 24), fill=WHITE, anchor="mm")
    d.text((DW // 2, DH - 86), "Primordia © 2026 · Ab 12 Jahren · Recycelbarer Karton · [GPSR-Kontakt vor Druck ergänzen]", font=resolve_font("bold", 26), fill=INK, anchor="mm")
    return img


def main() -> None:
    PATHS["packaging_out"].mkdir(parents=True, exist_ok=True)
    for fn, name in [(make_front, "booster_wrapper_front.png"), (make_back, "booster_wrapper_back.png"), (make_box, "booster_box_flat.png")]:
        fn().save(PATHS["packaging_out"] / name, dpi=(300, 300))
    print("Packaging OK: Wrapper vorne/hinten + Display-24 erstellt.")


if __name__ == "__main__":
    main()
