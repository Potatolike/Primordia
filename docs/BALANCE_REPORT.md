# Primordia v8.1 — Interactive Playtest Report

Automatisiert erhoben mit **genau derselben JavaScript-Engine wie in der Browser-App** (`website/engine.js` + `website/data.js`, ausgeführt über `.\.venv\Scripts\python.exe scripts/playtest_sim.py 100 --splash --ab` → Node `v24.19.0` in `.venv`).

## 1. Kernänderungen v8.0 → v8.1 (aus echtem Playtest!)
- **Paket 1 Ramp-Angleichung:** `Tee` (`PRM-C019`) `+3 WP → +2 WP & 1 HP`, `Weide` (`PRM-C013`) Fallback `+2 WP → +1 WP`, `Lactobacillus rhamnosus` (`PRM-C025`) `+3 ATP → +2 ATP`. (Alle drei Fraktionen teilen nun dieselbe `+2`-Hauptramper-Skala; *Reishi* & *Schlafmohn* blieben vorerst unverändert.)
- **Purpur-Sonnenhut (`PRM-C017`):** Aktivierungskosten einheitlich auf `2 WP`.
- **Keine Evolution im Beschwörungszug:** Frisch gerufene Charaktere (`🌱 Neu`) können sich frühestens ab dem nächsten eigenen Zug entwickeln — ihre Fähigkeit bleibt sofort nutzbar. Das entfernt un-interaktive Sofort-EK aus der Hand und gibt dem Gegner ein echtes Reaktionsfenster.
- **Tappen-Bug behoben:** **Symbiose blockt keine Lähmung (Tappen) mehr!** Vorher schluckte Symbiose auf Pflanzen den `paralyzed`-Marker lautlos ohne Log-Eintrag — Gegner konnten im nächsten Zug einfach weiterspielen.
- **Tolypocladium inflatum (`PRM-C004`) aufgewertet:** Jetzt `5 MP / 4 HP / act 2` (vorher `6 / 4 / 3`); Fähigkeit entfernt zuerst alle Symbiose von bis zu 2 Gegnern und verteilt dann **immer** je `1 Schaden & 2 Sporen` (bzw. `2 Direktschaden` bei leerem Feld); Abwurf legt `1 Sporen` auch ohne gegnerische Symbiose an.
- **Karten spürbarer & interaktiver:** Schwächere/passivere Karten aufgewertet (*Schimmel* auch gegen Pflanzen aktiv, *Mutterkorn* `act 1`, *Shiitake* `4 MP / act 1`, *Reishi* zieht ab `5 HP`, *Cordyceps/Zauberpilz/Fingerhut/Clostridium/Treponema* `−1` Kosten/Aktivierung, *Holunder* gibt Symbiose + 1 Sch., *Schlafmohn* tappt + 2 Sch., *Streptomyces* bricht bis zu 2 Gegner).
- **Proaktive KI:** Bewusste Zielauswahl (`tap`, `spores`, `infektion`, `damage`), Kämpfer agieren vor passiver Evolution, offensive **und** Ramp-Abwurfeffekte werden aktiv genutzt.

## 2. Vergleich vor vs. nach Paket 1 Ramp-Angleichung (900 Mono-Partien)

| Kennzahl | vorher (vor Paket 1) | **aktuell (Paket 1 Ramp)** | Trend |
| --- | --- | --- | --- |
| Ø Zugdauer | 15,0 Züge | **15,4 Züge** | stabil |
| P1 / P2 Winrate | 56,7 % / 43,3 % | **55,4 % / 44,6 %** | leicht ausgeglichener ✅ |
| Remis / Hänger | 0,0 % | **0,0 %** | 0 Hänger ✅ |
| Aktive Charakter-Evos | 30 / 30 | **30 / 30** | alle erreichbar ✅ |
| **Evo- / K.O.-Siege** | 30,7 % / 69,3 % | **29,0 % / 71,0 %** | K.O.-lastig |
| **Sporen-Durchbrüche / Partie** | 1,98 | **2,25** | **+14 %** |
| **Direktangriffe / Partie** | 1,85 | **1,17** | −37 % |
| **Reaktionen / Partie** | 4,15 | **3,96** | hoch & stabil ✅ |
| Pilze Gesamt | 46,0 % | **56,0 %** | +10,0 % |
| Pflanzen Gesamt | 45,7 % | **31,8 %** | −13,9 % (beobachten!) |
| Bakterien Gesamt | 58,3 % | **62,2 %** | +3,9 % |

## 3. Matchups, Mirrors & Hüter-Evo A/B

| Test | **Aktuelles Ergebnis** | Status |
| --- | --- | --- |
| Pilze vs. Pflanzen | **87,0 % / 13,0 %** | OUT (beobachten!) |
| Pilze vs. Bakterien | **31,0 % / 69,0 %** | OUT (Playtest-Rohwert) |
| Pflanzen vs. Bakterien | **32,5 % / 67,5 %** | OUT (beobachten!) |
| Mirror Pilze (P1 / Evo / K.O.) | **54,0 % / 2,0 % / 98,0 %** | OK |
| Mirror Pflanzen (P1 / Evo / K.O.) | **58,0 % / 92,0 % / 8,0 %** | OUT |
| Mirror Bakterien (P1 / Evo / K.O.) | **58,0 % / 8,0 % / 92,0 %** | OUT |
| Splash vs. Mono (297 P.) | **37,0 % / 63,0 %** | Splash weiter stärker! |
| **Hüter-Evo A/B: Paulina** | **82,2 %** | **OK (> 52 %)** |
| **Hüter-Evo A/B: Bettina** | **47,8 %** | **LOW (< 52 %)** |
| **Hüter-Evo A/B: Staphylus** | **77,8 %** | **OK (> 52 %)** |
