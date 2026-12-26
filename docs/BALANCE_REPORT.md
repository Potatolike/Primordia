# Primordia v8.0 — Clean Playtest Baseline Report

Automatisiert erhoben mit **genau derselben JavaScript-Engine wie in der Browser-App** (`website/engine.js` + `website/data.js`, ausgeführt über `.\.venv\Scripts\python.exe scripts/playtest_sim.py 100 --splash --ab` → Node `v24.19.0` in `.venv`).

> **Ziel v8.0:** Keine überpräzise Vorab-Balance! Alle versteckten Balancing-Sonderregeln (Comeback, Verdrängung, künstliche Marker-Caps, Kopfrechen-Zugzähler) wurden entfernt und alle 33 Karten auf **einen klaren Satz** eingedampft. Dieser Report dient ausschließlich als ehrliche **Playtest-Baseline**.

## 1. Technische Gesundheit & Basiswerte (900 Mono-Partien)

| Kennzahl | v7.2 | **v8.0 (Clean Playtest)** | Bewertung |
| --- | --- | --- | --- |
| Ø Zugdauer | 14,9 Züge | **13,1 Züge** | schnell & flüssig ✅ |
| P1 / P2 Winrate | 54,0 % / 46,0 % | **50,8 % / 49,2 %** | fast exakt 50/50 ✅ |
| Remis / Endlosschleifen | 0,0 % | **0,0 %** | 0 Hänger ✅ |
| Aktive Charakter-Evos | 30 / 30 | **30 / 30** | jede Karte erreichbar ✅ |
| Evo- / K.O.-Siege | 58,1 % / 41,9 % | **84,4 % / 15,6 %** | Evo sehr dominant (s. Playtest-Fokus) |
| Comeback-Spiele | 96,7 % | **0,0 %** | wie gewollt entfernt ✅ |
| Sporen-Durchbrüche / Partie | 0,75 | **0,90** | aktiv |
| Direktangriffe / Partie | 0,29 | **0,41** | aktiv |
| Reaktionen / Partie | 3,33 | **2,69** | aktiv |

## 2. Fraktionen & Matchups (Playtest-Hinweise)

| Kennzahl | **v8.0 Ergebnis** |
| --- | --- |
| Pilze Gesamt | **49,2 %** |
| Pflanzen Gesamt | **74,2 %** |
| Bakterien Gesamt | **26,7 %** |
| Pilze vs. Pflanzen | **25,0 % / 75,0 %** |
| Pilze vs. Bakterien | **72,5 % / 27,5 %** |
| Pflanzen vs. Bakterien | **97,5 % / 2,5 %** |
| Mirrors P1 (Pilze / Pflanzen / Bakterien) | **53,0 % / 40,0 % / 62,0 %** |
| Splash vs. Mono (297 P.) | **32,7 % / 67,3 %** |
| Hüter-Evo A/B (Paulina / Bettina / Staphylus) | **47,8 % / 68,9 % / 43,3 %** |

## 3. Was wir für den realen Playtest beobachten sollten
1. **Pflanzen snowballen zu schnell auf 10 EK:** Unbegrenzte Symbiose + sehr einfache Evolutionsbedingungen (*„2+ Charaktere“*, *„3+ Symbiose“*) lassen Pflanzen fast jedes Spiel über Evo gewinnen (`84,4 %` Evo-Siege gesamt, `100 %` im Pflanzen-Mirror).
2. **Bakterien verlieren im Rennen:** Ohne die alten Infektions-Steuern und gegen unbegrenzte Symbiose ticken ihre Schäden zu langsam gegen den schnellen Evo-Timer.
3. **Nächster Schritt nach echten Tischpartien:** Erst **mit Menschen spielen** und dann gezielt an wenigen großen Stellschrauben drehen (z. B. Kosten oder Evo-Schwellen bei Pflanzen/Bakterien) — ohne das Regelwerk wieder aufzublähen!
