# Primordia v5.1 — Balance-Bericht (Playtest-Turnier)

Automatisiert erhoben mit `scripts/playtest_sim.py 100 --splash` gegen `primordia_data.py` v5.1 (**Paulina-Exklusiv-Rabatt nach Entwicklung, 3-HP-Tempo & fairer Splash-Ramp**):
- **Exklusiver Paulina-Rabatt (nur nach Entwicklung!):** Erst nach der Hüter-Entwicklung (`Sporenwolke`) reduziert **Paulina Agarim** die Kosten der ersten Charakter-Fähigkeit pro Zug um **`−1 MP`** (mind. 0). **Bettina** und **Staphylus** behalten ihre eigenen klaren Rollen — **keine** Kostenreduktionen dort!
- **Fairer Cross-Faction-Ramp (`gain_res`):** Fremdkarten-Ressourcengewinne werden im Einheits-Takt umgerechnet (`1 MP = 2 WP = 3 ATP` — kein `+3 MP`-Exploit durch *Lactobacillus* / *Tee* mehr!).
- **Knackigeres Removal:** 12 Motoren-/Glaskanonen-Karten (4 je Fraktion) auf **3 HP** gesenkt; Tanks bleiben bei **4–5 HP**.
- **Wichtige Werte:** Paulina **25 HP** / Bettina **22 HP** (entw. `Wurzelgeflecht` +2 Sch.) / Staphylus **18 HP** · `Fliegenpilz 2 MP`, `Zauberpilz 3 MP`, `Mutterkorn 2 MP`, `Purpur-Sonnenhut 3 WP` · Verdrängungs-Cap **2 HP/Zug** (mit Simulator-Button-Vorschau) · Deck-Erschöpfung **−2 HP fest**.

---

## 1. Vergleich v4.0 → v5.0 → v5.1 (final)

| Kennzahl | v4.0 | v5.0 | **v5.1 (final)** |
|---|---:|---:|---:|
| **Ø Spieldauer** | 24,4 Züge | 16,2 Züge | **17,3 Züge** |
| **Zeitlimit / Draws** | 2,1 % | 0,0 % | **0,0 %** |
| **Pilze / Pflanzen / Bakterien** | 50,0 / 50,2 / 49,8 % | 51,3 / 48,8 / 49,8 % | **52,3 / 47,7 / 50,0 %** |
| **Siegart (Evo / K.O.)** | 49,0 / 48,9 % | 56,7 / 43,3 % | **52,9 / 47,1 %** |
| **Hüter-Evo A/B (Bettina)** | — | 44,2 % *(gesamt 50,0 %)* | **60,8 %** *(gesamt 59,2 %!)* |
| **Schwächste Evo (900 Sp.)** | `E. coli` 14× | `E. coli` 94× | **`S. griseus` 81×** |

---

## 2. 900 Mono-Fraktions-Partien (100 / Paarung)

- **Ø Züge:** **17,3** · **Startspieler:** P1 **59,6 %** / P2 **40,4 %**
- **Siegart:** Evo 476 (**52,9 %**) · K.O. 424 (**47,1 %**) · Zeitlimit 0 (**0,0 %**)
- **Events / Spiel:** Sporen-Pops **1,43** · Char-Evos **14,24** · Hüter-Evos **1,40** · Verdrängung **18,32**
- **Gegenprobe (2. unabhängiger 900er-Seed):** Pilze **50,0 %** · Pflanzen **49,8 %** · Bakterien **50,2 %** · Ø **17,1 Züge** · Evo **54,1 %** / K.O. **45,9 %**

| Fraktion | Siegrate | Siege / Spiele |
|---|---:|---:|
| **Pilze** | **52,3 %** | 314 / 600 |
| **Pflanzen** | **47,7 %** | 286 / 600 |
| **Bakterien** | **50,0 %** | 300 / 600 |

| Paarung (P1 vs. P2) | P1–P2 | P1-Quote | Ø Züge | Evo % / K.O. % |
|---|---:|---:|---:|---:|
| Pilze vs. Pilze | 58–42 | 58,0 % | 19,4 | 45 % / 55 % |
| Pilze vs. Pflanzen | 69–31 | 69,0 % | 17,8 | 75 % / 25 % |
| Pilze vs. Bakterien | 53–47 | 53,0 % | 17,2 | 30 % / 70 % |
| Pflanzen vs. Pilze | 50–50 | 50,0 % | 16,2 | 72 % / 28 % |
| Pflanzen vs. Pflanzen | 66–34 | 66,0 % | 16,0 | 99 % / 1 % |
| Pflanzen vs. Bakterien | 63–37 | 63,0 % | 17,3 | 58 % / 42 % |
| Bakterien vs. Pilze | 58–42 | 58,0 % | 17,5 | 37 % / 63 % |
| Bakterien vs. Pflanzen | 58–42 | 58,0 % | 18,7 | 55 % / 45 % |
| Bakterien vs. Bakterien | 61–39 | 61,0 % | 15,6 | 5 % / 95 % |

---

## 3. Sonder-Tests (Hüter-Evo A/B & Splash)

- **360 gespiegelte Hüter-Evo A/B-Partien (mit vs. ohne Hüter-Evo):**
  - **Gesamt:** **59,2 %** (213/360) — Hüter entwickeln lohnt sich jetzt für **alle 3 Fraktionen** stark!
  - **Pilze (`Paulina`):** **55,8 %** (67/120) · **Pflanzen (`Bettina`):** **60,8 %** (73/120) · **Bakterien (`Staphylus`):** **60,8 %** (73/120)
- **297 zufällige Splash-Partien (P1 18+6 vs. P2 Mono):**
  - Ø **17,9 Züge** · P1 Splash **44,4 %** vs. P2 Mono **55,6 %** · Evo **48,8 %** / K.O. **51,2 %** · Zeitlimit **0,0 %**
  - Pilze **45,5 %** (90/198) · Pflanzen **47,5 %** (94/198) · Bakterien **57,1 %** (113/198)

---

## 4. Alle 30 Evolutionsbedingungen (Auslösungen in 900 Spielen)

Spanne: **81× bis 1.021×** — alle 30 Karten lösen zuverlässig aus!
- **Top 5:** `Lactobacillus rhamnosus` (**1.021**), `Chinarinde` (**981**), `Fliegenpilz` (**868**), `Mariendistel` (**776**), `Rauwolfia` (**735**)
- **Bottom 5:** `Streptomyces griseus` (**81**), `Shiitake` (**94**), `Mutterkorn` (**102**), `Escherichia coli` (**105**), `Mycobacterium tuberculosis` (**122**)

## Reproduzieren
```powershell
.\.venv\Scripts\python.exe scripts\playtest_sim.py 100 --splash
```
