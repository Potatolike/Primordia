# Primordia v4.0 — Produktions-, Druck- & Launch-Leitfaden

Alles, was du brauchst, um Primordia von digitalen Dateien in ein echtes, verkaufsfähiges Kartenspiel zu überführen.

---

## 1. Stückliste (Bill of Materials — BOM)

### A. Komplettes Spiel-Grundset (für 2 Spieler sofort spielbar)
- 30 Charakterkarten (63 × 88 mm, 300–330 gsm Blackcore, Satin/Leinen-Lack) — für 2 volle Decks inkl. Auswahl: 60–90 Karten
- 3 Hüterkarten (63 × 88 mm, weißer Rand)
- 60 Ressourcenkarten (2× 30) + 20 Evolutionskarten (2× 10)
- 48 Marker-Tokens (2–3 mm Graupappe, gestanzt oder A4-Selbstschnitt aus `druck/heimdruck/Primordia_Tokens_A4.png`)
- 1 Regelheft A5 (8 Seiten, 135–170 gsm Bilderdruck, Rückendrahtheftung) — `druck/heimdruck/primordia_rulebook.pdf`
- 2 Schnellreferenz-Karten (`druck/heimdruck/referenz/player_ref_{front,back}.png`)
- Optional: 2× A3-Spielmatte (`druck/heimdruck/Primordia_Playmat_A3.png`)

### B. Booster- & Display-Produkt
- **Booster Pack:** 10 Karten in recycelbarem Kraftpapier-Wrapper (`druck/druckerei/verpackung/booster_wrapper_{front,back}.png`) — Collation: `karten/daten/booster_collation/packs_{20,24,40}.json`
- **24er-Display-Box:** Faltschachtel 600 × 400 mm flach (`druck/druckerei/verpackung/booster_box_flat.png`)

---

## 2. Drei Produktions-Stufen (Vergleich & Kalkulation)

| Stufe | Auflage | Lieferanten (Beispiele) | Gesch. Stückkosten (Booster / Display) | Einsatz |
|---|---|---|---:|---|
| **1. Home / Playtest** | 1–5 Sets | Eigener Farbdrucker / Copyshop (`druck/heimdruck/`) | ~€0,12 / Karte · ~€12–18 / 2-Spieler-Kit | Tisch-Playtests, Freunde |
| **2. Kleinserie / POD** | 25–250 Displays | MakePlayingCards (MPC), PrinterStudio, Spielmaterial.de, Game Crafter (`druck/druckerei/`) | ~€0,65–0,95 / Booster · ~€16–22 / Display | Erster Testverkauf, Conventions, Kickstarter-Prototyp |
| **3. Offset-Massenproduktion** | 1.000+ Displays | Ludo Fact (DE), Cartamundi (BE/EU), PrintNinja, LongPack | ~€0,28–0,42 / Booster · ~€7,50–10,50 / Display (zzgl. Fracht/Zoll/Tooling) | Handel, Online-Shop, großer Launch |

### Preis-, Margen- & Break-Even-Rechnung (Beispiel Kleinserie 100 Displays)
- **UVP Booster (10 Karten):** €1,99 (brutto inkl. 19 % MwSt = €1,67 netto)
- **UVP 24er-Display (240 Karten):** €39,99 (brutto = €33,61 netto)
- **Herstellungskosten/Display (Stufe 2, geschätzt):** €18,00 netto
- **Rohgewinn Direktverkauf/Display:** **~€15,61 netto** (≈ 46 % Bruttomarge vor Versand/Marketing)
- **Fixkosten vor Start (GS1-EAN, Muster, GPSR/LUCID, Website, Playtests):** ca. €600–€1.200
- **Break-Even (Direktverkauf):** ca. **40–75 Displays** (bei Offset 1.000 St. sinkt der Break-Even pro Einheit drastisch, aber Kapitalbedarf liegt bei ca. €9.000–€12.000).

> **Wichtige Empfehlung:** Erst **vor** einer Offset-Auflage die **21 verbleibenden Illustrationen** (`docs/ART_PROMPTS_TOMORROW.md`) neu generieren bzw. von einem Illustrator verfeinern lassen und 30+ echte Tisch-Partien (`Primordia_Playtest_Sheet_A4.png`) auswerten!

---

## 3. Druckerei-Anfragevorlagen (Copy-Paste)

### Deutsch (z. B. Ludo Fact, Spielmaterial.de, deutsche Offset-Druckereien)
```text
Betreff: Angebotsanfrage Kartenspiel „Primordia“ — Booster & 24er-Display (100 / 500 / 1.000 St.)

Hallo Druckerei-Team,

wir planen die Produktion unseres strategischen Kartenspiels „Primordia“ (v4.0) und bitten um ein unverbindliches Angebot für 100, 500 und 1.000 Display-Boxen:

- Kartenformat: 63 × 88 mm (Pokergröße) + 3 mm Beschnitt (69 × 94 mm = 816 × 1112 px @ 300 dpi, CMYK-TIFF)
- Material: 300–330 g/m² Blackcore-Spielkartenkarton, Leinen- oder Satin-Lack
- Grundset: 37 unterschiedliche Motive (30 Charaktere, 3 Hüter, 4 Ressourcen/EK), 3 Rückseiten-Motive
- Konfektionierung: Booster à 10 Karten im recycelbaren Papier-Wrapper (gemäß Collation-CSV/JSON), 24 Booster pro Faltschachtel-Display
- Beilage (optional): A5-Regelheft (8 Seiten, Rückendrahtheftung, 150 g/m² matt)

Bitte teilen Sie uns Stückpreise, Drucknebenkosten/Stanzwerkzeuge, Musterkosten, Lieferzeiten sowie Ihre Dateivorgaben (ICC-Profil) mit.

Vielen Dank & beste Grüße
[Dein Name / Kontakt]
```

