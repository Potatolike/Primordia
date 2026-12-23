# GitHub Pages veröffentlichen & WebRTC-P2P erklärt

Primordia v4.0 läuft zu **100 % in JavaScript im Browser** — ganz ohne eigenen Python-Backend-Server.  
Damit kannst du die komplette App (Landingpage, KI, Lokal, Deckbuilder, Booster/Sealed, Galerie & Online-P2P) kostenlos über **GitHub Pages** veröffentlichen!

---

## Teil 1: Wie funktioniert die direkte P2P-Verbindung (WebRTC)?

Normalerweise schicken Spiele jeden Zug über einen eigenen Server. **WebRTC (Web Real-Time Communication)** baut stattdessen eine **direkte, verschlüsselte Verbindung von Browser zu Browser** auf.

Damit zwei Geräte sich überhaupt im Internet finden können, braucht es nur ein einziges Mal einen kurzen **Handshake** (ohne eigenen Server):

1. **STUN (Adressbuch):** Beim Erstellen der Einladung fragen beide Browser kurz kostenlose öffentliche STUN-Server (`stun.l.google.com`, `stun.cloudflare.com`), unter welcher öffentlichen IP/Port-Kombination sie erreichbar sind. *Spieldaten laufen dabei nie über STUN!*
2. **Einladungs-Code (Offer):** Der **Host** tippt in Primordia auf **„1. Einladung erstellen“**. Sein Browser verpackt die Verbindungsdaten komprimiert in einen kompakten Link/Code (`PRM1-...`), den du per WhatsApp, Signal, Discord oder AirDrop teilst.
3. **Antwort-Code (Answer):** Der **Gast** öffnet den Link (oder fügt den Code ein), tippt auf **„2. Antwort-Code erzeugen“** und schickt den Antwort-Code (`PRM2-...`) zurück.
4. **Direkter Datenkanal:** Sobald der Host die Antwort einfügt und auf **„3. Verbindung starten“** tippt, öffnet sich ein verschlüsselter **`RTCDataChannel`** direkt zwischen beiden Geräten.
   - Der **Host** führt die Spielregeln (`engine.js`) aus und sendet jedem Spieler **nur seine eigene Hand** — so bleibt die Gegnerhand fair geheim!
   - Nach dem Start der Partie brauchst du keine weiteren Codes mehr (auch nicht für eine **Revanche**).

### Tipps für Handy & WLAN
- Im **gleichen WLAN** oder zwischen zwei **normalen Heim-WLANs** klappt WebRTC fast immer sofort.
- Bei **strengen Firmen-/Uni-Netzwerken oder bestimmten Mobilfunk-NATs** kann eine Direktverbindung blockiert werden — wechselt in diesem Fall beide ins normale WLAN (oder nutzt „Lokal Pass & Play“ an einem Gerät).

---

## Teil 2: In 3 Minuten auf GitHub Pages veröffentlichen

Das Repository bringt bereits die fertige Workflow-Datei [`.github/workflows/deploy-pages.yml`](../.github/workflows/deploy-pages.yml) und `website/.nojekyll` mit. Alle Pfade in `website/` sind **100 % relativ** — GitHub-Pages-Unterpfade wie `https://<dein-name>.github.io/Primordia/` funktionieren direkt ohne Anpassung!

1. **Repository bei GitHub anlegen** und das Projekt hochladen:
   ```powershell
   git init
   git add .
   git commit -m "Primordia v4.0 — Pure-JS Web-App & WebRTC P2P"
   git branch -M main
   git remote add origin https://github.com/<DEIN-NAME>/<DEIN-REPO>.git
   git push -u origin main
   ```
   *(Hinweis: `.venv/` ist über `.gitignore` automatisch ausgeschlossen!)*
2. Auf GitHub im Repository öffnen: **Settings → Pages**.
3. Bei **Build and deployment → Source** auswählen: **`GitHub Actions`**.
4. Fertig! Nach ca. 30–60 Sekunden erscheint deine fertige App unter `https://<DEIN-NAME>.github.io/<DEIN-REPO>/` — auf PC und Handy direkt spielbar (inkl. „Zum Startbildschirm hinzufügen“).

---

## Teil 3: Lokal auf dem PC testen

Für WebRTC braucht der Browser `http://localhost` / `http://127.0.0.1` oder `https://` (nicht `file://`).  
Starte einfach per Doppelklick **`start_website.bat`** — es öffnet einen winzigen lokalen Dateiserver für `website/` unter **`http://127.0.0.1:8000`** (kein Backend, nur HTML/JS/Bilder).
