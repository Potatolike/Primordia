# Primordia v4.0 — Balance-Bericht (Playtest-Turnier)

Automatisiert erhoben mit `scripts/playtest_sim.py 100 --splash` gegen `primordia_data.py` v4.0 (inkl. aller 30 Fähigkeiten, 30 Abwurfeffekte, 30 Evolutionsbedingungen, 3 Hüter, 6 Schlüsselwörter und der festen **2-HP-Deckerschöpfung** beim Neumischen).

---

## 1. Zusammenfassung: 900 Mono-Fraktions-Partien (100 / Paarung)

| Kennzahl | Ergebnis | Zielkorridor | Bewertung |
|---|---:|---:|---|
| **Spiele gesamt** | 900 | — | 9 Matchups × 100 |
| **Ø Spieldauer** | **24,4 Züge** | 18–28 Züge | Ideal |
| **Startspieler-Vorteil** | P1 **53,0 %** / P2 **47,0 %** | 50–55 % | Sehr fair |
| **Evolutionssieg (10 EK)** | 441 (**49,0 %**) | 40–60 % | Perfekte Balance |
| **K.O.-Sieg (0 HP)** | 440 (**48,9 %**) | 40–60 % | Perfekte Balance |
| **Zeitlimit (Draw/Stop)** | 19 (**2,1 %**) | < 5 % | Durch −2 HP Erschöpfung stabil |
| **Events / Spiel** | Sporen-Pops **1,10** · Char-Evos **13,09** · Hüter-Evos **1,26** · Verdrängung **23,63** | — | Beide Systeme aktiv |

### Fraktions-Siegraten (Mono)

| Fraktion | Siegrate | Siege / Spiele |
|---|---:|---:|
| **Pilze** | **50,0 %** | 300 / 600 |
| **Pflanzen** | **50,2 %** | 301 / 600 |
| **Bakterien** | **49,8 %** | 299 / 600 |

### Matchup-Matrix (P1 vs. P2)

| Paarung (P1 vs. P2) | P1–P2 | P1-Quote | Ø Züge | Evo % / K.O. % |
|---|---:|---:|---:|---:|
| Pilze vs. Pilze | 48–52 | 48,0 % | 25,4 | 65 % / 35 % |
| Pilze vs. Pflanzen | 64–36 | 64,0 % | 26,6 | 66 % / 32 % |
| Pilze vs. Bakterien | 48–52 | 48,0 % | 22,8 | 29 % / 71 % |
| Pflanzen vs. Pilze | 52–48 | 52,0 % | 26,8 | 77 % / 17 % |
| Pflanzen vs. Pflanzen | 44–56 | 44,0 % | 25,7 | 96 % / 4 % |
| Pflanzen vs. Bakterien | 59–41 | 59,0 % | 25,9 | 31 % / 62 % |
| Bakterien vs. Pilze | 60–40 | 60,0 % | 23,0 | 34 % / 66 % |
| Bakterien vs. Pflanzen | 46–54 | 46,0 % | 24,8 | 40 % / 56 % |
| Bakterien vs. Bakterien | 56–44 | 56,0 % | 18,3 | 3 % / 97 % |

---

## 2. Splash-Test: 297 Partien (P1 zufälliges 18+6 Splash vs. P2 Mono)

| Kennzahl | Ergebnis |
|---|---:|
| **Spiele gesamt** | 297 (33 / Paarung) |
| **Ø Züge** | **25,2** |
| **P1 (Splash) vs. P2 (Mono)** | **41,4 %** vs. **58,2 %** |
| **Siegart** | Evo 111 (**37,4 %**) · K.O. 172 (**57,9 %**) · Zeitlimit 14 (**4,7 %**) |
| **Fraktionen** | Pilze **50,5 %** (100/198) · Pflanzen **52,0 %** (103/198) · Bakterien **47,0 %** (93/198) |

| Paarung (P1 Splash vs. P2 Mono) | P1–P2 | P1-Quote | Ø Züge | Evo % / K.O. % |
|---|---:|---:|---:|---:|
| Pilze vs. Pilze | 13–20 | 39,4 % | 27,1 | 36 % / 61 % |
| Pilze vs. Pflanzen | 13–20 | 39,4 % | 26,8 | 67 % / 30 % |
| Pilze vs. Bakterien | 15–18 | 45,5 % | 22,1 | 27 % / 73 % |
| Pflanzen vs. Pilze | 11–22 | 33,3 % | 27,1 | 55 % / 36 % |
| Pflanzen vs. Pflanzen | 9–23 | 27,3 % | 28,1 | 88 % / 3 % |
| Pflanzen vs. Bakterien | 19–14 | 57,6 % | 24,6 | 24 % / 76 % |
| Bakterien vs. Pilze | 16–17 | 48,5 % | 25,5 | 15 % / 79 % |
| Bakterien vs. Pflanzen | 12–21 | 36,4 % | 26,4 | 24 % / 64 % |
| Bakterien vs. Bakterien | 15–18 | 45,5 % | 19,2 | 0 % / 100 % |

**Einordnung:** Ein *zufälliges* 18+6-Splash-Deck unterliegt einem fokussierten Mono-Deck durch den **+1-Takt-Aufpreis** deutlich (41,4 % vs. 58,2 %) — gezielte Synergie-Splashes bleiben jedoch taktisch attraktiv (z. B. Pflanzen-Splash gegen Bakterien: 57,6 %).

---

## 3. Deck-Erschöpfung (−2 HP fest) & Stall-Prävention

Die v4.0-Regel (`deck_reshuffle_penalty = 2` in `primordia_data.py`) verhindert endlose Stall-Decks und führt zu einer klaren, spannenden Ressource „Restdeck“:
- Ist das Charakterdeck leer, wird der Ablagestapel sofort neu gemischt (**−2 HP** am eigenen Hüter).
- Sind Deck *und* Ablage leer, kostet jede nicht gezogene Karte ebenfalls **−2 HP**.
- Ergebnis: **nur 2,1 % Zeitlimit-Partien** in 900 Mono-Spielen.

---

## 4. Evolutionsbedingungen — Beobachtungsliste für echte Tisch-Playtests

**Top 5 häufigste Auslösungen (in 900 Spielen):**
1. `PRM-C013` **Weide** (Pflanzen): 1.404
2. `PRM-C011` **Holunder** (Pflanzen): 1.349
3. `PRM-C025` **Lactobacillus rhamnosus** (Bakterien): 1.323
4. `PRM-C001` **Fliegenpilz** (Pilze): 1.185
5. `PRM-C029` **Akkermansia muciniphila** (Bakterien): 934

**Bottom 5 seltenste Auslösungen (auf `Primordia_Playtest_Sheet_A4.png` gezielt beobachten!):**
1. `PRM-C023` **Escherichia coli** (Bakterien): 14
2. `PRM-C016` **Rauwolfia** (Pflanzen): 37
3. `PRM-C019` **Tee** (Pflanzen): 48
4. `PRM-C020` **Mariendistel** (Pflanzen): 60
5. `PRM-C009` **Backhefe** (Pilze) & `PRM-C022` **Streptomyces griseus** (Bakterien): je 61

---

## 5. Reproduzieren
```powershell
python scripts/playtest_sim.py 100 --splash
```