### English (z. B. MakePlayingCards, Cartamundi, PrintNinja, LongPack)
```text
Subject: Quote Request — Custom TCG "Primordia" (10-Card Boosters & 24-Pack Displays)

Hello Sales Team,

We are preparing to print our original botanical strategy card game "Primordia" (v4.0) and would like a quote for 100, 500, and 1,000 display boxes:

- Card size: 63 × 88 mm (Poker size) with 3 mm bleed (69 × 94 mm @ 300 dpi, CMYK TIFFs ready)
- Cardstock: 300–330 gsm black-core, satin/linen varnish
- Unique faces: 37 (30 Characters, 3 Guardians, 4 Resources/EK) + 3 card backs
- Packaging: 10-card boosters in recyclable paper/kraft wrappers (collation JSON/CSV provided), packed 24 boosters per retail display box
- Optional insert: 8-page A5 saddle-stitched rulebook (150 gsm matte)

Please include unit pricing, setup/die-cut fees, physical proof cost, estimated lead time, shipping to Germany (DDP/DAP), and required ICC color profile.

Best regards,
[Your Name / Contact]
```

---

## 4. Rechtliches & Compliance (DE / EU-Checkliste)

> *Hinweis: Keine Rechtsberatung — vor gewerblichem Verkauf kurz durch Fachanwalt / Steuerberater prüfen lassen.*

- **Altersempfehlung „Ab 12 Jahren“ & EN-71:** Primordia ist bewusst ab 12 Jahren positioniert (thematische Wirkstoffe/Gifte & taktische Tiefe). Spiele für 14+ unterliegen nicht der EU-SpielzeugRichtlinie; für **12–13-Jährige** ist eine Konformitätsprüfung nach **EN-71-1/2/3** (mechanische Sicherheit, Entflammbarkeit, Schadstoffe/Farben) sehr ratsam bzw. vom Handel häufig gefordert.
- **EU-GPSR (Produktsicherheitsverordnung, seit Dez. 2024):** Auf Produkt/Display-Box und im Online-Shop müssen Name, Postanschrift und elektronische Kontaktadresse des Verantwortlichen in der EU stehen (Platzhalter `[GPSR-Kontakt vor Druck ergänzen]` auf `booster_box_flat.png` ersetzen!).
- **VerpackG / LUCID (Deutschland):** Vor dem ersten Inverkehrbringen von Verpackungen (Booster-Wrapper, Display-Box, Versandkarton) Registrierung im **LUCID-Register** (ZSVR) und Beteiligung an einem dualen System (Lizenzierung).
- **GS1 EAN-13 Barcode:** Für den Handel eigene GTIN/EAN-13 bei **GS1 Germany** beantragen (Platzhalter auf `booster_box_flat.png` vor Druck ersetzen!).
- **Urheberrecht & KI-Illustrationen:** Dokumentiere alle Prompts, Tools und Lizenzen. Reine KI-Bilder haben in Deutschland/EU/USA oft eingeschränkten Urheberrechtsschutz; echte menschliche Überarbeitung, eigenes Layout, Typografie, Marke („PRIMORDIA“ ggf. DPMA-Markenrecherche!) und Regelwerk sind schutzfähig.
- **Gewerbe & Impressum:** Vor Verkauf Gewerbeanmeldung, USt-Regelung (Kleinunternehmer § 19 UStG prüfen), Impressum & DSGVO-konforme Datenschutzerklärung auf der Website.
- **Dextrous-Sicherheit:** Das im früheren Chat genutzte Passwort umgehend ändern!

---

## 5. 12-Wochen-Roadmap bis zum Launch

| Wochen | Meilenstein |
|---|---|
| **1–2** | Restliche 21 Illustrationen (`docs/ART_PROMPTS_TOMORROW.md`) erstellen & in `build_all.py` rendern |
| **3–4** | 2 Home-Playtest-Sets drucken (`druck/heimdruck/`), 20–30 echte Tisch-Partien + Protokollbogen auswerten |
| **5** | Letzte Text-/Balancing-Feinschliffe in `primordia_data.py`, `build_all.py` & `playtest_sim.py` laufen lassen |
| **6** | POD-Andruckmuster bestellen (MakePlayingCards / Spielmaterial.de) & Farbabnahme prüfen |
| **7–8** | Rechtliches erledigen: Gewerbe, LUCID, GS1-EAN, GPSR-Adresse auf Display-Box, DPMA-Markencheck |
| **9** | Einheitliche Web-App (`website/`) auf **GitHub Pages** veröffentlichen (inkl. WebRTC-P2P, siehe `docs/GITHUB_PAGES_AND_P2P.md`) |
| **10–11** | Vorbesteller-Phase / Community-Testspiele / lokale Spieleläden ansprechen |
| **12** | Kleinserie / Crowdfunding-Start & Versand! |
