#!/usr/bin/env python3
"""Primordia v4.0 — Collector's Binder (A4 @ 300 dpi, Dextrous-Botanik-Stil) -> druck/heimdruck/sammelordner/."""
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

    pw, ph, gap = 580, 760, 70
    x0 = (A4_W - (3 * pw + 2 * gap)) // 2
    for i, g in enumerate(GUARDIANS):
        gx = x0 + i * (pw + gap)
        d.rounded_rectangle([gx - 8, 952, gx + pw + 8, 960 + ph + 8], radius=28, fill=WHITE, outline=FACTION_HEX[g["faction"]], width=5)
        ap = PATHS["guardian_art"] / g["art_file"]
        if ap.exists():
            art = ImageOps.fit(Image.open(ap).convert("RGB"), (pw, ph - 120), Image.Resampling.LANCZOS, centering=(0.5, 0.2))
            mk = Image.new("L", art.size, 0)
            ImageDraw.Draw(mk).rounded_rectangle([0, 0, art.width - 1, art.height - 1], radius=22, fill=255)
            img.paste(art, (gx, 960), mk)
            d = ImageDraw.Draw(img)
        d.text((gx + pw // 2, 960 + ph - 78), g["faction"].upper(), font=resolve_serif_font("bold", 40), fill=FACTION_HEX[g["faction"]], anchor="mm")
        d.text((gx + pw // 2, 960 + ph - 32), g["name"], font=resolve_font("regular", 28), fill=INK, anchor="mm")

    bw, bh, gp = 460, 176, 42
    bx0 = (A4_W - (4 * bw + 3 * gp)) // 2
    for i, (big, sub) in enumerate([("37", "Karten im Grundset"), ("12 / 9 / 9", "Common / Unc. / Rare"), ("3", "Hüter"), ("12+", "Empfohlenes Alter")]):
        bx = bx0 + i * (bw + gp)
        d.rounded_rectangle([bx, 1980, bx + bw, 1980 + bh], radius=22, fill=OLIVE, outline=WHITE, width=3)
        d.text((bx + bw // 2, 2048), big, font=resolve_serif_font("bold", 56), fill=(252, 232, 148), anchor="mm")
        d.text((bx + bw // 2, 2112), sub, font=resolve_font("regular", 28), fill=WHITE, anchor="mm")

    d.rounded_rectangle([260, 2500, A4_W - 260, 2720], radius=22, fill=(32, 40, 12), outline=GOLD, width=3)
    d.text((A4_W // 2, 2566), "SAMMLUNG VON:", font=resolve_serif_font("bold", 34), fill=GOLD, anchor="mm")
    d.line([(460, 2662), (A4_W - 460, 2662)], fill=PARCHMENT, width=3)
    d.text((A4_W // 2, A4_H - 186), "20 Booster = Komplettset (37/37)  ·  40 Booster = Playset (alle 30 Charaktere 3×)", font=resolve_font("bold", 30), fill=PARCHMENT, anchor="mm")
    d.text((A4_W // 2, A4_H - 126), f"Primordia v{GAME_META['version']}  ·  {GAME_META['players']}  ·  {GAME_META['duration']}  ·  {GAME_META['age']}", font=resolve_font("regular", 26), fill=(214, 222, 204), anchor="mm")
    return img


def make_checklist() -> Image.Image:
    img = Image.new("RGB", (A4_W, A4_H), PARCHMENT)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, A4_W, 180], fill=OLIVE)
    d.rectangle([0, 180, A4_W, 192], fill=CYAN)
    d.text((90, 74), "PRIMORDIA — SAMMELLISTE (37 KARTEN)", font=resolve_serif_font("bold", 62), fill=WHITE, anchor="lm")
    d.text((90, 134), f"Edition v{GAME_META['version']}  ·  12 Common / 9 Uncommon / 9 Rare / 3 Hüter / 4 Ress. & EK  ·  Playset = 3× je Charakter", font=resolve_font("regular", 26), fill=PARCHMENT, anchor="lm")

    y, m, tw = 228, 84, A4_W - 168
    groups = [
        ("PILZE (MP) — 10 Charaktere + 1 Hüter + 1 Ressource", FACTION_HEX["Pilze"], [c for c in CHARACTERS if c["faction"] == "Pilze"] + [g for g in GUARDIANS if g["faction"] == "Pilze"] + [r for r in RESOURCES if r["faction"] == "Pilze"]),
        ("PFLANZEN (WP) — 10 Charaktere + 1 Hüter + 1 Ressource", FACTION_HEX["Pflanzen"], [c for c in CHARACTERS if c["faction"] == "Pflanzen"] + [g for g in GUARDIANS if g["faction"] == "Pflanzen"] + [r for r in RESOURCES if r["faction"] == "Pflanzen"]),
        ("BAKTERIEN (ATP) — 10 Charaktere + 1 Hüter + 1 Ressource", FACTION_HEX["Bakterien"], [c for c in CHARACTERS if c["faction"] == "Bakterien"] + [g for g in GUARDIANS if g["faction"] == "Bakterien"] + [r for r in RESOURCES if r["faction"] == "Bakterien"]),
        ("ALLE FRAKTIONEN — Evolutionskarte", CYAN, [r for r in RESOURCES if r["faction"] == "Alle"]),
    ]
    for title, col, items in groups:
        d.rounded_rectangle([m, y, m + tw, y + 58], radius=12, fill=col)
        d.text((m + 26, y + 29), title, font=resolve_serif_font("bold", 29), fill=WHITE, anchor="lm")
        d.text((m + tw - 26, y + 29), "1×   2×   3×", font=resolve_font("bold", 24), fill=PARCHMENT, anchor="rm")
        y += 66
        for it in items:
            d.rounded_rectangle([m, y, m + tw, y + 60], radius=8, fill=WHITE, outline=(210, 204, 190), width=2)
            rc = RARITY_COLORS.get(it["rarity"], (160, 160, 160))
            d.ellipse([m + 18, y + 20, m + 38, y + 40], fill=rc, outline=(80, 80, 80), width=1)
            d.text((m + 56, y + 30), it["code"], font=resolve_font("bold", 23), fill=col, anchor="lm")
            d.text((m + 215, y + 30), it["name"], font=resolve_serif_font("bold", 25), fill=INK, anchor="lm")
            extra = it["rarity"] + (f" · K {it['cost']} · HP {it['hp']}" if "cost" in it else "")
            d.text((m + 940, y + 30), extra, font=resolve_font("regular", 21), fill=MUTED, anchor="lm")
            for b in range(3):
                bx = m + tw - 168 + b * 54
                d.rounded_rectangle([bx, y + 14, bx + 32, y + 46], radius=6, fill=PARCHMENT_DARK, outline=col, width=2)
            y += 68
        y += 28
    d.text((A4_W // 2, A4_H - 72), "Tipp: Rare-Charaktere (goldener Punkt) geben 2 EK bei Evolution!", font=resolve_font("bold", 24), fill=OLIVE_DARK, anchor="mm")
    return img


def make_example_decks() -> Image.Image:
    img = Image.new("RGB", (A4_W, A4_H), PARCHMENT)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, A4_W, 180], fill=OLIVE)
    d.rectangle([0, 180, A4_W, 192], fill=CYAN)
    d.text((90, 74), "PRIMORDIA — BEISPIEL-DECKS (24 KARTEN)", font=resolve_serif_font("bold", 56), fill=WHITE, anchor="lm")
    d.text((90, 134), "3 Mono-Fraktions-Decks + 1 Splash-Deck (18 + 6) · max. 3 Kopien je Karte", font=resolve_font("regular", 25), fill=PARCHMENT, anchor="lm")

    decks = [
        ("Sporen-Schwarm (Pilze)", "Paulina Agarim (PRM-G001)", FACTION_HEX["Pilze"], "Aggressives Tempo über Sporen-Durchbruch (3 Sch.) & Lähmung.", [("PRM-C001",3),("PRM-C002",3),("PRM-C003",3),("PRM-C009",3),("PRM-C005",2),("PRM-C006",2),("PRM-C007",2),("PRM-C004",2),("PRM-C008",2),("PRM-C010",2)]),
        ("Symbiose-Kontrolle (Pflanzen)", "Bettina Eichler (PRM-G002)", FACTION_HEX["Pflanzen"], "Symbiose-Wand, Heilung gegen Infektion & Rare-EK (2 EK).", [("PRM-C011",3),("PRM-C013",3),("PRM-C015",3),("PRM-C019",3),("PRM-C016",2),("PRM-C017",2),("PRM-C020",2),("PRM-C012",2),("PRM-C014",2),("PRM-C018",2)]),
        ("Schleichender Verfall (Bakterien)", "Staphylus (PRM-G003)", FACTION_HEX["Bakterien"], "Robuste 3-ATP-Präsenz, bricht Symbiose-Schilde & Druck.", [("PRM-C021",3),("PRM-C023",3),("PRM-C025",3),("PRM-C029",3),("PRM-C022",2),("PRM-C027",2),("PRM-C028",2),("PRM-C024",2),("PRM-C026",2),("PRM-C030",2)]),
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
        d.rounded_rectangle([x + 26, y + 132, x + cw - 26, y + 224], radius=12, fill=PARCHMENT_DARK)
        d.text((x + 42, y + 178), desc, font=resolve_serif_font("italic", 22), fill=INK, anchor="lm")
        ly = y + 248
        for code, qty in cards:
            it = get_card_by_code(code)
            fc = FACTION_HEX[it["faction"]]
            d.rounded_rectangle([x + 26, ly, x + cw - 26, ly + 92], radius=10, fill=PARCHMENT, outline=(216, 210, 196), width=2)
            d.rounded_rectangle([x + 36, ly + 19, x + 94, ly + 73], radius=10, fill=fc)
            d.text((x + 65, ly + 46), f"{qty}×", font=resolve_font("bold", 26), fill=WHITE, anchor="mm")
            d.text((x + 114, ly + 31), it["name"], font=resolve_serif_font("bold", 26), fill=INK, anchor="lm")
            d.text((x + 114, ly + 64), f"{it['code']} · {it['faction']} · Kosten {it['cost']} · HP {it['hp']}", font=resolve_font("regular", 19), fill=MUTED, anchor="lm")
            d.ellipse([x + cw - 66, ly + 35, x + cw - 44, ly + 57], fill=RARITY_COLORS[it["rarity"]], outline=(80, 80, 80), width=1)
            ly += 106
        d.text((x + cw // 2, y + ch - 46), "Dazu: 30 Ressourcenkarten + 10 EK-Vorrat", font=resolve_font("bold", 20), fill=MUTED, anchor="mm")
    d.text((A4_W // 2, A4_H - 60), "Splash-Kosten: (Fremdkosten / Fremd-Takt aufgerundet + 1) × eigener Takt", font=resolve_font("bold", 24), fill=OLIVE_DARK, anchor="mm")
    return img


def main() -> None:
    PATHS["binder_out"].mkdir(parents=True, exist_ok=True)
    for fn, name in [(make_cover, "binder_cover.png"), (make_checklist, "collection_checklist.png"), (make_example_decks, "example_decks.png")]:
        fn().save(PATHS["binder_out"] / name, dpi=(300, 300))
    print("Binder OK: 3 A4-Seiten erstellt.")


if __name__ == "__main__":
    main()
