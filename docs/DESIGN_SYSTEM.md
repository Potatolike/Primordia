# Primordia v4.0 — Design-System (Dextrous-Botanik-Stil)

Alle visuellen Bestandteile (Karten, Regelheft, Referenzkarte, Marker, Spielmatte, Binder, Verpackung, Website und Decksimulator) nutzen verbindlich dieses Design-System.

---

## 1. Rahmen-Logik (identisch vorne & hinten!)

| Kartentyp | Außenrand | Farbe (Hex / RGB) | Rückseite |
|---|---|---|---|
| **Charakter** | 18 px, abgerundet | `#000000` / `(0, 0, 0)` | `Character_Cardback.png` (Schwarz) |
| **Hüter** | 18 px, abgerundet | `#FFFFFF` / `(255, 255, 255)` | `Guardian_Cardback.png` (Weiß) |
| **Ressource & EK** | 18 px, abgerundet | `#596918` / `(89, 105, 24)` | `Resource_Cardback.png` (Oliv) |

---

## 2. Farbpalette

| Token | Hex | RGB / RGBA | Verwendung |
|---|---|---|---|
| `OLIVE` | `#596918` | `(89, 105, 24)` | Primärfarbe, Ressourcen-Rahmen, Icon-Ringe |
| `OLIVE_GLASS` | — | `(89, 105, 24, 214)` | Halbtransparente Fähigkeitszonen über Fraktionshintergrund |
| `OLIVE_DARK` | `#2E370D` | `(46, 55, 13)` | Kontrastreicher dunkler Olivton, Flavour-Balken, Header |
| `PARCHMENT` | `#F6F2E8` | `(246, 242, 232)` | Warmer Papierhintergrund (Regelheft, Website, Simulator, Binder) |
| `WHITE` | `#FFFFFF` | `(255, 255, 255)` | Namensbanner (rechts abgerundete Pill-Form), Kartenrand Hüter |
| `CYAN` | `#218EC8` | `(33, 142, 200)` | Soforteffekt-Reiter, Banner-Schimmer, Evo-Akzente, Ziel-Markierung |
| `CRIMSON` | `#C1020C` | `(193, 2, 12)` | HP-Herz (Charaktere & Hüter) |
| `GOLD` | `#D4A634` | `(212, 166, 52)` | Evolutions-Stern, Rare-Markierung, Trennlinien |
| `INK` | `#1F241B` | `(31, 36, 27)` | Fließtext auf hellem Grund |
| `MUTED` | `#5E6456` | `(94, 100, 86)` | Wissenschaftliche Namen, Nebentexte |

Fraktions-Akzente (nur sekundär — z. B. für Badges, Spielmatte, Filter, Tabs):
- **Pilze (MP):** `#7A4E2D` / hell `#C68B59`
- **Pflanzen (WP):** `#2D6E35` / hell `#6BB46F`
- **Bakterien (ATP):** `#1C5C9E` / hell `#60A9E8`
- **Evolution (EK):** `#218EC8` / Gold `#D4A634`

---

## 3. Typografie

- **Display / Namen / Überschriften / Flavour:** `Cambria` (`cambria.ttc` / `cambriab.ttf` / `cambriai.ttf` — wie in Dextrous!).
- **Regeltexte / Zahlen / UI-Werte:** `Noto Sans` (`NotoSans-Regular.ttf` / `NotoSans-Bold.ttf` — gestochen scharf auch bei 6,5 pt).
- **Verboten in Pillow-Grafiken:** Rohe Unicode-Emojis! Alle Symbole (Herz, Blitz, Stern, Raute, Krone, Sporen, Schild, Infektion, Lähmung) werden als saubere Vektorformen in `scripts/design_tokens.py` gezeichnet.

---

## 4. Art-Style-Bibel (für alle 30 Charakter-Illustrationen + `evolutions.png`)

- **Referenzstil:** Ernst Haeckels botanisch-mikroskopische Naturkunst kombiniert mit feinen, klaren Linien einer Studio-Ghibli-/Anime-Illustration.
- **Farbwelt:** Helle, organische, erdnahe Töne (Oliv, Moosgrün, Ocker, warmes Creme, Terrakotta, Bernstein) mit **dezenter Biolumineszenz** (sanfte türkis-/goldgrüne Lichtpunkte bei Pilzen und Bakterien).
- **Bildaufbau:** Klar erkennbarer Organismus im Zentrum (sofort unterscheidbar, nicht abstrakt/verwaschen!), ausgewogener, leicht illustrierter Hintergrund.
- **Strikte Ausschlüsse:** Keine Fotos, keine Rasterelektronenmikroskop-Schwarzweißbilder, keine Rahmen, keine Texte, keine Beschriftungen, keine Wasserzeichen, keine Signaturen.

---

## 5. Karten-Geometrie (63 × 88 mm @ 300 dpi)

- **Nettoformat:** `744 × 1040 px`
- **Bruttoformat (+3 mm gespiegelter Beschnitt):** `816 × 1112 px` (`36 px` je Seite)
- **Website-Thumbnail:** `320 × 448 px`
- **Mindest-Schriftgröße:** Spielwerte & Fähigkeiten ≥ 20 px (~4,8 mm? Nein: 20 px @ 300 dpi ≈ 4,8 pt? Wait — 24 px ≈ 5,8 pt, **26 px ≈ 6,2 pt**, Flavour ≥ 21 px ≈ 5 pt? Bei 300 dpi: `1 pt = 4,167 px`! Daher: **Body 24–27 px (5,8–6,5 pt)**, **Flavour 20–22 px (4,8–5,3 pt)**, **Kosten/HP 44–50 px**!)
