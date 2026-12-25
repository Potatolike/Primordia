#!/usr/bin/env python3
"""
Primordia v4.0 — Single Source of Truth.
Alle Kartendaten, Hüter, Ressourcen, Glossar, Spielregeln, Pfade und Font-Helper
für Kartenrenderer, Druckpipeline, Spreadsheet, Dextrous-CSV, Simulator und Website.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(__file__).resolve().parent

PATHS = {
    "base": BASE_DIR,
    "art": BASE_DIR / "art",
    "characters_art": BASE_DIR / "art" / "characters",
    "guardian_art": BASE_DIR / "art" / "guardians",
    "backgrounds_art": BASE_DIR / "art" / "backgrounds",
    "icons_art": BASE_DIR / "art" / "icons",
    "cardbacks": BASE_DIR / "art" / "cardbacks",
    "scripts": BASE_DIR / "scripts",
    "karten": BASE_DIR / "karten",
    "cards_out": BASE_DIR / "karten" / "einzelkarten",
    "cards_bleed": BASE_DIR / "karten" / "mit_beschnitt",
    "data_out": BASE_DIR / "karten" / "daten",
    "dextrous_export": BASE_DIR / "karten" / "daten" / "dextrous_csv",
    "boosters_out": BASE_DIR / "karten" / "daten" / "booster_collation",
    "xlsx": BASE_DIR / "karten" / "daten" / "Primordia.xlsx",
    "druck": BASE_DIR / "druck",
    "print_home": BASE_DIR / "druck" / "heimdruck",
    "rulebook_out": BASE_DIR / "druck" / "heimdruck" / "regelheft",
    "reference_out": BASE_DIR / "druck" / "heimdruck" / "referenz",
    "binder_out": BASE_DIR / "druck" / "heimdruck" / "sammelordner",
    "pod_cmyk": BASE_DIR / "druck" / "druckerei" / "cmyk_karten",
    "pod_a3": BASE_DIR / "druck" / "druckerei" / "a3_boegen",
    "packaging_out": BASE_DIR / "druck" / "druckerei" / "verpackung",
    "website": BASE_DIR / "website",
    "website_cards": BASE_DIR / "website" / "cards",
    "website_thumbs": BASE_DIR / "website" / "thumbnails",
    "website_downloads": BASE_DIR / "website" / "downloads",
    "docs": BASE_DIR / "docs",
}


# ── Font-Auflösung (Dextrous-Serifen Cambria + klares Noto Sans) ─────────────
def find_serif_font_path(weight: str = "regular") -> str | None:
    """Sucht Cambria (Dextrous-Schrift) oder Georgia/NotoSerif als Fallback."""
    candidates_map = {
        "regular": [
            r"C:\Windows\Fonts\cambria.ttc",
            r"C:\Windows\Fonts\georgia.ttf",
            r"C:\Windows\Fonts\NotoSerif-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
            "/usr/share/fonts/noto/NotoSerif-Regular.ttf",
        ],
        "bold": [
            r"C:\Windows\Fonts\cambriab.ttf",
            r"C:\Windows\Fonts\georgiab.ttf",
            r"C:\Windows\Fonts\NotoSerif-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
            "/usr/share/fonts/noto/NotoSerif-Bold.ttf",
        ],
        "italic": [
            r"C:\Windows\Fonts\cambriai.ttf",
            r"C:\Windows\Fonts\georgiai.ttf",
            r"C:\Windows\Fonts\NotoSerif-Italic.ttf",
            "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
            "/usr/share/fonts/noto/NotoSerif-Italic.ttf",
        ],
        "bolditalic": [
            r"C:\Windows\Fonts\cambriaz.ttf",
            r"C:\Windows\Fonts\georgiaz.ttf",
            r"C:\Windows\Fonts\NotoSerif-BoldItalic.ttf",
            "/usr/share/fonts/truetype/noto/NotoSerif-BoldItalic.ttf",
            "/usr/share/fonts/noto/NotoSerif-BoldItalic.ttf",
        ],
    }
    for path in candidates_map.get(weight.lower(), candidates_map["regular"]):
        if os.path.exists(path):
            return path
    return find_font_path(weight)


def resolve_serif_font(weight: str = "regular", size: int = 24):
    """Lädt Cambria (Dextrous-Display-Schrift) via Pillow."""
    from PIL import ImageFont

    p = find_serif_font_path(weight)
    if p:
        try:
            # cambria.ttc index 0 = Cambria (1 = Cambria Math)
            if p.lower().endswith(".ttc"):
                return ImageFont.truetype(p, size, index=0)
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return resolve_font(weight, size)


# ── Font-Auflösung (Windows + Linux plattformunabhängig) ────────────────────
def find_font_path(weight: str = "regular") -> str | None:
    """Sucht eine installierte Noto-Sans- oder Arial-Schriftart."""
    candidates_map = {
        "regular": [
            r"C:\Windows\Fonts\NotoSans-Regular.ttf",
            "/usr/share/fonts/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ],
        "bold": [
            r"C:\Windows\Fonts\NotoSans-Bold.ttf",
            "/usr/share/fonts/noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ],
        "italic": [
            r"C:\Windows\Fonts\NotoSans-Italic.ttf",
            "/usr/share/fonts/noto/NotoSans-Italic.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf",
            r"C:\Windows\Fonts\ariali.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
        ],
        "bolditalic": [
            r"C:\Windows\Fonts\NotoSans-BoldItalic.ttf",
            "/usr/share/fonts/noto/NotoSans-BoldItalic.ttf",
            r"C:\Windows\Fonts\arialbi.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",
        ],
        "black": [
            r"C:\Windows\Fonts\NotoSans-Bold.ttf",
            "/usr/share/fonts/noto/NotoSans-Black.ttf",
            r"C:\Windows\Fonts\ariblk.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
        ],
        "medium": [
            r"C:\Windows\Fonts\NotoSans-Regular.ttf",
            "/usr/share/fonts/noto/NotoSans-Medium.ttf",
            r"C:\Windows\Fonts\arial.ttf",
        ],
        "light": [
            r"C:\Windows\Fonts\NotoSans-Regular.ttf",
            "/usr/share/fonts/noto/NotoSans-Light.ttf",
            r"C:\Windows\Fonts\arial.ttf",
        ],
    }
    for path in candidates_map.get(weight.lower(), candidates_map["regular"]):
        if os.path.exists(path):
            return path
    return None


def resolve_font(weight: str = "regular", size: int = 24):
    """Lädt eine TrueType-Schriftart via Pillow."""
    from PIL import ImageFont

    p = find_font_path(weight)
    if p:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


# ── Spiel-Metadaten & Konstanten ─────────────────────────────────────────────
GAME_META: Dict[str, Any] = {
    "title": "PRIMORDIA",
    "subtitle": "Das Evolutions-Kartenspiel",
    "version": "5.0",
    "players": "2 Spieler",
    "duration": "20–30 Minuten",
    "age": "Ab 12 Jahren",
    "age_short": "12+",
    "deck_size": 24,
    "max_copies": 3,
    "max_splash": 6,
    "evo_to_win": 10,
    "evo_guardian_cost": 5,
    "evo_guardian_keep": 1,
    "board_limit": 5,
    "hand_limit": 7,
    "opening_hand": 5,
    "starting_takt": 1,            # Start-Pool: 1 Takt (1 MP / 2 WP / 3 ATP) — kein leerer Zug 1!
    "res_deck_size": 30,
    "card_count_total": 37,
    "card_count_characters": 30,
    "card_count_guardians": 3,
    "card_count_resources": 4,
    "booster_price_eur": 1.99,
    "booster_size": 10,
    "sealed_packs": 6,
    "box_24_price_eur": 39.99,
    "box_40_price_eur": 59.99,
    "binder_price_eur": 19.99,
    "crowd_damage_per_excess": 1,  # Verdrängungsschaden pro überschüssigem Charakter
    "crowd_damage_cap": 3,         # Maximaler Verdrängungsschaden pro Zug
    "spore_breakthrough_dmg": 4,   # Hüterschaden bei 3 Sporen (5 mit ent. Paulina)
    "rare_evo_ek": 2,              # Rare-Charaktere bringen 2 EK bei Evolution
    "guardian_inf_cap": 2,         # Max. Infektions-Marker gleichzeitig auf einem Hüter
    "deck_reshuffle_penalty": 2,   # Schaden am Hüter beim Neumischen des Ablagestapels
    "deck_empty_penalty": 2,       # Schaden pro nicht gezogener Karte, wenn Deck UND Ablagestapel leer sind
    "card_w_300": 744,             # 63 mm @ 300 dpi
    "card_h_300": 1040,            # 88 mm @ 300 dpi
    "bleed_px": 36,                # 3 mm @ 300 dpi
    "final_w_300": 816,
    "final_h_300": 1112,
}

# 1 Takt = 1 MP = 2 WP = 3 ATP
TAKT_VALUE: Dict[str, int] = {
    "Pilze": 1,
    "Pflanzen": 2,
    "Bakterien": 3,
}

FACTION_RESOURCE: Dict[str, str] = {
    "Pilze": "MP",
    "Pflanzen": "WP",
    "Bakterien": "ATP",
    "Alle": "EK",
}

FACTION_COLORS: Dict[str, Dict[str, Any]] = {
    "Pilze": {
        "frame": (110, 72, 38),
        "frame_light": (205, 152, 92),
        "bar": (72, 44, 22),
        "accent": (222, 160, 82),
        "primary": (139, 94, 60),
        "dark": (34, 20, 10),
        "hex": "#8B5E3C",
        "hex_light": "#DEA052",
        "bg_file": "mushrooms.png",
        "res_bg_file": "mushrooms.png",
        "res_icon": "MP.png",
        "res_short": "MP",
        "tagline": "Sporen & Ausbreitung",
    },
    "Pflanzen": {
        "frame": (28, 92, 42),
        "frame_light": (106, 196, 110),
        "bar": (18, 64, 28),
        "accent": (110, 204, 114),
        "primary": (46, 125, 50),
        "dark": (10, 32, 14),
        "hex": "#2E7D32",
        "hex_light": "#6ECC72",
        "bg_file": "plants_background.png",
        "res_bg_file": "plants.png",
        "res_icon": "WP.png",
        "res_short": "WP",
        "tagline": "Symbiose & Resilienz",
    },
    "Bakterien": {
        "frame": (18, 68, 148),
        "frame_light": (92, 174, 245),
        "bar": (12, 42, 96),
        "accent": (104, 184, 250),
        "primary": (21, 101, 192),
        "dark": (8, 22, 52),
        "hex": "#1565C0",
        "hex_light": "#68B8FA",
        "bg_file": "bacteria.png",
        "res_bg_file": "bacteria.png",
        "res_icon": "ATP.png",
        "res_short": "ATP",
        "tagline": "Infektion & Verfall",
    },
    "Alle": {
        "frame": (89, 105, 24),
        "frame_light": (162, 186, 68),
        "bar": (54, 66, 14),
        "accent": (33, 142, 200),
        "primary": (89, 105, 24),
        "dark": (34, 42, 10),
        "hex": "#596918",
        "hex_light": "#218EC8",
        "bg_file": "evolutions.png",
        "res_bg_file": "evolutions.png",
        "res_icon": "EK.png",
        "res_short": "EK",
        "tagline": "Evolution & Sieg",
    },
}

RARITY_COLORS: Dict[str, tuple] = {
    "Common": (190, 195, 205),
    "Uncommon": (88, 180, 255),
    "Rare": (255, 208, 64),
    "Guardian": (200, 145, 255),
    "Resource": (225, 190, 95),
}

RARITY_LABELS_DE: Dict[str, str] = {
    "Common": "Common",
    "Uncommon": "Uncommon",
    "Rare": "Rare",
    "Guardian": "Hüter",
    "Resource": "Ressource",
}

# ── Glossar (6 fest definierte Begriffe) ─────────────────────────────────────
GLOSSARY: List[Dict[str, str]] = [
    {
        "term": "Sporen (Marker)",
        "short": "3 Sporen = Entfernen + 4 Hüterschaden",
        "detail": (
            "Liegen auf gegnerischen Charakteren. Sobald ein Charakter 3 Sporen-Marker trägt, "
            "wird er sofort auf den Ablagestapel gelegt und sein Hüter verliert 4 HP "
            "(Sporen-Durchbruch; 5 HP + 1 MP bei entwickelter Paulina Agarim)."
        ),
    },
    {
        "term": "Symbiose (Marker)",
        "short": "Blockt 1 Schaden oder 1 neg. Marker (max. 3)",
        "detail": (
            "Liegen auf eigenen Charakteren (höchstens 3 pro Charakter). Wird der Charakter von "
            "Schaden oder einem negativen Marker (Sporen, Infektion, Lähmung) getroffen, entferne "
            "stattdessen 1 Symbiose-Marker, um genau 1 Schaden oder 1 Marker zu verhindern."
        ),
    },
    {
        "term": "Infektion (Marker)",
        "short": "1 Sch./Zug (baut 1 ab); ab 2: +1 Takt Kosten",
        "detail": (
            "Auf gegnerischen Charakteren oder dem gegnerischen Hüter (max. 2 auf dem Hüter). "
            "Zu Beginn des Zuges seines Besitzers erleidet das Ziel 1 Schaden pro Infektions-Marker, "
            "danach wird 1 Marker entfernt. Auf Charakteren kostet eine aktive Fähigkeit ab 2 Markern "
            "+1 Takt extra. Jede Heilung ab 2 HP am Hüter entfernt zusätzlich 1 Infektions-Marker."
        ),
    },
    {
        "term": "Lähmung (Marker)",
        "short": "Keine aktive Fähigkeit im nächsten Zug",
        "detail": (
            "Ein gelähmter Charakter kann in seinem nächsten Zug seine aktive Fähigkeit nicht "
            "einsetzen (passive Effekte bleiben aktiv). Der Marker wird am Ende jenes Zuges entfernt."
        ),
    },
    {
        "term": "Gift-Immunität",
        "short": "Immun gegen neue Sporen & Infektion",
        "detail": (
            "Ein geschütztes Ziel kann bis zum angegebenen Zeitpunkt keine neuen Sporen- oder "
            "Infektions-Marker erhalten (bereits liegende Marker bleiben davon unberührt)."
        ),
    },
    {
        "term": "Verdrängung",
        "short": "Mehr Charaktere = 1 Sch./Überschuss (max. 3)",
        "detail": (
            "Am Ende deiner Aktionsphase (ab Runde 2): Hast du mehr Charaktere auf dem Feld als "
            "dein Gegner, verliert der gegnerische Hüter 1 HP pro überschüssigem Charakter (höchstens 3 HP pro Zug)."
        ),
    },
]

# ── Hüter (3) ────────────────────────────────────────────────────────────────
GUARDIANS: List[Dict[str, Any]] = [
    {
        "code": "PRM-G001",
        "dextrous_num": "G0002",
        "file_slug": "Agarus",
        "name": "Paulina Agarim",
        "short_name": "Agarus",
        "faction": "Pilze",
        "rarity": "Guardian",
        "hp": 26,
        "res_type": "MP",
        "res_per_round": 1,
        "evo_res_bonus": 1,       # Gesamt 2 MP/Runde nach Entwicklung
        "evo_burst": 2,           # Sofort +2 MP bei Entwicklung
        "ability_cost": 1,
        "ability_name": "Myzel-Netzwerk",
        "ability": "1×/Zug (1 MP): Lege 1 Sporen-Marker auf einen gegnerischen Charakter ODER ziehe 1 Karte, falls du 3+ Charaktere kontrollierst.",
        "evo_ability_name": "Sporenwolke",
        "evo_ability": "Passiv: Immer wenn ein gegnerischer Charakter durch 3 Sporen entfernt wird, verliert der gegnerische Hüter +1 zusätzlichen HP (gesamt 5) und du erhältst +1 MP.",
        "art_file": "agarus.png",
        "res_icon": "MP.png",
        "flavour": "Forscherin des uralten Myzels. Ihr Sporennetzwerk durchdringt den gesamten Waldboden.",
    },
    {
        "code": "PRM-G002",
        "dextrous_num": "G0001",
        "file_slug": "Oakus",
        "name": "Bettina Eichler",
        "short_name": "Oakus",
        "faction": "Pflanzen",
        "rarity": "Guardian",
        "hp": 22,
        "res_type": "WP",
        "res_per_round": 2,
        "evo_res_bonus": 2,       # Gesamt 4 WP/Runde nach Entwicklung
        "evo_burst": 4,           # Sofort +4 WP bei Entwicklung
        "ability_cost": 0,
        "ability_name": "Symbiose-Ring",
        "ability": "Passiv: Der erste eigene Charakter, den du pro Zug beschwörst, kommt mit 1 Symbiose-Marker ins Spiel.",
        "evo_ability_name": "Wurzelgeflecht",
        "evo_ability": "1×/Zug (2 WP): Entferne alle negativen Marker von einem eigenen Ziel und heile 2 HP an deinem Hüter oder einem eigenen Charakter.",
        "art_file": "oakus.png",
        "res_icon": "WP.png",
        "flavour": "Hüterin der Waldsymbiose. Wo ihre Wurzeln reichen, schützt das Ökosystem sich selbst.",
    },
    {
        "code": "PRM-G003",
        "dextrous_num": "G0003",
        "file_slug": "Staphylus",
        "name": "Staphylus",
        "short_name": "Staphylus",
        "faction": "Bakterien",
        "rarity": "Guardian",
        "hp": 18,
        "res_type": "ATP",
        "res_per_round": 3,
        "evo_res_bonus": 3,       # Gesamt 6 ATP/Runde nach Entwicklung
        "evo_burst": 6,           # Sofort +6 ATP bei Entwicklung
        "ability_cost": 3,
        "ability_name": "Biofilm",
        "ability": "1×/Zug (3 ATP): Lege 1 Infektions-Marker auf einen gegnerischen Charakter.",
        "evo_ability_name": "Resistenz",
        "evo_ability": "Passiv: Deine Bakterien erleiden bei 3 Sporen 2 Schaden (Sporen auf 0) statt entfernt zu werden. 1×/Zug (3 ATP): 1 Infektion auf jeden gegn. Charakter.",
        "art_file": "staphylus.png",
        "res_icon": "ATP.png",
        "flavour": "Mikrobiologin der extremen Anpassung. Ihre Kulturen überdauern jedes Gegenmittel.",
    },
]

# ── Charakterkarten (30 — je Fraktion: 6 Grundlage + 4 Kombo; 4C / 3U / 3R) ───
CHARACTERS: List[Dict[str, Any]] = [
    # ══════════════ PILZE (1–3 MP, Basis-Takt 1 MP) ══════════════
    {
        "code": "PRM-C001", "dextrous_num": "C0001", "file_slug": "Fliegenpilz",
        "name": "Fliegenpilz", "scientific_name": "Amanita muscaria",
        "faction": "Pilze", "rarity": "Common", "role": "Grundlage",
        "cost": 1, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "+1 MP / GZ: 1 Sporen",
        "immediate": "+1 MP im eigenen Zug; im Gegnerzug: 1 Sporen-Marker auf einen gegnerischen Charakter.",
        "ability_name": "Muscimol-Gift",
        "ability": "Lege 2 Sporen-Marker und füge 1 Schaden auf einen gegnerischen Charakter zu.",
        "evo_condition": "2+ Sporen auf einem gegn. Charakter (oder Gegner diesen Zug durch Sporen entfernt).",
        "flavour": "Sein leuchtend roter Hut warnt vor Muscimol — einem Wirkstoff, der das Nervensystem täuscht.",
        "res_icon": "MP.png", "art_file": "fliegenpilz.png",
    },
    {
        "code": "PRM-C002", "dextrous_num": "C0002", "file_slug": "Schimmel_A_Fleming",
        "name": "Schimmel (A. Fleming)", "scientific_name": "Penicillium notatum",
        "faction": "Pilze", "rarity": "Common", "role": "Grundlage",
        "cost": 2, "hp": 4, "act_cost": 0, "is_passive": False,
        "immediate_short": "+1 MP / 1 Marker weg",
        "immediate": "+1 MP ODER entferne 1 negativen Marker von einem eigenen Ziel.",
        "ability_name": "Penicillin",
        "ability": "Entferne alle negativen Marker von einem eigenen Ziel und heile 1 HP (oder heile 2 HP am Hüter).",
        "evo_condition": "In diesem Zug mind. 1 neg. Marker entfernt oder 2+ HP geheilt.",
        "flavour": "Quelle für Penicillin G, das erste Antibiotikum — rettet bis heute Millionen Leben.",
        "res_icon": "MP.png", "art_file": "penicillium_notatum.png",
    },
    {
        "code": "PRM-C003", "dextrous_num": "C0003", "file_slug": "Mutterkorn",
        "name": "Mutterkorn", "scientific_name": "Claviceps purpurea",
        "faction": "Pilze", "rarity": "Common", "role": "Grundlage",
        "cost": 2, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "Blocke nächste 2 Sch.",
        "immediate": "Verhindere die nächsten 2 Schaden an einem eigenen Ziel bis zum Ende dieses Zuges.",
        "ability_name": "Ergot-Alkaloid",
        "ability": "Füge einem gegnerischen Charakter 2 Schaden zu und heile 2 HP am eigenen Hüter.",
        "evo_condition": "2+ Schaden verursacht ODER Hüter geheilt mit 2+ Charakteren auf dem Feld.",
        "flavour": "Liefert Ergotalkaloide, die einst gegen Migräne und in der Geburtshilfe eingesetzt wurden.",
        "res_icon": "MP.png", "art_file": "claviceps_purpurea.png",
    },
    {
        "code": "PRM-C009", "dextrous_num": "C0009", "file_slug": "Backhefe",
        "name": "Backhefe", "scientific_name": "Saccharomyces cerevisiae",
        "faction": "Pilze", "rarity": "Common", "role": "Grundlage",
        "cost": 1, "hp": 4, "act_cost": 0, "is_passive": False,
        "immediate_short": "+2 MP (eigener Zug)",
        "immediate": "+2 MP (nur im eigenen Zug einsetzbar).",
        "ability_name": "Gärung",
        "ability": "Erhalte +1 MP und entferne 1 negativen Marker von einem eigenen Charakter.",
        "evo_condition": "Du hast in diesem Zug insgesamt 3+ MP ausgegeben.",
        "flavour": "Unscheinbarer Kraftprotz: vergärt Zucker, bildet B-Vitamine und schützt den Darm.",
        "res_icon": "MP.png", "art_file": "saccharomyces_cerevisiae.png",
    },
    {
        "code": "PRM-C005", "dextrous_num": "C0005", "file_slug": "Aspergillus_terreus",
        "name": "Aspergillus terreus", "scientific_name": "Aspergillus terreus",
        "faction": "Pilze", "rarity": "Uncommon", "role": "Kombo",
        "cost": 2, "hp": 3, "act_cost": 1, "is_passive": False,
        "immediate_short": "Charakter +2 HP (Zug)",
        "immediate": "Ein eigener Charakter erhält +2 HP bis zum Ende des Zuges.",
        "ability_name": "Lovastatin-Schub",
        "ability": "Ein anderer eigener Charakter erhält +1 HP und darf seine Fähigkeit diesen Zug gratis erneut nutzen.",
        "evo_condition": "Du hast in diesem Zug 2+ Charakterfähigkeiten aktiviert.",
        "flavour": "Produziert Lovastatin — ein Meilenstein unter den Cholesterinsenkern.",
        "res_icon": "MP.png", "art_file": "aspergillus_terreus.png",
    },
    {
        "code": "PRM-C006", "dextrous_num": "C0006", "file_slug": "Shiitake",
        "name": "Shiitake", "scientific_name": "Lentinula edodes",
        "faction": "Pilze", "rarity": "Uncommon", "role": "Grundlage",
        "cost": 2, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "Heile 2 HP am Hüter",
        "immediate": "Heile 2 HP an deinem Hüter.",
        "ability_name": "Lentinan-Stärkung",
        "ability": "Heile 3 HP am Hüter (4 entw.), gib eigenem Charakter +1 HP und 1 Sporen auf einen Gegner.",
        "evo_condition": "Du kontrollierst 3+ Charaktere gleichzeitig auf dem Feld.",
        "flavour": "Enthält Lentinan, ein Polysaccharid, das die menschliche Immunabwehr unterstützt.",
        "res_icon": "MP.png", "art_file": "lentinula_edodes.png",
    },
    {
        "code": "PRM-C007", "dextrous_num": "C0007", "file_slug": "Reishi",
        "name": "Reishi", "scientific_name": "Ganoderma lucidum",
        "faction": "Pilze", "rarity": "Uncommon", "role": "Grundlage",
        "cost": 2, "hp": 4, "act_cost": 0, "is_passive": False,
        "immediate_short": "Ziehe 1 Karte",
        "immediate": "Ziehe 1 Charakterkarte von deinem Deck.",
        "ability_name": "Vitalpilz",
        "ability": "Reishi +1 HP (max. 7) und +1 Symbiose; hat Reishi 5+ HP, ziehe zusätzlich 1 Karte.",
        "evo_condition": "Reishi hat 5+ HP und mind. 1 gegnerischen Zug überlebt.",
        "flavour": "Als Pilz der Unsterblichkeit verehrt — reich an Triterpenen und Beta-Glucanen.",
        "res_icon": "MP.png", "art_file": "ganoderma_lucidum.png",
    },
    {
        "code": "PRM-C004", "dextrous_num": "C0004", "file_slug": "Tolypocladium_inflatum",
        "name": "Tolypocladium inflatum", "scientific_name": "Tolypocladium inflatum",
        "faction": "Pilze", "rarity": "Rare", "role": "Kombo",
        "cost": 2, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "+1 MP / -1 Symbiose",
        "immediate": "+1 MP im eigenen Zug; im Gegnerzug: entferne 1 Symbiose-Marker vom Gegner.",
        "ability_name": "Immunsuppression",
        "ability": "Entferne alle Symbiose von bis zu 2 gegn. Charakteren; lege je 1 Sporen & füge je 1 Schaden zu.",
        "evo_condition": "Mind. 2 gegnerische Charaktere tragen je 1+ Sporen-Marker.",
        "flavour": "Lieferant von Ciclosporin — erst damit wurden Organtransplantationen dauerhaft möglich.",
        "res_icon": "MP.png", "art_file": "tolypocladium_inflatum.png",
    },
    {
        "code": "PRM-C008", "dextrous_num": "C0008", "file_slug": "Cordyceps_sinensis",
        "name": "Cordyceps sinensis", "scientific_name": "Ophiocordyceps sinensis",
        "faction": "Pilze", "rarity": "Rare", "role": "Kombo",
        "cost": 3, "hp": 5, "act_cost": 1, "is_passive": False,
        "immediate_short": "1 Sporen + 1 Schaden",
        "immediate": "Lege 1 Sporen-Marker und füge 1 Schaden auf einen gegnerischen Charakter zu.",
        "ability_name": "Parasitäre Übernahme",
        "ability": "1 Sporen + 1 Schaden an JEDEN Gegner (hat er schon 2+ Sporen: sofort +1 Extra-Sporen!).",
        "evo_condition": "Gesamt 3+ Sporen auf dem gegn. Feld (oder Gegner diesen Zug durch Sporen entfernt).",
        "flavour": "Übernimmt im Hochgebirge Insektenwirte und wächst anschließend aus deren Körper hervor.",
        "res_icon": "MP.png", "art_file": "cordyceps_sinensis.png",
    },
    {
        "code": "PRM-C010", "dextrous_num": "C0010", "file_slug": "Zauberpilz",
        "name": "Zauberpilz", "scientific_name": "Psilocybe cubensis",
        "faction": "Pilze", "rarity": "Rare", "role": "Kombo",
        "cost": 2, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "1 Lähmung auf Gegner",
        "immediate": "Lege 1 Lähmungs-Marker auf einen gegnerischen Charakter.",
        "ability_name": "Psilocybin-Rausch",
        "ability": "Lähme 1 Gegner + 1 Sporen. War er schon gelähmt oder trug Sporen: ziehe 1 Karte & 1 Sch. am Hüter.",
        "evo_condition": "Ein gegn. Charakter ist gelähmt und du hast 2+ Charaktere auf dem Feld.",
        "flavour": "Psilocybin wird im Körper zu Psilocin; erforscht gegen Depressionen und PTBS.",
        "res_icon": "MP.png", "art_file": "psilocybe_cubensis.png",
    },

    # ══════════════ PFLANZEN (2–5 WP, Basis-Takt 2 WP) ══════════════
    {
        "code": "PRM-C011", "dextrous_num": "C0011", "file_slug": "Holunder",
        "name": "Holunder", "scientific_name": "Sambucus nigra",
        "faction": "Pflanzen", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "+1 Symbiose (eigen)",
        "immediate": "Lege 1 Symbiose-Marker auf einen eigenen Charakter.",
        "ability_name": "Flavonoid-Schutz",
        "ability": "Gib bis zu 2 eigenen Charakteren je 1 Symbiose; bei 3+ Symbiose gesamt zusätzlich 1 Sch. am Gegner.",
        "evo_condition": "Insgesamt 3+ Symbiose-Marker liegen auf deinen Charakteren.",
        "flavour": "Reich an Vitamin C und Flavonoiden — stärkt die Abwehr gegen Infekte.",
        "res_icon": "WP.png", "art_file": "Sambucus_nigra.png",
    },
    {
        "code": "PRM-C013", "dextrous_num": "C0013", "file_slug": "Weide",
        "name": "Weide", "scientific_name": "Salix alba",
        "faction": "Pflanzen", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 4, "act_cost": 0, "is_passive": False,
        "immediate_short": "Alle Sporen/Inf. weg",
        "immediate": "Entferne alle Sporen- und Infektions-Marker von einem eigenen Charakter.",
        "ability_name": "Salicylsäure",
        "ability": "Entferne bis zu 2 neg. Marker (+1 HP je Marker); gab es keine Marker: erhalte +1 WP.",
        "evo_condition": "In diesem Zug mind. 1 neg. Marker entfernt ODER 2 eigene Charaktere haben Symbiose.",
        "flavour": "Aus ihrer Rinde stammt Salicylsäure — das chemische Vorbild für Aspirin.",
        "res_icon": "WP.png", "art_file": "salix_alba.png",
    },
    {
        "code": "PRM-C015", "dextrous_num": "C0015", "file_slug": "Chinarinde",
        "name": "Chinarinde", "scientific_name": "Cinchona officinalis",
        "faction": "Pflanzen", "rarity": "Common", "role": "Grundlage",
        "cost": 4, "hp": 5, "act_cost": 1, "is_passive": False,
        "immediate_short": "+2 WP / Heile 2 HP",
        "immediate": "+2 WP (eigener Zug) ODER heile 2 HP an deinem Hüter.",
        "ability_name": "Chinin-Therapie",
        "ability": "Heile 3 HP am Hüter, entferne 1 neg. Marker und füge einem Gegner 1 Schaden zu.",
        "evo_condition": "Hüter hat 18+ HP (oder 3+ HP geheilt) und 2+ eigene Charaktere liegen.",
        "flavour": "Chinin aus ihrer Rinde rettete über Jahrhunderte unzählige Menschen vor Malaria.",
        "res_icon": "WP.png", "art_file": "cinchona_officinalis.png",
    },
    {
        "code": "PRM-C019", "dextrous_num": "C0019", "file_slug": "Tee",
        "name": "Tee", "scientific_name": "Camellia sinensis",
        "faction": "Pflanzen", "rarity": "Common", "role": "Grundlage",
        "cost": 2, "hp": 3, "act_cost": 0, "is_passive": False,
        "immediate_short": "+2 WP (eigener Zug)",
        "immediate": "+2 WP (nur im eigenen Zug einsetzbar).",
        "ability_name": "Coffein-Kick",
        "ability": "Erhalte +2 WP; ein eigener Charakter erhält +1 HP bis zum Ende des Zuges.",
        "evo_condition": "Du hast in diesem Zug insgesamt 6+ WP ausgegeben.",
        "flavour": "Polyphenole schützen Zellen, Coffein hält den Stoffwechsel wach.",
        "res_icon": "WP.png", "art_file": "camellia_sinensis.png",
    },
    {
        "code": "PRM-C016", "dextrous_num": "C0016", "file_slug": "Rauwolfia",
        "name": "Rauwolfia", "scientific_name": "Rauvolfia serpentina",
        "faction": "Pflanzen", "rarity": "Uncommon", "role": "Kombo",
        "cost": 4, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "Halbiere nächsten Sch.",
        "immediate": "Halbiere den nächsten Schaden an einem eigenen Ziel (aufgerundet verhindert).",
        "ability_name": "Reserpin-Ruhe",
        "ability": "Hüterschaden −2 bis nächster Zug & lähme 1 Gegner; nahm Hüter 0 Sch. letzten Zug: ziehe 1 Karte.",
        "evo_condition": "Ein gegn. Charakter ist gelähmt ODER dein Hüter nahm letzten Zug 0 Schaden.",
        "flavour": "Reserpin dämpft Überreaktionen — früher ein Mittel gegen Bluthochdruck.",
        "res_icon": "WP.png", "art_file": "rauvolfia_serpentina.png",
    },
    {
        "code": "PRM-C017", "dextrous_num": "C0017", "file_slug": "Purpur-Sonnenhut",
        "name": "Purpur-Sonnenhut", "scientific_name": "Echinacea purpurea",
        "faction": "Pflanzen", "rarity": "Uncommon", "role": "Grundlage",
        "cost": 4, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "+2 auf nächsten Sch.",
        "immediate": "Dein nächster Schaden in diesem Zug wird um +2 erhöht.",
        "ability_name": "Immunboost",
        "ability": "2 Schaden an gegn. Charakter; deine Fähigkeiten & Verdrängung machen diesen Zug je +1 Schaden.",
        "evo_condition": "Du hast in diesem Zug insgesamt 3+ Schaden verursacht.",
        "flavour": "Aktiviert die Abwehrreaktion des Körpers gegen fremde Eindringlinge.",
        "res_icon": "WP.png", "art_file": "echinacea_purpurea.png",
    },
    {
        "code": "PRM-C020", "dextrous_num": "C0020", "file_slug": "Mariendistel",
        "name": "Mariendistel", "scientific_name": "Silybum marianum",
        "faction": "Pflanzen", "rarity": "Uncommon", "role": "Kombo",
        "cost": 4, "hp": 5, "act_cost": 1, "is_passive": False,
        "immediate_short": "Gift-Immun (Zug)",
        "immediate": "1 eigenes Ziel erhält Gift-Immunität bis zum Ende dieses Zuges.",
        "ability_name": "Silymarin-Schild",
        "ability": "Alle eigenen Ziele Gift-Immun + 1 Symbiose; 1 Sch. an 1 Gegner je 2 eigene Symbiose-Marker.",
        "evo_condition": "Mariendistel hat 1 gegn. Zug überlebt ODER du hast 3+ Symbiose auf dem Feld.",
        "flavour": "Silymarin stabilisiert Zellmembranen der Leber und blockiert Gifte.",
        "res_icon": "WP.png", "art_file": "silybum_marianum.png",
    },
    {
        "code": "PRM-C012", "dextrous_num": "C0012", "file_slug": "Fingerhut",
        "name": "Fingerhut", "scientific_name": "Digitalis purpurea",
        "faction": "Pflanzen", "rarity": "Rare", "role": "Grundlage",
        "cost": 5, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "2 Schaden an Gegner",
        "immediate": "Füge einem gegnerischen Charakter 2 Schaden zu.",
        "ability_name": "Digoxin-Gift",
        "ability": "Füge einem gegn. Charakter 4 Schaden zu. Überschuss-Schaden trifft den gegnerischen Hüter.",
        "evo_condition": "In diesem Zug einen gegnerischen Charakter auf 0 HP reduziert.",
        "flavour": "Herzglykoside wie Digoxin wirken präzise — eine Frage der Dosis zwischen Heilung und Gift.",
        "res_icon": "WP.png", "art_file": "digitalis_purpurea.png",
    },
    {
        "code": "PRM-C014", "dextrous_num": "C0014", "file_slug": "Schlafmohn",
        "name": "Schlafmohn", "scientific_name": "Papaver somniferum",
        "faction": "Pflanzen", "rarity": "Rare", "role": "Kombo",
        "cost": 5, "hp": 5, "act_cost": 2, "is_passive": False,
        "immediate_short": "1 Karte + Heile 2 HP",
        "immediate": "Ziehe 1 Charakterkarte und heile 2 HP an deinem Hüter.",
        "ability_name": "Opioid-Betäubung",
        "ability": "Hüter ignoriert Effekte & Verdrängung bis nächster Zug; lähme 1 Gegner und ziehe 1 Karte.",
        "evo_condition": "Du kontrollierst 3+ Charaktere ODER 2+ Symbiose & 1 gelähmter Gegner.",
        "flavour": "Morphin und Codein schalten Schmerzsignale aus — mächtige wie riskante Alkaloide.",
        "res_icon": "WP.png", "art_file": "papaver_somniferum.png",
    },
    {
        "code": "PRM-C018", "dextrous_num": "C0018", "file_slug": "Gemeiner_Bärlapp",
        "name": "Gemeiner Bärlapp", "scientific_name": "Lycopodium clavatum",
        "faction": "Pflanzen", "rarity": "Rare", "role": "Kombo",
        "cost": 4, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "1 Sch. an ALLE Gegner",
        "immediate": "Füge ALLEN gegnerischen Charakteren 1 Schaden zu.",
        "ability_name": "Sporenexplosion",
        "ability": "Lege Bärlapp ab: 3 Schaden an ALLEN gegn. Charakteren und 3 Schaden am gegn. Hüter.",
        "evo_condition": "Trifft Sporenexplosion 2+ gegn. Charaktere, erhältst du sofort 2 EK.",
        "flavour": "Seine extrem feinen Sporen entzünden sich in der Luft wie eine Mehlstaubexplosion.",
        "res_icon": "WP.png", "art_file": "lycopodium_clavatum.png",
    },

    # ══════════════ BAKTERIEN (3–7 ATP, Basis-Takt 3 ATP) ══════════════
    {
        "code": "PRM-C021", "dextrous_num": "C0021", "file_slug": "Staphylococcus_Aureus",
        "name": "Staphylococcus aureus", "scientific_name": "Staphylococcus aureus",
        "faction": "Bakterien", "rarity": "Common", "role": "Grundlage",
        "cost": 5, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "+3 ATP / 1 Infektion",
        "immediate": "+3 ATP (eigener Zug) ODER 1 Infektions-Marker auf einen gegnerischen Charakter.",
        "ability_name": "Hautbesiedlung",
        "ability": "Lege 1 Infektions-Marker auf einen gegnerischen Charakter und füge ihm 1 Schaden zu.",
        "evo_condition": "Ein gegn. Charakter trägt 2+ Infektion ODER wurde diesen Zug besiegt.",
        "flavour": "Lebt friedlich auf der Haut — doch in Wunden verursacht es hartnäckige Infektionen.",
        "res_icon": "ATP.png", "art_file": "staphylococcus_aureus.png",
    },
    {
        "code": "PRM-C023", "dextrous_num": "C0023", "file_slug": "Escherichia_coli",
        "name": "Escherichia coli", "scientific_name": "Escherichia coli",
        "faction": "Bakterien", "rarity": "Common", "role": "Grundlage",
        "cost": 5, "hp": 4, "act_cost": 0, "is_passive": False,
        "immediate_short": "+3 ATP (eigener Zug)",
        "immediate": "+3 ATP (nur im eigenen Zug einsetzbar).",
        "ability_name": "Biotechnologie",
        "ability": "Heile 2 HP an deinem Hüter und ziehe 1 Karte (bei 7 Handkarten: +2 ATP).",
        "evo_condition": "In diesem Zug 6+ ATP ausgegeben ODER 2+ HP geheilt.",
        "flavour": "Das Arbeitstier der Biotechnologie — produziert unter anderem menschliches Insulin.",
        "res_icon": "ATP.png", "art_file": "escherichia_coli.png",
    },
    {
        "code": "PRM-C025", "dextrous_num": "C0025", "file_slug": "Lactobacillus_rhamnosus",
        "name": "Lactobacillus rhamnosus", "scientific_name": "Lactobacillus rhamnosus",
        "faction": "Bakterien", "rarity": "Common", "role": "Grundlage",
        "cost": 4, "hp": 4, "act_cost": 0, "is_passive": False,
        "immediate_short": "2 neg. Marker weg",
        "immediate": "Entferne bis zu 2 negative Marker von einem eigenen Ziel.",
        "ability_name": "Darmflora-Boost",
        "ability": "Erhalte +3 ATP und entferne 1 negativen Marker von einem eigenen Bakterien-Charakter.",
        "evo_condition": "Du kontrollierst 2+ Bakterien-Charaktere gleichzeitig auf dem Feld.",
        "flavour": "Nützlicher Begleiter im Darm: verdrängt Erreger und stärkt die Barriere.",
        "res_icon": "ATP.png", "art_file": "lactobacillus_rhamnosus.png",
    },
    {
        "code": "PRM-C029", "dextrous_num": "C0029", "file_slug": "Akkermansia_muciniphila",
        "name": "Akkermansia muciniphila", "scientific_name": "Akkermansia muciniphila",
        "faction": "Bakterien", "rarity": "Common", "role": "Grundlage",
        "cost": 5, "hp": 5, "act_cost": 1, "is_passive": False,
        "immediate_short": "+2 HP & Gift-Immun",
        "immediate": "1 eigener Charakter erhält +2 HP und Gift-Immunität bis zum Zugende.",
        "ability_name": "Schleimbarriere",
        "ability": "Eigenem Charakter +1 Symbiose & heile 2 HP; füge 1 gegn. Charakter 1 Schaden zu.",
        "evo_condition": "Akkermansia hat 4+ HP und mind. 1 gegnerischen Zug überlebt.",
        "flavour": "Erneuert die schützende Schleimschicht der Darmwand und fördert die Stoffwechselgesundheit.",
        "res_icon": "ATP.png", "art_file": "akkermansia_muciniphila.png",
    },
    {
        "code": "PRM-C022", "dextrous_num": "C0022", "file_slug": "Streptomyces_griseus",
        "name": "Streptomyces griseus", "scientific_name": "Streptomyces griseus",
        "faction": "Bakterien", "rarity": "Uncommon", "role": "Kombo",
        "cost": 6, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "Symbiose weg (Gegner)",
        "immediate": "Entferne alle Symbiose-Marker von einem gegnerischen Charakter.",
        "ability_name": "Streptomycin",
        "ability": "Entferne alle Symbiose von bis zu 2 Gegnern; lege je 1 Infektion & füge je 1 Schaden zu.",
        "evo_condition": "Gesamt 3+ Infektions-Marker liegen auf gegnerischen Zielen.",
        "flavour": "Produziert Streptomycin — das erste wirksame Antibiotikum gegen Tuberkulose.",
        "res_icon": "ATP.png", "art_file": "streptomyces_griseus.png",
    },
    {
        "code": "PRM-C027", "dextrous_num": "C0027", "file_slug": "Helicobacter_pylori",
        "name": "Helicobacter pylori", "scientific_name": "Helicobacter pylori",
        "faction": "Bakterien", "rarity": "Uncommon", "role": "Grundlage",
        "cost": 6, "hp": 4, "act_cost": 0, "is_passive": True,
        "immediate_short": "2 Schaden am Hüter",
        "immediate": "Füge dem gegnerischen Hüter sofort 2 direkten Schaden zu.",
        "ability_name": "Schleichende Gefahr",
        "ability": "Passiv: Zu Beginn jedes eigenen Zuges verliert der gegn. Hüter 1 HP und du erhältst +1 ATP.",
        "evo_condition": "Helicobacter hat 2 volle eigene Runden auf dem Feld überlebt.",
        "flavour": "Überlebt in Magensäure und bleibt oft jahrelang unbemerkt, bis Geschwüre entstehen.",
        "res_icon": "ATP.png", "art_file": "helicobacter_pylori.png",
    },
    {
        "code": "PRM-C028", "dextrous_num": "C0028", "file_slug": "Salmonella_enterica",
        "name": "Salmonella enterica", "scientific_name": "Salmonella enterica",
        "faction": "Bakterien", "rarity": "Uncommon", "role": "Grundlage",
        "cost": 6, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "2 Sch. + 1 Infektion",
        "immediate": "Füge einem gegn. Charakter 2 Schaden zu und lege 1 Infektions-Marker auf ihn.",
        "ability_name": "Lebensmittelvergiftung",
        "ability": "Füge einem gegn. Charakter 3 Schaden zu und lege 1 Infektions-Marker auf ihn.",
        "evo_condition": "In diesem Zug einen gegn. Charakter besiegt ODER auf 2+ Infektion gebracht.",
        "flavour": "Auslöser schwerer Magen-Darm-Infekte — breitet sich rasant in Lebensmitteln aus.",
        "res_icon": "ATP.png", "art_file": "salmonella_enterica.png",
    },
    {
        "code": "PRM-C024", "dextrous_num": "C0024", "file_slug": "Clostridium_botulinum",
        "name": "Clostridium botulinum", "scientific_name": "Clostridium botulinum",
        "faction": "Bakterien", "rarity": "Rare", "role": "Kombo",
        "cost": 7, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "1 Lähmung + 1 Karte",
        "immediate": "1 Lähmungs-Marker auf einen gegnerischen Charakter und ziehe 1 Charakterkarte.",
        "ability_name": "Botox-Lähmung",
        "ability": "Bis zu 2 Gegner je 1 Lähmung & 1 Schaden; bei 2 getroffenen Zielen ziehe 1 Karte.",
        "evo_condition": "Mind. 2 gegn. Charaktere sind gelähmt (oder Gegner hat 0 ungelähmte).",
        "flavour": "Sein Neurotoxin ist eines der stärksten Gifte — in Winzdosen hilft es in der Medizin.",
        "res_icon": "ATP.png", "art_file": "clostridium_botulinum.png",
    },
    {
        "code": "PRM-C026", "dextrous_num": "C0026", "file_slug": "Treponema_pallidum",
        "name": "Treponema pallidum", "scientific_name": "Treponema pallidum",
        "faction": "Bakterien", "rarity": "Rare", "role": "Kombo",
        "cost": 7, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "2 Sch. (ign. Symbiose)",
        "immediate": "2 Schaden an gegnerischem Ziel (ignoriert Symbiose-Marker).",
        "ability_name": "Gewebe-Penetration",
        "ability": "Ignoriert Symbiose & Immunität: 3 Sch. + 1 Infektion an Gegner (oder am gegn. Hüter!).",
        "evo_condition": "Gegnerisches Ziel hat durch Treponema Schaden erlitten und trägt 1+ Infektion.",
        "flavour": "Schraubt sich mit seiner charakteristischen Spiralform tief durch Gewebebarrieren.",
        "res_icon": "ATP.png", "art_file": "treponema_pallidum.png",
    },
    {
        "code": "PRM-C030", "dextrous_num": "C0030", "file_slug": "Mycobacterium_tuberculosis",
        "name": "Mycobacterium tuberculosis", "scientific_name": "Mycobacterium tuberculosis",
        "faction": "Bakterien", "rarity": "Rare", "role": "Kombo",
        "cost": 7, "hp": 5, "act_cost": 2, "is_passive": False,
        "immediate_short": "1 Infektion auf Hüter",
        "immediate": "Lege 1 Infektions-Marker direkt auf den gegnerischen Hüter.",
        "ability_name": "Langsamer Verfall",
        "ability": "1 Infektion auf gegn. Hüter + 1 Sch. an ALLE Gegner (hat Hüter 2 Inf.: +2 Zusatzschaden!).",
        "evo_condition": "Der gegnerische Hüter trägt insgesamt 2+ Infektions-Marker.",
        "flavour": "Berüchtigt für ihre Latenz — eine der folgenreichsten Infektionskrankheiten der Geschichte.",
        "res_icon": "ATP.png", "art_file": "mycobacterium_tuberculosis.png",
    },
]

# ── Ressourcen- & Evolutionskarten (4) ───────────────────────────────────────
RESOURCES: List[Dict[str, Any]] = [
    {
        "code": "PRM-R001", "file_slug": "MP", "symbol": "MP",
        "name": "Myzelpunkte", "faction": "Pilze", "rarity": "Resource",
        "bg_file": "mushrooms.png", "icon_file": "MP.png",
        "subtitle": "Basis-Takt: 1 MP",
        "rule": "Bleiben im Pool, bis du sie ausgibst.\nBasis-Aktion (1 MP): Lege 1 Sporen-Marker auf einen gegnerischen Charakter.\nBei 3 Sporen: Charakter ablegen + 4 Schaden am Hüter.\nCross-Faction: Wird automatisch zu deiner Hüter-Ressource.",
    },
    {
        "code": "PRM-R002", "file_slug": "WP", "symbol": "WP",
        "name": "Wachstumspunkte", "faction": "Pflanzen", "rarity": "Resource",
        "bg_file": "plants.png", "icon_file": "WP.png",
        "subtitle": "Basis-Takt: 2 WP",
        "rule": "Bleiben im Pool, bis du sie ausgibst.\nBasis-Aktion (2 WP): Lege 1 Symbiose-Marker auf einen eigenen Charakter ODER füge 1 Schaden an einem gegnerischen Charakter zu.\nSymbiose blockt 1 Schaden oder 1 neg. Marker.\nCross-Faction: Wird automatisch zu deiner Hüter-Ressource.",
    },
    {
        "code": "PRM-R003", "file_slug": "ATP", "symbol": "ATP",
        "name": "Adenosintriphosphat", "faction": "Bakterien", "rarity": "Resource",
        "bg_file": "bacteria.png", "icon_file": "ATP.png",
        "subtitle": "Basis-Takt: 3 ATP",
        "rule": "Bleiben im Pool, bis du sie ausgibst.\nBasis-Aktion (3 ATP): Lege 1 Infektions-Marker auf einen gegnerischen Charakter.\nInfektion: 1 Sch./Zug (baut 1 ab); ab 2: +1 Takt Kosten.\nCross-Faction: Wird automatisch zu deiner Hüter-Ressource.",
    },
    {
        "code": "PRM-R004", "file_slug": "EK", "symbol": "EK",
        "name": "Evolutionskarte", "faction": "Alle", "rarity": "Resource",
        "bg_file": "evolutions.png", "icon_file": "EK.png",
        "subtitle": "10er-Vorrat (nicht im Ressourcendeck)",
        "rule": "Gewinnziel: Sammle 10 Evolutionskarten, um sofort zu gewinnen! (Rare-Charaktere bringen 2 EK!)\nHüter entwickeln (1× pro Spiel): Gib 5 gesammelte EK aus — 1 bleibt unter deinem Hüter liegen (zählt weiter!), 4 gehen zurück. Dein Zug endet sofort.",
    },
]

# ── Pools für Booster-Collation ──────────────────────────────────────────────
COMMON_CODES = [c["code"] for c in CHARACTERS if c["rarity"] == "Common"]       # 12
UNCOMMON_CODES = [c["code"] for c in CHARACTERS if c["rarity"] == "Uncommon"]   # 9
RARE_CODES = [c["code"] for c in CHARACTERS if c["rarity"] == "Rare"]           # 9
GUARDIAN_CODES = [g["code"] for g in GUARDIANS]                                 # 3
RESOURCE_CODES = [r["code"] for r in RESOURCES]                                 # 4


def get_card_by_code(code: str) -> Dict[str, Any] | None:
    for item in (*CHARACTERS, *GUARDIANS, *RESOURCES):
        if item["code"] == code:
            return item
    return None


def get_all_cards() -> List[Dict[str, Any]]:
    return [*CHARACTERS, *GUARDIANS, *RESOURCES]


def card_production_filename(item: Dict[str, Any]) -> str:
    clean_name = item["file_slug"].replace("_", " ")
    return f"{item['code']}-{clean_name}.png"


if __name__ == "__main__":
    print(f"Primordia v{GAME_META['version']} — Single Source of Truth OK")
    print(f"  Charaktere: {len(CHARACTERS)} (C={len(COMMON_CODES)}, U={len(UNCOMMON_CODES)}, R={len(RARE_CODES)})")
    print(f"  Hüter:      {len(GUARDIANS)}")
    print(f"  Ressourcen: {len(RESOURCES)}")
    # Artwork-Existenz prüfen
    missing = []
    for c in CHARACTERS:
        if not (PATHS["characters_art"] / c["art_file"]).exists():
            missing.append(str(PATHS["characters_art"] / c["art_file"]))
    for g in GUARDIANS:
        if not (PATHS["guardian_art"] / g["art_file"]).exists():
            missing.append(str(PATHS["guardian_art"] / g["art_file"]))
    for r in RESOURCES:
        if not (PATHS["backgrounds_art"] / r["bg_file"]).exists():
            missing.append(str(PATHS["backgrounds_art"] / r["bg_file"]))
        if not (PATHS["icons_art"] / r["icon_file"]).exists():
            missing.append(str(PATHS["icons_art"] / r["icon_file"]))
    if missing:
        print("  FEHLENDE DATEIEN:", missing)
        raise SystemExit(1)
    print("  Alle Artworks vorhanden (30 + 3 + 4).")
