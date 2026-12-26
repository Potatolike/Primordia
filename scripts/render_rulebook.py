#!/usr/bin/env python3
"""
Primordia v6.0 — Regelheft (8 Seiten A5, 1748×2480 px @ 300 dpi, Dextrous-Botanik-Stil).
Schreibt nach druck/heimdruck/regelheft/ und kopiert das PDF nach druck/heimdruck/ & website/downloads/.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import GAME_META, GLOSSARY, GUARDIANS, PATHS, resolve_font, resolve_serif_font
from scripts.design_tokens import (
    CRIMSON,
    CYAN,
    FACTION_HEX,
    GOLD,
    INK,
    LINE_LIGHT,
    MUTED,
    OLIVE,
    OLIVE_DARK,
    PARCHMENT,
    PARCHMENT_DARK,
    WHITE,
    draw_star,
)

PAGE_W, PAGE_H = 1748, 2480
MARGIN = 88
CW = PAGE_W - 2 * MARGIN


def wrap(d: ImageDraw.ImageDraw, text: str, font, max_w: int) -> list[str]:
    lines = []
    for para in text.split("\n"):
        if not para.strip():
            lines.append("")
            continue
        cur = ""
        for w in para.split():
            cand = f"{cur} {w}" if cur else w
            if d.textbbox((0, 0), cand, font=font)[2] <= max_w:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_p(d, x, y, text, font, max_w, fill=INK, mult=1.30, align="left") -> int:
    lh = int(font.size * mult)
    for ln in wrap(d, text, font, max_w):
        if not ln:
            y += lh // 2
            continue
        if align == "center":
            lw = d.textbbox((0, 0), ln, font=font)[2]
            d.text((x + (max_w - lw) // 2, y), ln, font=font, fill=fill)
        else:
            d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def bullets(d, x, y, items, font, max_w, dot=OLIVE, mult=1.28, gap=12) -> int:
    for it in items:
        d.ellipse([x, y + 12, x + 13, y + 25], fill=dot)
        y = draw_p(d, x + 28, y, it, font, max_w - 28, fill=INK, mult=mult)
        y += gap
    return y


def frame(page_num: int, title: str, sub: str):
    img = Image.new("RGB", (PAGE_W, PAGE_H), PARCHMENT)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([32, 32, PAGE_W - 32, PAGE_H - 32], radius=18, outline=OLIVE, width=4)
    d.rectangle([32, 32, PAGE_W - 32, 54], fill=OLIVE)
    d.line([(MARGIN, PAGE_H - 108), (PAGE_W - MARGIN, PAGE_H - 108)], fill=LINE_LIGHT, width=2)
    d.text((MARGIN, PAGE_H - 74), f"PRIMORDIA v{GAME_META['version']} — Regelheft", font=resolve_serif_font("bold", 25), fill=OLIVE, anchor="lm")
    d.text((PAGE_W - MARGIN, PAGE_H - 74), f"Seite {page_num} / 8", font=resolve_font("bold", 23), fill=CYAN, anchor="rm")
    y = 92
    d.text((MARGIN, y), title, font=resolve_serif_font("bold", 62), fill=OLIVE_DARK)
    y += 78
    d.text((MARGIN, y), sub, font=resolve_serif_font("italic", 29), fill=MUTED)
    y += 44
    d.rectangle([MARGIN, y, PAGE_W - MARGIN, y + 6], fill=CYAN)
    return img, d, y + 34


def box(d, x, y, w, h, fill=PARCHMENT_DARK, outline=OLIVE, width=3, radius=16):
    d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill, outline=outline, width=width)


def page_1() -> Image.Image:
    bg_p = PATHS["backgrounds_art"] / "bg.webp"
    if bg_p.exists():
        tex = ImageOps.fit(Image.open(bg_p).convert("RGB"), (PAGE_W, PAGE_H), Image.Resampling.LANCZOS)
        img = Image.alpha_composite(tex.convert("RGBA"), Image.new("RGBA", (PAGE_W, PAGE_H), (*OLIVE_DARK, 188))).convert("RGB")
    else:
        img = Image.new("RGB", (PAGE_W, PAGE_H), OLIVE_DARK)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([40, 40, PAGE_W - 40, PAGE_H - 40], radius=24, outline=GOLD, width=6)
    d.rounded_rectangle([60, 60, PAGE_W - 60, PAGE_H - 60], radius=18, outline=(255, 255, 255), width=2)

    d.rounded_rectangle([PAGE_W // 2 - 230, 128, PAGE_W // 2 + 230, 188], radius=30, fill=OLIVE, outline=WHITE, width=3)
    d.text((PAGE_W // 2, 158), f"EDITION v{GAME_META['version']}  ·  DEUTSCH", font=resolve_font("bold", 25), fill=WHITE, anchor="mm")

    d.text((PAGE_W // 2, 350), "PRIMORDIA", font=resolve_serif_font("bold", 162), fill=WHITE, anchor="mm")
    d.text((PAGE_W // 2, 466), "Das Evolutions-Kartenspiel", font=resolve_serif_font("italic", 52), fill=(248, 224, 132), anchor="mm")
    d.rectangle([PAGE_W // 2 - 190, 526, PAGE_W // 2 + 190, 533], fill=CYAN)

    # 3 Hüter-Portraits im weißen Dextrous-Rahmen
    pw, ph, gap = 394, 500, 46
    x0 = (PAGE_W - (3 * pw + 2 * gap)) // 2
    for i, g in enumerate(GUARDIANS):
        gx = x0 + i * (pw + gap)
        d.rounded_rectangle([gx - 6, 604, gx + pw + 6, 610 + ph], radius=22, fill=WHITE, outline=FACTION_HEX[g["faction"]], width=4)
        ap = PATHS["guardian_art"] / g["art_file"]
        if ap.exists():
            art = ImageOps.fit(Image.open(ap).convert("RGB"), (pw, ph - 82), Image.Resampling.LANCZOS, centering=(0.5, 0.2))
            mk = Image.new("L", art.size, 0)
            ImageDraw.Draw(mk).rounded_rectangle([0, 0, art.width - 1, art.height - 1], radius=16, fill=255)
            img.paste(art, (gx, 610), mk)
            d = ImageDraw.Draw(img)
        d.text((gx + pw // 2, 610 + ph - 50), g["faction"].upper(), font=resolve_serif_font("bold", 26), fill=FACTION_HEX[g["faction"]], anchor="mm")
        d.text((gx + pw // 2, 610 + ph - 20), g["name"], font=resolve_font("regular", 20), fill=INK, anchor="mm")

    draw_p(
        d, MARGIN + 60, 1210,
        "Pilze, Pflanzen und Bakterien kämpfen um das Ökosystem. "
        "Verwalte dauerhafte Ressourcen, kombiniere echte Organismen & Wirkstoffe, "
        "entwickle deinen Hüter und gewinne über 10 Evolutionskarten oder K.O.",
        resolve_serif_font("regular", 36), CW - 120, fill=PARCHMENT, mult=1.34, align="center",
    )

    bw, bgap = 326, 28
    bx0 = (PAGE_W - (4 * bw + 3 * bgap)) // 2
    for i, (lbl, val) in enumerate([("SPIELER", GAME_META["players"]), ("DAUER", GAME_META["duration"]), ("ALTER", GAME_META["age"]), ("GRUNDSET", f"{GAME_META['card_count_total']} Karten")]):
        bx = bx0 + i * (bw + bgap)
        d.rounded_rectangle([bx, 1690, bx + bw, 1830], radius=18, fill=OLIVE, outline=WHITE, width=3)
        d.text((bx + bw // 2, 1732), lbl, font=resolve_font("bold", 20), fill=(252, 232, 148), anchor="mm")
        d.text((bx + bw // 2, 1784), val, font=resolve_serif_font("bold", 34), fill=WHITE, anchor="mm")

    d.rounded_rectangle([MARGIN + 60, 1920, PAGE_W - MARGIN - 60, 2260], radius=18, fill=(28, 36, 10), outline=GOLD, width=3)
    d.text((PAGE_W // 2, 1966), "INHALT", font=resolve_serif_font("bold", 30), fill=GOLD, anchor="mm")
    toc = [
        "S. 2  Spielziel & Die 3 Fraktionen",
        "S. 3  Material, Deckbau & Aufbau",
        "S. 4  Spielzug, Ressourcen & Takt",
        "S. 5  Karten, Abwurf & Hüter-Entwicklung",
        "S. 6  Schlüsselwort-Glossar (6 Begriffe)",
        "S. 7  Booster, Splash & Sealed-Modus",
        "S. 8  Schnellreferenz & Hüter-Übersicht",
    ]
    for col, sl in [(0, toc[:4]), (1, toc[4:])]:
        tx, ty = MARGIN + 116 + col * 720, 2016
        for ln in sl:
            d.text((tx, ty), ln, font=resolve_font("regular", 26), fill=PARCHMENT)
            ty += 52
    d.text((PAGE_W // 2, PAGE_H - 96), "Primordia — Wissenschaftlich inspiriertes Evolutions-Kartenspiel", font=resolve_serif_font("italic", 25), fill=PARCHMENT, anchor="mm")
    return img


def page_2() -> Image.Image:
    img, d, y = frame(2, "Spielziel & Die 3 Fraktionen", "Zwei gleichwertige Wege zum Sieg — drei asymmetrische Lebensformen")
    d.text((MARGIN, y), "Die zwei Siegbedingungen", font=resolve_serif_font("bold", 40), fill=OLIVE_DARK); y += 58
    for head, col, body in [
        ("1. EVOLUTIONS-SIEG (10 EK)", CYAN, "Sammle als Erster 10 Evolutionskarten (EK) über die Evolutionsbedingungen deiner Charaktere. Common/Uncommon bringen 1 EK, Rare-Charaktere bringen 2 EK!"),
        ("2. K.O.-SIEG (0 HP)", CRIMSON, "Reduziere die Lebenspunkte des gegnerischen Hüters auf 0 — durch Sporen-Durchbruch, direkten Schaden, Infektion, Verdrängung oder 2-HP-Erschöpfung."),
    ]:
        box(d, MARGIN, y, CW, 178, fill=WHITE, outline=col, width=4)
        d.rectangle([MARGIN, y, MARGIN + 18, y + 178], fill=col)
        d.text((MARGIN + 40, y + 26), head, font=resolve_serif_font("bold", 33), fill=col)
        draw_p(d, MARGIN + 40, y + 74, body, resolve_font("regular", 26), CW - 70, mult=1.28)
        y += 206

    y += 18
    d.text((MARGIN, y), "Die 3 Fraktionen", font=resolve_serif_font("bold", 40), fill=OLIVE_DARK); y += 60
    for name, res, stats, desc in [
        ("Pilze", "MP (Myzelpunkte)", "Basis-Takt: 1 MP/Rd  |  Kosten: 1–3 MP", "Paulina Agarim (24 HP) — 3 Sporen = 4 Sch. am Hüter. Entwickelt (Sporenwolke): 1. Charakter-Fähigkeit/Zug −1 MP, 5 Sch. & +1 MP."),
        ("Pflanzen", "WP (Wachstumspunkte)", "Basis-Takt: 2 WP/Rd  |  Kosten: 2–5 WP", "Bettina Eichler (23 HP) — Passiv: +1 Symbiose auf 1. Beschwörung/Zug. Entwickelt (Wurzelgeflecht): reinigt, heilt 2 & 2 Schaden."),
        ("Bakterien", "ATP (Adenosintriphosphat)", "Basis-Takt: 3 ATP/Rd  |  Kosten: 4–7 ATP", "Staphylus (19 HP) — Infektion tickt 1 Sch./Zug (baut 1 ab) & verteuert ab 2 Markern die Aktivierung. Entwickelt: Resistenz & AoE."),
    ]:
        col = FACTION_HEX[name]
        box(d, MARGIN, y, CW, 290, fill=PARCHMENT_DARK, outline=col, width=4)
        d.rounded_rectangle([MARGIN, y, MARGIN + CW, y + 66], radius=14, fill=col)
        d.text((MARGIN + 28, y + 33), name.upper(), font=resolve_serif_font("bold", 36), fill=WHITE, anchor="lm")
        d.text((MARGIN + CW - 28, y + 33), res, font=resolve_font("bold", 23), fill=PARCHMENT, anchor="rm")
        d.text((MARGIN + 28, y + 86), stats, font=resolve_font("bold", 25), fill=col)
        draw_p(d, MARGIN + 28, y + 128, desc, resolve_font("regular", 26), CW - 56, mult=1.30)
        y += 322

    box(d, MARGIN, y + 14, CW, 140, fill=WHITE, outline=OLIVE, width=3)
    d.text((MARGIN + 28, y + 34), "ECHTE BIOLOGIE & ALTERSEMPFEHLUNG (12+)", font=resolve_serif_font("bold", 27), fill=OLIVE)
    draw_p(d, MARGIN + 28, y + 72, "Jede Karte zeigt einen realen Organismus samt echtem Wirkstoff. Wegen Themen wie Toxinen, Heil-/Suchtstoffen und Erregern gilt die Empfehlung Ab 12 Jahren.", resolve_font("regular", 23), CW - 56, mult=1.24)
    return img


def page_3() -> Image.Image:
    img, d, y = frame(3, "Material, Deckbau & Aufbau", "Startklar in 2 Minuten — mit echtem Deckbau & 2-HP-Erschöpfung")
    d.text((MARGIN, y), "Material pro Spieler", font=resolve_serif_font("bold", 38), fill=OLIVE_DARK); y += 54
    box(d, MARGIN, y, CW, 260, fill=WHITE, outline=OLIVE, width=3)
    bullets(d, MARGIN + 30, y + 26, [
        "1 Hüterkarte (weißer Rand) — bestimmt Fraktion, Start-HP & Ressource",
        "24 Charakterkarten (schwarzer Rand; max. 3× gleich, bis 6 Splash erlaubt)",
        "30× Ressourcenkarte (olivgrüner Rand, 3 Zonen für MP / WP / ATP)",
        "10 Evolutionskarten (EK) im offenen Vorrat (nicht im Ressourcendeck!)",
        "Marker für Sporen, Symbiose, Infektion + HP-Zähler (Tappen 90° = Lähmung)",
    ], resolve_font("regular", 25), CW - 60, dot=OLIVE, gap=11)
    y += 296

    d.text((MARGIN, y), "Spielaufbau", font=resolve_serif_font("bold", 38), fill=OLIVE_DARK); y += 54
    for num, head, body in [
        ("1", "Hüter & Vorrat auslegen", "Hüter offen auslegen (24 / 23 / 19 HP), 10 EK-Vorrat & Start-Pool: P1 = 1 Takt, P2 = 2 Takte."),
        ("2", "Decks mischen", "24er-Charakterdeck und 30er-Ressourcendeck getrennt mischen."),
        ("3", "Startspieler bestimmen", "Los entscheidet. Der Startspieler überspringt in Zug 1 das Kartenziehen."),
        ("4", "Starthand & Mulligan", "5 Charakterkarten ziehen. 1× Mulligan: beliebig viele zurückmischen & auffüllen."),
        ("5", "Limits beachten", "Max. 5 Charaktere auf dem Feld (bei 5/5 darfst du 1 ersetzen!). Handlimit: 7."),
    ]:
        d.ellipse([MARGIN, y + 6, MARGIN + 56, y + 62], fill=OLIVE)
        d.text((MARGIN + 28, y + 34), num, font=resolve_serif_font("bold", 30), fill=WHITE, anchor="mm")
        d.text((MARGIN + 80, y + 4), head, font=resolve_serif_font("bold", 30), fill=OLIVE_DARK)
        y = draw_p(d, MARGIN + 80, y + 42, body, resolve_font("regular", 25), CW - 84, mult=1.24) + 22

    y += 14
    d.text((MARGIN, y), "Fremdfraktions-Regel (Splash)", font=resolve_serif_font("bold", 38), fill=CYAN); y += 54
    box(d, MARGIN, y, CW, 240, fill=WHITE, outline=CYAN, width=3)
    bullets(d, MARGIN + 30, y + 24, [
        "Bis zu 6 Charakterkarten fremder Fraktionen dürfen ins 24er-Deck.",
        "Beschwörungskosten: (Fremdkosten / Fremd-Takt aufgerundet + 1) × eigener Takt.",
        "Beispiel: Pilz (2 MP = 2 Takte) kostet für Pflanzen (2 WP/Takt): (2 + 1) × 2 = 6 WP.",
        "Aktivierungskosten werden ohne Aufpreis im Takt umgerechnet. Fremde +MP/+WP/+ATP-Effekte erzeugen keine Ressourcen (Anti-Ramp).",
    ], resolve_font("regular", 24), CW - 60, dot=CYAN, gap=10)
    y += 276

    box(d, MARGIN, y, CW, 162, fill=PARCHMENT_DARK, outline=CRIMSON, width=3)
    d.text((MARGIN + 28, y + 24), "DECK-ERSCHÖPFUNG (NEUMISCHEN KOSTET FEST 2 HP)", font=resolve_serif_font("bold", 26), fill=CRIMSON)
    draw_p(d, MARGIN + 28, y + 64, "Ist dein Charakterdeck leer und du musst ziehen, mische sofort deinen Ablagestapel als neues Deck — dein Hüter verliert dabei 2 HP (Erschöpfung). Sind Deck und Ablagestapel leer, verlierst du ebenfalls 2 HP pro nicht gezogener Karte.", resolve_font("regular", 24), CW - 56, mult=1.26)
    return img


def page_4() -> Image.Image:
    img, d, y = frame(4, "Spielzug & Persistente Ressourcen", "Ressourcen bleiben im Pool — kein Verfall am Zugende")
    for head, col, items in [
        ("PHASE 1 — START DES ZUGES", (102, 58, 138), [
            "Infektions-Schaden: 1 Schaden pro Infektions-Marker; danach 1 Marker abbauen.",
            "Passive Effekte „Zu Beginn deines Zuges“ auslösen (z. B. Helicobacter pylori).",
            "1 Charakterkarte ziehen (Startspieler überspringt dies in Zug 1!).",
        ]),
        ("PHASE 2 — RESSOURCEN AUFDECKEN", GOLD, [
            "Karten gemäß Hüter aufdecken (Pilze 1 / Pflanzen 2 / Bakterien 3; ent. 2 / 4 / 6).",
            "Cross-Faction: Jede aufgedeckte Karte liefert immer +1 deiner Hüter-Ressource.",
            "Persistenter Pool: Nicht genutzte Punkte verfallen NICHT am Zugende!",
        ]),
        ("PHASE 3 — AKTIONSPHASE (BELIEBIGE REIHENFOLGE)", OLIVE, [
            "Charakter beschwören (Kosten oben links, max. 5; bei 5/5: 1 eigenen ersetzen).",
            "Aktive Fähigkeit nutzen (1×/Charakter & Zug, nicht 90° getappt).",
            "Hüter-Fähigkeit nutzen (1×/Zug, falls aktiv).",
            "Basis-Ressourcenaktion mit deinem Pool ausführen (beliebig oft).",
            "Handkarte abwerfen für Soforteffekt / Schildkarte (auch im Gegnerzug!).",
            "Charakter entwickeln (1×/Char.): EK darunter schieben — bleibt auf dem Feld!",
            "Hüter entwickeln (1×/Spiel für 5 EK — Zug endet sofort, s. Seite 5).",
        ]),
        ("PHASE 4 — ZUGENDE & VERDRÄNGUNG", CYAN, [
            "Verdrängung (ab Rd. 2): Mehr Charaktere als Gegner = 1 HP (max. 1 HP/Zug).",
            "Handkarten über 7 ohne Soforteffekt abwerfen.",
            "Getappte (90° gedrehte) eigene Charaktere wieder aufrecht drehen.",
        ]),
    ]:
        ft = resolve_font("regular", 24)
        th = sum(len(wrap(d, it, ft, CW - 84)) * int(24 * 1.24) + 10 for it in items)
        bh = 74 + th + 16
        box(d, MARGIN, y, CW, bh, fill=WHITE, outline=col, width=3)
        d.rounded_rectangle([MARGIN, y, MARGIN + CW, y + 52], radius=12, fill=col)
        d.text((MARGIN + 26, y + 26), head, font=resolve_serif_font("bold", 26), fill=WHITE, anchor="lm")
        bullets(d, MARGIN + 26, y + 68, items, ft, CW - 54, dot=col, mult=1.24, gap=10)
        y += bh + 22

    d.text((MARGIN, y), "Takt-Umrechnung & Basisaktion", font=resolve_serif_font("bold", 36), fill=OLIVE_DARK); y += 52
    for fn, eq, act in [
        ("Pilze", "1 MP = 1 Takt", "1 Sporen-Marker auf einen gegnerischen Charakter."),
        ("Pflanzen", "2 WP = 1 Takt", "1 Symbiose (eigen) ODER 1 Sch. (leer = Hüter)."),
        ("Bakterien", "3 ATP = 1 Takt", "1 Infektions-Marker auf einen gegnerischen Charakter."),
    ]:
        col = FACTION_HEX[fn]
        box(d, MARGIN, y, CW, 74, fill=WHITE, outline=col, width=2, radius=10)
        d.rounded_rectangle([MARGIN, y, MARGIN + 206, y + 74], radius=10, fill=col)
        d.text((MARGIN + 103, y + 37), fn, font=resolve_serif_font("bold", 26), fill=WHITE, anchor="mm")
        d.text((MARGIN + 230, y + 37), eq, font=resolve_font("bold", 23), fill=col, anchor="lm")
        d.text((MARGIN + 448, y + 37), act, font=resolve_font("regular", 23), fill=INK, anchor="lm")
        y += 86
    return img


def page_5() -> Image.Image:
    img, d, y = frame(5, "Karten & Hüter-Entwicklung", "Jede Handkarte ist Beschwörung, Soforteffekt oder Evolutionsschritt")
    sample = PATHS["cards_out"] / "Fliegenpilz.png"
    if sample.exists():
        cim = Image.open(sample).convert("RGB").resize((464, 648), Image.Resampling.LANCZOS)
        d.rounded_rectangle([MARGIN - 4, y - 4, MARGIN + 468, y + 652], radius=18, outline=INK, width=4)
        img.paste(cim, (MARGIN, y))
        d = ImageDraw.Draw(img)

    rx, rw = MARGIN + 506, CW - 506
    d.text((rx, y), "Anatomie (Dextrous-Stil)", font=resolve_serif_font("bold", 34), fill=OLIVE_DARK)
    cy = y + 54
    for title, col, desc in [
        ("Kostenkreis (oben links)", OLIVE, "Persistente Ressourcen bezahlen. Schwarzer Rand = Charakter."),
        ("Cyan-Reiter (Soforteffekt)", CYAN, "Von der Hand abwerfen — Reaktionen auch im Gegnerzug!"),
        ("HP-Blutkörperchen (oben rechts)", CRIMSON, "Bei 0 HP wandert der Charakter auf den Ablagestapel."),
        ("Oliv-Fähigkeitsband", OLIVE_DARK, "Aktivierungskosten-Pill (oder PASSIV). 1× pro Zug nutzbar."),
        ("Blaue DNA-Evolutions-Box", CYAN, "Bedingung erfüllt? 1×/Char. EK darunter — bleibt! (Rare: 2 EK)."),
        ("Weiße Fuß-Plakette", MUTED, "Fraktion, Kartennummer und Seltenheit."),
    ]:
        d.rectangle([rx, cy + 4, rx + 10, cy + 74], fill=col)
        d.text((rx + 24, cy), title, font=resolve_serif_font("bold", 25), fill=col)
        cy = draw_p(d, rx + 24, cy + 32, desc, resolve_font("regular", 22), rw - 24, mult=1.20) + 18

    y += 692
    d.text((MARGIN, y), "Hüter entwickeln — das Dilemma", font=resolve_serif_font("bold", 38), fill=CYAN); y += 54
    box(d, MARGIN, y, CW, 340, fill=WHITE, outline=CYAN, width=4)
    bullets(d, MARGIN + 30, y + 26, [
        "Voraussetzung: Mindestens 5 gesammelte EK und Hüter noch nicht entwickelt.",
        "Kosten & Rückgabe: 1 EK bleibt unter dem Hüter liegen (zählt weiter zum Sieg!), 4 EK gehen zurück in deinen offenen Vorrat.",
        "Sofort-Belohnung: Ressourcen-Burst (+2 MP / +4 WP / +6 ATP), dauerhaft verdoppeltes Einkommen und entwickelte Fähigkeit freigeschaltet.",
        "Tempo-Preis: Dein Zug endet sofort (Phase 4 folgt unmittelbar).",
    ], resolve_font("regular", 25), CW - 60, dot=CYAN, mult=1.24, gap=14)
    y += 378

    d.text((MARGIN, y), "Soforteffekte (auch im Gegnerzug)", font=resolve_serif_font("bold", 38), fill=OLIVE_DARK); y += 54
    box(d, MARGIN, y, CW, 210, fill=PARCHMENT_DARK, outline=OLIVE, width=3)
    draw_p(d, MARGIN + 30, y + 28, "Jede Handkarte darf jederzeit für ihren blauen Soforteffekt abgeworfen werden. Mutterkorn und Rauwolfia können auch im Gegnerzug verdeckt als Schildkarte unterlegt werden, um den nächsten Schaden oder negativen Effekt komplett abzufangen! Effekte mit „(eigener Zug)“ sind nur in deiner Aktionsphase spielbar.", resolve_font("regular", 25), CW - 60, mult=1.30)
    return img


def page_6() -> Image.Image:
    img, d, y = frame(6, "Schlüsselwort-Glossar", "Alle 6 Begriffe präzise definiert — keine Regelfragen am Tisch")
    cols = [FACTION_HEX["Pilze"], FACTION_HEX["Pflanzen"], FACTION_HEX["Bakterien"], (102, 58, 138), (34, 128, 118), CRIMSON]
    for i, kw in enumerate(GLOSSARY):
        col = cols[i]
        box(d, MARGIN, y, CW, 230, fill=WHITE, outline=col, width=3)
        d.rounded_rectangle([MARGIN, y, MARGIN + CW, y + 58], radius=12, fill=col)
        d.text((MARGIN + 28, y + 29), kw["term"], font=resolve_serif_font("bold", 30), fill=WHITE, anchor="lm")
        d.text((MARGIN + CW - 28, y + 29), kw["short"], font=resolve_font("bold", 20), fill=PARCHMENT, anchor="rm")
        draw_p(d, MARGIN + 28, y + 76, kw["detail"], resolve_font("regular", 25), CW - 56, mult=1.28)
        y += 258

    box(d, MARGIN, y + 12, CW, 190, fill=PARCHMENT_DARK, outline=GOLD, width=3)
    draw_star(d, MARGIN + 40, y + 52, 16, fill=GOLD)
    d.text((MARGIN + 70, y + 52), "REIHENFOLGE & ZUSAMMENSPIEL", font=resolve_serif_font("bold", 27), fill=OLIVE_DARK, anchor="lm")
    bullets(d, MARGIN + 28, y + 84, [
        "Symbiose greift VOR Schaden und negativen Markern (außer Treponema pallidum).",
        "Heilung am Hüter ab 2 HP entfernt gleichzeitig 1 Infektions-Marker.",
        "Evolutionsbedingungen werden am Ende der eigenen Aktionsphase (oder sofort bei Bärlapp) geprüft.",
    ], resolve_font("regular", 23), CW - 56, dot=GOLD, mult=1.22, gap=8)
    return img


def page_7() -> Image.Image:
    img, d, y = frame(7, "Booster, Deckbau & Sealed", "Sammeln, kombinieren und im 6-Booster-Sealed gegeneinander antreten")
    d.text((MARGIN, y), "Inhalt pro Booster (10 Karten · €1,99)", font=resolve_serif_font("bold", 36), fill=OLIVE_DARK); y += 54
    box(d, MARGIN, y, CW, 248, fill=WHITE, outline=OLIVE, width=3)
    sy = y + 26
    for slot, main, note in [
        ("Slot 1–4", "4 Common-Charaktere", "aus 12 (4 je Fraktion), keine Duplikate"),
        ("Slot 5–6", "2 Uncommon-Charaktere", "aus 9 (3 je Fraktion), keine Duplikate"),
        ("Slot 7", "1 Rare (2/3) oder Hüter (1/3)", "Rares bringen 2 EK bei Evolution!"),
        ("Slot 8–10", "3 Ressourcen / EK", "2× 3-Zonen-Ressource + 1× EK"),
    ]:
        d.text((MARGIN + 28, sy), slot, font=resolve_font("bold", 25), fill=OLIVE)
        d.text((MARGIN + 210, sy), main, font=resolve_font("bold", 25), fill=INK)
        d.text((MARGIN + 630, sy), note, font=resolve_font("regular", 23), fill=MUTED)
        sy += 52
    y += 282

    box(d, MARGIN, y, CW, 134, fill=PARCHMENT_DARK, outline=GOLD, width=3)
    d.text((MARGIN + 28, y + 26), "GARANTIERTE VERTEILUNG (COLLATION-GEPRÜFT)", font=resolve_serif_font("bold", 25), fill=OLIVE_DARK)
    draw_p(d, MARGIN + 28, y + 64, "20 Booster (€39,80) = Komplettset (35/35).  24er-Display (€39,99) = 240 Karten.  40 Booster = volles Playset (alle 30 Charaktere mind. 3×).  0 Duplikate in Slots 1–7 & mind. 2 Fraktionen pro Booster.", resolve_font("regular", 23), CW - 56, mult=1.24)
    y += 170

    d.text((MARGIN, y), "Sealed-Deck-Modus (6 Booster / Spieler)", font=resolve_serif_font("bold", 36), fill=CYAN); y += 54
    box(d, MARGIN, y, CW, 240, fill=WHITE, outline=CYAN, width=3)
    bullets(d, MARGIN + 30, y + 24, [
        "Jeder öffnet 6 Booster (42 Charaktere + 18 Ressourcen/EK).",
        "Wählt einen gezogenen Hüter (oder frei aus den 3 Basis-Hütern).",
        "Baut ein 24er-Deck — ohne 6-Karten-Splash-Limit!",
        "Takt-Umrechnung (+1 Takt Aufpreis) gilt normal. Auch digital im Decksimulator spielbar!",
    ], resolve_font("regular", 24), CW - 60, dot=CYAN, gap=12)
    y += 276

    d.text((MARGIN, y), "Online-Web-App (KI · Lokal · WebRTC-P2P)", font=resolve_serif_font("bold", 36), fill=OLIVE_DARK); y += 54
    box(d, MARGIN, y, CW, 194, fill=OLIVE_DARK, outline=GOLD, width=3)
    draw_p(d, MARGIN + 30, y + 28, "Unter website/index.html liegt die komplette Primordia-Web-App — 100 % JavaScript, ohne eigenen Server, mobiloptimiert und GitHub-Pages-fertig! Spiele gegen Computer (KI), Lokal (Pass & Play) oder direkt per WebRTC-P2P-Link mit Freunden. Inklusive Deckbuilder, Booster & 6-Pack-Sealed.", resolve_font("regular", 24), CW - 60, fill=PARCHMENT, mult=1.30)
    y += 230

    d.text((MARGIN, y), "Taktik-Tipps je Fraktion", font=resolve_serif_font("bold", 36), fill=OLIVE_DARK); y += 52
    for fn, tip in [
        ("Pilze", "Aggressives Tempo: Fliegenpilz & Cordyceps erzwingen Sporen-Durchbrüche (4 Sch.)."),
        ("Pflanzen", "Symbiose-Kontrolle: Infektion wegheilen, über Rare-EK (2 EK) oder Bärlapp siegen."),
        ("Bakterien", "Verschleiß & Druck: Mit 3 ATP/Rd robuste Körper stellen und Schilde brechen."),
    ]:
        col = FACTION_HEX[fn]
        box(d, MARGIN, y, CW, 92, fill=WHITE, outline=col, width=2)
        d.text((MARGIN + 26, y + 46), fn.upper(), font=resolve_serif_font("bold", 25), fill=col, anchor="lm")
        d.text((MARGIN + 220, y + 46), tip, font=resolve_font("regular", 23), fill=INK, anchor="lm")
        y += 108
    return img


def page_8() -> Image.Image:
    img, d, y = frame(8, "Schnellreferenz", "Alles Wichtige während der Partie auf einer Seite")
    d.text((MARGIN, y), "Die 3 Hüter", font=resolve_serif_font("bold", 36), fill=OLIVE_DARK); y += 50
    for g in GUARDIANS:
        col = FACTION_HEX[g["faction"]]
        evo_tot = g["res_per_round"] + g["evo_res_bonus"]
        box(d, MARGIN, y, CW, 200, fill=WHITE, outline=col, width=3)
        d.rounded_rectangle([MARGIN, y, MARGIN + CW, y + 50], radius=12, fill=col)
        d.text((MARGIN + 24, y + 25), f"{g['name']} ({g['faction']})", font=resolve_serif_font("bold", 26), fill=WHITE, anchor="lm")
        d.text((MARGIN + CW - 24, y + 25), f"{g['hp']} HP  |  +{g['res_per_round']} » +{evo_tot} {g['res_type']}/Rd  |  Burst +{g['evo_burst']}", font=resolve_font("bold", 21), fill=PARCHMENT, anchor="rm")
        draw_p(d, MARGIN + 24, y + 66, f"Basis — {g['ability_name']}: {g['ability']}", resolve_font("regular", 22), CW - 48, mult=1.20)
        draw_p(d, MARGIN + 24, y + 126, f"Entwickelt — {g['evo_ability_name']}: {g['evo_ability']}", resolve_font("regular", 22), CW - 48, fill=OLIVE_DARK, mult=1.20)
        y += 220

    y += 14
    d.text((MARGIN, y), "Zug-Checkliste", font=resolve_serif_font("bold", 36), fill=OLIVE_DARK); y += 50
    box(d, MARGIN, y, CW, 286, fill=WHITE, outline=OLIVE, width=3)
    bullets(d, MARGIN + 28, y + 24, [
        "1. Start: Infektion (dann −1) · Passive · 1 Karte ziehen (P1 überspringt Zug 1).",
        "2. Ressourcen: P1 Start 1T / P2 2T; +1/2/3 je Zug (ent. 2/4/6). Kein Verfall!",
        "3. Aktionen: Rufen (5, 5/5 ersetzen) · Fähigk. · Abwurf/Schild · Evo (bleibt!).",
        "4. Hüter entw.: 5 EK (1 bleibt, 4 zurück) » Burst + 2× Einkommen » Zug endet.",
        "5. Ende: Verdrängung (ab Rd. 2: max. 1 Sch.) · Handlimit 7 · Getappte aufrichten.",
    ], resolve_font("regular", 24), CW - 56, dot=OLIVE, mult=1.24, gap=10)
    y += 322

    grid = [("SIEG A", "10 EK sammeln"), ("SIEG B", "Hüter auf 0 HP"), ("DECK", "24 Char. (max. 3×)"), ("DECK LEER", "Neu mischen −2 HP"), ("FELD / HAND", "max. 5 / max. 7"), ("BASIS-TAKT", "1 MP = 2 WP = 3 ATP")]
    bw, bh, gp = (CW - 48) // 3, 128, 24
    for i, (lbl, val) in enumerate(grid):
        r, c = divmod(i, 3)
        bx, by = MARGIN + c * (bw + gp), y + r * (bh + gp)
        box(d, bx, by, bw, bh, fill=OLIVE_DARK, outline=GOLD, width=2, radius=14)
        d.text((bx + bw // 2, by + 40), lbl, font=resolve_font("bold", 20), fill=GOLD, anchor="mm")
        d.text((bx + bw // 2, by + 84), val, font=resolve_serif_font("bold", 28), fill=WHITE, anchor="mm")

    y += 2 * (bh + gp) + 34
    box(d, MARGIN, y, CW, 178, fill=OLIVE, outline=CYAN, width=4, radius=20)
    d.text((PAGE_W // 2, y + 66), "Viel Erfolg, Hüter der Evolution!", font=resolve_serif_font("bold", 44), fill=WHITE, anchor="mm")
    d.text((PAGE_W // 2, y + 124), f"Primordia v{GAME_META['version']}  ·  {GAME_META['players']}  ·  {GAME_META['duration']}  ·  {GAME_META['age']}", font=resolve_font("regular", 25), fill=PARCHMENT, anchor="mm")
    return img


def main() -> None:
    PATHS["rulebook_out"].mkdir(parents=True, exist_ok=True)
    PATHS["print_home"].mkdir(parents=True, exist_ok=True)
    PATHS["website_downloads"].mkdir(parents=True, exist_ok=True)
    pages = [f() for f in (page_1, page_2, page_3, page_4, page_5, page_6, page_7, page_8)]
    for i, p in enumerate(pages, 1):
        out = PATHS["rulebook_out"] / f"page_{i:02d}.png"
        p.save(out, dpi=(300, 300))
    pdf = PATHS["rulebook_out"] / "primordia_rulebook.pdf"
    pages[0].convert("RGB").save(pdf, save_all=True, append_images=[x.convert("RGB") for x in pages[1:]], resolution=300.0)
    shutil.copy2(pdf, PATHS["print_home"] / "primordia_rulebook.pdf")
    shutil.copy2(pdf, PATHS["website_downloads"] / "primordia_rulebook.pdf")
    print(f"Regelheft OK: 8 Seiten + PDF ({pdf.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
