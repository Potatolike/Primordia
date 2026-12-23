#!/usr/bin/env python3
"""
Primordia v4.0 — Einheitlicher Dextrous-Botanik-Kartenrenderer (@ 300 dpi).
Rahmenlogik (identisch vorne & hinten):
  - Charakter:    Schwarzer Außenrand (#000000)
  - Hüter:        Weißer Außenrand (#FFFFFF)
  - Ressource/EK: Olivgrüner Außenrand (#596918)

Erzeugt:
  - karten/einzelkarten/<file_slug>.png        (744×1040 px Nettoformat)
  - karten/mit_beschnitt/PRM-XXXX-<Name>.png   (816×1112 px, +3 mm gespiegelter Beschnitt)
  - karten/mit_beschnitt/PRM-BACK-<Typ>.png    (3 Rückseiten, 816×1112 px)
  - website/thumbnails/PRM-XXXX.webp           (320×448 px, WebP für schnelle Mobil-Ladezeit)
  - website/cards/PRM-XXXX.webp                (560×783 px, WebP HD-Zoom & Spieltisch)
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import (
    CHARACTERS,
    GAME_META,
    GUARDIANS,
    PATHS,
    RARITY_COLORS,
    RARITY_LABELS_DE,
    RESOURCES,
    card_production_filename,
    resolve_font,
    resolve_serif_font,
)
from scripts.design_tokens import (
    BLACK,
    BLEED,
    CARD_H,
    CARD_W,
    CRIMSON,
    CYAN,
    FACTION_ACCENT,
    FACTION_HEX,
    FINAL_H,
    FINAL_W,
    GOLD,
    INK,
    MUTED,
    OLIVE,
    OLIVE_DEEP,
    OLIVE_GLASS,
    OLIVE_LIGHT,
    THUMB_H,
    THUMB_W,
    WHITE,
    add_bleed_mirror,
    composite_glow_pill,
    composite_rounded_rect,
    draw_diamond,
    draw_heart,
    draw_lightning,
    draw_star,
    fit_text,
    load_circle_icon,
    load_cover,
    paste_rounded,
)

BG_BY_FACTION = {
    "Pilze": "mushrooms.png",
    "Pflanzen": "plants_background.png",
    "Bakterien": "bacteria.png",
    "Alle": "evolutions.png",
}


# ── Charakterkarte (Schwarzer Dextrous-Rahmen) ───────────────────────────────
def render_character(c: dict) -> Image.Image:
    faction = c["faction"]
    fcol = FACTION_HEX[faction]
    bg = load_cover(PATHS["backgrounds_art"] / BG_BY_FACTION[faction], CARD_W, CARD_H, brightness=0.88)
    img = bg

    # Schwarzer 18-px Außenrand (wie Dextrous Character + Character_Cardback!)
    border_layer = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    ImageDraw.Draw(border_layer).rounded_rectangle([(0, 0), (CARD_W - 1, CARD_H - 1)], radius=30, outline=(*BLACK, 255), width=36)
    img = Image.alpha_composite(img, border_layer)

    # Artwork-Fenster oben (gerundete obere Ecken, Cover-Crop ohne Balken)
    art_x, art_y, art_w, art_h = 18, 18, CARD_W - 36, 514
    art = load_cover(PATHS["characters_art"] / c["art_file"], art_w, art_h, brightness=1.02, centering=(0.5, 0.45))
    paste_rounded(img, art, (art_x, art_y), radius=20, corners=(True, True, False, False))

    # Obere Leiste über dem Artwork: Cyan-Soforteffekt-Reiter + Oliv Kostenkreis + HP-Herz
    imm_text = c["immediate_short"]
    imm_font = resolve_font("bold", 21)
    tmp_d = ImageDraw.Draw(img)
    tw = tmp_d.textbbox((0, 0), imm_text, font=imm_font)[2]
    imm_w = min(468, max(220, tw + 68))
    img = composite_rounded_rect(
        img, (104, 34, 104 + imm_w, 86), radius=24,
        fill=(*CYAN, 242), outline=(*WHITE, 235), width=3,
        corners=(False, True, True, False),
    )
    d = ImageDraw.Draw(img)
    draw_lightning(d, 144, 60, 28, fill=(255, 255, 255, 255))
    while d.textbbox((0, 0), imm_text, font=imm_font)[2] > imm_w - 64 and imm_font.size > 16:
        imm_font = resolve_font("bold", imm_font.size - 1)
    d.text((166, 60), imm_text, font=imm_font, fill=(255, 255, 255, 255), anchor="lm")

    # Oliv-gerahmter Ressourcen-Kosten-Kreis oben links
    cx, cy, rc = 74, 74, 52
    d.ellipse([(cx - rc - 4, cy - rc - 4), (cx + rc + 4, cy + rc + 4)], fill=(*OLIVE, 255), outline=(*WHITE, 240), width=4)
    res_im = load_circle_icon(PATHS["icons_art"] / c["res_icon"], rc * 2 - 10)
    img.paste(res_im, (cx - rc + 5, cy - rc + 5), res_im)
    img = composite_rounded_rect(img, (cx - 32, cy - 32, cx + 32, cy + 32), radius=32, fill=(0, 0, 0, 145))
    d = ImageDraw.Draw(img)
    d.text((cx, cy - 1), str(c["cost"]), font=resolve_serif_font("bold", 54), fill=(255, 255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, 225))

    # Karmesinrotes HP-Herz oben rechts
    hx, hy = CARD_W - 76, 74
    draw_heart(d, hx, hy + 2, 50, fill=(*CRIMSON, 252), outline=(*WHITE, 245), width=4)
    d.text((hx, hy + 1), str(c["hp"]), font=resolve_serif_font("bold", 46), fill=(255, 255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(80, 0, 0, 230))

    # ── Mittleres halbtransparentes Oliv-Band (Signature Dextrous!) ──
    band_y, band_h = 532, 290
    img = composite_rounded_rect(
        img, (18, band_y, CARD_W - 18, band_y + band_h), radius=0,
        fill=OLIVE_GLASS, outline=(*WHITE, 120), width=1,
    )
    d = ImageDraw.Draw(img)
    d.line([(18, band_y), (CARD_W - 18, band_y)], fill=(*WHITE, 210), width=3)

    # Aktivierungskosten-Pill + Fähigkeitsname
    tx, tw = 42, CARD_W - 84
    y = band_y + 20
    res_lbl = c["res_icon"].replace(".png", "")
    act_txt = "PASSIV" if c["is_passive"] else f"{c['act_cost']} {res_lbl}"
    pill_fill = (102, 58, 138, 248) if c["is_passive"] else (*fcol, 248)
    pf = resolve_font("bold", 21)
    pw = d.textbbox((0, 0), act_txt, font=pf)[2] + 28
    img = composite_rounded_rect(img, (tx, y, tx + pw, y + 36), radius=12, fill=pill_fill, outline=(*WHITE, 225), width=2)
    d = ImageDraw.Draw(img)
    d.text((tx + pw // 2, y + 18), act_txt, font=pf, fill=(255, 255, 255, 255), anchor="mm")
    ab_max_w = CARD_W - 42 - (tx + pw + 14)
    ab_font = resolve_serif_font("bold", 29)
    while d.textbbox((0, 0), c["ability_name"], font=ab_font)[2] > ab_max_w and ab_font.size > 20:
        ab_font = resolve_serif_font("bold", ab_font.size - 1)
    d.text((tx + pw + 14, y + 18), c["ability_name"], font=ab_font, fill=(255, 248, 220, 255), anchor="lm")
    y += 48

    # Fähigkeitstext (gestochen scharfes Noto Sans)
    af, alines, alh = fit_text(d, c["ability"], resolve_font, "regular", 25, 20, tw, 114, line_mult=1.22)
    for ln in alines:
        d.text((tx, y), ln, font=af, fill=(255, 255, 255, 255))
        y += alh

    # Gold/Creme Evolutions-Box innerhalb des Oliv-Bands
    evo_y, evo_h = band_y + 186, 86
    img = composite_rounded_rect(
        img, (tx - 6, evo_y, tx + tw + 6, evo_y + evo_h), radius=12,
        fill=(38, 46, 12, 205), outline=(*GOLD, 240), width=2,
    )
    d = ImageDraw.Draw(img)
    draw_star(d, tx + 22, evo_y + evo_h // 2, 16, fill=(*GOLD, 255))
    evo_head = "EVOLUTION  ·  2 EK (RARE)" if c["rarity"] == "Rare" else "EVOLUTION  ·  1 EK"
    d.text((tx + 46, evo_y + 10), evo_head, font=resolve_font("bold", 17), fill=(255, 224, 110, 255))
    ef, elines, elh = fit_text(d, c["evo_condition"], resolve_font, "regular", 20, 17, tw - 50, 50, line_mult=1.18)
    ey = evo_y + 32
    for ln in elines:
        d.text((tx + 46, ey), ln, font=ef, fill=(252, 248, 232, 255))
        ey += elh

    # ── Signature Dextrous: Weißes rechts-abgerundetes Namensbanner mit Cyan-Glow ──
    img = composite_glow_pill(img, (18, 830, CARD_W - 72, 912), radius=40)
    d = ImageDraw.Draw(img)
    nf = resolve_serif_font("bold", 40)
    while d.textbbox((0, 0), c["name"], font=nf)[2] > CARD_W - 148 and nf.size > 26:
        nf = resolve_serif_font("bold", nf.size - 1)
    d.text((42, 858), c["name"], font=nf, fill=INK, anchor="lm")
    d.text((42, 892), c["scientific_name"], font=resolve_serif_font("italic", 21), fill=MUTED, anchor="lm")

    # ── Untere Leiste: Oliv Flavour-Box links + Weiße Fraktions/Code-Plakette rechts ──
    img = composite_rounded_rect(img, (26, 926, 540, 1010), radius=14, fill=OLIVE_DEEP, outline=(*OLIVE_LIGHT, 200), width=2)
    d = ImageDraw.Draw(img)
    ff, flines, flh = fit_text(d, f"„{c['flavour']}“", resolve_serif_font, "italic", 19, 16, 486, 68, line_mult=1.16)
    fy = 936 + max(0, (66 - len(flines) * flh) // 2)
    for ln in flines:
        d.text((40, fy), ln, font=ff, fill=(246, 242, 228, 255))
        fy += flh

    # Weiße Plakette unten rechts (Fraktion, Kartennummer, Seltenheit)
    img = composite_rounded_rect(img, (552, 926, CARD_W - 26, 1010), radius=14, fill=(255, 255, 255, 246), outline=(*CYAN, 180), width=2)
    d = ImageDraw.Draw(img)
    d.text((CARD_W - 40, 946), faction, font=resolve_serif_font("bold", 20), fill=fcol, anchor="rm")
    d.text((CARD_W - 40, 970), c["code"], font=resolve_font("bold", 16), fill=INK, anchor="rm")
    rc = RARITY_COLORS[c["rarity"]]
    r_txt = RARITY_LABELS_DE[c["rarity"]]
    rw = d.textbbox((0, 0), r_txt, font=resolve_font("bold", 16))[2]
    d.text((CARD_W - 40, 993), r_txt, font=resolve_font("bold", 16), fill=MUTED, anchor="rm")
    draw_diamond(d, CARD_W - 40 - rw - 14, 993, 7, fill=(*rc, 255), outline=(60, 60, 60, 180))

    # Sauberen schwarzen Abschlussrahmen drüberziehen (innen exakt bündig bei 18 px)
    outer = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    ImageDraw.Draw(outer).rounded_rectangle([(0, 0), (CARD_W - 1, CARD_H - 1)], radius=28, outline=(*BLACK, 255), width=36)
    return Image.alpha_composite(img, outer)


# ── Hüterkarte (Weißer Dextrous-Rahmen) ──────────────────────────────────────
def render_guardian(g: dict) -> Image.Image:
    faction = g["faction"]
    fcol = FACTION_HEX[faction]
    bg = load_cover(PATHS["backgrounds_art"] / BG_BY_FACTION[faction], CARD_W, CARD_H, brightness=0.88)
    img = bg

    # Portrait oben
    art_x, art_y, art_w, art_h = 18, 18, CARD_W - 36, 560
    art = load_cover(PATHS["guardian_art"] / g["art_file"], art_w, art_h, brightness=1.02, centering=(0.5, 0.16))
    paste_rounded(img, art, (art_x, art_y), radius=20, corners=(True, True, False, False))

    # Halbtransparentes Oliv-Band für Basis + Entwickelt
    band_y, band_h = 578, 300
    img = composite_rounded_rect(img, (18, band_y, CARD_W - 18, band_y + band_h), radius=0, fill=OLIVE_GLASS)
    d = ImageDraw.Draw(img)
    d.line([(18, band_y), (CARD_W - 18, band_y)], fill=(*WHITE, 210), width=3)

    # Signature Dextrous: Weißes Namensbanner über der Bildnaht!
    img = composite_glow_pill(img, (18, 526, CARD_W - 110, 608), radius=40)
    d = ImageDraw.Draw(img)
    d.text((44, 566), g["name"], font=resolve_serif_font("bold", 44), fill=INK, anchor="lm")

    # Kleines Hüter-Label oben links im Bild
    img = composite_rounded_rect(img, (34, 34, 178, 76), radius=18, fill=(255, 255, 255, 240), outline=(*OLIVE, 240), width=3)
    d = ImageDraw.Draw(img)
    d.text((106, 55), "HÜTER", font=resolve_serif_font("bold", 22), fill=OLIVE, anchor="mm")

    # Textzonen im Oliv-Band
    tx, tw = 42, CARD_W - 84
    y = 626
    d.text((tx, y), f"BASIS — {g['ability_name']}", font=resolve_serif_font("bold", 24), fill=(255, 248, 216, 255))
    y += 30
    af, alines, alh = fit_text(d, g["ability"], resolve_font, "regular", 22, 18, tw, 82, line_mult=1.20)
    for ln in alines:
        d.text((tx, y), ln, font=af, fill=(255, 255, 255, 255))
        y += alh

    y = max(y + 10, 742)
    d.line([(tx, y), (tx + tw, y)], fill=(255, 255, 255, 165), width=2)
    y += 10
    d.text((tx, y), f"ENTWICKELT — {g['evo_ability_name']}", font=resolve_serif_font("bold", 24), fill=(182, 236, 255, 255))
    y += 30
    ef, elines, elh = fit_text(d, g["evo_ability"], resolve_font, "regular", 22, 17, tw, 870 - y, line_mult=1.18)
    for ln in elines:
        d.text((tx, y), ln, font=ef, fill=(246, 252, 255, 255))
        y += elh

    # ── Dextrous-Stat-Leiste unten (Weiß → kräftiges Oliv für perfekten Kontrast) ──
    stat_y, stat_h = 882, 88
    bar = Image.new("RGBA", (CARD_W - 36, stat_h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    for x in range(bar.width):
        t = x / max(1, bar.width - 1)
        blend = min(1.0, max(0.0, (t - 0.12) * 1.15))
        r = int(255 * (1 - blend) + OLIVE[0] * blend)
        gg = int(255 * (1 - blend) + OLIVE[1] * blend)
        b = int(255 * (1 - blend) + OLIVE[2] * blend)
        bd.line([(x, 0), (x, stat_h)], fill=(r, gg, b, 248))
    img.paste(bar, (18, stat_y), bar)
    d = ImageDraw.Draw(img)
    d.line([(18, stat_y), (CARD_W - 18, stat_y)], fill=(*WHITE, 235), width=2)

    # 1) HP-Herz
    draw_heart(d, 78, stat_y + 44, 46, fill=(*CRIMSON, 255), outline=(*WHITE, 250), width=4)
    d.text((78, stat_y + 43), str(g["hp"]), font=resolve_serif_font("bold", 38), fill=(255, 255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(80, 0, 0, 230))

    # 2) Basis-Ressourcenkreis (Oliv)
    rcx, rcy, rr = 176, stat_y + 44, 40
    d.ellipse([(rcx - rr - 3, rcy - rr - 3), (rcx + rr + 3, rcy + rr + 3)], fill=(*OLIVE, 255), outline=(*WHITE, 245), width=3)
    res_im = load_circle_icon(PATHS["icons_art"] / g["res_icon"], rr * 2 - 8)
    img.paste(res_im, (rcx - rr + 4, rcy - rr + 4), res_im)
    img = composite_rounded_rect(img, (rcx - 24, rcy - 24, rcx + 24, rcy + 24), radius=24, fill=(0, 0, 0, 145))
    d = ImageDraw.Draw(img)
    d.text((rcx, rcy - 1), str(g["res_per_round"]), font=resolve_serif_font("bold", 42), fill=(255, 255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 220))

    # 3) Evolutions-Ressourcenkreis (Cyan + EK-DNA-Icon!)
    ecx, ecy, er = 278, stat_y + 44, 40
    d.ellipse([(ecx - er - 3, ecy - er - 3), (ecx + er + 3, ecy + er + 3)], fill=(*CYAN, 255), outline=(*WHITE, 245), width=3)
    ek_im = load_circle_icon(PATHS["icons_art"] / "EK.png", er * 2 - 8)
    img.paste(ek_im, (ecx - er + 4, ecy - er + 4), ek_im)
    img = composite_rounded_rect(img, (ecx - 24, ecy - 24, ecx + 24, ecy + 24), radius=24, fill=(0, 0, 0, 155))
    d = ImageDraw.Draw(img)
    evo_tot = g["res_per_round"] + g["evo_res_bonus"]
    d.text((ecx, ecy - 1), str(evo_tot), font=resolve_serif_font("bold", 42), fill=(255, 255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(0, 40, 80, 230))

    # 4) Cyan-Evolutionstext rechts (scharf lesbar auf kräftigem Oliv)
    d.text((342, stat_y + 29), f"Sofort +{g['evo_burst']} {g['res_type']}", font=resolve_serif_font("bold", 32), fill=(198, 242, 255, 255), anchor="lm", stroke_width=2, stroke_fill=(14, 58, 86, 235))
    d.text((342, stat_y + 62), "5 EK (1 bleibt, 4 zurück) · Zug endet", font=resolve_font("bold", 17), fill=(255, 255, 255, 255), anchor="lm")

    # Weiße Fußzeile (Fraktion links, Code rechts)
    img = composite_rounded_rect(img, (18, 970, CARD_W - 18, CARD_H - 18), radius=0, fill=(255, 255, 255, 248))
    d = ImageDraw.Draw(img)
    d.text((42, 996), f"{faction}  ·  {g['res_type']}", font=resolve_serif_font("bold", 22), fill=fcol, anchor="lm")
    d.text((CARD_W - 42, 996), f"{g['code']}  |  Hüter", font=resolve_font("bold", 20), fill=MUTED, anchor="rm")

    # Weißer 18-px Abschlussrahmen (innen exakt bündig bei 18 px)
    outer = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    ImageDraw.Draw(outer).rounded_rectangle([(0, 0), (CARD_W - 1, CARD_H - 1)], radius=28, outline=(*WHITE, 255), width=36)
    return Image.alpha_composite(img, outer)


# ── Ressourcen- & Evolutionskarte (Olivgrüner Dextrous-Rahmen) ───────────────
def render_resource(r: dict) -> Image.Image:
    faction = r["faction"]
    bg = load_cover(PATHS["backgrounds_art"] / r["bg_file"], CARD_W, CARD_H, brightness=0.96)
    img = bg

    # Schriftgröße zuerst sauber messen, dann Panel + Text genau EINMAL zeichnen (kein Ghosting!)
    tmp_d = ImageDraw.Draw(img)
    full_t = f"{r['name']} ({r['symbol']})"
    nf = resolve_serif_font("bold", 33)
    max_title_w = CARD_W - 350
    while (tmp_d.textbbox((0, 0), full_t, font=nf)[2] - tmp_d.textbbox((0, 0), full_t, font=nf)[0]) > max_title_w and nf.size > 20:
        nf = resolve_serif_font("bold", nf.size - 1)

    img = composite_rounded_rect(img, (38, 690, CARD_W - 38, 994), radius=24, fill=(246, 242, 232, 238), outline=(*OLIVE, 255), width=5)
    d = ImageDraw.Draw(img)
    d.text((278, 736), full_t, font=nf, fill=INK, anchor="lm")
    sub_col = CYAN if r["symbol"] == "EK" else FACTION_HEX[faction]
    d.text((278, 774), r["subtitle"], font=resolve_font("bold", 21), fill=sub_col, anchor="lm")
    d.line([(278, 798), (CARD_W - 64, 798)], fill=(*OLIVE, 180), width=2)

    rf, rlines, rlh = fit_text(d, r["rule"], resolve_font, "regular", 19, 16, CARD_W - 344, 142, line_mult=1.20)
    ry = 810
    for ln in rlines:
        if not ln:
            ry += 5
            continue
        d.text((278, ry), ln, font=rf, fill=INK)
        ry += rlh

    # Kleiner Karten-Code unten rechts
    d.text((CARD_W - 64, 972), f"{r['code']}  |  {faction}", font=resolve_font("bold", 16), fill=MUTED, anchor="rm")

    # Signature Dextrous: Großes kreisförmiges Emblem links unten mit Oliv-Ring!
    ecx, ecy, er = 154, 838, 108
    ring_col = CYAN if r["symbol"] == "EK" else OLIVE
    d.ellipse([(ecx - er - 10, ecy - er - 10), (ecx + er + 10, ecy + er + 10)], fill=(*ring_col, 255), outline=(*WHITE, 245), width=5)
    icon_im = load_circle_icon(PATHS["icons_art"] / r["icon_file"], er * 2)
    img.paste(icon_im, (ecx - er, ecy - er), icon_im)

    # Dezentes Symbol-Badge oben zentriert (lässt das Haeckel-Artwork atmen!)
    img = composite_rounded_rect(img, (CARD_W // 2 - 96, 48, CARD_W // 2 + 96, 114), radius=33, fill=(*OLIVE, 232), outline=(*WHITE, 240), width=4)
    d = ImageDraw.Draw(img)
    d.text((CARD_W // 2, 81), r["symbol"], font=resolve_serif_font("bold", 42), fill=(255, 255, 255, 255), anchor="mm")

    # Olivgrüner 18-px Abschlussrahmen (innen exakt bündig bei 18 px)
    outer = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    ImageDraw.Draw(outer).rounded_rectangle([(0, 0), (CARD_W - 1, CARD_H - 1)], radius=28, outline=(*OLIVE, 255), width=36)
    return Image.alpha_composite(img, outer)


def render_cardbacks() -> None:
    backs = [
        ("PRM-BACK-Character.png", "Character_Cardback.png"),
        ("PRM-BACK-Guardian.png", "Guardian_Cardback.png"),
        ("PRM-BACK-Resource.png", "Resource_Cardback.png"),
    ]
    for dst_name, src_name in backs:
        src = PATHS["cardbacks"] / src_name
        im = load_cover(src, CARD_W, CARD_H)
        add_bleed_mirror(im, BLEED).save(PATHS["cards_bleed"] / dst_name, dpi=(300, 300))
        print(f"  [BACK] {dst_name} ({FINAL_W}×{FINAL_H})")


def main() -> None:
    for key in ("cards_out", "cards_bleed", "website_thumbs", "website_cards"):
        PATHS[key].mkdir(parents=True, exist_ok=True)
    for d in (PATHS["cards_out"], PATHS["cards_bleed"], PATHS["website_thumbs"], PATHS["website_cards"]):
        for old in list(d.glob("*.png")) + list(d.glob("*.webp")):
            old.unlink()

    jobs = (
        [(c, render_character) for c in CHARACTERS]
        + [(g, render_guardian) for g in GUARDIANS]
        + [(r, render_resource) for r in RESOURCES]
    )
    for idx, (item, fn) in enumerate(jobs, 1):
        card = fn(item)
        card.save(PATHS["cards_out"] / f"{item['file_slug']}.png", dpi=(300, 300))
        add_bleed_mirror(card, BLEED).save(PATHS["cards_bleed"] / card_production_filename(item), dpi=(300, 300))
        rgb = card.convert("RGB")
        rgb.resize((THUMB_W, THUMB_H), Image.Resampling.LANCZOS).save(
            PATHS["website_thumbs"] / f"{item['code']}.webp", "WEBP", quality=85, method=4
        )
        rgb.resize((560, 783), Image.Resampling.LANCZOS).save(
            PATHS["website_cards"] / f"{item['code']}.webp", "WEBP", quality=88, method=4
        )
        print(f"  [{idx:2d}/37] {item['code']}  {item['name']}")

    render_cardbacks()
    print(f"Fertig: 37 Karten + 3 Rückseiten (Netto {CARD_W}×{CARD_H}, Bleed {FINAL_W}×{FINAL_H}, WebP Thumbs {THUMB_W}×{THUMB_H} & Cards 560×783)")


if __name__ == "__main__":
    main()
