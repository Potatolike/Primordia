# PRIMORDIA v5.1 — Das Evolutions-Kartenspiel

**2 Spieler · 20–30 Minuten · Ab 12 Jahren · Grundset: 37 Karten (je Fraktion 6 Grundlage + 4 Kombo)**

Wissenschaftlich inspiriertes Strategie-Kartenspiel im **Dextrous-Botanik-Design** (Pergament `#F6F2E8`, Oliv `#596918`, Cyan `#218EC8`, Karmin `#C1020C`, Cambria + Noto Sans).  
Die komplette Online-App läuft **zu 100 % in JavaScript direkt im Browser** — **kein Python-Server nötig**, **handyoptimiert** und sofort bereit für **GitHub Pages** (inkl. KI, Lokal Pass & Play und direkter **WebRTC-P2P-Verbindung**)!

> **Status Balancing (v5.1, 900 Mono-Partien):** Pilze **52,3 %** · Pflanzen **47,7 %** · Bakterien **50,0 %** · Sieg: **52,9 % Evolution** / **47,1 % K.O.** · Ø **17,3 Züge** (**0,0 % Draws!**) · **Nur entwickelte Paulina** gibt `−1 MP` auf die 1. Charakter-Fähigkeit/Zug.  
> **Status Artworks:** **30/30** originale Haeckel×Ghibli-Illustrationen **KOMPLETT** (**10 Pilze + 10 Pflanzen + 10 Bakterien**, 0 Platzhalter!). Alle Prompts dokumentiert in [`docs/ART_PROMPTS_TOMORROW.md`](docs/ART_PROMPTS_TOMORROW.md).

---

## Schnellstart (mit `.venv`)

```powershell
# Einmalig (schon eingerichtet):
# python -m venv .venv
# .\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 1. Einheitliche Web-App lokal öffnen (oder Doppelklick auf start_website.bat)
.\start_website.bat
# -> Browser öffnen: http://127.0.0.1:8000

# 2. Alles neu bauen, exportieren, WebP-Grafiken erzeugen & testen
.\.venv\Scripts\python.exe build_all.py

# 3. Balance-Turnier (900 Mono + 297 Splash)
.\.venv\Scripts\python.exe scripts\playtest_sim.py 100 --splash
```

---

## Einfache Ordnerstruktur (thematisch sortiert)

```text
Primordia/
├── art/                          # Ausgangs-Illustrationen (characters/, guardians/, backgrounds/, icons/, cardbacks/)
├── karten/                       # einzelkarten/ (37 PNG), mit_beschnitt/ (40 PNG), daten/ (XLSX, CSV, Booster-JSON)
├── druck/                        # heimdruck/ (A4, Tokens, Playmat A3, Playtest, Regelheft-PDF, Referenz, Binder)
│                                 # druckerei/ (40 CMYK-TIFFs, 5 A3-Bögen, Verpackung)
├── website/                      # EINHEITLICHE PURE-JS WEB-APP (GitHub-Pages-fertig, Handy-optimiert!)
│   ├── index.html, style.css     # Übersicht, Spielen, Deckbuilder, Booster/Sealed & Galerie
│   ├── data.js, engine.js        # Alle 37 Karten + komplette Regel-Engine & KI in JavaScript
│   ├── p2p.js, app.js            # WebRTC Direct-P2P (ohne Server!) + UI-Steuerung
│   ├── cards/, thumbnails/       # Optimierte WebP-Bilder (schnelle Mobil-Ladezeit)
│   └── downloads/                # Regelheft-PDF
├── docs/                         # Regeln, Balancing, Design, Launch-Guide, GitHub-Pages/P2P, Prompts
├── scripts/                      # Generatoren, Platzhalter, Playtest-Sim, Web-App-Tests
├── .github/workflows/            # Automatisches GitHub-Pages-Deployment
├── start_website.bat             # Lokale Vorschau per Doppelklick (http://127.0.0.1:8000)
├── primordia_data.py             # Single Source of Truth (alle Kartendaten & Regeln)
├── requirements.txt              # Nur für die Build-Pipeline (pillow, openpyxl)
└── build_all.py                  # Ein-Klick-Build & Audit-Pipeline
```

---

## Dokumentation

- [`docs/GITHUB_PAGES_AND_P2P.md`](docs/GITHUB_PAGES_AND_P2P.md) — **So funktioniert WebRTC-P2P & GitHub-Pages-Veröffentlichung**
- [`docs/MASTER_SCHEMA.md`](docs/MASTER_SCHEMA.md) — Gesamtübersicht & Architektur
- [`docs/DESIGN_SYSTEM.md`](docs/DESIGN_SYSTEM.md) — Dextrous-Botanik-Stilguide (Farben, Schriften, Kartenrahmen)
- [`docs/RULES.md`](docs/RULES.md) — Vollständige Spielregeln v5.1
- [`docs/BALANCE_REPORT.md`](docs/BALANCE_REPORT.md) — 900 Mono- & 297 Splash-Simulationen
- [`docs/PRODUCTION_LAUNCH_GUIDE.md`](docs/PRODUCTION_LAUNCH_GUIDE.md) — BOM, Druck-Stufen, Anfragevorlagen (DE/EN), Kalkulation, Rechtliches (EU/DE) & 12-Wochen-Plan
- [`docs/ART_PROMPTS_TOMORROW.md`](docs/ART_PROMPTS_TOMORROW.md) — Fertige Prompts für die 12 verbleibenden Illustrationen
