#!/usr/bin/env python3
"""
Primordia v9.0 — Single Source of Truth.
Alle Kartendaten, Hüter, Ressourcen, Glossar, Spielregeln, Pfade und Font-Helper
für Kartenrenderer, Druckpipeline, Spreadsheet, Dextrous-CSV, JS-Simulator und Website.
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
    "version": "9.0",
    "players": "2 Spieler",
    "duration": "20–30 Minuten",
    "age": "Ab 12 Jahren",
    "age_short": "12+",
    "deck_size": 24,
    "max_copies": 3,
    "max_splash": 6,
    "evo_to_win": 10,
    "evo_guardian_cost": 5,
    "evo_guardian_keep": 0,
    "board_limit": 5,
    "hand_limit": 7,
    "opening_hand": 5,
    "p1_starting_res": 0,          # Sauberer Playtest-Start: beide beginnen bei 0 Ressourcen
    "p2_starting_res": 0,          # (nur P1 überspringt das Ziehen in Zug 1)
    "splash_cost_surcharge": 1,    # Fremdkarten kosten +1 Ressource; Abwurfeffekte bleiben frei
    "basic_action_cost": 3,        # Einheitliche Basisaktion für alle Fraktionen (3 Ressourcen)
    "comeback_hp_threshold": 8,
    "comeback_opp_ek_threshold": 6,
    "comeback_res_bonus": 0,       # v8.0: Comeback-Sonderregel für klaren Playtest entfernt
    "shield_card_cap": 99,         # v8.0: keine künstlichen Marker-Limits
    "res_deck_size": 30,
    "card_count_total": 47,
    "card_count_characters": 39,
    "card_count_guardians": 6,
    "card_count_resources": 2,
    "booster_price_eur": 1.99,
    "booster_size": 10,
    "sealed_packs": 6,
    "box_24_price_eur": 39.99,
    "box_40_price_eur": 59.99,
    "binder_price_eur": 19.99,
    "crowd_damage_per_excess": 0,  # v8.0: Verdrängung für klaren Playtest entfernt
    "crowd_damage_cap": 0,
    "spore_breakthrough_dmg": 4,   # Hüterschaden bei 3 Sporen (5 mit ent. Paulina)
    "rare_evo_ek": 2,              # Rare-Charaktere bringen 2 EK bei Evolution
    "guardian_inf_cap": 99,        # v8.0: keine künstlichen Marker-Limits
    "deck_reshuffle_penalty": 2,   # Schaden am Hüter beim Neumischen des Ablagestapels
    "deck_empty_penalty": 2,       # Schaden pro nicht gezogener Karte, wenn Deck UND Ablagestapel leer sind
    "card_w_300": 744,             # 63 mm @ 300 dpi
    "card_h_300": 1040,            # 88 mm @ 300 dpi
    "bleed_px": 36,                # 3 mm @ 300 dpi
    "final_w_300": 816,
    "final_h_300": 1112,
}

# Einheitliche Skala: Keine Takt-Umrechnung mehr; Splash zahlt pauschal +2 Ressourcen.
# Die Ökonomie (HP, Ressourcen/Zug, Evo-Burst) steuert allein der gewählte Hüter.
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

# ── Glossar (5 klare Grundbegriffe — ohne versteckte Sonderregeln!) ────────────
GLOSSARY: List[Dict[str, str]] = [
    {
        "term": "Sporen (Marker)",
        "short": "3 Sporen = Entfernen + 4 Hüterschaden",
        "detail": (
            "Liegen auf gegnerischen Charakteren (Einzahl: 1 Spore). Sobald ein Charakter 3 Sporen trägt, "
            "wird er sofort auf den Ablagestapel gelegt und sein Hüter verliert 4 HP "
            "(5 HP mit entwickelter Paulina Agarim). "
            "Ist das gegnerische Feld leer, dürfen Sporen direkt auf den gegnerischen Hüter gelegt werden "
            "(3 Sporen = 4 HP Schaden)."
        ),
    },
    {
        "term": "Symbiose (Marker)",
        "short": "Blockt 1 Schaden, 1 Spore oder 1 Infektion",
        "detail": (
            "Liegen auf eigenen Charakteren. Wird der Charakter von Schaden, Sporen oder Infektion "
            "getroffen, entferne stattdessen 1 Symbiose. Erschöpft wird nicht durch Symbiose geblockt!"
        ),
    },
    {
        "term": "Infektion (Marker)",
        "short": "Zu Zugbeginn: 1 Schaden/Marker, baut 1 ab",
        "detail": (
            "Kann jederzeit auf gegnerische Charaktere oder direkt auf den gegnerischen Hüter gelegt werden. "
            "Zu Beginn des Zuges seines Besitzers erleidet das Ziel 1 Schaden pro Infektions-Marker, "
            "danach wird 1 Marker entfernt. Reinigen entfernt Infektion auch vom eigenen Hüter."
        ),
    },
    {
        "term": "Erschöpft (90° drehen)",
        "short": "Negativer Effekt: 90° gedreht (reinigbar!)",
        "detail": (
            "Nach dem Einsatz einer aktiven Fähigkeit, nach der eigenen Charakter-Evolution "
            "(Entscheidung: Fähigkeit oder Evolution) oder durch einen gegnerischen Effekt drehst du "
            "die Karte um 90°. Erschöpft zählt als negativer Effekt und kann durch Reinigen entfernt werden. "
            "Am Ende deines eigenen Zuges richtest du alle erschöpften Charaktere wieder auf."
        ),
    },
    {
        "term": "Schildkarte (reaktiv)",
        "short": "Per Abwurf: fängt 1 Schaden/Effekt ab",
        "detail": (
            "Entsteht ausschließlich reaktiv durch das Abwerfen einer geeigneten Handkarte "
            "(Mutterkorn, Rauwolfia, Mariendistel, Akkermansia, Aspergillus). Sie liegt verdeckt unter "
            "Hüter oder Charakter und fängt den nächsten Schaden oder negativen Effekt ab."
        ),
    },
]

# ── Hüter (6 — 2 pro Fraktion) ───────────────────────────────────────────────
GUARDIANS: List[Dict[str, Any]] = [
    {
        "code": "PRM-G001",
        "dextrous_num": "G0002",
        "file_slug": "Agarus",
        "name": "Paulina Agarim",
        "short_name": "Agarus",
        "faction": "Pilze",
        "rarity": "Guardian",
        "hp": 19,
        "res_type": "MP",
        "res_per_round": 3,
        "evo_res_bonus": 4,       # Gesamt 7 MP/Runde nach Entwicklung
        "evo_burst": 6,           # Sofort +6 MP bei Entwicklung
        "ability_cost": 3,
        "ability_name": "Myzel-Netzwerk",
        "ability": "3 MP (beliebig oft): Lege 1 Spore auf 1 Gegner. Ist das gegnerische Feld leer, trifft sie den gegnerischen Hüter.",
        "evo_ability_name": "Sporenwolke",
        "evo_ability": "Passiv: Deine erste Charakter-Fähigkeit pro Zug kostet 1 MP weniger. Bei 3 Sporen verliert der gegnerische Hüter 5 HP.",
        "art_file": "agarus.png",
        "res_icon": "MP.png",
        "flavour": "Mykologin aus Leidenschaft: Sie lenkt das unterirdische Pilzgeflecht wie ein stilles Nervensystem.",
    },
    {
        "code": "PRM-G002",
        "dextrous_num": "G0001",
        "file_slug": "Oakus",
        "name": "Bettina Eichler",
        "short_name": "Oakus",
        "faction": "Pflanzen",
        "rarity": "Guardian",
        "hp": 18,
        "res_type": "WP",
        "res_per_round": 3,
        "evo_res_bonus": 4,       # Gesamt 7 WP/Runde nach Entwicklung
        "evo_burst": 6,           # Sofort +6 WP bei Entwicklung
        "ability_cost": 0,
        "ability_name": "Symbiose-Ring",
        "ability": "Passiv: Dein erster gerufener Charakter pro Zug startet mit 1 Symbiose.",
        "evo_ability_name": "Wurzelgeflecht",
        "evo_ability": "1× pro Zug (2 WP): Heile 2 HP an 1 eigenen Ziel und füge 1 Gegner 2 Schaden zu.",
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
        "evo_res_bonus": 4,       # Gesamt 7 ATP/Runde nach Entwicklung
        "evo_burst": 6,           # Sofort +6 ATP bei Entwicklung
        "ability_cost": 3,
        "ability_name": "Biofilm",
        "ability": "3 ATP (beliebig oft): Lege 1 Infektion auf 1 Gegner oder den gegnerischen Hüter.",
        "evo_ability_name": "Resistenz",
        "evo_ability": "1× pro Zug (2 ATP): Lege 1 Infektion auf alle Gegner. Ist das gegnerische Feld leer, lege 1 Infektion auf den gegnerischen Hüter. Deine Bakterien überleben 3 Sporen und erleiden stattdessen 2 Schaden.",
        "art_file": "staphylus.png",
        "res_icon": "ATP.png",
        "flavour": "Mikrobiologin der extremen Anpassung. Ihre Kulturen überdauern jedes Gegenmittel.",
    },
    {
        "code": "PRM-G004",
        "dextrous_num": "G0004",
        "file_slug": "Mykos",
        "name": "Dr. Henrik Mykos",
        "short_name": "Mykos",
        "faction": "Pilze",
        "rarity": "Guardian",
        "hp": 20,
        "res_type": "MP",
        "res_per_round": 3,
        "evo_res_bonus": 4,
        "evo_burst": 6,
        "ability_cost": 0,
        "ability_name": "Sporen-Echo",
        "ability": "Passiv: Nach jedem Sporen-Durchbruch ziehst du 1 Karte, erhältst 2 MP und heilst 2 HP an deinem Hüter.",
        "evo_ability_name": "Myzel-Ausbruch",
        "evo_ability": "1× pro Zug (2 MP): Lege 1 Spore auf bis zu 2 Gegner und füge ihnen je 1 Schaden zu. Ist das gegnerische Feld leer, lege 2 Sporen auf den gegnerischen Hüter.",
        "art_file": "mykos.png",
        "res_icon": "MP.png",
        "flavour": "Bodenökologe aus Überzeugung: Aus jedem Zerfall lässt er neues Wachstum sprießen.",
    },
    {
        "code": "PRM-G005",
        "dextrous_num": "G0005",
        "file_slug": "Vernalis",
        "name": "Prof. Clara Vernalis",
        "short_name": "Vernalis",
        "faction": "Pflanzen",
        "rarity": "Guardian",
        "hp": 20,
        "res_type": "WP",
        "res_per_round": 3,
        "evo_res_bonus": 4,
        "evo_burst": 6,
        "ability_cost": 0,
        "ability_name": "Blütenstachel",
        "ability": "1× pro Zug (0 WP): Lege 1 Symbiose auf 1 eigenen Charakter.",
        "evo_ability_name": "Dornenkrone",
        "evo_ability": "1× pro Zug (2 WP): Lege 1 Symbiose auf 1 eigenen Charakter. Füge dann 1 Gegner Schaden gleich deiner Symbiose auf dem Feld zu bis maximal 5 und ziehe 1 Karte.",
        "art_file": "vernalis.png",
        "res_icon": "WP.png",
        "flavour": "Botanikerin der wehrhaften Flora: Ihre Gewächse verwandeln Schutz in messerscharfe Abwehr.",
    },
    {
        "code": "PRM-G006",
        "dextrous_num": "G0006",
        "file_slug": "Kolon",
        "name": "Dr. Viktor Kolon",
        "short_name": "Kolon",
        "faction": "Bakterien",
        "rarity": "Guardian",
        "hp": 17,
        "res_type": "ATP",
        "res_per_round": 3,
        "evo_res_bonus": 4,
        "evo_burst": 6,
        "ability_cost": 0,
        "ability_name": "Quorum Sensing",
        "ability": "Passiv: Zu Beginn deines Zuges mit mindestens 3 eigenen Bakterien erhält der gegnerische Hüter 1 Infektion.",
        "evo_ability_name": "Sepsis-Schock",
        "evo_ability": "1× pro Zug (2 ATP): Füge dem gegnerischen Hüter Schaden gleich seinen Infektions-Markern zu bis maximal 3.",
        "art_file": "kolon.png",
        "res_icon": "ATP.png",
        "flavour": "Erforscht bakterielle Schwarmkommunikation — einzeln harmlos, gemeinsam unaufhaltsam.",
    },
]

# ── Charakterkarten (39 — 13 pro Fraktion, v9.0 Styleguide-konform) ──────────
CHARACTERS: List[Dict[str, Any]] = [
    # ══════════════ PILZE ══════════════
    {
        "code": "PRM-C001", "dextrous_num": "C0001", "file_slug": "Fliegenpilz",
        "name": "Fliegenpilz", "scientific_name": "Amanita muscaria",
        "faction": "Pilze", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 3, "act_cost": 2, "is_passive": False,
        "immediate_short": "+2 MP",
        "immediate": "Erhalte sofort 2 MP.",
        "ability_name": "Muscimol-Gift",
        "ability": "Füge 1 Gegner 1 Schaden zu und lege 2 Sporen auf ihn.",
        "evo_condition": "Ein Gegner trägt mindestens 2 Sporen.",
        "flavour": "Sein leuchtend roter Hut warnt vor Muscimol — einem Wirkstoff, der das Nervensystem täuscht.",
        "res_icon": "MP.png", "art_file": "fliegenpilz.png",
    },
    {
        "code": "PRM-C002", "dextrous_num": "C0002", "file_slug": "Schimmel_A_Fleming",
        "name": "Schimmel (A. Fleming)", "scientific_name": "Penicillium notatum",
        "faction": "Pilze", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "Negative Effekte entfernen",
        "immediate": "Entferne alle negativen Effekte von 1 eigenen Ziel.",
        "ability_name": "Penicillin",
        "ability": "Entferne alle negativen Effekte von 1 eigenen Ziel und heile ihm 1 HP.",
        "evo_condition": "Du hast mindestens 2 Charaktere ohne negative Effekte.",
        "flavour": "Quelle für Penicillin G, das erste Antibiotikum — rettet bis heute Millionen Leben.",
        "res_icon": "MP.png", "art_file": "penicillium_notatum.png",
    },
    {
        "code": "PRM-C003", "dextrous_num": "C0003", "file_slug": "Mutterkorn",
        "name": "Mutterkorn", "scientific_name": "Claviceps purpurea",
        "faction": "Pilze", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "Reaktiv: Schildkarte",
        "immediate": "Reaktiv abwerfen: Lege diese Karte als Schildkarte unter 1 eigenes Ziel.",
        "ability_name": "Ergot-Alkaloid",
        "ability": "Füge 1 Gegner 2 Schaden zu und heile 1 HP an deinem Hüter.",
        "evo_condition": "Du hast mindestens 2 Charaktere auf dem Feld.",
        "flavour": "Seine Ergotalkaloide dienten historisch als Ausgangsstoff für LSD — und fanden Eingang in die Medizin.",
        "res_icon": "MP.png", "art_file": "claviceps_purpurea.png",
    },
    {
        "code": "PRM-C009", "dextrous_num": "C0009", "file_slug": "Backhefe",
        "name": "Backhefe", "scientific_name": "Saccharomyces cerevisiae",
        "faction": "Pilze", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 3, "act_cost": 0, "is_passive": False,
        "immediate_short": "+3 MP",
        "immediate": "Erhalte sofort 3 MP.",
        "ability_name": "Gärung",
        "ability": "Erhalte 2 MP.",
        "evo_condition": "Du hast mindestens 4 MP im Pool.",
        "flavour": "Unscheinbarer Kraftprotz: vergärt Zucker, bildet B-Vitamine und schützt den Darm.",
        "res_icon": "MP.png", "art_file": "saccharomyces_cerevisiae.png",
    },
    {
        "code": "PRM-C005", "dextrous_num": "C0005", "file_slug": "Aspergillus_terreus",
        "name": "Aspergillus terreus", "scientific_name": "Aspergillus terreus",
        "faction": "Pilze", "rarity": "Uncommon", "role": "Kombo",
        "cost": 4, "hp": 3, "act_cost": 1, "is_passive": False,
        "immediate_short": "Reaktiv: Schildkarte",
        "immediate": "Reaktiv abwerfen: Lege diese Karte als Schildkarte unter 1 eigenes Ziel.",
        "ability_name": "Lovastatin-Schub",
        "ability": "Lege 1 Spore auf 1 Gegner. Trug er zuvor schon Sporen, füge ihm zusätzlich 2 Schaden zu.",
        "evo_condition": "Mindestens 2 eigene Charaktere sind erschöpft.",
        "flavour": "Produziert Lovastatin — ein Meilenstein unter den Cholesterinsenkern.",
        "res_icon": "MP.png", "art_file": "aspergillus_terreus.png",
    },
    {
        "code": "PRM-C006", "dextrous_num": "C0006", "file_slug": "Shiitake",
        "name": "Shiitake", "scientific_name": "Lentinula edodes",
        "faction": "Pilze", "rarity": "Uncommon", "role": "Grundlage",
        "cost": 4, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "Heile 2 HP am Hüter",
        "immediate": "Heile 2 HP an deinem Hüter.",
        "ability_name": "Lentinan-Stärkung",
        "ability": "Lege 1 Spore auf 1 Gegner und heile 3 HP an deinem Hüter.",
        "evo_condition": "Du hast mindestens 3 Charaktere auf dem Feld.",
        "flavour": "Enthält Lentinan, ein Polysaccharid, das die menschliche Immunabwehr unterstützt.",
        "res_icon": "MP.png", "art_file": "lentinula_edodes.png",
    },
    {
        "code": "PRM-C007", "dextrous_num": "C0007", "file_slug": "Reishi",
        "name": "Reishi", "scientific_name": "Ganoderma lucidum",
        "faction": "Pilze", "rarity": "Uncommon", "role": "Grundlage",
        "cost": 4, "hp": 4, "act_cost": 0, "is_passive": False,
        "immediate_short": "Ziehe 1 Karte (−2 HP)",
        "immediate": "Dein Hüter verliert 2 HP. Ziehe dann 1 Charakterkarte.",
        "ability_name": "Vitalpilz",
        "ability": "Erhöhe Reishis HP um 1 (max. 7) und lege 1 Symbiose auf ihn. Hat er danach mindestens 5 HP, ziehe 1 Karte.",
        "evo_condition": "Reishi hat mindestens 5 HP.",
        "flavour": "Als Pilz der Unsterblichkeit verehrt — reich an Triterpenen und Beta-Glucanen.",
        "res_icon": "MP.png", "art_file": "ganoderma_lucidum.png",
    },
    {
        "code": "PRM-C004", "dextrous_num": "C0004", "file_slug": "Tolypocladium_inflatum",
        "name": "Tolypocladium inflatum", "scientific_name": "Tolypocladium inflatum",
        "faction": "Pilze", "rarity": "Rare", "role": "Kombo",
        "cost": 5, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "Symbiose weg und 1 Spore",
        "immediate": "Entferne alle Symbiose von 1 Gegner und lege 1 Spore auf ihn.",
        "ability_name": "Immunsuppression",
        "ability": "Wähle bis zu 2 Gegner: Entferne ihre Symbiose, füge je 1 Schaden zu und lege je 1 Spore auf sie.",
        "evo_condition": "Mindestens 2 Gegner tragen Sporen.",
        "flavour": "Lieferant von Ciclosporin — erst damit wurden Organtransplantationen dauerhaft möglich.",
        "res_icon": "MP.png", "art_file": "tolypocladium_inflatum.png",
    },
    {
        "code": "PRM-C008", "dextrous_num": "C0008", "file_slug": "Cordyceps_sinensis",
        "name": "Cordyceps sinensis", "scientific_name": "Ophiocordyceps sinensis",
        "faction": "Pilze", "rarity": "Rare", "role": "Kombo",
        "cost": 6, "hp": 5, "act_cost": 2, "is_passive": False,
        "immediate_short": "1 Spore auf 1 Gegner",
        "immediate": "Lege 1 Spore auf 1 Gegner.",
        "ability_name": "Parasitäre Übernahme",
        "ability": "Füge allen Gegnern 1 Schaden zu und lege je 1 Spore auf sie.",
        "evo_condition": "Beim Gegner liegen insgesamt mindestens 3 Sporen.",
        "flavour": "Übernimmt im Hochgebirge Insektenwirte und wächst anschließend aus deren Körper hervor.",
        "res_icon": "MP.png", "art_file": "cordyceps_sinensis.png",
    },
    {
        "code": "PRM-C010", "dextrous_num": "C0010", "file_slug": "Zauberpilz",
        "name": "Zauberpilz", "scientific_name": "Psilocybe cubensis",
        "faction": "Pilze", "rarity": "Rare", "role": "Kombo",
        "cost": 5, "hp": 3, "act_cost": 2, "is_passive": False,
        "immediate_short": "Erschöpfe 1 Gegner",
        "immediate": "Erschöpfe 1 Gegner.",
        "ability_name": "Psilocybin-Rausch",
        "ability": "Erschöpfe 1 Gegner, lege 1 Spore auf ihn und ziehe 1 Karte.",
        "evo_condition": "Mindestens 1 Gegner ist erschöpft.",
        "flavour": "Psilocybin wird im Körper zu Psilocin; erforscht gegen Depressionen und PTBS.",
        "res_icon": "MP.png", "art_file": "psilocybe_cubensis.png",
    },

    # ══════════════ PFLANZEN ══════════════
    {
        "code": "PRM-C011", "dextrous_num": "C0011", "file_slug": "Holunder",
        "name": "Holunder", "scientific_name": "Sambucus nigra",
        "faction": "Pflanzen", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "1 Symbiose (eigen)",
        "immediate": "Lege 1 Symbiose auf 1 eigenen Charakter.",
        "ability_name": "Flavonoid-Schutz",
        "ability": "Wähle bis zu 2 eigene Charaktere: Lege je 1 Symbiose auf sie und heile ihnen je 1 HP.",
        "evo_condition": "Auf deinem Feld liegen insgesamt mindestens 4 Symbiose.",
        "flavour": "Reich an Vitamin C und Flavonoiden — stärkt die Abwehr gegen Infekte.",
        "res_icon": "WP.png", "art_file": "Sambucus_nigra.png",
    },
    {
        "code": "PRM-C013", "dextrous_num": "C0013", "file_slug": "Weide",
        "name": "Weide", "scientific_name": "Salix alba",
        "faction": "Pflanzen", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "Negative Effekte entfernen",
        "immediate": "Entferne alle negativen Effekte von 1 eigenen Ziel.",
        "ability_name": "Salicylsäure",
        "ability": "Entferne alle negativen Effekte von 1 eigenen Ziel. Ist es ein Charakter, lege 1 Symbiose auf ihn.",
        "evo_condition": "Du hast mindestens 3 Charaktere auf dem Feld.",
        "flavour": "Aus ihrer Rinde stammt Salicylsäure — das chemische Vorbild für Aspirin.",
        "res_icon": "WP.png", "art_file": "salix_alba.png",
    },
    {
        "code": "PRM-C015", "dextrous_num": "C0015", "file_slug": "Chinarinde",
        "name": "Chinarinde", "scientific_name": "Cinchona officinalis",
        "faction": "Pflanzen", "rarity": "Common", "role": "Grundlage",
        "cost": 5, "hp": 5, "act_cost": 1, "is_passive": False,
        "immediate_short": "+2 WP",
        "immediate": "Erhalte sofort 2 WP.",
        "ability_name": "Chinin-Therapie",
        "ability": "Heile 3 HP an deinem Hüter und füge 1 Gegner 1 Schaden zu.",
        "evo_condition": "Dein Hüter hat mindestens 15 HP und du hast mindestens 3 Charaktere.",
        "flavour": "Chinin aus ihrer Rinde rettete über Jahrhunderte unzählige Menschen vor Malaria.",
        "res_icon": "WP.png", "art_file": "cinchona_officinalis.png",
    },
    {
        "code": "PRM-C019", "dextrous_num": "C0019", "file_slug": "Tee",
        "name": "Tee", "scientific_name": "Camellia sinensis",
        "faction": "Pflanzen", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 4, "act_cost": 0, "is_passive": False,
        "immediate_short": "+3 WP",
        "immediate": "Erhalte sofort 3 WP.",
        "ability_name": "Coffein-Kick",
        "ability": "Erhalte 2 WP und heile 1 HP an 1 eigenen Charakter.",
        "evo_condition": "Du hast mindestens 6 WP im Pool.",
        "flavour": "Polyphenole schützen Zellen, Coffein hält den Stoffwechsel wach.",
        "res_icon": "WP.png", "art_file": "camellia_sinensis.png",
    },
    {
        "code": "PRM-C016", "dextrous_num": "C0016", "file_slug": "Rauwolfia",
        "name": "Rauwolfia", "scientific_name": "Rauvolfia serpentina",
        "faction": "Pflanzen", "rarity": "Uncommon", "role": "Kombo",
        "cost": 4, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "Reaktiv: Schildkarte",
        "immediate": "Reaktiv abwerfen: Lege diese Karte als Schildkarte unter 1 eigenes Ziel.",
        "ability_name": "Reserpin-Ruhe",
        "ability": "Erschöpfe 1 Gegner und ziehe 1 Karte.",
        "evo_condition": "Mindestens 1 Gegner ist erschöpft oder du hast 1 Schildkarte.",
        "flavour": "Reserpin dämpft Überreaktionen — früher ein Mittel gegen Bluthochdruck.",
        "res_icon": "WP.png", "art_file": "rauvolfia_serpentina.png",
    },
    {
        "code": "PRM-C017", "dextrous_num": "C0017", "file_slug": "Purpur-Sonnenhut",
        "name": "Purpur-Sonnenhut", "scientific_name": "Echinacea purpurea",
        "faction": "Pflanzen", "rarity": "Uncommon", "role": "Grundlage",
        "cost": 4, "hp": 3, "act_cost": 2, "is_passive": False,
        "immediate_short": "+2 Schaden nächste Aktion",
        "immediate": "Erhöhe deinen nächsten Schaden in diesem Zug um 2.",
        "ability_name": "Immunboost",
        "ability": "Füge 1 Gegner 3 Schaden zu.",
        "evo_condition": "Ein Gegner hat höchstens 2 HP.",
        "flavour": "Aktiviert die Abwehrreaktion des Körpers gegen fremde Eindringlinge.",
        "res_icon": "WP.png", "art_file": "echinacea_purpurea.png",
    },
    {
        "code": "PRM-C020", "dextrous_num": "C0020", "file_slug": "Mariendistel",
        "name": "Mariendistel", "scientific_name": "Silybum marianum",
        "faction": "Pflanzen", "rarity": "Uncommon", "role": "Kombo",
        "cost": 5, "hp": 5, "act_cost": 1, "is_passive": False,
        "immediate_short": "Reaktiv: Schildkarte",
        "immediate": "Reaktiv abwerfen: Lege diese Karte als Schildkarte unter 1 eigenes Ziel.",
        "ability_name": "Silymarin-Pflege",
        "ability": "Lege 1 Symbiose auf 1 eigenen Charakter und füge 1 Gegner 2 Schaden zu.",
        "evo_condition": "Auf deinem Feld liegen mindestens 3 Symbiose oder du hast 1 Schildkarte.",
        "flavour": "Silymarin stabilisiert Zellmembranen der Leber und blockiert Gifte.",
        "res_icon": "WP.png", "art_file": "silybum_marianum.png",
    },
    {
        "code": "PRM-C012", "dextrous_num": "C0012", "file_slug": "Fingerhut",
        "name": "Fingerhut", "scientific_name": "Digitalis purpurea",
        "faction": "Pflanzen", "rarity": "Rare", "role": "Grundlage",
        "cost": 6, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "2 Schaden an 1 Gegner",
        "immediate": "Füge 1 Gegner 2 Schaden zu.",
        "ability_name": "Digoxin-Gift",
        "ability": "Füge 1 Gegner 4 Schaden zu. Überschüssiger Schaden trifft den gegnerischen Hüter.",
        "evo_condition": "Ein Gegner hat höchstens 2 HP oder der Gegner hat keine Charaktere.",
        "flavour": "Herzglykoside wie Digoxin wirken präzise — eine Frage der Dosis zwischen Heilung und Gift.",
        "res_icon": "WP.png", "art_file": "digitalis_purpurea.png",
    },
    {
        "code": "PRM-C014", "dextrous_num": "C0014", "file_slug": "Schlafmohn",
        "name": "Schlafmohn", "scientific_name": "Papaver somniferum",
        "faction": "Pflanzen", "rarity": "Rare", "role": "Kombo",
        "cost": 6, "hp": 5, "act_cost": 2, "is_passive": False,
        "immediate_short": "Ziehe 1 Karte (−2 HP)",
        "immediate": "Dein Hüter verliert 2 HP. Ziehe dann 1 Charakterkarte.",
        "ability_name": "Opioid-Betäubung",
        "ability": "Erschöpfe 1 Gegner und füge ihm 2 Schaden zu.",
        "evo_condition": "Du hast mindestens 3 Charaktere auf dem Feld.",
        "flavour": "Morphin und Codein schalten Schmerzsignale aus — mächtige wie riskante Alkaloide.",
        "res_icon": "WP.png", "art_file": "papaver_somniferum.png",
    },
    {
        "code": "PRM-C018", "dextrous_num": "C0018", "file_slug": "Gemeiner_Bärlapp",
        "name": "Gemeiner Bärlapp", "scientific_name": "Lycopodium clavatum",
        "faction": "Pflanzen", "rarity": "Rare", "role": "Kombo",
        "cost": 6, "hp": 3, "act_cost": 2, "is_passive": False,
        "immediate_short": "1 Schaden an alle Gegner",
        "immediate": "Füge allen Gegnern 1 Schaden zu.",
        "ability_name": "Sporenexplosion",
        "ability": "Lege Bärlapp ab: Füge allen Gegnern und dem gegnerischen Hüter 3 Schaden zu.",
        "evo_condition": "Du hast mindestens 3 Charaktere auf dem Feld.",
        "flavour": "Seine extrem feinen Sporen entzünden sich in der Luft wie eine Mehlstaubexplosion.",
        "res_icon": "WP.png", "art_file": "lycopodium_clavatum.png",
    },

    # ══════════════ BAKTERIEN ══════════════
    {
        "code": "PRM-C021", "dextrous_num": "C0021", "file_slug": "Staphylococcus_Aureus",
        "name": "Staphylococcus aureus", "scientific_name": "Staphylococcus aureus",
        "family": "Staphylococcaceae",
        "faction": "Bakterien", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "1 Infektion (Gegner/Hüter)",
        "immediate": "Lege 1 Infektion auf 1 Gegner oder den gegnerischen Hüter.",
        "ability_name": "Hautbesiedlung",
        "ability": "Füge 1 Gegner oder dem gegnerischen Hüter 1 Schaden zu und lege 1 Infektion auf das Ziel.",
        "evo_condition": "Mindestens 1 Gegner trägt Infektion.",
        "flavour": "Lebt friedlich auf der Haut — doch in Wunden verursacht es hartnäckige Infektionen.",
        "res_icon": "ATP.png", "art_file": "staphylococcus_aureus.png",
    },
    {
        "code": "PRM-C023", "dextrous_num": "C0023", "file_slug": "Escherichia_coli",
        "name": "Escherichia coli", "scientific_name": "Escherichia coli",
        "family": "Enterobacteriaceae",
        "faction": "Bakterien", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 4, "act_cost": 0, "is_passive": False,
        "immediate_short": "+3 ATP",
        "immediate": "Erhalte sofort 3 ATP.",
        "ability_name": "Biotechnologie",
        "ability": "Ziehe 1 Karte und heile 1 HP an deinem Hüter.",
        "evo_condition": "Du hast mindestens 4 Handkarten.",
        "flavour": "Das Arbeitstier der Biotechnologie — produziert unter anderem menschliches Insulin.",
        "res_icon": "ATP.png", "art_file": "escherichia_coli.png",
    },
    {
        "code": "PRM-C025", "dextrous_num": "C0025", "file_slug": "Lactobacillus_rhamnosus",
        "name": "Lactobacillus rhamnosus", "scientific_name": "Lactobacillus rhamnosus",
        "family": "Lactobacillaceae",
        "faction": "Bakterien", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 3, "act_cost": 0, "is_passive": False,
        "immediate_short": "Negative Effekte entfernen",
        "immediate": "Entferne alle negativen Effekte von 1 eigenen Ziel.",
        "ability_name": "Darmflora-Boost",
        "ability": "Erhalte 2 ATP.",
        "evo_condition": "Du hast mindestens 2 Bakterien auf dem Feld.",
        "flavour": "Nützlicher Begleiter im Darm: verdrängt Erreger und stärkt die Barriere.",
        "res_icon": "ATP.png", "art_file": "lactobacillus_rhamnosus.png",
    },
    {
        "code": "PRM-C029", "dextrous_num": "C0029", "file_slug": "Akkermansia_muciniphila",
        "name": "Akkermansia muciniphila", "scientific_name": "Akkermansia muciniphila",
        "family": "Akkermansiaceae",
        "faction": "Bakterien", "rarity": "Common", "role": "Grundlage",
        "cost": 4, "hp": 5, "act_cost": 1, "is_passive": False,
        "immediate_short": "Reaktiv: Schildkarte",
        "immediate": "Reaktiv abwerfen: Lege diese Karte als Schildkarte unter 1 eigenes Ziel.",
        "ability_name": "Schleimbarriere",
        "ability": "Lege 1 Symbiose auf 1 eigenen Charakter und heile ihm 2 HP.",
        "evo_condition": "Akkermansia hat mindestens 4 HP und trägt Symbiose oder eine Schildkarte.",
        "flavour": "Erneuert die schützende Schleimschicht der Darmwand und fördert die Stoffwechselgesundheit.",
        "res_icon": "ATP.png", "art_file": "akkermansia_muciniphila.png",
    },
    {
        "code": "PRM-C022", "dextrous_num": "C0022", "file_slug": "Streptomyces_griseus",
        "name": "Streptomyces griseus", "scientific_name": "Streptomyces griseus",
        "family": "Streptomycetaceae",
        "faction": "Bakterien", "rarity": "Uncommon", "role": "Kombo",
        "cost": 4, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "Symbiose weg (1 Gegner)",
        "immediate": "Entferne alle Symbiose von 1 Gegner.",
        "ability_name": "Streptomycin",
        "ability": "Wähle bis zu 2 Gegner oder den gegnerischen Hüter: Entferne Symbiose, füge je 1 Schaden zu und lege je 1 Infektion auf sie.",
        "evo_condition": "Beim Gegner liegen insgesamt mindestens 2 Infektion.",
        "flavour": "Produziert Streptomycin — das erste wirksame Antibiotikum gegen Tuberkulose.",
        "res_icon": "ATP.png", "art_file": "streptomyces_griseus.png",
    },
    {
        "code": "PRM-C027", "dextrous_num": "C0027", "file_slug": "Helicobacter_pylori",
        "name": "Helicobacter pylori", "scientific_name": "Helicobacter pylori",
        "family": "Helicobacteraceae",
        "faction": "Bakterien", "rarity": "Uncommon", "role": "Grundlage",
        "cost": 4, "hp": 4, "act_cost": 0, "is_passive": True,
        "immediate_short": "2 Schaden am gegn. Hüter",
        "immediate": "Füge dem gegnerischen Hüter 2 Schaden zu.",
        "ability_name": "Schleichende Gefahr",
        "ability": "Passiv: Zu Beginn deines Zuges verliert der gegnerische Hüter 2 HP und du erhältst 1 ATP.",
        "evo_condition": "Der gegnerische Hüter hat höchstens 15 HP.",
        "flavour": "Überlebt in Magensäure und bleibt oft jahrelang unbemerkt, bis Geschwüre entstehen.",
        "res_icon": "ATP.png", "art_file": "helicobacter_pylori.png",
    },
    {
        "code": "PRM-C028", "dextrous_num": "C0028", "file_slug": "Salmonella_enterica",
        "name": "Salmonella enterica", "scientific_name": "Salmonella enterica",
        "family": "Enterobacteriaceae",
        "faction": "Bakterien", "rarity": "Uncommon", "role": "Grundlage",
        "cost": 5, "hp": 3, "act_cost": 1, "is_passive": False,
        "immediate_short": "2 Schaden an 1 Gegner",
        "immediate": "Füge 1 Gegner 2 Schaden zu.",
        "ability_name": "Lebensmittelvergiftung",
        "ability": "Füge 1 Gegner 3 Schaden zu und lege 1 Infektion auf ihn, oder lege 2 Infektion auf den gegnerischen Hüter.",
        "evo_condition": "Mindestens 1 Gegner trägt Infektion.",
        "flavour": "Auslöser schwerer Magen-Darm-Infekte — breitet sich rasant in Lebensmitteln aus.",
        "res_icon": "ATP.png", "art_file": "salmonella_enterica.png",
    },
    {
        "code": "PRM-C024", "dextrous_num": "C0024", "file_slug": "Clostridium_botulinum",
        "name": "Clostridium botulinum", "scientific_name": "Clostridium botulinum",
        "family": "Clostridiaceae",
        "faction": "Bakterien", "rarity": "Rare", "role": "Kombo",
        "cost": 5, "hp": 3, "act_cost": 2, "is_passive": False,
        "immediate_short": "Erschöpfe 1 Gegner",
        "immediate": "Erschöpfe 1 Gegner.",
        "ability_name": "Botox-Lähmung",
        "ability": "Wähle bis zu 2 Gegner: Erschöpfe sie und füge ihnen je 1 Schaden zu.",
        "evo_condition": "Mindestens 2 Gegner sind erschöpft.",
        "flavour": "Sein Neurotoxin ist eines der stärksten Gifte — in Winzdosen hilft es in der Medizin.",
        "res_icon": "ATP.png", "art_file": "clostridium_botulinum.png",
    },
    {
        "code": "PRM-C026", "dextrous_num": "C0026", "file_slug": "Treponema_pallidum",
        "name": "Treponema pallidum", "scientific_name": "Treponema pallidum",
        "family": "Spirochaetaceae",
        "faction": "Bakterien", "rarity": "Rare", "role": "Kombo",
        "cost": 6, "hp": 3, "act_cost": 2, "is_passive": False,
        "immediate_short": "2 Schaden (ignoriert Schutz)",
        "immediate": "Füge 1 Gegner 2 Schaden zu (ignoriert Symbiose und Schilde).",
        "ability_name": "Gewebe-Penetration",
        "ability": "Füge 1 Gegner 3 Schaden zu und lege 1 Infektion auf ihn, oder lege 2 Infektion auf den gegnerischen Hüter. Ignoriert Schutz.",
        "evo_condition": "Mindestens 1 Gegner trägt Infektion.",
        "flavour": "Schraubt sich mit seiner charakteristischen Spiralform tief durch Gewebebarrieren.",
        "res_icon": "ATP.png", "art_file": "treponema_pallidum.png",
    },
    {
        "code": "PRM-C030", "dextrous_num": "C0030", "file_slug": "Mycobacterium_tuberculosis",
        "name": "Mycobacterium tuberculosis", "scientific_name": "Mycobacterium tuberculosis",
        "family": "Mycobacteriaceae",
        "faction": "Bakterien", "rarity": "Rare", "role": "Kombo",
        "cost": 6, "hp": 5, "act_cost": 2, "is_passive": False,
        "immediate_short": "1 Infektion auf gegn. Hüter",
        "immediate": "Lege 1 Infektion auf den gegnerischen Hüter.",
        "ability_name": "Langsamer Verfall",
        "ability": "Lege 1 Infektion auf den gegnerischen Hüter und füge allen Gegnern 2 Schaden zu.",
        "evo_condition": "Der gegnerische Hüter trägt Infektion.",
        "flavour": "Berüchtigt für ihre Latenz — eine der folgenreichsten Infektionskrankheiten der Geschichte.",
        "res_icon": "ATP.png", "art_file": "mycobacterium_tuberculosis.png",
    },

    # ══════════════ ERWEITERUNGSWELLE v9.0 — PILZE ══════════════
    {
        "code": "PRM-C031", "dextrous_num": "C0031", "file_slug": "Austernseitling",
        "name": "Austernseitling", "scientific_name": "Pleurotus ostreatus",
        "faction": "Pilze", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "1 Spore auf 1 Gegner",
        "immediate": "Lege 1 Spore auf 1 Gegner. Ist das gegnerische Feld leer, trifft sie den gegnerischen Hüter.",
        "ability_name": "Myzel-Verdauung",
        "ability": "Lege 1 Spore auf 1 Gegner. Trägt das Ziel danach mindestens 2 Sporen, ziehe 1 Karte.",
        "evo_condition": "Ein Gegner oder der gegnerische Hüter trägt mindestens 1 Spore.",
        "flavour": "Ein fleischfressender Pilz im Kleinen: Sein Myzel lähmt winzige Fadenwürmer, um Stickstoff zu gewinnen.",
        "res_icon": "MP.png", "art_file": "pleurotus_ostreatus.png",
    },
    {
        "code": "PRM-C032", "dextrous_num": "C0032", "file_slug": "Schopftintling",
        "name": "Schopftintling", "scientific_name": "Coprinus comatus",
        "faction": "Pilze", "rarity": "Uncommon", "role": "Kombo",
        "cost": 4, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "2 Schaden pro Spore",
        "immediate": "Wähle 1 Ziel mit Sporen: Füge ihm 2 Schaden pro Spore auf ihm zu.",
        "ability_name": "Tinten-Zerfluss",
        "ability": "Füge 1 Gegner 1 Schaden plus 1 Schaden pro Spore auf ihm zu und lege 1 Spore auf ihn.",
        "evo_condition": "Beim Gegner liegen insgesamt mindestens 2 Sporen.",
        "flavour": "Verdaut seinen eigenen Hut binnen Stunden zu schwarzer Sporentinte, um seine Brut im Regen zu verteilen.",
        "res_icon": "MP.png", "art_file": "coprinus_comatus.png",
    },
    {
        "code": "PRM-C033", "dextrous_num": "C0033", "file_slug": "Gruener_Knollenblaetterpilz",
        "name": "Grüner Knollenblätterpilz", "scientific_name": "Amanita phalloides",
        "faction": "Pilze", "rarity": "Rare", "role": "Kombo",
        "cost": 6, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "1 Spore auf alle Gegner",
        "immediate": "Lege 1 Spore auf alle Gegner. Ist das gegnerische Feld leer, lege 2 Sporen auf den gegnerischen Hüter.",
        "ability_name": "Amatoxin-Schock",
        "ability": "Füge allen Gegnern und dem gegnerischen Hüter 2 Schaden pro Spore auf ihnen zu. Liegen keine Sporen, lege 2 Sporen auf 1 Ziel.",
        "evo_condition": "In diesem Zug erfolgte ein Sporen-Durchbruch oder beim Gegner liegen mindestens 3 Sporen.",
        "flavour": "Seine Amatoxine blockieren die RNA-Polymerase — einer der giftigsten Pilze der Welt.",
        "res_icon": "MP.png", "art_file": "amanita_phalloides.png",
    },

    # ══════════════ ERWEITERUNGSWELLE v9.0 — PFLANZEN ══════════════
    {
        "code": "PRM-C034", "dextrous_num": "C0034", "file_slug": "Grosse_Brennnessel",
        "name": "Große Brennnessel", "scientific_name": "Urtica dioica",
        "faction": "Pflanzen", "rarity": "Common", "role": "Grundlage",
        "cost": 3, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "1 Symbiose, 1 Schaden",
        "immediate": "Lege 1 Symbiose auf 1 eigenen Charakter und füge 1 Gegner 1 Schaden zu.",
        "ability_name": "Brennhaar-Stich",
        "ability": "Füge 1 Gegner 2 Schaden zu. Für jede Symbiose auf Brennnessel steigt der Schaden um 1 bis maximal 4.",
        "evo_condition": "Brennnessel trägt mindestens 2 Symbiose.",
        "flavour": "Feine Kieselsäure-Nadeln injizieren Histamin und Ameisensäure — Schutzwehr und Kinderstube für Falter zugleich.",
        "res_icon": "WP.png", "art_file": "urtica_dioica.png",
    },
    {
        "code": "PRM-C035", "dextrous_num": "C0035", "file_slug": "Venusfliegenfalle",
        "name": "Venusfliegenfalle", "scientific_name": "Dionaea muscipula",
        "faction": "Pflanzen", "rarity": "Uncommon", "role": "Kombo",
        "cost": 4, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "1 Symbiose weg: 3 Schaden",
        "immediate": "Entferne 1 eigene Symbiose und füge 1 Gegner 3 Schaden zu. Ohne Symbiose füge 1 Schaden zu.",
        "ability_name": "Klappfalle",
        "ability": "Füge 1 Gegner 2 Schaden zu. Liegen auf deinem Feld mindestens 2 Symbiose, füge 4 Schaden zu und ziehe 1 Karte.",
        "evo_condition": "Auf deinem Feld liegen insgesamt mindestens 3 Symbiose.",
        "flavour": "Zählt zwei Berührungen ihrer Sinneshaare binnen 20 Sekunden und schließt ihre Falle in einer Zehntelsekunde.",
        "res_icon": "WP.png", "art_file": "dionaea_muscipula.png",
    },
    {
        "code": "PRM-C036", "dextrous_num": "C0036", "file_slug": "Schwarze_Tollkirsche",
        "name": "Schwarze Tollkirsche", "scientific_name": "Atropa belladonna",
        "faction": "Pflanzen", "rarity": "Rare", "role": "Kombo",
        "cost": 5, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "2 Symbiose (eigen)",
        "immediate": "Lege 2 Symbiose auf 1 eigenen Charakter.",
        "ability_name": "Atropin-Entladung",
        "ability": "Entferne bis zu 2 eigene Symbiose vom Feld: Füge 1 Gegner 2 Schaden plus 2 Schaden pro entfernter Symbiose zu und erschöpfe ihn.",
        "evo_condition": "Auf deinem Feld liegen mindestens 3 Symbiose oder mindestens 1 Gegner ist erschöpft.",
        "flavour": "Ihr Atropin weitet die Pupillen und rettet heute in der Notfallmedizin als Gegengift Leben.",
        "res_icon": "WP.png", "art_file": "atropa_belladonna.png",
    },

    # ══════════════ ERWEITERUNGSWELLE v9.0 — BAKTERIEN ══════════════
    {
        "code": "PRM-C037", "dextrous_num": "C0037", "file_slug": "Vibrio_fischeri",
        "name": "Vibrio fischeri", "scientific_name": "Vibrio fischeri",
        "family": "Vibrionaceae",
        "faction": "Bakterien", "rarity": "Common", "role": "Grundlage",
        "cost": 2, "hp": 2, "act_cost": 1, "is_passive": False,
        "immediate_short": "+2 ATP",
        "immediate": "Erhalte sofort 2 ATP.",
        "ability_name": "Biolumineszenz",
        "ability": "Füge 1 Gegner 1 Schaden zu. Hast du mindestens 3 Bakterien auf dem Feld, lege 1 Infektion auf den gegnerischen Hüter.",
        "evo_condition": "Du hast mindestens 3 Bakterien auf dem Feld.",
        "flavour": "Leuchtet erst, wenn der Schwarm dicht genug ist — das Paradebeispiel für Quorum Sensing in der Natur.",
        "res_icon": "ATP.png", "art_file": "vibrio_fischeri.png",
    },
    {
        "code": "PRM-C038", "dextrous_num": "C0038", "file_slug": "Pseudomonas_aeruginosa",
        "name": "Pseudomonas aeruginosa", "scientific_name": "Pseudomonas aeruginosa",
        "family": "Pseudomonadaceae",
        "faction": "Bakterien", "rarity": "Uncommon", "role": "Kombo",
        "cost": 4, "hp": 4, "act_cost": 1, "is_passive": False,
        "immediate_short": "1 Infektion auf gegn. Hüter",
        "immediate": "Lege 1 Infektion auf den gegnerischen Hüter.",
        "ability_name": "Biofilm-Schwarm",
        "ability": "Füge 1 Gegner Schaden gleich deiner Bakterienzahl zu bis maximal 4 und lege 1 Infektion auf ihn, oder lege 2 Infektion auf den gegnerischen Hüter.",
        "evo_condition": "Du hast mindestens 3 Bakterien auf dem Feld oder der gegnerische Hüter trägt Infektion.",
        "flavour": "Koordiniert im dichten Biofilm gemeinsame Angriffe und trotzt vielen Antibiotika gleichzeitig.",
        "res_icon": "ATP.png", "art_file": "pseudomonas_aeruginosa.png",
    },
    {
        "code": "PRM-C039", "dextrous_num": "C0039", "file_slug": "Yersinia_pestis",
        "name": "Yersinia pestis", "scientific_name": "Yersinia pestis",
        "family": "Yersiniaceae",
        "faction": "Bakterien", "rarity": "Rare", "role": "Kombo",
        "cost": 6, "hp": 4, "act_cost": 2, "is_passive": False,
        "immediate_short": "1 Inf. + 1 Sch. am Hüter",
        "immediate": "Lege 1 Infektion auf den gegnerischen Hüter und füge ihm 1 Schaden zu.",
        "ability_name": "Schwarzer Tod",
        "ability": "Lege 1 Infektion auf den gegnerischen Hüter. Lagen zuvor schon Infektionen dort, erleidet er sofort 2 Schaden.",
        "evo_condition": "Der gegnerische Hüter trägt mindestens 2 Infektion.",
        "flavour": "Veränderte im Mittelalter ganze Kontinente — ein extremes Beispiel für rasante bakterielle Ausbreitung.",
        "res_icon": "ATP.png", "art_file": "yersinia_pestis.png",
    },
]

# ── Ressourcen- & Evolutionskarten (2 — 47-Karten-Set v9.0!) ────────────────
RESOURCES: List[Dict[str, Any]] = [
    {
        "code": "PRM-R001", "file_slug": "Ressource", "symbol": "MP · WP · ATP",
        "name": "Ressourcenkarte", "faction": "Alle", "rarity": "Resource",
        "bg_file": "mushrooms.png", "icon_file": "MP.png",
        "subtitle": "Universelle 3-Zonen-Ressourcenkarte",
        "rule": "Zählt im Pool immer als 1 MP, WP oder ATP deines Hüters (kein Verfall am Zugende).",
    },
    {
        "code": "PRM-R002", "file_slug": "EK", "symbol": "EK",
        "name": "Evolutionskarte", "faction": "Alle", "rarity": "Resource",
        "bg_file": "evolutions.png", "icon_file": "EK.png",
        "subtitle": "10er-Vorrat (nicht im Ressourcendeck)",
        "rule": "Charakter-Evolution (1×/Char., erschöpft ihn um 90°): Ist die Bedingung erfüllt, schiebe die angegebenen EK sichtbar darunter — er bleibt auf dem Feld!\nZiel: 10 EK = Sieg!\nHüter entwickeln: Kosten 5 EK. Zug endet.",
    },
]

# ── Pools für Booster-Collation ──────────────────────────────────────────────
COMMON_CODES = [c["code"] for c in CHARACTERS if c["rarity"] == "Common"]       # 15
UNCOMMON_CODES = [c["code"] for c in CHARACTERS if c["rarity"] == "Uncommon"]   # 12
RARE_CODES = [c["code"] for c in CHARACTERS if c["rarity"] == "Rare"]           # 12
GUARDIAN_CODES = [g["code"] for g in GUARDIANS]                                 # 6
RESOURCE_CODES = [r["code"] for r in RESOURCES]                                 # 2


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
    print(f"  Alle Artworks vorhanden ({len(CHARACTERS)} + {len(GUARDIANS)} + {len(RESOURCES)}).")
