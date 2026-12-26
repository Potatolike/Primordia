# PRIMORDIA v6.0 — Das Evolutions-Kartenspiel

**2 Spieler · 20–30 Minuten · Ab 12 Jahren · Grundset: 35 Karten (30 Charaktere + 3 Hüter + 1 3-Zonen-Ressourcenkarte + 1 Evolutionskarte)**

Wissenschaftlich inspiriertes Strategie-Kartenspiel im **Dextrous-Botanik-Design** (Pergament `#F6F2E8`, Oliv `#596918`, Cyan `#218EC8`, Karmin `#C1020C`, Cambria + Noto Sans).  
Die komplette Online-App läuft **zu 100 % in JavaScript direkt im Browser** — **kein Python-Server nötig**, **handyoptimiert** und sofort bereit für **GitHub Pages** (inkl. KI, Lokal Pass & Play und direkter **WebRTC-P2P-Verbindung**)!

> **Status Balancing (v6.0, 900 Mono-Partien):** Pilze **50,7 %** · Pflanzen **51,7 %** · Bakterien **47,7 %** · Fair-Start **P1 51,2 % / P2 48,8 %** · Sieg: **35,6 % Evolution** / **64,4 % K.O.** · Ø **12,7 Züge** (**0,0 % Draws!**) · **Hüter-Evo A/B:** `53,3 / 60,6 / 56,1 %` · **30/30** Evolutionsbedingungen aktiv.  
> **Neu in v6.0:** Eine **3-Zonen-Ressourcenkarte (`PRM-R001`)**, Fair-Start (`P1 = 1 Takt / P2 = 2 Takte`), **Direktangriff bei leerem Gegnerfeld** (Verdrängung max. **1 HP/Zug**), **Marker-Diät** (verdeckte **Schildkarte** + **90° Tappen** + 0 Temp-HP + 0 Gedächtnis-Evos), **Bleib-auf-Feld-Evolution** (`1×`/Charakter, EK sichtbar darunter) + **5/5-Ersetzen**, **Splash-Anti-Ramp**.  
> **Status Artworks:** **30/30** originale Haeckel×Ghibli-Illustrationen **KOMPLETT** (**10 Pilze + 10 Pflanzen + 10 Bakterien**, 0 Platzhalter!).

---

## Schnellstart (mit `.venv`)

```powershell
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
├── karten/                       # einzelkarten/ (35 PNG), mit_beschnitt/ (38 PNG), daten/ (XLSX, CSV, Booster-JSON)
├── druck/                        # heimdruck/ (4× A4, Tokens [3 Typen], Playmat A3, Playtest, Regelheft-PDF, Referenz, Binder)
│                                 # druckerei/ (38 CMYK-TIFFs, 4 A3-Bögen, Verpackung)
├── website/                      # EINHEITLICHE PURE-JS WEB-APP (GitHub-Pages-fertig, Handy-optimiert!)
│   ├── index.html, style.css     # Übersicht, Spielen, Deckbuilder, Booster/Sealed & Galerie
│   ├── data.js, engine.js        # Alle 35 Karten + komplette v6.0 Regel-Engine & KI in JavaScript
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
- [`docs/RULES.md`](docs/RULES.md) — Vollständige Spielregeln v6.0
- [`docs/BALANCE_REPORT.md`](docs/BALANCE_REPORT.md) — 900 Mono-, 297 Splash- & A/B-Simulationen
- [`docs/PRODUCTION_LAUNCH_GUIDE.md`](docs/PRODUCTION_LAUNCH_GUIDE.md) — BOM, Druck-Stufen, Anfragevorlagen (DE/EN), Kalkulation, Rechtliches (EU/DE) & 12-Wochen-Plan
- [`docs/ART_PROMPTS_TOMORROW.md`](docs/ART_PROMPTS_TOMORROW.md) — Dokumentierte Prompts für alle 30 Illustrationen
