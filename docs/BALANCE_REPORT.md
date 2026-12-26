# Primordia v6.0 — Balance-Bericht (Playtest-Turnier)

Automatisiert erhoben mit `scripts/playtest_sim.py 100 --splash` gegen `primordia_data.py` v6.0 (**Core-Engine-Overhaul, 3-Zonen-Ressourcenkarte, Fair-Start, Marker-Diät & Bleib-auf-Feld-Evolution**):
- **Fair-Start:** P1 startet mit **1 Takt**, P2 mit **2 Takten** (`1/2 MP`, `2/4 WP`, `3/6 ATP`) — senkt die Startspieler-Quote von `59,6 %` auf **`51,2 %`**!
- **Bleib-auf-Feld-Evolution (`0 Takt`, `1×`/Charakter):** Charaktere bleiben nach der Evolution auf dem Feld (1 EK sichtbar darunter). Im Vergleichstest brach eine `1-Takt`-Kostenpflicht den Evolutionssieg auf `0,2 %` ein (und selbst bei `7 EK / 4 G` wurde die Hüter-Entwicklung eine Falle: `42,5–47,5 %`). Mit `0 Takt` (`1×`/Exemplar) bleiben **Evo (`35,6 %`) und K.O. (`64,4 %`)** lebendig und **alle 3 Hüter-Evos klar positiv (`53,3 / 60,6 / 56,1 %`)**!
- **Direktangriff & Verdrängungs-Cap 1:** Leeres Gegnerfeld erlaubt direkte Treffer auf den gegnerischen Hüter (**Ø 2,29 Direktangriffe/Partie**); Verdrängung ist auf **max. 1 HP/Zug** gedeckelt.
- **Marker-Diät:** Alle unsichtbaren Einmal-Schilde und Temp-HP ersetzt durch physisch unterlegte **Schildkarten** (max. 2); Lähmung = **90° Tappen**; alle „Gedächtnis“-Evolutionen (*Reishi*, *Rauwolfia*, *Mariendistel*, *Akkermansia*, *Helicobacter*) durch sofort sichtbare Feldzustände ersetzt.
- **Splash-Anti-Ramp (`gain_res`):** Fremdkarten erzeugen keine Ressourcen (`+MP / +WP / +ATP` nur für die eigene Fraktion) — stoppt den `Backhefe + Tee + Lactobacillus`-Exploit (`72,8 %` → **`44,2 %`** gegen optimiertes Mono-Pilze!).
- **Feinabstimmung:** Paulina **24 HP** (exklusiver `−1 MP`-Rabatt nach Entwicklung), Bettina **23 HP** (`Chinarinde` `3 WP`), Staphylus **19 HP**.

---

## 1. Entwicklung v5.1 → v6.0

| Kennzahl | v5.1 | **v6.0 (final)** |
|---|---:|---:|
| **Grundset-Karten** | 37 | **35** (1× 3-Zonen-Ressource!) |
| **Ø Spieldauer** | 17,3 Züge | **12,7 Züge** |
| **Startspieler (P1 / P2)** | 59,6 / 40,4 % | **51,2 / 48,8 %** |
| **Zeitlimit / Draws** | 0,0 % | **0,0 %** |
| **Pilze / Pflanzen / Bakterien** | 52,3 / 47,7 / 50,0 % | **50,7 / 51,7 / 47,7 %** |
| **Siegart (Evo / K.O.)** | 52,9 / 47,1 % | **35,6 / 64,4 %** |
| **Hüter-Evo A/B (Pil / Pfl / Bak)** | 55,8 / 60,8 / 60,8 % | **53,3 / 60,6 / 56,1 %** |
| **Schwächste Evo (900 Sp.)** | `S. griseus` 81× | **`Mutterkorn` 54×** |

---

## 2. 900 Mono-Fraktions-Partien (100 / Paarung)

- **Ø Züge:** **12,7** · **Startspieler:** P1 **51,2 %** / P2 **48,8 %**
- **Siegart:** Evo 320 (**35,6 %**) · K.O. 580 (**64,4 %**) · Zeitlimit 0 (**0,0 %**)
- **Events / Spiel:** Sporen-Pops **1,81** · Char-Evos **11,29** · Hüter-Evos **1,15** · Verdräng.-Sch. **9,69** · Direktangriffe **2,29**

| Fraktion | Siegrate | Siege / Spiele |
|---|---:|---:|
| **Pilze** | **50,7 %** | 304 / 600 |
| **Pflanzen** | **51,7 %** | 310 / 600 |
| **Bakterien** | **47,7 %** | 286 / 600 |

| Paarung (P1 vs. P2) | P1–P2 | P1-Quote | Ø Züge | Evo % / K.O. % |
|---|---:|---:|---:|---:|
| Pilze vs. Pilze | 53–47 | 53,0 % | 13,3 | 15 % / 85 % |
| Pilze vs. Pflanzen | 65–35 | 65,0 % | 13,7 | 42 % / 58 % |
| Pilze vs. Bakterien | 39–61 | 39,0 % | 11,8 | 18 % / 82 % |
| Pflanzen vs. Pilze | 46–54 | 46,0 % | 13,1 | 40 % / 60 % |
| Pflanzen vs. Pflanzen | 58–42 | 58,0 % | 13,0 | 85 % / 15 % |
| Pflanzen vs. Bakterien | 70–30 | 70,0 % | 12,7 | 43 % / 57 % |
| Bakterien vs. Pilze | 54–46 | 54,0 % | 11,8 | 24 % / 76 % |
| Bakterien vs. Pflanzen | 41–59 | 41,0 % | 13,8 | 47 % / 53 % |
| Bakterien vs. Bakterien | 35–65 | 35,0 % | 11,2 | 6 % / 94 % |

---

## 3. Sonder-Tests (Hüter-Evo A/B, Splash & Triple-Ramp)

- **Hüter-Evo A/B (180 Partien / Fraktion, mit vs. ohne Hüter-Evo):**
  - **Pilze (`Paulina`):** **53,3 %** · **Pflanzen (`Bettina`):** **60,6 %** · **Bakterien (`Staphylus`):** **56,1 %**
- **297 zufällige Splash-Partien (P1 18+6 vs. P2 Mono):**
  - Ø **13,3 Züge** · P1 Splash **39,1 %** vs. P2 Mono **60,9 %** · Evo **30,0 %** / K.O. **70,0 %** · Zeitlimit **0,0 %**
  - Pilze **43,9 %** · Pflanzen **50,5 %** · Bakterien **55,6 %**
- **Triple-Ramp-Stresstest (`Pilze + 3× Tee + 3× Lactobacillus` vs. optimiertes Mono-Pilze, 120 Spiele):**
  - Mit Cross-Faction-Ramp: `72,8 %` *(Exploit!)* → Mit Anti-Ramp-Regel (`gain_res` nur eigene Fraktion): **`44,2 %`** *(behoben!)*

---

## 4. Alle 30 Evolutionsbedingungen (Auslösungen in 900 Spielen)

Spanne: **54× bis 757×** — alle 30 Karten lösen zuverlässig aus (0 tote Karten)!
- **Top 5:** `Lactobacillus rhamnosus` (**757**), `Mariendistel` (**721**), `Weide` (**666**), `Fliegenpilz` (**600**), `Holunder` (**550**)
- **Bottom 5:** `Mutterkorn` (**54**), `Akkermansia muciniphila` (**82**), `Escherichia coli` (**92**), `Chinarinde` (**99**), `Mycobacterium tuberculosis` (**100**)

## Reproduzieren
```powershell
.\.venv\Scripts\python.exe scripts\playtest_sim.py 100 --splash
```
