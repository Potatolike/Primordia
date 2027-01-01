# Primordia v8.1 — Interactive Playtest Report

Automatisiert erhoben mit **genau derselben JavaScript-Engine wie in der Browser-App** (`website/engine.js` + `website/data.js`, ausgeführt über `.\.venv\Scripts\python.exe scripts/playtest_sim.py 100 --splash --ab` → Node `v24.19.0` in `.venv`).

## 1. Kernänderungen v8.0 → v8.1 (aus echtem Playtest!)
- **v8.2.3 Karten-Rebalance (6 Karten):**
  - `Tolypocladium inflatum` (`PRM-C004`): `2 Sporen → 1 Spore` pro gewähltem Ziel (Symbiose weg + `1 Schaden` + `1 Spore`).
  - `Holunder` (`PRM-C011`, `2 WP`): Wähle bis zu 2 eigene Charaktere: je **`+1 Symbiose`** und **`+1 HP` Heilung**.
  - `Chinarinde` (`PRM-C015`): Aktivierung **`2 → 1 WP`**, Abwurf **`+2 WP`** (vorher `Heile 2 HP am Hüter`).
  - `Tee` (`PRM-C019`): **`3 → 4 HP`**.
  - `Mariendistel` (`PRM-C020`): Aktivierung **`2 → 1 WP`**.
  - `Fingerhut` (`PRM-C012`): **`3 → 4 HP`**.
- **v8.2.2 Karten-Rebalance (4 Karten):**
  - `Staphylococcus aureus` (`PRM-C021`): `2 → 1 Schaden` und `1 Infektion`.
  - `Streptomyces griseus` (`PRM-C022`): `1 → 2 ATP`, bis zu 2 Gegner: Symbiose weg, `je 1 Schaden` (vorher `2`) und `1 Infektion`.
  - `Shiitake` (`PRM-C006`): `1 Spore` und **`3 HP` Heilung** am Hüter (vorher `2 HP`).
  - `Aspergillus terreus` (`PRM-C005`, `1 MP`): Immer **`1 Spore`**; lagen zuvor schon Sporen darauf, zusätzlich **`2 Schaden`**.
- **v8.2.1 Regel-Vereinfachungen:**
  - **Hüter-Entwicklung kostet einfach `5 EK`** (`evo_guardian_keep = 0`).
  - **Sofort-Evolution wieder erlaubt** (auch in Zug 1 direkt nach dem Rufen — erschöpft den Charakter normal um 90°).
- **v8.2 Neulings-Playtest-Überarbeitung:**
  - `Tappen` → **`Erschöpft`** (negativer Effekt, durch Reinigen entfernbar), neuer [STYLEGUIDE.md](STYLEGUIDE.md), einheitliche Hüter-Fähigkeiten (kein Doppel-Button mehr), `5 EK`-Entwicklung auf Hüterkarten + pulsierender Button, freie 2-Ziel-Auswahl und `reactionQueue` (`Bärlappexplosion`).

## 2. Vergleich v8.2.2 vs. v8.2.3 (900 Mono-Partien)

| Kennzahl | v8.2.2 | **v8.2.3 (6-Karten-Rebalance)** | Trend |
| --- | --- | --- | --- |
| Ø Zugdauer | 14,1 Züge | **14,5 Züge** | stabil & knackig ✅ |
| P1 / P2 Winrate | 55,0 % / 45,0 % | **52,2 % / 47,8 %** | **super ausgeglichen!** ✅ |
| Remis / Hänger | 0,0 % | **0,0 %** | 0 Hänger ✅ |
| Aktive Charakter-Evos | 30 / 30 | **30 / 30** | alle erreichbar ✅ |
| **Evo- / K.O.-Siege** | 45,7 % / 54,3 % | **52,4 % / 47,6 %** | **perfekt ~50/50!** ✅ |
| **Sporen-Durchbrüche / Partie** | 2,18 | **2,03** | stabil |
| **Direktangriffe / Partie** | 0,76 | **0,89** | stabil |
| **Reaktionen / Partie** | 3,68 | **3,55** | stabil ✅ |
| Pilze Gesamt | 63,2 % | **56,7 %** | −6,5 % ✅ |
| Pflanzen Gesamt | 45,7 % | **55,3 %** | +9,6 % ✅ |
| Bakterien Gesamt | 41,2 % | **38,0 %** | −3,2 % (beobachten!) |

## 3. Matchups, Mirrors & Hüter-Evo A/B

