#!/usr/bin/env python3
"""Primordia v4.0 — Spreadsheet & Dextrous-CSV Exporter -> karten/daten/."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import (
    CHARACTERS,
    COMMON_CODES,
    GAME_META,
    GLOSSARY,
    GUARDIAN_CODES,
    GUARDIANS,
    PATHS,
    RARE_CODES,
    RESOURCE_CODES,
    RESOURCES,
    UNCOMMON_CODES,
)

FILL_MUSHROOM = PatternFill(start_color="EFE6DD", end_color="EFE6DD", fill_type="solid")
FILL_PLANT = PatternFill(start_color="E5F1E6", end_color="E5F1E6", fill_type="solid")
FILL_BACTERIA = PatternFill(start_color="E3EDF8", end_color="E3EDF8", fill_type="solid")
FILL_ALLE = PatternFill(start_color="FBF3DC", end_color="FBF3DC", fill_type="solid")
FILL_HEADER = PatternFill(start_color="2E370D", end_color="2E370D", fill_type="solid")
FILL_GUARDIAN = PatternFill(start_color="F3F0FA", end_color="F3F0FA", fill_type="solid")
FILL_GRAY = PatternFill(start_color="F4F3EE", end_color="F4F3EE", fill_type="solid")
FILL_NOTE = PatternFill(start_color="FAF5E4", end_color="FAF5E4", fill_type="solid")
THIN = Border(left=Side("thin", color="CCC8B8"), right=Side("thin", color="CCC8B8"), top=Side("thin", color="CCC8B8"), bottom=Side("thin", color="CCC8B8"))


def ffill(fac: str) -> PatternFill:
    return {"Pilze": FILL_MUSHROOM, "Pflanzen": FILL_PLANT, "Bakterien": FILL_BACTERIA, "Alle": FILL_ALLE}.get(fac, FILL_GRAY)


def style_hdr(ws, n: int) -> None:
    ws.row_dimensions[1].height = 28
    for c in range(1, n + 1):
        cell = ws.cell(1, c)
        cell.fill, cell.font, cell.border = FILL_HEADER, Font(bold=True, color="FFFFFF", size=11), THIN
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def style_row(ws, r: int, n: int, fill: PatternFill) -> None:
    for c in range(1, n + 1):
        cell = ws.cell(r, c)
        cell.fill, cell.border = fill, THIN
        cell.font = Font(color="1F241B", size=10)
        cell.alignment = Alignment(vertical="top", wrap_text=True)


def set_w(ws, widths: list[int]) -> None:
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def main() -> None:
    PATHS["data_out"].mkdir(parents=True, exist_ok=True)
    PATHS["dextrous_export"].mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Characters"
    ch = ["Code", "Dextrous#", "Fraktion", "Name", "Wiss. Name", "Seltenheit", "Kosten", "HP", "Akt.-Kosten", "Soforteffekt (Kurz)", "Soforteffekt (Abwurf)", "Fähigkeitsname", "Fähigkeit", "Evolutionsbedingung", "Flavourtext", "Bilddatei"]
    ws1.append(ch); style_hdr(ws1, len(ch))
    for i, c in enumerate(CHARACTERS, 2):
        act = "PASSIV" if c["is_passive"] else f"{c['act_cost']} {c['res_icon'].replace('.png','')}"
        ws1.append([c["code"], c["dextrous_num"], c["faction"], c["name"], c["scientific_name"], c["rarity"], c["cost"], c["hp"], act, c["immediate_short"], c["immediate"], c["ability_name"], c["ability"], c["evo_condition"], c["flavour"], c["art_file"]])
        style_row(ws1, i, len(ch), ffill(c["faction"]))
        ws1.cell(i, 4).font = Font(bold=True, color="1F241B", size=10)
    set_w(ws1, [11, 10, 11, 24, 24, 11, 8, 6, 12, 22, 38, 20, 48, 42, 46, 26])
    ws1.freeze_panes = "E2"

    ws2 = wb.create_sheet("Guardians")
    gh = ["Code", "Name", "Fraktion", "HP", "Ress.", "Basis/Rd", "Entw./Rd", "Burst", "Basis-Fähigkeit", "Entwickelte Fähigkeit", "Flavourtext", "Bilddatei"]
    ws2.append(gh); style_hdr(ws2, len(gh))
    for i, g in enumerate(GUARDIANS, 2):
        ws2.append([g["code"], g["name"], g["faction"], g["hp"], g["res_type"], g["res_per_round"], g["res_per_round"] + g["evo_res_bonus"], f"+{g['evo_burst']} {g['res_type']}", f"{g['ability_name']}: {g['ability']}", f"{g['evo_ability_name']}: {g['evo_ability']}", g["flavour"], g["art_file"]])
        style_row(ws2, i, len(gh), FILL_GUARDIAN)
    set_w(ws2, [11, 18, 11, 6, 8, 9, 9, 10, 50, 54, 46, 16])

    ws3 = wb.create_sheet("Resources")
    rh = ["Code", "Symbol", "Name", "Fraktion", "Untertitel", "Regeltext", "Hintergrund", "Icon"]
    ws3.append(rh); style_hdr(ws3, len(rh))
    for i, r in enumerate(RESOURCES, 2):
        ws3.append([r["code"], r["symbol"], r["name"], r["faction"], r["subtitle"], r["rule"].replace("\n", " | "), r["bg_file"], r["icon_file"]])
        style_row(ws3, i, len(rh), ffill(r["faction"]))
    set_w(ws3, [11, 8, 22, 12, 28, 70, 18, 12])

    ws4 = wb.create_sheet("Glossary & Rules")
    ws4.append(["Kategorie", "Begriff", "Definition"]); style_hdr(ws4, 3)
    ri = 2
    for kw in GLOSSARY:
        ws4.append(["Glossar", kw["term"], kw["detail"]]); style_row(ws4, ri, 3, FILL_NOTE); ri += 1
    for cat, k, v in [
        ("Rahmen", "Spieler / Dauer / Alter", f"{GAME_META['players']} | {GAME_META['duration']} | {GAME_META['age']}"),
        ("Sieg", "Evolutionssieg / K.O.", f"{GAME_META['evo_to_win']} EK (Rare = 2 EK!) ODER gegnerischer Hüter auf 0 HP"),
        ("Ökonomie", "Ressourcen & Takt", "Persistenter Pool (kein Verfall!). 1 Takt = 1 MP = 2 WP = 3 ATP"),
        ("Deckbau", "Konstruiert & Splash", f"24 Charaktere (max. 3×, bis 6 Splash) + 1 Hüter + 30 Ress. + 10 EK-Vorrat"),
        ("Deck leer", "Erschöpfung", f"Ablage neu mischen & -{GAME_META['deck_reshuffle_penalty']} HP (Erschöpfung). Ganz leer: -{GAME_META['deck_empty_penalty']} HP/Karte"),
        ("Entwicklung", "Hüter entwickeln", "1×/Spiel: 5 EK ausgeben (1 bleibt, 4 zurück). Burst + 2× Einkommen. Zug endet sofort."),
    ]:
        ws4.append([cat, k, v]); style_row(ws4, ri, 3, FILL_GRAY); ri += 1
    set_w(ws4, [14, 26, 90])

    ws5 = wb.create_sheet("Booster & Design")
    ws5.append(["Bereich", "Wert", "Details"]); style_hdr(ws5, 3)
    for i, (a, b, d) in enumerate([
        ("Grundset", f"{GAME_META['card_count_total']} Karten", f"{len(COMMON_CODES)}C / {len(UNCOMMON_CODES)}U / {len(RARE_CODES)}R / {len(GUARDIAN_CODES)} Hüter / {len(RESOURCE_CODES)} Ress.&EK"),
        ("Booster", "10 Karten · €1,99", "4 Common + 2 Uncommon + 1 Rare(2/3)/Hüter(1/3) + 3 Ress./EK; 0 Duplikate; ≥2 Fraktionen"),
        ("Displays", "24er €39,99 / 40er €59,99", "240 Karten / 400 Karten (Playset-Garantie: alle 30 Char. 3+)"),
        ("Sealed", "6 Booster/Spieler", "42 Charaktere -> 24er Deck ohne 6-Karten-Splash-Limit"),
        ("Design", "Dextrous-Botanik v4.0", "Rahmen: Charakter Schwarz / Hüter Weiß / Ress. Oliv (#596918); Cambria + Noto Sans; Haeckel×Ghibli Art"),
    ], 2):
        ws5.append([a, b, d]); style_row(ws5, i, 3, FILL_NOTE if i % 2 else FILL_GRAY)
    set_w(ws5, [16, 28, 86])

    wb.save(PATHS["xlsx"])
    print(f"XLSX gespeichert: {PATHS['xlsx']} ({PATHS['xlsx'].stat().st_size:,} Bytes)")

    # Dextrous-CSVs (UTF-8-BOM)
    bg_map = {"Pilze": "mushrooms.png", "Pflanzen": "plants_background.png", "Bakterien": "bacteria.png"}
    with (PATHS["dextrous_export"] / "Guardians.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Copies", "Nickname", "faction", "name", "guardian_pic", "life", "resource_num", "evolve_resource_num", "Ability", "evolve_ability", "cardnumber", "resource", "card_background", "evolve_picture", "flavourtext"])
        for g in GUARDIANS:
            w.writerow([1, g["short_name"], g["faction"], g["name"], g["art_file"], g["hp"], g["res_per_round"], g["res_per_round"] + g["evo_res_bonus"], f"{g['ability_name']}: {g['ability']}", f"Sofort +{g['evo_burst']} {g['res_type']}. {g['evo_ability_name']}: {g['evo_ability']}", g["code"], g["res_icon"], bg_map[g["faction"]], "EK.png", g["flavour"]])
    with (PATHS["dextrous_export"] / "Characters.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Copies", "Nickname", "faction", "name", "character_img", "hp", "act_cost", "ability", "immediate", "immediate_short", "evo_condition", "rarity", "cost", "cardnumber", "resource", "card_background", "flavourtext"])
        for c in CHARACTERS:
            w.writerow([1, c["scientific_name"], c["faction"], c["name"], c["art_file"], c["hp"], "PASSIV" if c["is_passive"] else c["act_cost"], f"{c['ability_name']}: {c['ability']}", c["immediate"], c["immediate_short"], c["evo_condition"], c["rarity"], c["cost"], c["code"], c["res_icon"], bg_map[c["faction"]], c["flavour"]])
    with (PATHS["dextrous_export"] / "Resources.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Copies", "Nickname", "card_background", "zone4image", "zone5text", "rule", "cardnumber"])
        for r in RESOURCES:
            w.writerow([1, r["name"], r["bg_file"], r["icon_file"], f"{r['name']} ({r['symbol']})", r["rule"].replace("\n", " "), r["code"]])
    print(f"Dextrous-CSVs gespeichert: {PATHS['dextrous_export']}")


if __name__ == "__main__":
    main()
