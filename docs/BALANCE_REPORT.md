# Primordia v8.1 — Interactive Playtest Report

Automatisiert erhoben mit **genau derselben JavaScript-Engine wie in der Browser-App** (`website/engine.js` + `website/data.js`, ausgeführt über `.\.venv\Scripts\python.exe scripts/playtest_sim.py 100 --splash --ab` → Node `v24.19.0` in `.venv`).

## 1. Kernänderungen v8.0 → v8.1 (aus echtem Playtest!)
- **v8.2 Neulings-Playtest-Überarbeitung (9 Punkte):**
  - `Tappen` → **`Erschöpft`** (zählt als negativer Effekt und wird durch Reinigen entfernt).
  - Neuer [STYLEGUIDE.md](STYLEGUIDE.md) — alle 33 Kartentexte in klaren deutschen Imperativsätzen (Einzahl **`1 Spore`**, keine Mechaniken in Klammern, kein `&` im Fließtext), inklusive *Mutterkorn*-LSD-Flavour, neuem *Paulina Agarim*-Flavour und eindeutigem *Reishi*.
  - `Schimmel` (`2 MP`) & `Weide` (`2 WP`, `+1 Symbiose`, kein WP-Gain mehr) reinigen inklusive `Erschöpft`; `Aspergillus terreus` (*Lovastatin*): `1 Spore`, falls Ziel schon Sporen trägt, sonst `2 Schaden`.
  - Einheitliche Hüter-Fähigkeiten (kein Doppel-Knopf / keine separate Basisaktion mehr!): Paulina (`3 MP`, beliebig oft), Staphylus (`3 ATP`, beliebig oft; entw. `2 ATP` AoE), Bettina (Passiv; entw. `2 WP` `1×`).
  - `5 EK` Hüter-Entwicklung klar hervorgehoben (`5 EK`-Pill auf Hüterkarten + pulsierender Button in der Web-App).
  - Echte **2-Ziel-Auswahl** (`Tolypocladium`, `Streptomyces`, `Clostridium`, `Holunder`, `Mariendistel`, `Wurzelgeflecht`) und **`reactionQueue`** (behebt den `Bärlappexplosion`-Bug gegen 3+ Gegner!).
- **Paket 1 Ramp-Angleichung:** `Tee` (`PRM-C019`) `+3 WP → +2 WP & 1 HP`, `Lactobacillus rhamnosus` (`PRM-C025`) `+3 ATP → +2 ATP`.
- **Draw-Abwurf-Kosten:** `Reishi` & `Schlafmohn` kosten beim Abwurf-Ziehen einheitlich **`−2 HP`**.
- **Purpur-Sonnenhut (`PRM-C017`):** Aktivierungskosten einheitlich auf `2 WP`.
- **Keine Evolution im Beschwörungszug:** Frisch gerufene Charaktere (`🌱 Neu`) können sich frühestens ab dem nächsten eigenen Zug entwickeln — ihre Fähigkeit bleibt sofort nutzbar.
- **Tolypocladium inflatum (`PRM-C004`):** `5 MP / 4 HP / 2 MP`; entfernt erst alle Symbiose von bis zu 2 gewählten Gegnern und verteilt dann je `1 Schaden` und `2 Sporen`.

## 2. Vergleich v8.1 vs. v8.2 (900 Mono-Partien)

| Kennzahl | v8.1 (vor Playtest-Update) | **v8.2 (Neulings-Playtest)** | Trend |
| --- | --- | --- | --- |
| Ø Zugdauer | 15,4 Züge | **15,5 Züge** | stabil |
| P1 / P2 Winrate | 55,4 % / 44,6 % | **52,6 % / 47,4 %** | **super ausgeglichen!** ✅ |
| Remis / Hänger | 0,0 % | **0,0 %** | 0 Hänger ✅ |
| Aktive Charakter-Evos | 30 / 30 | **30 / 30** | alle erreichbar ✅ |
| **Evo- / K.O.-Siege** | 29,0 % / 71,0 % | **28,0 % / 72,0 %** | stabil |
| **Sporen-Durchbrüche / Partie** | 2,25 | **2,09** | hoch & stabil |
| **Direktangriffe / Partie** | 1,17 | **1,28** | +9 % |
| **Reaktionen / Partie** | 3,96 | **4,03** | hoch & stabil ✅ |
| Pilze Gesamt | 56,0 % | **53,3 %** | nahe 50 % ✅ |
| Pflanzen Gesamt | 31,8 % | **30,0 %** | Playtest-Rohwert |
| Bakterien Gesamt | 62,2 % | **66,7 %** | hoch (3 ATP Biofilm) |

## 3. Matchups, Mirrors & Hüter-Evo A/B

| Test | **v8.2 Ergebnis** | Status |
| --- | --- | --- |
| Pilze vs. Pflanzen | **82,5 % / 17,5 %** | OUT (beobachten!) |
| Pilze vs. Bakterien | **27,5 % / 72,5 %** | OUT (beobachten!) |
| Pflanzen vs. Bakterien | **22,5 % / 77,5 %** | OUT (beobachten!) |
| Mirror Pilze (P1 / Evo / K.O.) | **51,0 % / 4,0 % / 96,0 %** | **OK** |
| Mirror Pflanzen (P1 / Evo / K.O.) | **48,0 % / 83,0 % / 17,0 %** | **OK** |
| Mirror Bakterien (P1 / Evo / K.O.) | **55,0 % / 18,0 % / 82,0 %** | **OK** |
| Splash vs. Mono (297 P.) | **39,1 % / 60,9 %** | Splash weiter stärker! ✅ |
| **Hüter-Evo A/B: Paulina** | **76,7 %** | **OK (> 52 %)** |
| **Hüter-Evo A/B: Bettina** | **53,3 %** | **OK (> 52 %)** |
| **Hüter-Evo A/B: Staphylus** | **75,6 %** | **OK (> 52 %)** |
