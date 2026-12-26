# Primordia v8.1 — Interactive Playtest Report

Automatisiert erhoben mit **genau derselben JavaScript-Engine wie in der Browser-App** (`website/engine.js` + `website/data.js`, ausgeführt über `.\.venv\Scripts\python.exe scripts/playtest_sim.py 100 --splash --ab` → Node `v24.19.0` in `.venv`).

## 1. Kernänderungen v8.0 → v8.1 (aus echtem Playtest!)
- **Keine Evolution im Beschwörungszug:** Frisch gerufene Charaktere (`🌱 Neu`) können sich frühestens ab dem nächsten eigenen Zug entwickeln — ihre Fähigkeit bleibt sofort nutzbar. Das entfernt un-interaktive Sofort-EK aus der Hand und gibt dem Gegner ein echtes Reaktionsfenster.
- **Tappen-Bug behoben:** **Symbiose blockt keine Lähmung (Tappen) mehr!** Vorher schluckte Symbiose auf Pflanzen den `paralyzed`-Marker lautlos ohne Log-Eintrag — Gegner konnten im nächsten Zug einfach weiterspielen.
- **Tolypocladium inflatum (`PRM-C004`) aufgewertet:** Jetzt `5 MP / 4 HP / act 2` (vorher `6 / 4 / 3`); Fähigkeit entfernt zuerst alle Symbiose von bis zu 2 Gegnern und verteilt dann **immer** je `1 Schaden & 2 Sporen` (bzw. `2 Direktschaden` bei leerem Feld); Abwurf legt `1 Sporen` auch ohne gegnerische Symbiose an.
- **Karten spürbarer & interaktiver:** Schwächere/passivere Karten aufgewertet (*Schimmel* auch gegen Pflanzen aktiv, *Mutterkorn* `act 1`, *Shiitake* `4 MP / act 1`, *Reishi* zieht ab `5 HP`, *Cordyceps/Zauberpilz/Fingerhut/Clostridium/Treponema* `−1` Kosten/Aktivierung, *Holunder* gibt Symbiose + 1 Sch., *Schlafmohn* tappt + 2 Sch., *Streptomyces* bricht bis zu 2 Gegner).
- **Proaktive KI:** Bewusste Zielauswahl (`tap`, `spores`, `infektion`, `damage`), Kämpfer agieren vor passiver Evolution, offensive **und** Ramp-Abwurfeffekte werden aktiv genutzt.

## 2. Vergleich vor vs. nach „Keine Sofort-Evolution“ (900 Mono-Partien)

| Kennzahl | vorher (Sofort-Evo) | **aktuell (keine Sofort-Evo)** | Trend |
| --- | --- | --- | --- |
| Ø Zugdauer | 13,1 Züge | **15,0 Züge** | etwas taktischer ✅ |
| P1 / P2 Winrate | 52,9 % / 47,1 % | **56,7 % / 43,3 %** | P1-Vorteil beobachten |
| Remis / Hänger | 0,0 % | **0,0 %** | 0 Hänger ✅ |
| Aktive Charakter-Evos | 30 / 30 | **30 / 30** | alle erreichbar ✅ |
| **Evo- / K.O.-Siege** | 48,6 % / 51,4 % | **30,7 % / 69,3 %** | K.O.-lastiger |
| **Sporen-Durchbrüche / Partie** | 1,88 | **1,98** | **+5 %** |
| **Direktangriffe / Partie** | 1,55 | **1,85** | **+19 %** |
| **Reaktionen / Partie** | 3,72 | **4,15** | **+12 %** |
| Pilze Gesamt | 50,8 % | **46,0 %** | enger Spread! ✅ |
| Pflanzen Gesamt | 56,7 % | **45,7 %** | enger Spread! ✅ |
| Bakterien Gesamt | 42,5 % | **58,3 %** | enger Spread! ✅ |

## 3. Matchups, Mirrors & Hüter-Evo A/B

| Test | **Aktuelles Ergebnis** | Status |
| --- | --- | --- |
| Pilze vs. Pflanzen | **62,5 % / 37,5 %** | OUT (Playtest-Rohwert) |
| Pilze vs. Bakterien | **25,5 % / 74,5 %** | OUT (Playtest-Rohwert) |
| Pflanzen vs. Bakterien | **49,5 % / 50,5 %** | **OK** |
| Mirror Pilze (P1 / Evo / K.O.) | **54,0 % / 2,0 % / 98,0 %** | OK |
| Mirror Pflanzen (P1 / Evo / K.O.) | **56,0 % / 85,0 % / 15,0 %** | OK |
| Mirror Bakterien (P1 / Evo / K.O.) | **61,0 % / 15,0 % / 85,0 %** | P1-lastig |
| Splash vs. Mono (297 P.) | **35,4 % / 64,6 %** | Splash +5,4 %! |
| **Hüter-Evo A/B: Paulina** | **71,1 %** | **OK (> 52 %)** |
| **Hüter-Evo A/B: Bettina** | **62,2 %** | **OK (> 52 %)** |
| **Hüter-Evo A/B: Staphylus** | **73,3 %** | **OK (> 52 %)** |
