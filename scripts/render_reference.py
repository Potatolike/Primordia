#!/usr/bin/env python3
"""Primordia v4.0 — Beidseitige Spieler-Referenzkarte (816×1112 px @ 300 dpi, Dextrous-Botanik-Stil)."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import GAME_META, GLOSSARY, GUARDIANS, PATHS, resolve_font, resolve_serif_font
from scripts.design_tokens import (
    BLEED,
    CYAN,
    FACTION_HEX,
    FINAL_H,
    FINAL_W,
    GOLD,
    INK,
    MUTED,
    OLIVE,
    OLIVE_DARK,
    PARCHMENT,
    PARCHMENT_DARK,
    WHITE,
    wrap_lines,
)

SL, ST, SR, SB = BLEED, BLEED, FINAL_W - BLEED, FINAL_H - BLEED
SW = SR - SL


def canvas(title: str, sub: str):
    img = Image.new("RGB", (FINAL_W, FINAL_H), PARCHMENT)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([SL + 6, ST + 6, SR - 6, SB - 6], radius=18, outline=OLIVE, width=4)
    for cx, cy, dx, dy in [(SL, ST, -1, -1), (SR, ST, 1, -1), (SL, SB, -1, 1), (SR, SB, 1, 1)]:
        d.line([(cx, cy), (cx + dx * 18, cy)], fill=(110, 110, 100), width=2)
        d.line([(cx, cy), (cx, cy + dy * 18)], fill=(110, 110, 100), width=2)
    d.rounded_rectangle([SL + 20, ST + 20, SR - 20, ST + 110], radius=14, fill=OLIVE_DARK, outline=GOLD, width=2)
    d.text((FINAL_W // 2, ST + 52), title, font=resolve_serif_font("bold", 34), fill=WHITE, anchor="mm")
    d.text((FINAL_W // 2, ST + 88), sub, font=resolve_font("bold", 18), fill=(246, 224, 132), anchor="mm")
    return img, d, ST + 126


def make_front() -> Image.Image:
    img, d, y = canvas("PRIMORDIA — SPIELZUG", f"v{GAME_META['version']}  ·  Vorderseite")
    x, w = SL + 22, SW - 44
    for num, head, col, bh, body in [
        ("1", "START DES ZUGES", (102, 58, 138), 118, "Infektion tickt (1 Sch./Marker, dann −1). Passive Effekte. 1 Karte ziehen (P1 überspringt Zug 1)."),
        ("2", "RESSOURCEN AUFDECKEN", GOLD, 118, "Gemäß Hüter aufdecken (1/2/3; ent. 2/4/6). Fremdfarbe = eigene Ressource. Kein Verfall!"),
        ("3", "AKTIONSPHASE", OLIVE, 140, "Beschwören (max. 5) · Fähigk. (1×/Zug) · Hüter · Basisaktion · Abwurf (auch Gegnerzug) · Evolution (Rare = 2 EK) · Hüter entw. (5 EK, beendet Zug!)."),
        ("4", "ZUGENDE & VERDRÄNGUNG", CYAN, 118, "Ab Rd. 2: Mehr Charaktere = 1 HP/Überschuss (max. 2 HP/Zug). Handlimit 7. Lähmung endet."),
    ]:
        d.rounded_rectangle([x, y, x + w, y + bh], radius=14, fill=WHITE, outline=col, width=2)
        d.ellipse([x + 14, y + 14, x + 56, y + 56], fill=col)
        d.text((x + 35, y + 35), num, font=resolve_serif_font("bold", 26), fill=WHITE, anchor="mm")
        d.text((x + 72, y + 35), head, font=resolve_serif_font("bold", 22), fill=col, anchor="lm")
        ly, bf = y + 64, resolve_font("regular", 18)
        for ln in wrap_lines(d, body, bf, w - 34):
            d.text((x + 18, ly), ln, font=bf, fill=INK); ly += 22
        y += bh + 12

    y += 4
    d.text((x, y), "TAKT-UMRECHNUNG & BASISAKTION", font=resolve_serif_font("bold", 22), fill=OLIVE_DARK); y += 28
    d.text((x, y), "1 Takt  =  1 MP (Pilze)  =  2 WP (Pflanzen)  =  3 ATP (Bakterien)", font=resolve_font("bold", 18), fill=INK); y += 30
    for cost, col, desc in [
        ("1 MP", FACTION_HEX["Pilze"], "1 Sporen-Marker auf gegnerischen Charakter."),
        ("2 WP", FACTION_HEX["Pflanzen"], "1 Symbiose (eigen) ODER 1 Schaden (Gegner)."),
        ("3 ATP", FACTION_HEX["Bakterien"], "1 Infektions-Marker auf gegnerischen Charakter."),
    ]:
        d.rounded_rectangle([x, y, x + w, y + 42], radius=10, fill=WHITE, outline=col, width=2)
        d.rounded_rectangle([x, y, x + 98, y + 42], radius=10, fill=col)
        d.text((x + 49, y + 21), cost, font=resolve_font("bold", 19), fill=WHITE, anchor="mm")
        d.text((x + 114, y + 21), desc, font=resolve_font("regular", 18), fill=INK, anchor="lm")
        y += 50

    y += 8
    d.rounded_rectangle([x, y, x + w, y + 64], radius=12, fill=PARCHMENT_DARK, outline=CYAN, width=2)
    d.text((FINAL_W // 2, y + 20), "SPLASH-KOSTEN (BIS 6 FREMDKARTEN IM 24ER-DECK)", font=resolve_font("bold", 15), fill=CYAN, anchor="mm")
    d.text((FINAL_W // 2, y + 45), "(Fremdkosten / Fremd-Takt aufgerundet + 1) × eigener Takt", font=resolve_font("regular", 17), fill=INK, anchor="mm")
    d.text((FINAL_W // 2, SB - 24), f"{GAME_META['players']} · {GAME_META['duration']} · {GAME_META['age']}", font=resolve_font("bold", 17), fill=MUTED, anchor="mm")
    return img


def make_back() -> Image.Image:
    img, d, y = canvas("SCHNELLREFERENZ & GLOSSAR", f"v{GAME_META['version']}  ·  Rückseite")
    x, w = SL + 22, SW - 44
    cols = [FACTION_HEX["Pilze"], FACTION_HEX["Pflanzen"], FACTION_HEX["Bakterien"], (102, 58, 138), (34, 128, 118), (193, 2, 12)]
    for i, kw in enumerate(GLOSSARY):
        col = cols[i]
        d.rounded_rectangle([x, y, x + w, y + 60], radius=10, fill=WHITE, outline=col, width=2)
        d.rectangle([x, y, x + 10, y + 60], fill=col)
        d.text((x + 22, y + 18), kw["term"], font=resolve_serif_font("bold", 19), fill=col, anchor="lm")
        d.text((x + 22, y + 42), kw["short"], font=resolve_font("regular", 17), fill=INK, anchor="lm")
        y += 68

    y += 8
    d.rounded_rectangle([x, y, x + w, y + 66], radius=12, fill=OLIVE_DARK, outline=CYAN, width=2)
    d.text((FINAL_W // 2, y + 20), "HÜTER ENTWICKELN (1× PRO SPIEL)", font=resolve_serif_font("bold", 19), fill=GOLD, anchor="mm")
    d.text((FINAL_W // 2, y + 46), "5 EK: 1 bleibt liegen, 4 zurück · Burst + 2× Einkommen · Zug endet", font=resolve_font("regular", 16), fill=WHITE, anchor="mm")
    y += 78

    d.text((x, y), "HÜTER-ÜBERSICHT", font=resolve_serif_font("bold", 20), fill=OLIVE_DARK); y += 26
    for g in GUARDIANS:
        col = FACTION_HEX[g["faction"]]
        evo_tot = g["res_per_round"] + g["evo_res_bonus"]
        d.rounded_rectangle([x, y, x + w, y + 54], radius=10, fill=WHITE, outline=col, width=2)
        d.text((x + 16, y + 18), f"{g['name']} ({g['faction']})", font=resolve_serif_font("bold", 18), fill=col, anchor="lm")
        d.text((x + w - 16, y + 18), f"{g['hp']} HP · +{g['res_per_round']}->{evo_tot} {g['res_type']} · Burst +{g['evo_burst']}", font=resolve_font("bold", 15), fill=INK, anchor="rm")
        d.text((x + 16, y + 40), f"{g['ability_name']}  |  Entw.: {g['evo_ability_name']}", font=resolve_font("regular", 15), fill=MUTED, anchor="lm")
        y += 60

    y += 10
    d.rounded_rectangle([x, y, x + w, y + 64], radius=12, fill=OLIVE, outline=GOLD, width=2)
    d.text((FINAL_W // 2, y + 21), "SIEG: 10 EK  ODER  HÜTER 0 HP", font=resolve_serif_font("bold", 20), fill=WHITE, anchor="mm")
    d.text((FINAL_W // 2, y + 46), "Deck 24 (max. 3×)  ·  Feld 5  ·  Hand 7  ·  Start 5 (1× Mulligan)", font=resolve_font("regular", 16), fill=PARCHMENT, anchor="mm")
    d.text((FINAL_W // 2, SB - 24), "Deck leer -> Ablage neu mischen & −2 HP (Erschöpfung)", font=resolve_font("bold", 16), fill=MUTED, anchor="mm")
    return img


def main() -> None:
    PATHS["reference_out"].mkdir(parents=True, exist_ok=True)
    make_front().save(PATHS["reference_out"] / "player_ref_front.png", dpi=(300, 300))
    make_back().save(PATHS["reference_out"] / "player_ref_back.png", dpi=(300, 300))
    print("Referenzkarte OK: player_ref_front.png & player_ref_back.png")


if __name__ == "__main__":
    main()
