#!/usr/bin/env python3
"""
Primordia v4.0 — Spielmaterial-Generator (@ 300 dpi, Dextrous-Botanik-Stil):
  - druck/heimdruck/Primordia_Tokens_A4.png         (A4 Ausschneide-Marker: 12× Sporen, 12× Symbiose, 12× Infektion, 6× Lähmung, 6× Gift-Immun)
  - druck/heimdruck/Primordia_Playmat_A3.png        (A3 1-Spieler-Spielmatte, 2× drucken für 2 Spieler)
  - druck/heimdruck/Primordia_Playtest_Sheet_A4.png (A4 Playtest-Protokollbogen für echte Tisch-Partien)
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import GAME_META, PATHS, resolve_font, resolve_serif_font
from scripts.design_tokens import (
    CYAN,
    GOLD,
    INK,
    LINE_LIGHT,
    MUTED,
    OLIVE,
    OLIVE_DARK,
    OLIVE_LIGHT,
    PARCHMENT,
    PARCHMENT_DARK,
    WHITE,
    draw_bio_icon,
    draw_droplet_icon,
    draw_pause_icon,
    draw_shield_icon,
    draw_spore_icon,
    draw_star,
)


def make_tokens_a4() -> Image.Image:
    W, H = 2480, 3508  # A4 @ 300 dpi
    img = Image.new("RGB", (W, H), PARCHMENT)
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, W, 190], fill=OLIVE)
    d.rectangle([0, 190, W, 200], fill=GOLD)
    d.text((96, 78), "PRIMORDIA — MARKER-BOGEN (48 STÜCK)", font=resolve_serif_font("bold", 58), fill=WHITE, anchor="lm")
    d.text((96, 138), f"Edition v{GAME_META['version']}  ·  A4 @ 300 dpi (100 % drucken, ideal auf 250–300 g/m² Karton)", font=resolve_font("regular", 25), fill=(242, 245, 224), anchor="lm")

    # 6 Spalten × 8 Reihen = 48 runde Marker (Ø ≈ 26 mm = 307 px!)
    specs = (
        [("SPOREN", (122, 78, 45), (198, 139, 89), draw_spore_icon)] * 12
        + [("SYMBIOSE", (45, 110, 53), (107, 180, 111), draw_shield_icon)] * 12
        + [("INFEKTION", (28, 92, 158), (96, 169, 232), draw_bio_icon)] * 12
        + [("LÄHMUNG", (104, 58, 140), (186, 142, 224), draw_pause_icon)] * 6
        + [("IMMUN", (34, 128, 118), (112, 208, 198), draw_droplet_icon)] * 6
    )
    cols, rows = 6, 8
    rad = 148
    gap_x, gap_y = 66, 66
    cell_w, cell_h = rad * 2 + gap_x, rad * 2 + gap_y
    x0 = (W - (cols * rad * 2 + (cols - 1) * gap_x)) // 2 + rad
    y0 = 285 + rad

    for idx, (label, fill, accent, icon_fn) in enumerate(specs):
        r, c = divmod(idx, cols)
        cx, cy = x0 + c * cell_w, y0 + r * cell_h
        # Schnittkreis (dezent gestrichelt-ähnlicher dünner Außenring)
        d.ellipse([cx - rad - 6, cy - rad - 6, cx + rad + 6, cy + rad + 6], outline=(140, 142, 132), width=2)
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=fill, outline=WHITE, width=6)
        d.ellipse([cx - rad + 18, cy - rad + 18, cx + rad - 18, cy + rad - 18], outline=accent, width=4)
        icon_fn(d, cx, cy - 22, 68)
        d.text((cx, cy + 78), label, font=resolve_font("bold", 26), fill=WHITE, anchor="mm")

    # Fußzeile mit Kurzlegende
    d.line([(96, H - 148), (W - 96, H - 148)], fill=OLIVE, width=3)
    d.text((W // 2, H - 104), "Sporen: 3 = Entfernen + 4 Sch.  ·  Symbiose: blockt 1 Sch./Marker  ·  Infektion: 1 Sch./Zug (-1); ab 2: +1 Takt", font=resolve_font("bold", 24), fill=INK, anchor="mm")
    d.text((W // 2, H - 58), "Lähmung: nächste aktive Fähigk. aussetzen  ·  Immun: keine neuen Sporen/Infektion", font=resolve_font("regular", 23), fill=MUTED, anchor="mm")
    return img


def make_playmat_a3() -> Image.Image:
    W, H = 4961, 3508  # A3 Querformat @ 300 dpi (1 Spieler-Seite; 2× drucken!)
    img = Image.new("RGB", (W, H), PARCHMENT)
    d = ImageDraw.Draw(img)

    # Äußerer Botanik-Rahmen
    d.rounded_rectangle([48, 48, W - 48, H - 48], radius=36, fill=PARCHMENT, outline=OLIVE, width=14)
    d.rounded_rectangle([76, 76, W - 76, H - 76], radius=26, outline=GOLD, width=4)

    # Kopfzeile
    d.rounded_rectangle([120, 118, W - 120, 260], radius=22, fill=OLIVE_DARK)
    d.text((170, 189), "PRIMORDIA — SPIELMATTE", font=resolve_serif_font("bold", 70), fill=WHITE, anchor="lm")
    d.text((W - 170, 189), f"v{GAME_META['version']}  ·  1-Spieler-Feld (2× drucken)", font=resolve_font("bold", 34), fill=(238, 212, 118), anchor="rm")

    # Zone Helper
    def slot(x, y, w, h, title, sub="", outline=OLIVE, fill=PARCHMENT_DARK, accent=OLIVE):
        d.rounded_rectangle([x, y, x + w, y + h], radius=24, fill=fill, outline=outline, width=6)
        d.rounded_rectangle([x + 18, y + 18, x + w - 18, y + h - 18], radius=16, outline=(*outline, 120), width=2)
        d.text((x + w // 2, y + h // 2 - (22 if sub else 0)), title, font=resolve_serif_font("bold", 40), fill=accent, anchor="mm")
        if sub:
            d.text((x + w // 2, y + h // 2 + 34), sub, font=resolve_font("regular", 24), fill=MUTED, anchor="mm")

    # ── Obere Reihe: 5 Charakter-Slots (63×88 mm = 744×1040 px -> passend skaliert!) ──
    cw, ch, cgap = 780, 1080, 56
    fx0 = (W - (5 * cw + 4 * cgap)) // 2
    fy = 350
    for i in range(5):
        slot(fx0 + i * (cw + cgap), fy, cw, ch, f"CHARAKTER {i+1}", "63 × 88 mm", outline=OLIVE, fill=(242, 237, 224))

    # ── Untere Reihe: Hüter | Ressourcen-Pool & Deck | EK-Leiste | Charakter-Deck & Ablage ──
    by = 1520
    # Links: Charakterdeck & Ablage
    slot(160, by, 780, 1080, "CHARAKTERDECK", "24 Karten (max. 3×, bis 6 Splash)", outline=(40, 40, 40), fill=(236, 232, 220), accent=INK)
    slot(1000, by, 780, 1080, "ABLAGESTAPEL", "Leer beim Nachziehen? Neu mischen (−2 HP)", outline=(90, 92, 82), fill=(232, 228, 216), accent=MUTED)

    # Mitte: Hüter (weiß-gold betont!)
    slot(1920, by - 20, 860, 1120, "HÜTER", "Darunter: 1 EK nach Entwicklung", outline=CYAN, fill=(252, 250, 244), accent=CYAN)
    d.rounded_rectangle([1952, by + 12, 2748, by + 108], radius=16, fill=OLIVE)
    d.text((2350, by + 60), "DEIN HÜTER  ·  HP-ZÄHLER", font=resolve_font("bold", 30), fill=WHITE, anchor="mm")

    # Rechts: Ressourcendeck & Persistenter Pool
    slot(2920, by, 780, 1080, "RESSOURCENDECK", "30 Karten (MP / WP / ATP)", outline=OLIVE, fill=(232, 236, 216), accent=OLIVE)
    slot(3760, by, 1040, 1080, "RESSOURCEN-POOL", "KEIN VERFALL AM ZUGENDE!\n1 Takt = 1 MP = 2 WP = 3 ATP", outline=GOLD, fill=(248, 244, 224), accent=OLIVE_DARK)

    # ── EK-Fortschrittsleiste (1–10, mit Hervorhebung bei 5 = Hüter entwickeln!) ──
    ty, th = 2730, 300
    d.rounded_rectangle([160, ty, W - 160, ty + th], radius=24, fill=OLIVE_DARK, outline=GOLD, width=5)
    d.text((220, ty + 54), "EVOLUTIONSKARTEN-VORRAT (EK)  —  10 EK = SOFORTIGER SIEG!", font=resolve_serif_font("bold", 36), fill=(255, 228, 126), anchor="lm")
    d.text((W - 220, ty + 54), "Rare-Evolution = 2 EK", font=resolve_font("bold", 28), fill=(154, 224, 255), anchor="rm")
    bw, bgap = 410, 26
    bx0 = (W - (10 * bw + 9 * bgap)) // 2
    for n in range(1, 11):
        bx = bx0 + (n - 1) * (bw + bgap)
        is_5 = n == 5
        is_10 = n == 10
        fill = CYAN if is_5 else (GOLD if is_10 else PARCHMENT)
        tcol = WHITE if is_5 else (OLIVE_DARK if is_10 else OLIVE_DARK)
        d.rounded_rectangle([bx, ty + 106, bx + bw, ty + 258], radius=18, fill=fill, outline=WHITE, width=4)
        d.text((bx + bw // 2, ty + 168), str(n), font=resolve_serif_font("bold", 64), fill=tcol, anchor="mm")
        sub = "HÜTER ENTW." if is_5 else ("SIEG!" if is_10 else "EK")
        d.text((bx + bw // 2, ty + 226), sub, font=resolve_font("bold", 22), fill=tcol, anchor="mm")

    # ── Kompakte Fuß-Referenz ──
    d.rounded_rectangle([160, 3090, W - 160, 3360], radius=22, fill=PARCHMENT_DARK, outline=LINE_LIGHT, width=3)
    d.text((220, 3156), "ZUG:  1. Start (Infektion -1, Passive, Ziehen*)   »   2. Ressourcen aufdecken (Start: 1 Takt!)   »   3. Aktionen (Beschwören, Fähigk., Abwurf, Evolution)   »   4. Ende (Verdrängung max. 2, Hand 7)", font=resolve_font("bold", 28), fill=INK, anchor="lm")
    d.text((220, 3234), "BASISAKTION:   Pilze 1 MP = 1 Sporen   |   Pflanzen 2 WP = 1 Symbiose ODER 1 Schaden   |   Bakterien 3 ATP = 1 Infektion", font=resolve_font("bold", 28), fill=OLIVE, anchor="lm")
    d.text((220, 3304), "* Startspieler zieht in Zug 1 keine Karte  ·  Verdrängung erst ab Runde 2  ·  Hüter entwickeln (5 EK: 1 bleibt liegen, 4 zurück) beendet den Zug sofort", font=resolve_font("regular", 25), fill=MUTED, anchor="lm")
    return img


def make_playtest_sheet() -> Image.Image:
    W, H = 2480, 3508  # A4 @ 300 dpi
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, W, 190], fill=OLIVE)
    d.rectangle([0, 190, W, 200], fill=GOLD)
    d.text((96, 78), "PRIMORDIA — PLAYTEST-PROTOKOLL", font=resolve_serif_font("bold", 60), fill=WHITE, anchor="lm")
    d.text((96, 138), f"Edition v{GAME_META['version']}  ·  Zum Erfassen realer Tisch-Partien (Ziel: 10–15 Partien je Spielgruppe)", font=resolve_font("regular", 25), fill=(242, 245, 224), anchor="lm")

    # Kopfdaten
    m = 96
    tw = W - 2 * m
    y = 246
    d.rounded_rectangle([m, y, m + tw, y + 120], radius=14, fill=PARCHMENT, outline=OLIVE, width=3)
    d.text((m + 30, y + 36), "Tester / Gruppe: ____________________________________", font=resolve_font("bold", 26), fill=INK)
    d.text((m + 1200, y + 36), "Datum: ___________________", font=resolve_font("bold", 26), fill=INK)
    d.text((m + 30, y + 78), "Modus:   [ ] Konstruiert (24er)    [ ] Splash    [ ] Sealed (6 Booster)    [ ] Online-Simulator", font=resolve_font("regular", 24), fill=MUTED)
    y += 160

    # Tabelle für 12 Partien
    cols = [
        ("#", 70), ("Spieler 1\n(Fraktion)", 280), ("Spieler 2\n(Fraktion)", 280),
        ("Sieger\n(P1/P2)", 150), ("Siegart\n(EK/KO)", 170), ("Züge /\nMin.", 160),
        ("Hüter ent.?\n(P1 / P2)", 200), ("Auffällige Karten /\nRegelfragen / Spaß (1–5)", tw - 1310),
    ]
    # Header
    x = m
    for title, cw in cols:
        d.rectangle([x, y, x + cw, y + 92], fill=OLIVE_DARK, outline=WHITE, width=2)
        for li, ln in enumerate(title.split("\n")):
            d.text((x + cw // 2, y + 28 + li * 34), ln, font=resolve_font("bold", 22), fill=WHITE, anchor="mm")
        x += cw
    y += 92

    rh = 152
    for row in range(1, 13):
        x = m
        bg = (255, 255, 255) if row % 2 else PARCHMENT
        for idx, (_t, cw) in enumerate(cols):
            d.rectangle([x, y, x + cw, y + rh], fill=bg, outline=(180, 180, 168), width=2)
            if idx == 0:
                d.text((x + cw // 2, y + rh // 2), str(row), font=resolve_font("bold", 28), fill=OLIVE, anchor="mm")
            x += cw
        y += rh

    # Beobachtungs-Schwerpunkte unten
    y += 40
    d.rounded_rectangle([m, y, m + tw, H - 100], radius=18, fill=PARCHMENT, outline=CYAN, width=3)
    draw_star(d, m + 42, y + 48, 18, fill=GOLD)
    d.text((m + 78, y + 48), "BEOBACHTUNGS-SCHWERPUNKTE AUS DEM SIMULATOR (900 SPIELE)", font=resolve_serif_font("bold", 30), fill=OLIVE_DARK, anchor="lm")
    notes = [
        "1. Unteres Feld bei Evolutionsbedingungen prüfen: Escherichia coli, Rauwolfia, Tee, Backhefe & Mariendistel — lassen sie sich am Tisch gut auslösen?",
        "2. Fühlt sich der 2-HP-Erschöpfungsschaden beim Deck-Neumischen fair und spürbar genug an?",
        "3. Wie verständlich ist die Takt-Umrechnung (1 MP = 2 WP = 3 ATP) bei Splash-Karten?",
        "4. Notizen für nächste Balancing-Runde:",
    ]
    ny = y + 106
    for n in notes:
        d.text((m + 36, ny), n, font=resolve_font("regular", 25), fill=INK)
        ny += 58
    for _ in range(7):
        d.line([(m + 36, ny + 30), (m + tw - 36, ny + 30)], fill=(190, 190, 178), width=2)
        ny += 62
    return img


def main() -> None:
    PATHS["print_home"].mkdir(parents=True, exist_ok=True)
    for fname, fn in [
        ("Primordia_Tokens_A4.png", make_tokens_a4),
        ("Primordia_Playmat_A3.png", make_playmat_a3),
        ("Primordia_Playtest_Sheet_A4.png", make_playtest_sheet),
    ]:
        out = PATHS["print_home"] / fname
        fn().save(out, dpi=(300, 300))
        print(f"  OK {out.name} ({out.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
