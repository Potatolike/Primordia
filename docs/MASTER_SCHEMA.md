# Primordia v4.0 — Master-Schema

Siehe auch das formatierte Artifact `primordia_master_schema.md` in den Konversations-Artifacts.

## Ordnerstruktur

```text
Primordia/
├── art/                     ← Ausgangs-Illustrationen (characters/, guardians/, backgrounds/, icons/, cardbacks/)
├── karten/                  ← Fertige Karten & Daten (einzelkarten/, mit_beschnitt/, daten/)
├── druck/                   ← heimdruck/ (A4, Tokens, Spielmatte, Playtest, Regelheft, Referenz, Binder)
│                              & druckerei/ (cmyk_karten/, a3_boegen/, verpackung/)
├── website/                 ← EINHEITLICHE PURE-JS WEB-APP (Landingpage, KI, Lokal, WebRTC-P2P,
│                              Deckbuilder, Booster/Sealed, Galerie, WebP-Assets, GitHub-Pages-fertig)
├── docs/                    ← MASTER_SCHEMA, DESIGN_SYSTEM, RULES, BALANCE_REPORT,
│                              PRODUCTION_LAUNCH_GUIDE, GITHUB_PAGES_AND_P2P, ART_PROMPTS_TOMORROW
├── scripts/                 ← Alle Generatoren, Platzhalter-Skript, Regel-Engine, Playtest-Sim, Website-Builder, Tests
├── primordia_data.py        ← EINZIGE Datenquelle (37 Karten, Glossar, Regeln, Fonts, Pfade)
├── build_all.py             ← Master-Build + Output-Audit + E2E-Tests
└── README.md                ← Projektübersicht & Schnellstart
```

## Kernentscheidungen (v4.0)

1. **Einheitliches Dextrous-Botanik-Design:** Schwarzer Rahmen = Charakter, Weißer Rahmen = Hüter, Olivgrüner Rahmen (`#596918`) = Ressource & EK — passend zu den 3 Rückseiten. Schriften: `Cambria` + `Noto Sans`, Akzente: Cyan `#218EC8`, Karmesin `#C1020C`, Gold `#D4A634`.
2. **Einheitliche Illustrationen:** 9/30 Charaktere + `evolutions.png` bereits neu im Ernst-Haeckel-×-Ghibli-Aquarellstil, 1 älterer Entwurf (`staphylococcus_aureus.png`), 20 stilvolle Dextrous-Botanik-Platzhalter (Morgen-Prompts in `docs/ART_PROMPTS_TOMORROW.md`).
3. **Bewährte Balance (v3.0 → v4.0):** Persistente Ressourcen (`1 MP / 2 WP / 3 ATP`), Rare = `2 EK`, `5 EK` Hüter-Entwicklung (`1` bleibt, `4` zurück), **fest 2 HP Erschöpfungsschaden beim Deck-Neumischen** (~50/50/50 % Fraktionen, ~49/49 % Evo/K.O.).
4. **Einheitliche Web-App (Pure-JS, ohne Server):** Läuft zu 100 % im Browser (GitHub-Pages-fertig, Handy-optimiert) — gegen Computer (KI), Lokal (Pass & Play) oder direkt per verschlüsseltem **WebRTC-P2P-Datenkanal** (`website/engine.js` + `website/p2p.js`).
5. **Produktionsreife:** Karten (Netto + 3 mm Beschnitt), 5× A4-Kartenbögen, A4-Markerbogen, A3-Spielmatte, Playtest-Protokollbogen, 8-seitiges A5-Regelheft, Referenzkarte, Binder, Booster-Wrapper & Display-24, 40 CMYK-TIFFs + 5× A3-Imposition, `Primordia.xlsx`, 3 Dextrous-CSVs, Launch-Handbuch (DE/EU).
