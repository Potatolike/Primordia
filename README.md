# PRIMORDIA v7.1 — Das Evolutions-Kartenspiel

**2 Spieler · 20–30 Minuten · Ab 12 Jahren · Grundset: 35 Karten (30 Charaktere + 3 Hüter + 1 3-Zonen-Ressourcenkarte + 1 Evolutionskarte)**

Wissenschaftlich inspiriertes Strategie-Kartenspiel im **Dextrous-Botanik-Design** (Pergament `#F6F2E8`, Oliv `#596918`, Cyan `#218EC8`, Karmin `#C1020C`, Cambria + Noto Sans).  
Die komplette Online-App läuft **zu 100 % in JavaScript direkt im Browser** — **kein Python-Server nötig**, **handyoptimiert** und sofort bereit für **GitHub Pages** (inkl. KI, Lokal Pass & Play und direkter **WebRTC-P2P-Verbindung**)!

> **Status Balancing (v7.1 — 900 Mono-Partien, einheitliche JS-Engine):** Pilze **51,3 %** · Pflanzen **48,8 %** · Bakterien **49,8 %** · **Alle Matchups `48,0–52,0 %`!!** · **Sieg: `57,8 % Evo / 42,2 % K.O.`** · Ø **14,9 Züge** (**0,0 % Remis!**) · **Hüter-Evo A/B: `71,1 / 61,1 / 67,8 %`** · **30/30** Evos aktiv · Splash **40,4 %**.  
> **Neu in v7.1:** Granulare **3-Ressourcen/Zug-Skala** (`+3 → +7`, Burst `+6`, Kosten `3–7`, Aktiv `0–3`, Basisaktion `3`, Splash **`+3`**), flache Comeback-Regel **„Unter Druck“** (**`HP ≤ 8` oder `Gegner 6+ EK`** — ohne Rechnen!), verbesserte KI-Aktivierungs-Priorität, plus alle v7.0-Features (einheitliches **90°-Tappen**, **nur reaktive Schildkarten** mit Live-Reaktionsfenster, isoliertes Node `v24.19.0` im `.venv`, vereinheitlichtes **35-Karten-Design**).  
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
