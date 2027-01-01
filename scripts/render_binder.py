#!/usr/bin/env python3
"""Primordia v7.1 — Collector's Binder (A4 @ 300 dpi, Dextrous-Botanik-Stil) -> druck/heimdruck/sammelordner/."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import CHARACTERS, GAME_META, GUARDIANS, PATHS, RARITY_COLORS, RESOURCES, get_card_by_code, resolve_font, resolve_serif_font
from scripts.design_tokens import CYAN, FACTION_HEX, GOLD, INK, MUTED, OLIVE, OLIVE_DARK, PARCHMENT, PARCHMENT_DARK, WHITE

A4_W, A4_H = 2480, 3508


def make_cover() -> Image.Image:
    bp = PATHS["backgrounds_art"] / "bg.webp"
    if bp.exists():
        tex = ImageOps.fit(Image.open(bp).convert("RGB"), (A4_W, A4_H), Image.Resampling.LANCZOS)
        img = Image.alpha_composite(tex.convert("RGBA"), Image.new("RGBA", (A4_W, A4_H), (*OLIVE_DARK, 182))).convert("RGB")
    else:
        img = Image.new("RGB", (A4_W, A4_H), OLIVE_DARK)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([72, 72, A4_W - 72, A4_H - 72], radius=36, outline=GOLD, width=8)
    d.rounded_rectangle([98, 98, A4_W - 98, A4_H - 98], radius=26, outline=WHITE, width=3)
    d.rounded_rectangle([A4_W // 2 - 320, 210, A4_W // 2 + 320, 290], radius=40, fill=OLIVE, outline=WHITE, width=3)
    d.text((A4_W // 2, 250), f"SAMMELORDNER  ·  EDITION v{GAME_META['version']}", font=resolve_font("bold", 32), fill=WHITE, anchor="mm")
    d.text((A4_W // 2, 556), "PRIMORDIA", font=resolve_serif_font("bold", 214), fill=WHITE, anchor="mm")
    d.text((A4_W // 2, 712), "Das Evolutions-Kartenspiel", font=resolve_serif_font("italic", 70), fill=(248, 224, 132), anchor="mm")
    d.rectangle([A4_W // 2 - 260, 790, A4_W // 2 + 260, 800], fill=CYAN)

    # 6 Hüter sauber in einem 3×2-Raster
    pw, ph, gap_x, gap_y = 540, 440, 62, 42
    x0 = (A4_W - (3 * pw + 2 * gap_x)) // 2
    y0 = 870
    for i, g in enumerate(GUARDIANS):
        row, col = divmod(i, 3)
        gx = x0 + col * (pw + gap_x)
        gy = y0 + row * (ph + gap_y)
        d.rounded_rectangle([gx - 7, gy - 7, gx + pw + 7, gy + ph + 7], radius=24, fill=WHITE, outline=FACTION_HEX[g["faction"]], width=5)
        ap = PATHS["guardian_art"] / g["art_file"]
        if ap.exists():
            art = ImageOps.fit(Image.open(ap).convert("RGB"), (pw, ph - 88), Image.Resampling.LANCZOS, centering=(0.5, 0.2))
            mk = Image.new("L", art.size, 0)
            ImageDraw.Draw(mk).rounded_rectangle([0, 0, art.width - 1, art.height - 1], radius=18, fill=255)
            img.paste(art, (gx, gy), mk)
            d = ImageDraw.Draw(img)
        d.text((gx + pw // 2, gy + ph - 58), g["faction"].upper(), font=resolve_serif_font("bold", 28), fill=FACTION_HEX[g["faction"]], anchor="mm")
        d.text((gx + pw // 2, gy + ph - 24), g["name"], font=resolve_font("regular", 22), fill=INK, anchor="mm")

    bw, bh, gp = 460, 176, 42
    bx0 = (A4_W - (4 * bw + 3 * gp)) // 2
    for i, (big, sub) in enumerate([(str(GAME_META["card_count_total"]), "Karten im Set"), ("15 / 12 / 12", "Common / Unc. / Rare"), (str(len(GUARDIANS)), "Hüter (2/Fraktion)"), ("12+", "Empfohlenes Alter")]):
        bx = bx0 + i * (bw + gp)
        d.rounded_rectangle([bx, 1980, bx + bw, 1980 + bh], radius=22, fill=OLIVE, outline=WHITE, width=3)
        d.text((bx + bw // 2, 2048), big, font=resolve_serif_font("bold", 56), fill=(252, 232, 148), anchor="mm")
        d.text((bx + bw // 2, 2112), sub, font=resolve_font("regular", 28), fill=WHITE, anchor="mm")

    d.rounded_rectangle([260, 2500, A4_W - 260, 2720], radius=22, fill=(32, 40, 12), outline=GOLD, width=3)
    d.text((A4_W // 2, 2566), "SAMMLUNG VON:", font=resolve_serif_font("bold", 34), fill=GOLD, anchor="mm")
    d.line([(460, 2662), (A4_W - 460, 2662)], fill=PARCHMENT, width=3)
    d.text((A4_W // 2, A4_H - 186), "24 Booster = Komplettset (47/47)  ·  60 Booster = Playset (alle 39 Charaktere 3×)", font=resolve_font("bold", 30), fill=PARCHMENT, anchor="mm")
    d.text((A4_W // 2, A4_H - 126), f"Primordia v{GAME_META['version']}  ·  {GAME_META['players']}  ·  {GAME_META['duration']}  ·  {GAME_META['age']}", font=resolve_font("regular", 26), fill=(214, 222, 204), anchor="mm")
    return img


def make_checklist() -> Image.Image:
    img = Image.new("RGB", (A4_W, A4_H), PARCHMENT)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, A4_W, 170], fill=OLIVE)
    d.rectangle([0, 170, A4_W, 182], fill=CYAN)
    d.text((90, 68), f"PRIMORDIA — SAMMELLISTE ({GAME_META['card_count_total']} KARTEN)", font=resolve_serif_font("bold", 60), fill=WHITE, anchor="lm")
    d.text((90, 128), f"Edition v{GAME_META['version']}  ·  15 Common / 12 Uncommon / 12 Rare / 6 Hüter / 2 Ress. & EK  ·  Playset = 3× je Charakter", font=resolve_font("regular", 24), fill=PARCHMENT, anchor="lm")

    y, m, tw = 204, 84, A4_W - 168
    groups = [
        ("PILZE (MP) — 13 Charaktere + 2 Hüter", FACTION_HEX["Pilze"], [c for c in CHARACTERS if c["faction"] == "Pilze"] + [g for g in GUARDIANS if g["faction"] == "Pilze"]),
        ("PFLANZEN (WP) — 13 Charaktere + 2 Hüter", FACTION_HEX["Pflanzen"], [c for c in CHARACTERS if c["faction"] == "Pflanzen"] + [g for g in GUARDIANS if g["faction"] == "Pflanzen"]),
        ("BAKTERIEN (ATP) — 13 Charaktere + 2 Hüter", FACTION_HEX["Bakterien"], [c for c in CHARACTERS if c["faction"] == "Bakterien"] + [g for g in GUARDIANS if g["faction"] == "Bakterien"]),
        ("ALLE FRAKTIONEN — Ressourcen- & Evolutionskarte", CYAN, list(RESOURCES)),
    ]
    for title, col, items in groups:
        d.rounded_rectangle([m, y, m + tw, y + 48], radius=10, fill=col)
        d.text((m + 24, y + 24), title, font=resolve_serif_font("bold", 26), fill=WHITE, anchor="lm")
        d.text((m + tw - 24, y + 24), "1×   2×   3×", font=resolve_font("bold", 22), fill=PARCHMENT, anchor="rm")
        y += 54
        for it in items:
            d.rounded_rectangle([m, y, m + tw, y + 50], radius=7, fill=WHITE, outline=(210, 204, 190), width=2)
            rc = RARITY_COLORS.get(it["rarity"], (160, 160, 160))
            d.ellipse([m + 18, y + 16, m + 36, y + 34], fill=rc, outline=(80, 80, 80), width=1)
            d.text((m + 54, y + 25), it["code"], font=resolve_font("bold", 21), fill=col, anchor="lm")
            d.text((m + 210, y + 25), it["name"], font=resolve_serif_font("bold", 23), fill=INK, anchor="lm")
            extra = it["rarity"] + (f" · K {it['cost']} · HP {it['hp']}" if "cost" in it else "")
            d.text((m + 960, y + 25), extra, font=resolve_font("regular", 20), fill=MUTED, anchor="lm")
            for b in range(3):
                bx = m + tw - 166 + b * 54
                d.rounded_rectangle([bx, y + 10, bx + 30, y + 40], radius=6, fill=PARCHMENT_DARK, outline=col, width=2)
            y += 56
        y += 18
    d.text((A4_W // 2, A4_H - 58), "Tipp: Manche Charaktere geben bei Evolution 2 EK — achte auf die Evo-Box!", font=resolve_font("bold", 24), fill=OLIVE_DARK, anchor="mm")
    return img


def make_example_decks() -> Image.Image:
    img = Image.new("RGB", (A4_W, A4_H), PARCHMENT)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, A4_W, 180], fill=OLIVE)
    d.rectangle([0, 180, A4_W, 192], fill=CYAN)
    d.text((90, 74), "PRIMORDIA — BEISPIEL-DECKS (24 KARTEN)", font=resolve_serif_font("bold", 56), fill=WHITE, anchor="lm")
    d.text((90, 134), "3 Mono-Fraktions-Decks + 1 Splash-Deck (18 + 6) · max. 3 Kopien je Karte", font=resolve_font("regular", 25), fill=PARCHMENT, anchor="lm")

    decks = [
        ("Sporen-Echo (Pilze)", "Dr. Henrik Mykos (PRM-G004)", FACTION_HEX["Pilze"], "Sporen-Payoffs mit Austernseitling, Schopftintling & Knollenblätterpilz.", [("PRM-C031",3),("PRM-C001",3),("PRM-C009",2),("PRM-C003",2),("PRM-C005",2),("PRM-C032",3),("PRM-C006",1),("PRM-C004",2),("PRM-C008",2),("PRM-C033",2),("PRM-C010",2)]),
        ("Dornen-Symbiose (Pflanzen)", "Prof. Clara Vernalis (PRM-G005)", FACTION_HEX["Pflanzen"], "Symbiose aktiv nutzen mit Brennnessel, Venusfliegenfalle & Tollkirsche.", [("PRM-C011",3),("PRM-C034",3),("PRM-C019",3),("PRM-C013",1),("PRM-C035",3),("PRM-C020",2),("PRM-C017",2),("PRM-C036",3),("PRM-C012",2),("PRM-C018",2)]),
        ("Quorum-Schwarm (Bakterien)", "Dr. Viktor Kolon (PRM-G006)", FACTION_HEX["Bakterien"], "Viele Bakterien & direkte Hüter-Infektion (Vibrio, Pseudomonas, Yersinia).", [("PRM-C037",3),("PRM-C021",3),("PRM-C023",3),("PRM-C025",1),("PRM-C038",3),("PRM-C022",2),("PRM-C028",1),("PRM-C027",2),("PRM-C039",3),("PRM-C030",2),("PRM-C026",1)]),
        ("Gift & Schutz (Pflanzen + 6 Splash)", "Bettina Eichler (PRM-G002)", CYAN, "18 Pflanzen + 6 starke Kontroll-Splash (Zauberpilz, Cordyceps, Treponema).", [("PRM-C011",3),("PRM-C013",3),("PRM-C015",2),("PRM-C019",2),("PRM-C016",2),("PRM-C012",3),("PRM-C018",3),("PRM-C010",2),("PRM-C008",2),("PRM-C026",2)]),
    ]
    m, gx, gy, cw, ch = 84, 56, 56, (A4_W - 224) // 2, 1480
    for idx, (title, gt, col, desc, cards) in enumerate(decks):
        r, c = divmod(idx, 2)
        x, y = m + c * (cw + gx), 240 + r * (ch + gy)
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=22, fill=WHITE, outline=col, width=4)
        d.rounded_rectangle([x, y, x + cw, y + 112], radius=20, fill=col)
        d.text((x + 30, y + 40), title, font=resolve_serif_font("bold", 34), fill=WHITE, anchor="lm")
        d.text((x + 30, y + 84), f"Hüter: {gt}  ·  24 Karten", font=resolve_font("bold", 22), fill=PARCHMENT, anchor="lm")
        d.rounded_rectangle([x + 26, y + 132, x + cw - 26, y + 218], radius=12, fill=PARCHMENT_DARK)
        d.text((x + 42, y + 175), desc, font=resolve_serif_font("italic", 21), fill=INK, anchor="lm")
        ly = y + 236
        row_h = 84 if len(cards) > 10 else 92
        row_step = 96 if len(cards) > 10 else 106
        for code, qty in cards:
            it = get_card_by_code(code)
            fc = FACTION_HEX[it["faction"]]
            d.rounded_rectangle([x + 26, ly, x + cw - 26, ly + row_h], radius=10, fill=PARCHMENT, outline=(216, 210, 196), width=2)
            d.rounded_rectangle([x + 36, ly + (row_h - 52) // 2, x + 94, ly + (row_h + 52) // 2], radius=10, fill=fc)
            d.text((x + 65, ly + row_h // 2), f"{qty}×", font=resolve_font("bold", 25), fill=WHITE, anchor="mm")
            d.text((x + 114, ly + row_h // 2 - 14), it["name"], font=resolve_serif_font("bold", 25), fill=INK, anchor="lm")
            d.text((x + 114, ly + row_h // 2 + 17), f"{it['code']} · {it['faction']} · Kosten {it['cost']} · HP {it['hp']}", font=resolve_font("regular", 18), fill=MUTED, anchor="lm")
            d.ellipse([x + cw - 66, ly + row_h // 2 - 11, x + cw - 44, ly + row_h // 2 + 11], fill=RARITY_COLORS[it["rarity"]], outline=(80, 80, 80), width=1)
            ly += row_step
        d.text((x + cw // 2, y + ch - 46), "Dazu: 30× Ressourcenkarte + 10 EK-Vorrat", font=resolve_font("bold", 20), fill=MUTED, anchor="mm")
    d.text((A4_W // 2, A4_H - 60), "Splash-Kosten (v9.0): pauschal +1 Ressource Aufschlag (Abwurfeffekte bleiben frei!)", font=resolve_font("bold", 24), fill=OLIVE_DARK, anchor="mm")
    return img


def main() -> None:
    PATHS["binder_out"].mkdir(parents=True, exist_ok=True)
    for fn, name in [(make_cover, "binder_cover.png"), (make_checklist, "collection_checklist.png"), (make_example_decks, "example_decks.png")]:
        fn().save(PATHS["binder_out"] / name, dpi=(300, 300))
    print("Binder OK: 3 A4-Seiten erstellt.")


if __name__ == "__main__":
    main()