| Test | **v8.2.3 Ergebnis** | Status |
| --- | --- | --- |
| Pilze vs. Pflanzen | **63,5 % / 36,5 %** | OUT (deutlich enger!) |
| Pilze vs. Bakterien | **56,5 % / 43,5 %** | **OK** ✅ |
| Pflanzen vs. Bakterien | **79,5 % / 20,5 %** | OUT (beobachten!) |
| Mirror Pilze (P1 / Evo / K.O.) | **51,0 % / 17,0 % / 83,0 %** | **OK** |
| Mirror Pflanzen (P1 / Evo / K.O.) | **49,0 % / 95,0 % / 5,0 %** | **OK** |
| Mirror Bakterien (P1 / Evo / K.O.) | **61,0 % / 24,0 % / 76,0 %** | OUT |
| Splash vs. Mono (297 P.) | **32,7 % / 67,3 %** | gesund |
| **Hüter-Evo A/B: Paulina** | **77,8 %** | **OK (> 52 %)** |
| **Hüter-Evo A/B: Bettina** | **77,8 %** | **OK (> 52 %)** |
| **Hüter-Evo A/B: Staphylus** | **58,9 %** | **OK (> 52 %)** |


---

## v9.0 — Erweiterungswelle (47 Karten: 39 Charaktere, 6 Hüter)

**Simulation:** `node scripts/sim_runner.js 25 --ab --splash` — **900 Mono-Partien** über alle 36 Hüter-Paarungen (6×6) + 288 Splash-Partien + 6×72 Hüter-Evo A/B.

### Gesamtkennzahlen (v9.0 Final)
- **Ø Spieldauer:** `13.1` Züge · **Remis:** `0.0 %`
- **Sitzvorteil:** `P1 57.2 % / P2 42.8 %`
- **Siegarten:** **Evo `51.3 %`** | **K.O. `48.7 %`**
- **Aktive Evolutionen:** **`39 / 39`** (keine Karte bei 0!)
- **Ø Sporen-Durchbrüche:** `2.00` · **Direktangriffe:** `0.88` · **Reaktionen:** `2.34`
- **Splash-Check (288 Partien):** Splash `30.6 %` vs. Mono `69.4 %`

### Fraktions-Winrates
| Fraktion | Winrate |
|---|---|
| **Pilze (MP)** | **48.2 %** |
| **Pflanzen (WP)** | **51.5 %** |
| **Bakterien (ATP)** | **50.3 %** |

### Per-Hüter Winrates & Hüter-Evo A/B
| Code | Hüter | Fraktion | Winrate | Evo A/B (mit vs. ohne) |
|---|---|---|---|---|
| `PRM-G001` | Paulina Agarim | Pilze | **54.0 %** | `66.7 %` [OK] |
| `PRM-G004` | Dr. Henrik Mykos | Pilze | **42.3 %** | `56.9 %` [OK] |
| `PRM-G002` | Bettina Eichler | Pflanzen | **42.3 %** | `51.4 %` |
| `PRM-G005` | Prof. Clara Vernalis | Pflanzen | **60.7 %** | `73.6 %` [OK] |
| `PRM-G003` | Staphylus | Bakterien | **49.3 %** | `55.6 %` [OK] |
| `PRM-G006` | Dr. Viktor Kolon | Bakterien | **51.3 %** | `62.5 %` [OK] |

### Kombinierte Fraktions-Matchups
- **Pflanzen vs. Pilze:** `47.0 % / 53.0 %` `[OK]`
- **Bakterien vs. Pilze:** `58.5 % / 41.5 %`
- **Bakterien vs. Pflanzen:** `42.5 % / 57.5 %`

### Wichtigste Balance-Korrekturen während v9.0
1. **Hüter-Infektion ohne Faceburn:** Starke Schadenskarten (`Salmonella`, `Treponema`, `Pseudomonas`) legen gegen einen gegnerischen Hüter (solange Blocker stehen) **2 Infektion** statt 3–4 Direktschaden durch Blocker hindurch.
2. **Bakterien-Spitzen geglättet:** `Dr. Viktor Kolon` (`17 HP`, `Quorum Sensing` ohne Gratis-`+1 ATP`, `Sepsis-Schock` max. `3` Schaden), `Yersinia pestis` (`6 ATP`, `+1 Inf.` / `2 Sch.`), `Vibrio fischeri` (`2 HP`), `Staphylus` (`18 HP`, `Resistenz` nur bei leerem Feld auf den Hüter).
3. **Pflanzen- & Pilz-Synergien gestärkt:** `Prof. Clara Vernalis` (`20 HP`, `Blütenstachel` `0 WP`, `1×/Zug: +1 Symbiose`, `Dornenkrone` `+1 Karte`), `Große Brennnessel` (`4 HP`, Basis `2 Sch.`), `Venusfliegenfalle` (`+1 Karte` bei ≥2 Symbiose), `Schwarze Tollkirsche` (`2 + 2×entfernt Sch.`), `Dr. Henrik Mykos` (`20 HP`, `Sporen-Echo` heilt zusätzlich `2 HP`, `Myzel-Ausbruch` `1 Sch. + 1 Spore`).
