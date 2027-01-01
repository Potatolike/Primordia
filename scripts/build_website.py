#!/usr/bin/env python3
"""
Primordia v7.0 — Exportiert primordia_data.py nach website/data.js.
Alle Pfade sind 100 % relativ (kein führender Slash!), damit die Web-App sowohl lokal
als auch auf GitHub Pages (inkl. Unterpfaden wie https://<user>.github.io/<repo>/) funktioniert.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import (
    CHARACTERS,
    COMMON_CODES,
    FACTION_COLORS,
    FACTION_RESOURCE,
    GAME_META,
    GLOSSARY,
    GUARDIANS,
    GUARDIAN_CODES,
    PATHS,
    RARE_CODES,
    RESOURCE_CODES,
    RESOURCES,
    UNCOMMON_CODES,
)


def make_preset_deck(preset_id: str) -> tuple[str, list[str]]:
    decks = {
        "pilze_paulina": ("PRM-G001", [
            "PRM-C001", "PRM-C001", "PRM-C001",
            "PRM-C002", "PRM-C002",
            "PRM-C003", "PRM-C003",
            "PRM-C009", "PRM-C009", "PRM-C009",
            "PRM-C005", "PRM-C005",
            "PRM-C006", "PRM-C006",
            "PRM-C007", "PRM-C007",
            "PRM-C004", "PRM-C004",
            "PRM-C008", "PRM-C008",
            "PRM-C010", "PRM-C010",
            "PRM-C031", "PRM-C031",
        ]),
        "pilze_mykos": ("PRM-G004", [
            "PRM-C031", "PRM-C031",
            "PRM-C001", "PRM-C001", "PRM-C001",
            "PRM-C002", "PRM-C002",
            "PRM-C009", "PRM-C009", "PRM-C009",
            "PRM-C003", "PRM-C003",
            "PRM-C005", "PRM-C005",
            "PRM-C032", "PRM-C032",
            "PRM-C004", "PRM-C004",
            "PRM-C008", "PRM-C008",
            "PRM-C033", "PRM-C033",
            "PRM-C010", "PRM-C010",
        ]),
        "pflanzen_bettina": ("PRM-G002", [
            "PRM-C011", "PRM-C011", "PRM-C011",
            "PRM-C013", "PRM-C013",
            "PRM-C015", "PRM-C015",
            "PRM-C019", "PRM-C019", "PRM-C019",
            "PRM-C016", "PRM-C016",
            "PRM-C017", "PRM-C017",
            "PRM-C020", "PRM-C020",
            "PRM-C012", "PRM-C012",
            "PRM-C014", "PRM-C014",
            "PRM-C018", "PRM-C018",
            "PRM-C034", "PRM-C034",
        ]),
        "pflanzen_vernalis": ("PRM-G005", [
            "PRM-C011", "PRM-C011", "PRM-C011",
            "PRM-C034", "PRM-C034",
            "PRM-C019", "PRM-C019", "PRM-C019",
            "PRM-C015", "PRM-C015",
            "PRM-C013", "PRM-C013",
            "PRM-C035", "PRM-C035",
            "PRM-C020", "PRM-C020",
            "PRM-C014", "PRM-C014",
            "PRM-C036", "PRM-C036",
            "PRM-C018", "PRM-C018",
            "PRM-C012", "PRM-C012",
        ]),
        "bakterien_staphylus": ("PRM-G003", [
            "PRM-C021", "PRM-C021", "PRM-C021",
            "PRM-C023", "PRM-C023", "PRM-C023",
            "PRM-C025", "PRM-C025",
            "PRM-C029", "PRM-C029",
            "PRM-C022", "PRM-C022",
            "PRM-C027", "PRM-C027",
            "PRM-C028", "PRM-C028",
            "PRM-C024", "PRM-C024",
            "PRM-C026", "PRM-C026",
            "PRM-C030", "PRM-C030",
            "PRM-C037", "PRM-C037",
        ]),
        "bakterien_kolon": ("PRM-G006", [
            "PRM-C037", "PRM-C037", "PRM-C037",
            "PRM-C021", "PRM-C021", "PRM-C021",
            "PRM-C023", "PRM-C023", "PRM-C023",
            "PRM-C025",
            "PRM-C038", "PRM-C038", "PRM-C038",
            "PRM-C022", "PRM-C022",
            "PRM-C028",
            "PRM-C027", "PRM-C027",
            "PRM-C039", "PRM-C039", "PRM-C039",
            "PRM-C030", "PRM-C030",
            "PRM-C026",
        ]),
        "pflanzen_splash": ("PRM-G002", [
            "PRM-C011", "PRM-C011", "PRM-C011",
            "PRM-C013", "PRM-C013", "PRM-C013",
            "PRM-C015", "PRM-C015",
            "PRM-C019", "PRM-C019",
            "PRM-C016", "PRM-C016",
            "PRM-C012", "PRM-C012", "PRM-C012",
            "PRM-C018", "PRM-C018", "PRM-C018",
            "PRM-C010", "PRM-C010",
            "PRM-C008", "PRM-C008",
            "PRM-C026", "PRM-C026",
        ]),
    }
    gcode, deck = decks[preset_id]
    assert len(deck) == 24, f"Preset {preset_id} hat {len(deck)} statt 24 Karten!"
    return gcode, deck


def main() -> None:
    out_dir = PATHS["website"]
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = PATHS["website_downloads"] / "primordia_rulebook.pdf"
    pdf_kb = round(pdf_path.stat().st_size / 1024) if pdf_path.exists() else 0

    factions_js = {
        fn: {
            "hex": cfg["hex"],
            "hexLight": cfg["hex_light"],
            "resShort": cfg["res_short"],
            "tagline": cfg["tagline"],
        }
        for fn, cfg in FACTION_COLORS.items()
    }

    presets = []
    for pid, label, fac, splash, desc in [
        ("pilze_paulina", "Pilze — Paulina (Tempo)", "Pilze", False, "Aggressives Sporen-Tempo rund um Fliegenpilz & Cordyceps."),
        ("pilze_mykos", "Pilze — Dr. Mykos (Sporen-Echo)", "Pilze", False, "Sporen-Payoffs mit Austernseitling, Schopftintling & Knollenblätterpilz."),
        ("pflanzen_bettina", "Pflanzen — Bettina (Resilienz)", "Pflanzen", False, "Symbiose-Kontrolle, Heilung & Rare-Evolution (2 EK)."),
        ("pflanzen_vernalis", "Pflanzen — Prof. Vernalis (Dornen)", "Pflanzen", False, "Aktive Symbiose-Offensiven mit Brennnessel, Venusfliegenfalle & Tollkirsche."),
        ("bakterien_staphylus", "Bakterien — Staphylus (Verschleiß)", "Bakterien", False, "Hohes ATP-Einkommen, Infektionsdruck & Schilde brechen."),
        ("bakterien_kolon", "Bakterien — Dr. Kolon (Schwarm)", "Bakterien", False, "Quorum Sensing mit Vibrio, Pseudomonas & Yersinia auf den Hüter."),
        ("pflanzen_splash", "Pflanzen-Splash (Hybrid)", "Pflanzen", True, "18 Pflanzen + 6 Fremdfraktionskarten (+1 Aufschlag, Abwurf frei)."),
    ]:
        gcode, deck = make_preset_deck(pid)
        presets.append({
            "id": pid,
            "name": label,
            "faction": fac,
            "splash": splash,
            "description": desc,
            "guardianCode": gcode,
            "deck": deck,
        })

    payload = {
        "meta": {
            "title": GAME_META["title"],
            "subtitle": GAME_META["subtitle"],
            "version": GAME_META["version"],
            "players": GAME_META["players"],
            "duration": GAME_META["duration"],
            "age": GAME_META["age"],
            "deckSize": GAME_META["deck_size"],
            "maxCopies": GAME_META["max_copies"],
            "maxSplash": GAME_META["max_splash"],
            "evoToWin": GAME_META["evo_to_win"],
            "evoGuardianCost": GAME_META["evo_guardian_cost"],
            "evoGuardianKeep": GAME_META["evo_guardian_keep"],
            "boardLimit": GAME_META["board_limit"],
            "handLimit": GAME_META["hand_limit"],
            "openingHand": GAME_META["opening_hand"],
            "p1StartingRes": GAME_META["p1_starting_res"],
            "p2StartingRes": GAME_META["p2_starting_res"],
            "splashCostSurcharge": GAME_META["splash_cost_surcharge"],
            "basicActionCost": GAME_META["basic_action_cost"],
            "comebackHpThreshold": GAME_META["comeback_hp_threshold"],
            "comebackOppEkThreshold": GAME_META["comeback_opp_ek_threshold"],
            "comebackResBonus": GAME_META["comeback_res_bonus"],
            "shieldCardCap": GAME_META["shield_card_cap"],
            "cardCountTotal": GAME_META["card_count_total"],
            "sealedPacks": GAME_META["sealed_packs"],
            "boosterSize": GAME_META["booster_size"],
            "boosterPriceEur": GAME_META["booster_price_eur"],
            "box24PriceEur": GAME_META["box_24_price_eur"],
            "rareEvoEk": GAME_META["rare_evo_ek"],
            "reshufflePenalty": GAME_META["deck_reshuffle_penalty"],
            "emptyPenalty": GAME_META["deck_empty_penalty"],
            "sporeBreakthroughDmg": GAME_META["spore_breakthrough_dmg"],
            "crowdDamageCap": GAME_META["crowd_damage_cap"],
            "guardianInfCap": GAME_META["guardian_inf_cap"],
            "rulebookPdf": "downloads/primordia_rulebook.pdf",
            "rulebookKb": pdf_kb,
        },
        "balance": {
            "monoGames": 900,
            "avgTurns": 13.1,
            "p1WinPct": 57.2,
            "p2WinPct": 42.8,
            "evoWinPct": 51.3,
            "koWinPct": 48.7,
            "timeWinPct": 0.0,
            "pilzePct": 48.2,
            "pflanzenPct": 51.5,
            "bakterienPct": 50.3,
            "splashGames": 288,
            "splashWinPct": 30.6,
            "monoVsSplashPct": 69.4,
            "directGuardianHitsAvg": 0.88,
        },
        "factionResource": FACTION_RESOURCE,
        "factions": factions_js,
        "glossary": GLOSSARY,
        "guardians": [
            {
                "code": g["code"],
                "fileSlug": g["file_slug"],
                "name": g["name"],
                "faction": g["faction"],
                "hp": g["hp"],
                "resType": g["res_type"],
                "resPerRound": g["res_per_round"],
                "evoResBonus": g["evo_res_bonus"],
                "evoBurst": g["evo_burst"],
                "abilityCost": g["ability_cost"],
                "abilityName": g["ability_name"],
                "ability": g["ability"],
                "evoAbilityName": g["evo_ability_name"],
                "evoAbility": g["evo_ability"],
                "flavour": g.get("flavour", ""),
                "img": f"cards/{g['code']}.webp",
                "thumb": f"thumbnails/{g['code']}.webp",
            }
            for g in GUARDIANS
        ],
        "characters": [
            {
                "code": c["code"],
                "fileSlug": c["file_slug"],
                "name": c["name"],
                "scientificName": c["scientific_name"],
                "family": c.get("family", ""),
                "faction": c["faction"],
                "rarity": c["rarity"],
                "role": c.get("role", "Grundlage"),
                "cost": c["cost"],
                "hp": c["hp"],
                "actCost": c["act_cost"],
                "isPassive": c["is_passive"],
                "immediateShort": c["immediate_short"],
                "immediate": c["immediate"],
                "abilityName": c["ability_name"],
                "ability": c["ability"],
                "evoCondition": c["evo_condition"],
                "flavour": c["flavour"],
                "img": f"cards/{c['code']}.webp",
                "thumb": f"thumbnails/{c['code']}.webp",
            }
            for c in CHARACTERS
        ],
        "resources": [
            {
                "code": r["code"],
                "fileSlug": r["file_slug"],
                "symbol": r["symbol"],
                "name": r["name"],
                "faction": r["faction"],
                "subtitle": r["subtitle"],
                "rule": r["rule"],
                "img": f"cards/{r['code']}.webp",
                "thumb": f"thumbnails/{r['code']}.webp",
            }
            for r in RESOURCES
        ],
        "pools": {
            "common": COMMON_CODES,
            "uncommon": UNCOMMON_CODES,
            "rare": RARE_CODES,
            "guardian": GUARDIAN_CODES,
            "resource": RESOURCE_CODES,
        },
        "presets": presets,
    }

    js = "// Automatisch erzeugt von scripts/build_website.py — nicht manuell bearbeiten.\n"
    js += f"window.PRIMORDIA_DATA = {json.dumps(payload, ensure_ascii=False, indent=2)};\n"
    out_file = out_dir / "data.js"
    out_file.write_text(js, encoding="utf-8")
    print(f"OK website/data.js ({out_file.stat().st_size / 1024:.1f} KB, {len(CHARACTERS) + len(GUARDIANS) + len(RESOURCES)} Karten, relative Pfade)")


if __name__ == "__main__":
    main()
