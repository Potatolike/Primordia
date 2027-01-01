#!/usr/bin/env python3
"""
Primordia v9.0 — Master-Build & Prüfpipeline.
Führt Platzhalter-Check, alle Generatoren, Exporte, den Web-App-Build (GitHub-Pages-fertig)
und den automatisierten Web-App-E2E-Test aus.
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable

STEPS = [
    ("Artwork-Check (39/39 Charaktere & 6/6 Hüter vorhanden)", [PY, "scripts/generate_placeholders.py"]),
    ("Karten (47 PNG + Bleed + 47×2 WebP)", [PY, "scripts/render_cards.py"]),
    ("Heimdruckbögen A4 (6 Seiten)", [PY, "scripts/render_print_sheets.py"]),
    ("Tokens A4, Spielmatte A3 & Playtest-Bogen", [PY, "scripts/render_tokens_playmat.py"]),
    ("Regelheft A5 (8 Seiten + PDF)", [PY, "scripts/render_rulebook.py"]),
    ("Spieler-Referenzkarte (Vorder-/Rückseite)", [PY, "scripts/render_reference.py"]),
    ("Sammelordner (3 A4-Seiten)", [PY, "scripts/render_binder.py"]),
    ("Booster-Wrapper & 24er-Display-Box", [PY, "scripts/render_packaging.py"]),
    ("Booster-Collation (24 / 36 / 60 Packs)", [PY, "scripts/generate_collation.py", "--all"]),
    ("Druckerei CMYK-TIFFs & A3-Bögen (3×4)", [PY, "scripts/export_pod.py"]),
    ("Excel & Dextrous-CSVs", [PY, "scripts/export_spreadsheets.py"]),
    ("Web-App Daten exportieren (website/data.js)", [PY, "scripts/build_website.py"]),
    ("Web-App E2E-Tests (relative Pfade, Engine, HTTP 200)", [PY, "scripts/test_website.py"]),
]


def audit_outputs() -> None:
    checks = [
        ("art/characters", "*.png", 39),
        ("art/guardians", "*.png", 6),
        ("karten/einzelkarten", "*.png", 47),
        ("karten/mit_beschnitt", "*.png", 50),
        ("karten/daten/dextrous_csv", "*.csv", 3),
        ("karten/daten/booster_collation", "packs_*.json", 3),
        ("druck/heimdruck", "*.png", 9),
        ("druck/heimdruck/regelheft", "page_*.png", 8),
        ("druck/heimdruck/referenz", "*.png", 2),
        ("druck/heimdruck/sammelordner", "*.png", 3),
        ("druck/druckerei/cmyk_karten", "*.tif", 50),
        ("druck/druckerei/a3_boegen", "*.tif", 5),
        ("druck/druckerei/verpackung", "*.png", 3),
        ("website/cards", "*.webp", 47),
        ("website/thumbnails", "*.webp", 47),
    ]
    print("\n=== OUTPUT-AUDIT ===")
    ok = True
    for rel, pat, expected in checks:
        files = list((ROOT / rel).glob(pat))
        status = "OK" if len(files) >= expected else "FEHLT"
        if len(files) < expected:
            ok = False
        print(f"  [{status}] {rel:<34} {len(files):3d} / {expected} ({pat})")
    for single in [
        "karten/daten/Primordia.xlsx",
        "druck/heimdruck/primordia_rulebook.pdf",
        "druck/heimdruck/regelheft/primordia_rulebook.pdf",
        "website/downloads/primordia_rulebook.pdf",
        "website/index.html",
        "website/style.css",
        "website/data.js",
        "website/engine.js",
        "website/p2p.js",
        "website/app.js",
        "website/manifest.webmanifest",
    ]:
        p = ROOT / single
        exists = p.exists() and p.stat().st_size > 0
        print(f"  [{'OK' if exists else 'FEHLT'}] {single:<50} ({p.stat().st_size / 1024:.0f} KB)" if exists else f"  [FEHLT] {single}")
        if not exists:
            ok = False
    if not ok:
        raise SystemExit("Audit fehlgeschlagen!")


def main() -> None:
    t0 = time.time()
    print("=" * 64)
    print("  PRIMORDIA v9.0 — VOLLSTÄNDIGE BUILD-PIPELINE")
    print("=" * 64)
    for idx, (label, cmd) in enumerate(STEPS, 1):
        print(f"\n[{idx}/{len(STEPS)}] {label}")
        res = subprocess.run(cmd, cwd=ROOT)
        if res.returncode != 0:
            raise SystemExit(f"FEHLER in Schritt {idx} ({label})! Exit-Code {res.returncode}")
    audit_outputs()
    print(f"\nFERTIG in {time.time() - t0:.1f} s — alle Builds & Tests erfolgreich!")


if __name__ == "__main__":
    main()
