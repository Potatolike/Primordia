# Primordia v5.0 — Balance-Bericht (Playtest-Turnier)

Automatisiert erhoben mit `scripts/playtest_sim.py 100 --splash` gegen `primordia_data.py` v5.0 (**High-Impact & Snappy Pacing**):
- **Start-Pool:** Beide Spieler starten mit **1 Takt** (`1 MP / 2 WP / 3 ATP`) — kein toter Zug 1!
- **Rollenstruktur:** Je Fraktion **6 Grundlage** (zuverlässig, günstig, Draw/Motor) + **4 Kombo** (starke Synergie-Belohnung).
- **Wichtige Werte:** Paulina **26 HP** / Bettina **22 HP** / Staphylus **18 HP** · Sporen-Durchbruch **4 HP** (5 + 1 MP entw. Paulina) · Verdrängungs-Cap **3 HP/Zug** · Deck-Erschöpfung **−2 HP fest**.

---

## 1. Vergleich v4.0 vs. v5.0

| Kennzahl | v4.0 (alt) | **v5.0 (neu)** | Veränderung |
|---|---:|---:|---|
| **Ø Spieldauer** | 24,4 Züge | **16,2 Züge** | **−34 % schneller & knackiger!** |
| **Zeitlimit / Draws** | 2,1 % (19) | **0,0 % (0)** | 0 Hänger in 1.197 Spielen |
| **Pilze / Pflanzen / Bakterien** | 50,0 / 50,2 / 49,8 % | **51,3 / 48,8 / 49,8 %** | Alle im Optimal-Korridor |
| **Siegart (Evo / K.O.)** | 49,0 / 48,9 % | **56,7 / 43,3 %** *(Splash: 52,2 / 47,8 %)* | Beide Siegwege sehr stark |
| **Schwächste Evolutionskarte** | `E. coli` 14× | **`E. coli` 94×** | **6,7× häufiger ausgelöst!** |
| **Char-Evos / Spiel** | 13,09 | **14,92** | Mehr Dynamik & Entscheidungen |
| **Hüter-Evos / Spiel** | 1,26 | **1,48** | Häufigeres Midgame-Highlight |

---

## 2. 900 Mono-Fraktions-Partien (100 / Paarung)

- **Ø Züge:** **16,2** · **Startspieler:** P1 **56,8 %** / P2 **43,2 %**
- **Siegart:** Evo 510 (**56,7 %**) · K.O. 390 (**43,3 %**) · Zeitlimit 0 (**0,0 %**)
- **Events / Spiel:** Sporen-Pops **0,83** · Char-Evos **14,92** · Hüter-Evos **1,48** · Verdrängung **19,65**

| Fraktion | Siegrate | Siege / Spiele |
|---|---:|---:|
| **Pilze** | **51,3 %** | 308 / 600 |
| **Pflanzen** | **48,8 %** | 293 / 600 |
| **Bakterien** | **49,8 %** | 299 / 600 |

| Paarung (P1 vs. P2) | P1–P2 | P1-Quote | Ø Züge | Evo % / K.O. % |
|---|---:|---:|---:|---:|
| Pilze vs. Pilze | 50–50 | 50,0 % | 16,1 | 80 % / 20 % |
| Pilze vs. Pflanzen | 66–34 | 66,0 % | 16,6 | 75 % / 25 % |
| Pilze vs. Bakterien | 51–49 | 51,0 % | 16,4 | 42 % / 58 % |
| Pflanzen vs. Pilze | 54–46 | 54,0 % | 15,2 | 72 % / 28 % |
| Pflanzen vs. Pflanzen | 58–42 | 58,0 % | 16,4 | 94 % / 6 % |
| Pflanzen vs. Bakterien | 60–40 | 60,0 % | 16,7 | 54 % / 46 % |
| Bakterien vs. Pilze | 55–45 | 55,0 % | 16,1 | 39 % / 61 % |
| Bakterien vs. Pflanzen | 55–45 | 55,0 % | 17,8 | 48 % / 52 % |
| Bakterien vs. Bakterien | 62–38 | 62,0 % | 14,5 | 6 % / 94 % |

---

## 3. 297 Splash-Partien (P1 zufälliges 18+6 Splash vs. P2 Mono)

- **Ø Züge:** **16,9** · **P1 Splash 37,4 % vs. P2 Mono 62,6 %**
- **Siegart:** Evo 155 (**52,2 %**) · K.O. 142 (**47,8 %**) · Zeitlimit 0 (**0,0 %**)
- **Fraktionen:** Pilze **51,5 %** (102/198) · Pflanzen **53,0 %** (105/198) · Bakterien **45,5 %** (90/198)

---

## 4. Alle 30 Evolutionsbedingungen (Auslösungen in 900 Spielen)

Jede einzelne Karte im Spiel löst jetzt verlässlich aus (Spanne: **94× bis 1.027×** — keine toten Karten mehr!):

- **Top 5:** `Lactobacillus rhamnosus` (**1.027**), `Fliegenpilz` (**976**), `Weide` (**655**), `Chinarinde` (**645**), `Mariendistel` (**620**)
- **Bottom 5:** `Escherichia coli` (**94**), `Streptomyces griseus` (**112**), `Akkermansia muciniphila` (**134**), `Mycobacterium tuberculosis` (**152**), `Mutterkorn` (**166**)

## Reproduzieren
```powershell
.\.venv\Scripts\python.exe scripts\playtest_sim.py 100 --splash
```
