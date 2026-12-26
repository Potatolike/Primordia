#!/usr/bin/env python3
"""
Primordia v7.0 — Einheitlicher Dextrous-Botanik-Kartenrenderer (@ 300 dpi, 2x-AA).
Einheitliche Geometrie auf ALLEN 35 Karten:
  - 18 px Rahmenbreite, gerundete Innenecken (r=26), gerundete Außenecken (r=36, RGBA).
  - Charakter (30):   Schwarzer Außenrand (#000000)
  - Hüter (3):        Weißer Außenrand (#FFFFFF)
  - Ressource/EK (2): Olivgrüner Außenrand (#596918)
  - Bleed-Karten:     round_outer=False (volle Ecken für 3-mm-Spiegelbeschnitt).

Erzeugt:
  - karten/einzelkarten/<file_slug>.png        (744×1040 px RGBA Nettoformat)
  - karten/mit_beschnitt/PRM-XXXX-<Name>.png   (816×1112 px, +3 mm gespiegelter Beschnitt)
  - karten/mit_beschnitt/PRM-BACK-<Typ>.png    (3 Rückseiten, 816×1112 px)
  - website/thumbnails/PRM-XXXX.webp           (320×448 px, RGBA WebP)
  - website/cards/PRM-XXXX.webp                (560×783 px, RGBA WebP)
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import (
    CHARACTERS,
    GUARDIANS,
    PATHS,
    RARITY_COLORS,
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
    DAMAGE_BLACK,
    FACTION_HEX,
    FINAL_H,
    FINAL_W,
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
    apply_card_frame,
    composite_glow_pill,
    composite_rounded_rect,
    draw_aa_circle_ring,
    draw_diamond,
    draw_evo_emblem,
    draw_lightning,
    fit_text,
    load_circle_icon,
    load_cover,
    load_damage_icon,
    paste_rounded,
    rounded_mask,
)

BG_BY_FACTION = {
    "Pilze": "mushrooms.png",
    "Pflanzen": "plants_background.png",
    "Bakterien": "bacteria.png",
    "Alle": "evolutions.png",
}


# ── Charakterkarte (Schwarzer 18-px Dextrous-Rahmen, einheitlich mit Hütern!) ─
def render_character(c: dict, round_outer: bool = True) -> Image.Image:
    faction = c["faction"]
    fcol = FACTION_HEX[faction]
    img = load_cover(PATHS["backgrounds_art"] / BG_BY_FACTION[faction], CARD_W, CARD_H, brightness=0.88)

    # Artwork-Fenster oben — 550 px komplett frei ohne Overlays!
    art_x, art_y, art_w, art_h = 18, 18, CARD_W - 36, 550
    art = load_cover(PATHS["characters_art"] / c["art_file"], art_w, art_h, brightness=1.02, centering=(0.5, 0.45))
    paste_rounded(img, art, (art_x, art_y), radius=20, corners=(True, True, False, False))

    # ── Durchgehendes halbtransparentes Oliv-Band bis zur Fußzeile (y=568..992) ──
    band_y, band_h = 568, 424
    img = composite_rounded_rect(
        img, (18, band_y, CARD_W - 18, band_y + band_h), radius=0,
        fill=OLIVE_GLASS,
    )
    d = ImageDraw.Draw(img)
    d.line([(18, band_y), (CARD_W - 18, band_y)], fill=(*WHITE, 210), width=3)

    # ── Einheitliche Bildnaht: Weißes Namensbanner + Kosten + HP (cy=568) ──
    seam_y = 568
    img = composite_glow_pill(img, (18, 530, 548, 606), radius=36, glow=(*fcol, 240))
    d = ImageDraw.Draw(img)
    nf = resolve_serif_font("bold", 38)
    while d.textbbox((0, 0), c["name"], font=nf)[2] > 476 and nf.size > 26:
        nf = resolve_serif_font("bold", nf.size - 1)
    sub = c.get("family") or c["scientific_name"]
    if sub.strip().lower() == c["name"].strip().lower():
        d.text((40, seam_y), c["name"], font=nf, fill=INK, anchor="lm")
    else:
        d.text((40, 555), c["name"], font=nf, fill=INK, anchor="lm")
        d.text((40, 588), sub, font=resolve_serif_font("italic", 20), fill=MUTED, anchor="lm")

    # Kostenkreis (Fraktionsfarbe, 2x-AA)
    cx, cy, rc_rad = 598, seam_y, 34
    img = draw_aa_circle_ring(img, cx, cy, rc_rad + 4, fill=(*fcol, 255), outline=(*WHITE, 248), width=3)
    res_im = load_circle_icon(PATHS["icons_art"] / c["res_icon"], rc_rad * 2 - 10)
    img.paste(res_im, (cx - rc_rad + 5, cy - rc_rad + 5), res_im)
    img = draw_aa_circle_ring(img, cx, cy, 21, fill=(0, 0, 0, 145))
    d = ImageDraw.Draw(img)
    d.text((cx, cy - 1), str(c["cost"]), font=resolve_serif_font("bold", 40), fill=(255, 255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 225))

    # HP-Blutkörperchen (2x-AA)
    hx, hy, hr = 682, seam_y, 34
    img = draw_aa_circle_ring(img, hx, hy, hr + 4, fill=(*CRIMSON, 255), outline=(*WHITE, 248), width=3)
    hp_im = load_circle_icon(PATHS["icons_art"] / "HP.png", hr * 2 - 10)
    img.paste(hp_im, (hx - hr + 5, hy - hr + 5), hp_im)
    img = draw_aa_circle_ring(img, hx, hy, 21, fill=(55, 0, 8, 128))
    d = ImageDraw.Draw(img)
    d.text((hx, hy - 1), str(c["hp"]), font=resolve_serif_font("bold", 40), fill=(255, 255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(65, 0, 8, 235))

    # ── Zeile 1: Aktivierungskosten-Pill + Fähigkeitsname & Text ──
    tx, tw = 40, CARD_W - 80
    y = 628
    res_lbl = c["res_icon"].replace(".png", "")
    act_txt = "PASSIV" if c["is_passive"] else f"{c['act_cost']} {res_lbl}"
    pill_fill = (102, 58, 138, 248) if c["is_passive"] else (*fcol, 248)
    pf = resolve_font("bold", 20)
    pw = d.textbbox((0, 0), act_txt, font=pf)[2] + 26
    img = composite_rounded_rect(img, (tx, y, tx + pw, y + 34), radius=12, fill=pill_fill, outline=(*WHITE, 225), width=2)
    d = ImageDraw.Draw(img)
    d.text((tx + pw // 2, y + 17), act_txt, font=pf, fill=(255, 255, 255, 255), anchor="mm")
    ab_max_w = CARD_W - 40 - (tx + pw + 12)
    ab_font = resolve_serif_font("bold", 27)
    while d.textbbox((0, 0), c["ability_name"], font=ab_font)[2] > ab_max_w and ab_font.size > 19:
        ab_font = resolve_serif_font("bold", ab_font.size - 1)
    d.text((tx + pw + 12, y + 17), c["ability_name"], font=ab_font, fill=(255, 248, 220, 255), anchor="lm")

    y = 672
    af, alines, alh = fit_text(d, c["ability"], resolve_font, "regular", 23, 18, tw, 58, line_mult=1.18)
    for ln in alines:
        d.text((tx, y), ln, font=af, fill=(255, 255, 255, 255))
        y += alh

    # Dezente Trennlinie
    d.line([(tx, 742), (tx + tw, 742)], fill=(255, 255, 255, 115), width=2)

    # ── Zeile 2: Harmonische kompakte ABWURF-Zeile (gleiche Pill-Höhe wie Fähigkeit!) ──
    imm_y = 760
    imm_lbl_font = resolve_font("bold", 17)
    imm_lbl_w = d.textbbox((0, 0), "ABWURF", font=imm_lbl_font)[2]
    imm_pw = imm_lbl_w + 48
    img = composite_rounded_rect(
        img, (tx, imm_y, tx + imm_pw, imm_y + 34), radius=12,
        fill=(28, 128, 182, 238), outline=(*WHITE, 225), width=2,
    )
    d = ImageDraw.Draw(img)
    draw_lightning(d, tx + 19, imm_y + 17, 18, fill=(255, 255, 255, 255))
    d.text((tx + 34, imm_y + 17), "ABWURF", font=imm_lbl_font, fill=(255, 255, 255, 255), anchor="lm")
    imm_text = c["immediate_short"]
    imm_max_w = tw - imm_pw - 14
    imm_font = resolve_font("bold", 21)
    while d.textbbox((0, 0), imm_text, font=imm_font)[2] > imm_max_w and imm_font.size > 16:
        imm_font = resolve_font("bold", imm_font.size - 1)
    d.text((tx + imm_pw + 14, imm_y + 17), imm_text, font=imm_font, fill=(230, 248, 255, 255), anchor="lm")

    # ── Zeile 3: Zurückhaltende Evolutions-Box (einheitliches EK-Medaillon) ──
    evo_y, evo_h = 816, 74
    img = composite_rounded_rect(
        img, (tx, evo_y, tx + tw, evo_y + evo_h), radius=12,
        fill=(22, 46, 66, 145), outline=(135, 196, 226, 145), width=2,
    )
    img = draw_evo_emblem(img, tx + 30, evo_y + 37, r=24, ring_w=4, white_w=2)
    d = ImageDraw.Draw(img)
    evo_ek = c.get("evo_ek", 2 if c["rarity"] == "Rare" else 1)
    evo_head = f"EVOLUTION  ·  {evo_ek} EK"
    d.text((tx + 64, evo_y + 9), evo_head, font=resolve_font("bold", 16), fill=(176, 226, 246, 248))
    ef, elines, elh = fit_text(d, c["evo_condition"], resolve_font, "regular", 18, 15, tw - 70, 40, line_mult=1.16)
    ey = evo_y + 30
    for ln in elines:
        d.text((tx + 64, ey), ln, font=ef, fill=(242, 248, 252, 250))
        ey += elh

    # ── Untere Leiste: Flavour-Box ruhig auf durchgehendem Oliv-Band + Mikro-Fußzeile ──
    img = composite_rounded_rect(img, (26, 910, CARD_W - 26, 980), radius=14, fill=OLIVE_DEEP, outline=(*OLIVE_LIGHT, 165), width=2)
    d = ImageDraw.Draw(img)
    ff, flines, flh = fit_text(d, f"„{c['flavour']}“", resolve_serif_font, "italic", 20, 16, CARD_W - 84, 56, line_mult=1.16)
    fy = 917 + max(0, (56 - len(flines) * flh) // 2)
    for ln in flines:
        d.text((40, fy), ln, font=ff, fill=(246, 242, 228, 255))
        fy += flh

    img = composite_rounded_rect(img, (18, 992, CARD_W - 18, 1022), radius=0, fill=(14, 18, 10, 232))
    d = ImageDraw.Draw(img)
    d.text((34, 1007), f"{faction}  ·  {c['code']}", font=resolve_font("bold", 14), fill=(228, 224, 210, 242), anchor="lm")
    rc = RARITY_COLORS[c["rarity"]]
    draw_diamond(d, CARD_W - 38, 1007, 8, fill=(*rc, 255), outline=(255, 255, 255, 235))

    # ── Einheitlicher 18-px Außenrahmen (r=26 innen, r=36 außen) ──
    img = apply_card_frame(img, BLACK, wall=18, inner_r=26, outer_r=36, round_outer=round_outer)
    return img


# ── Hüterkarte (Weißer 18-px Dextrous-Rahmen, 0-px Gap!) ────────────────────
def render_guardian(g: dict, round_outer: bool = True) -> Image.Image:
    faction = g["faction"]
    fcol = FACTION_HEX[faction]
    img = load_cover(PATHS["backgrounds_art"] / BG_BY_FACTION[faction], CARD_W, CARD_H, brightness=0.88)

    # Portrait oben
    art_x, art_y, art_w, art_h = 18, 18, CARD_W - 36, 560
    art = load_cover(PATHS["guardian_art"] / g["art_file"], art_w, art_h, brightness=1.02, centering=(0.5, 0.16))
    paste_rounded(img, art, (art_x, art_y), radius=20, corners=(True, True, False, False))

    # Halbtransparentes Oliv-Band — exakt bündig bis stat_y=882 (578 + 304 = 882, 0-px Gap!)
    band_y, band_h = 578, 304
    img = composite_rounded_rect(img, (18, band_y, CARD_W - 18, band_y + band_h), radius=0, fill=OLIVE_GLASS)
    d = ImageDraw.Draw(img)
    d.line([(18, band_y), (CARD_W - 18, band_y)], fill=(*WHITE, 210), width=3)

    # Weißes Namensbanner über der Bildnaht mit fraktionsfarbigem 2x-AA Rahmen
    img = composite_glow_pill(img, (18, 526, CARD_W - 110, 608), radius=40, glow=(*fcol, 240))
    d = ImageDraw.Draw(img)
    d.text((44, 566), g["name"], font=resolve_serif_font("bold", 44), fill=INK, anchor="lm")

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
    # Auffällige 5-EK-Pill rechts neben dem ENTWICKELT-Titel
    ek_w, ek_h = 84, 28
    ek_x1 = tx + tw
    ek_x0 = ek_x1 - ek_w
    img = composite_rounded_rect(img, (ek_x0, y, ek_x1, y + ek_h), radius=14, fill=(*CYAN, 245), outline=(255, 255, 255, 235), width=2)
    d = ImageDraw.Draw(img)
    d.text((ek_x0 + ek_w // 2, y + ek_h // 2), "5 EK", font=resolve_font("bold", 16), fill=(255, 255, 255, 255), anchor="mm")
    y += 32
    ef, elines, elh = fit_text(d, g["evo_ability"], resolve_font, "regular", 22, 17, tw, 874 - y, line_mult=1.18)
    for ln in elines:
        d.text((tx, y), ln, font=ef, fill=(246, 252, 255, 255))
        y += elh

    # ── Stat-Leiste unten (Weiß → kräftiges Oliv, bündig bei y=882) ──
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

    # 1) HP-Emblem (Blutkörperchen, 2x-AA)
    hcx, hcy, hr = 78, stat_y + 44, 40
    img = draw_aa_circle_ring(img, hcx, hcy, hr + 3, fill=(*CRIMSON, 255), outline=(*WHITE, 245), width=3)
    hp_im = load_circle_icon(PATHS["icons_art"] / "HP.png", hr * 2 - 8)
    img.paste(hp_im, (hcx - hr + 4, hcy - hr + 4), hp_im)
    img = draw_aa_circle_ring(img, hcx, hcy, 24, fill=(55, 0, 8, 130))
    d = ImageDraw.Draw(img)
    d.text((hcx, hcy - 1), str(g["hp"]), font=resolve_serif_font("bold", 40), fill=(255, 255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(65, 0, 8, 235))

    # 2) Basis-Ressourcenkreis (Fraktionsfarbe, 2x-AA)
    rcx, rcy, rr = 176, stat_y + 44, 40
    img = draw_aa_circle_ring(img, rcx, rcy, rr + 4, fill=(*fcol, 255), outline=(*WHITE, 245), width=3)
    res_im = load_circle_icon(PATHS["icons_art"] / g["res_icon"], rr * 2 - 10)
    img.paste(res_im, (rcx - rr + 5, rcy - rr + 5), res_im)
    img = draw_aa_circle_ring(img, rcx, rcy, 24, fill=(0, 0, 0, 145))
    d = ImageDraw.Draw(img)
    d.text((rcx, rcy - 1), str(g["res_per_round"]), font=resolve_serif_font("bold", 42), fill=(255, 255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 220))

    # 3) Evolutions-Ressourcenkreis (einheitliches EK-Medaillon, 1 Ring, 2x-AA)
    ecx, ecy, er = 278, stat_y + 44, 40
    img = draw_evo_emblem(img, ecx, ecy, er + 4, ring_w=6, white_w=3)
    img = draw_aa_circle_ring(img, ecx, ecy, 24, fill=(0, 0, 0, 155))
    d = ImageDraw.Draw(img)
    evo_tot = g["res_per_round"] + g["evo_res_bonus"]
    d.text((ecx, ecy - 1), str(evo_tot), font=resolve_serif_font("bold", 42), fill=(255, 255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(0, 40, 80, 230))

    # 4) Cyan-Evolutionstext rechts
    d.text((342, stat_y + 29), f"Sofort +{g['evo_burst']} {g['res_type']}", font=resolve_serif_font("bold", 32), fill=(198, 242, 255, 255), anchor="lm", stroke_width=2, stroke_fill=(14, 58, 86, 235))
    d.text((342, stat_y + 62), "5 EK (1 bleibt, 4 zurück) · Zug endet", font=resolve_font("bold", 17), fill=(255, 255, 255, 255), anchor="lm")

    # Weiße Fußzeile
    img = composite_rounded_rect(img, (18, 970, CARD_W - 18, CARD_H - 18), radius=0, fill=(255, 255, 255, 248))
    d = ImageDraw.Draw(img)
    d.text((42, 996), f"{faction}  ·  {g['res_type']}", font=resolve_serif_font("bold", 22), fill=fcol, anchor="lm")
    d.text((CARD_W - 42, 996), f"{g['code']}  |  Hüter", font=resolve_font("bold", 20), fill=MUTED, anchor="rm")

    # Einheitlicher weißer 18-px Außenrahmen (r=26 innen, r=36 außen)
    return apply_card_frame(img, WHITE, wall=18, inner_r=26, outer_r=36, round_outer=round_outer)


# ── Universelle 3-Zonen-Ressourcenkarte (PRM-R001, Y-Dreiecksaufteilung) ─────
def _polygon_mask(w: int, h: int, pts: list[tuple[int, int]], ss: int = 2) -> Image.Image:
    m = Image.new("L", (w * ss, h * ss), 0)
    spts = [(x * ss, y * ss) for x, y in pts]
    ImageDraw.Draw(m).polygon(spts, fill=255)
    return m.resize((w, h), Image.Resampling.LANCZOS)


def render_resource_3zone(r: dict, round_outer: bool = True) -> Image.Image:
    """Puristische Ressourcenkarte in Y-Dreiecksaufteilung (Pilze MP / Pflanzen WP / Bakterien ATP)."""
    cx, cy = CARD_W // 2, 520
    side_y = 305
    img = Image.new("RGBA", (CARD_W, CARD_H), (*OLIVE, 255))

    sectors = [
        (
            [(0, 0), (CARD_W, 0), (CARD_W, side_y), (cx, cy), (0, side_y)],
            "mushrooms.png", "MP.png", "MP", (cx, 162), (cx, 324), 96,
            (222, 168, 102), (48, 28, 12),
        ),
        (
            [(0, side_y), (cx, cy), (cx, CARD_H), (0, CARD_H)],
            "plants.png", "WP.png", "WP", (192, 650), (192, 816), 96,
            (124, 212, 130), (14, 46, 20),
        ),
        (
            [(CARD_W, side_y), (CARD_W, CARD_H), (cx, CARD_H), (cx, cy)],
            "bacteria.png", "ATP.png", "ATP", (552, 650), (552, 816), 90,
            (112, 188, 252), (10, 32, 72),
        ),
    ]

    for pts, bg_file, icon_file, abbr, logo_pos, txt_pos, font_sz, accent, stroke_col in sectors:
        bg = load_cover(PATHS["backgrounds_art"] / bg_file, CARD_W, CARD_H, brightness=0.90)
        scrim = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(scrim)
        tx, ty = txt_pos
        sd.ellipse([(tx - 125, ty - 62), (tx + 125, ty + 62)], fill=(stroke_col[0], stroke_col[1], stroke_col[2], 95))
        scrim = scrim.filter(ImageFilter.GaussianBlur(34))
        bg = Image.alpha_composite(bg, scrim)
        img.paste(bg, (0, 0), _polygon_mask(CARD_W, CARD_H, pts, ss=2))

    # Klare olivgrüne Y-Trennlinien (ohne Gold, 2x supersampled)
    ss = 2
    div = Image.new("RGBA", (CARD_W * ss, CARD_H * ss), (0, 0, 0, 0))
    dd = ImageDraw.Draw(div)
    scx, scy = cx * ss, cy * ss
    for tx2, ty2 in [(0, side_y * ss), (CARD_W * ss, side_y * ss), (cx * ss, CARD_H * ss)]:
        dd.line([(scx, scy), (tx2, ty2)], fill=(*OLIVE, 255), width=12 * ss)
    img = Image.alpha_composite(img, div.resize((CARD_W, CARD_H), Image.Resampling.LANCZOS))

    # Einheitlicher olivgrüner 18-px Rahmen
    img = apply_card_frame(img, OLIVE, wall=18, inner_r=26, outer_r=36, round_outer=round_outer)

    # Embleme & Kürzel oben drauf (2x-AA Ringe)
    ir = 88
    for _pts, _bg, icon_file, abbr, logo_pos, txt_pos, font_sz, accent, stroke_col in sectors:
        lx, ly = logo_pos
        shadow = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).ellipse([(lx - ir - 7, ly - ir - 2), (lx + ir + 7, ly + ir + 12)], fill=(0, 0, 0, 100))
        img = Image.alpha_composite(img, shadow)
        img = draw_aa_circle_ring(img, lx, ly, ir + 8, fill=(*accent, 255))
        ic_im = load_circle_icon(PATHS["icons_art"] / icon_file, ir * 2)
        img.paste(ic_im, (lx - ir, ly - ir), ic_im)

        d = ImageDraw.Draw(img)
        af = resolve_serif_font("bold", font_sz)
        tx, ty = txt_pos
        d.text((tx, ty + 4), abbr, font=af, fill=(0, 0, 0, 130), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 115))
        d.text((tx, ty), abbr, font=af, fill=(255, 255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(*stroke_col, 245))

    if round_outer:
        img.putalpha(rounded_mask(CARD_W, CARD_H, radius=36, ss=2))
    return img


# ── Evolutionskarte (PRM-R002, puristisch wie Ressourcenkarte) ───────────────
def render_resource(r: dict, round_outer: bool = True) -> Image.Image:
    if r["code"] == "PRM-R001":
        return render_resource_3zone(r, round_outer=round_outer)
    img = load_cover(PATHS["backgrounds_art"] / r["bg_file"], CARD_W, CARD_H, brightness=0.95)

    # Dezenter weicher Hintergrund-Scrim hinter dem großen EK-Schriftzug
    cx, txt_y = CARD_W // 2, 626
    scrim = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    ImageDraw.Draw(scrim).ellipse([(cx - 145, txt_y - 72), (cx + 145, txt_y + 72)], fill=(10, 34, 68, 105))
    scrim = scrim.filter(ImageFilter.GaussianBlur(36))
    img = Image.alpha_composite(img, scrim)

    # Einheitlicher olivgrüner 18-px Rahmen
    img = apply_card_frame(img, OLIVE, wall=18, inner_r=26, outer_r=36, round_outer=round_outer)

    # Großes zentriertes DNA-Medaillon (einheitlicher Einzelring, weicher Schlagschatten)
    ecx, ecy, er = CARD_W // 2, 430, 122
    shadow = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([(ecx - er - 8, ecy - er - 2), (ecx + er + 8, ecy + er + 14)], fill=(0, 0, 0, 105))
    img = Image.alpha_composite(img, shadow)
    img = draw_evo_emblem(img, ecx, ecy, er, ring_w=11, white_w=0)

    # Kräftiges EK-Kürzel im Stil von MP / WP / ATP
    d = ImageDraw.Draw(img)
    af = resolve_serif_font("bold", 118)
    d.text((cx, txt_y + 4), r["symbol"], font=af, fill=(0, 0, 0, 130), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 115))
    d.text((cx, txt_y), r["symbol"], font=af, fill=(255, 255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(12, 42, 76, 245))

    if round_outer:
        img.putalpha(rounded_mask(CARD_W, CARD_H, radius=36, ss=2))
    return img


def render_resource_cardback(round_outer: bool = True) -> Image.Image:
    """Ressourcen-Rückseite mit Leben-Icon (unten links) & geschwärztem Schadens-Icon (oben rechts)."""
    src = Image.open(PATHS["cardbacks"] / "Resource_Cardback.png").convert("RGBA")
    fitted = ImageOps.fit(src, (CARD_W, CARD_H), method=Image.Resampling.LANCZOS)
    base = Image.new("RGBA", (CARD_W, CARD_H), (*OLIVE, 255))
    base.paste(fitted, (0, 0), fitted)
    img = apply_card_frame(base, OLIVE, wall=18, inner_r=26, outer_r=36, round_outer=round_outer)

    r = 52
    icon_sz = r * 2 - 10

    # Leben (unten links)
    lx, ly = 84, CARD_H - 84
    sh = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([(lx - r - 6, ly - r - 2), (lx + r + 6, ly + r + 10)], fill=(0, 0, 0, 108))
    img = Image.alpha_composite(img, sh)
    img = draw_aa_circle_ring(img, lx, ly, r + 4, fill=(*CRIMSON, 255))
    hp_im = load_circle_icon(PATHS["icons_art"] / "HP.png", icon_sz)
    img.paste(hp_im, (lx - r + 5, ly - r + 5), hp_im)

    # Schaden (oben rechts — geschwärztes Blutkörperchen)
    dx, dy = CARD_W - 84, 84
    sh2 = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    ImageDraw.Draw(sh2).ellipse([(dx - r - 6, dy - r - 2), (dx + r + 6, dy + r + 10)], fill=(0, 0, 0, 108))
    img = Image.alpha_composite(img, sh2)
    img = draw_aa_circle_ring(img, dx, dy, r + 4, fill=(*DAMAGE_BLACK, 255))
    dmg_im = load_damage_icon(icon_sz)
    img.paste(dmg_im, (dx - r + 5, dy - r + 5), dmg_im)

    if round_outer:
        img.putalpha(rounded_mask(CARD_W, CARD_H, radius=36, ss=2))
    return img


def render_cardbacks() -> None:
    backs = [
        ("PRM-BACK-Character.png", "Character_Cardback.png", BLACK),
        ("PRM-BACK-Guardian.png", "Guardian_Cardback.png", WHITE),
    ]
    for dst_name, src_name, bg_col in backs:
        src = Image.open(PATHS["cardbacks"] / src_name).convert("RGBA")
        fitted = ImageOps.fit(src, (CARD_W, CARD_H), method=Image.Resampling.LANCZOS)
        base = Image.new("RGBA", (CARD_W, CARD_H), (*bg_col, 255))
        base.paste(fitted, (0, 0), fitted)
        add_bleed_mirror(base, BLEED).save(PATHS["cards_bleed"] / dst_name, dpi=(300, 300))
        print(f"  [BACK] {dst_name} ({FINAL_W}×{FINAL_H})")

    res_netto = render_resource_cardback(round_outer=True)
    res_netto.save(PATHS["cards_out"] / "Rueckseite_Ressource.png", dpi=(300, 300))
    res_bleed = render_resource_cardback(round_outer=False)
    add_bleed_mirror(res_bleed, BLEED).save(PATHS["cards_bleed"] / "PRM-BACK-Resource.png", dpi=(300, 300))
    print(f"  [BACK] PRM-BACK-Resource.png ({FINAL_W}×{FINAL_H}) + Rueckseite_Ressource.png ({CARD_W}×{CARD_H})")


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
    total_cards = len(jobs)
    for idx, (item, fn) in enumerate(jobs, 1):
        card = fn(item, round_outer=True)
        bleed_src = fn(item, round_outer=False)
        card.save(PATHS["cards_out"] / f"{item['file_slug']}.png", dpi=(300, 300))
        add_bleed_mirror(bleed_src, BLEED).save(PATHS["cards_bleed"] / card_production_filename(item), dpi=(300, 300))
        card.resize((THUMB_W, THUMB_H), Image.Resampling.LANCZOS).save(
            PATHS["website_thumbs"] / f"{item['code']}.webp", "WEBP", quality=85, method=4
        )
        card.resize((560, 783), Image.Resampling.LANCZOS).save(
            PATHS["website_cards"] / f"{item['code']}.webp", "WEBP", quality=88, method=4
        )
        print(f"  [{idx:2d}/{total_cards}] {item['code']}  {item['name']}")

    render_cardbacks()
    print(f"Fertig: {total_cards} Karten + 3 Rückseiten (Netto {CARD_W}×{CARD_H}, Bleed {FINAL_W}×{FINAL_H}, RGBA WebP Thumbs {THUMB_W}×{THUMB_H} & Cards 560×783)")


if __name__ == "__main__":
    main()
