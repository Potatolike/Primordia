#!/usr/bin/env python3
"""
Primordia v6.0 — E2E-Prüfung der einheitlichen, serverlosen Web-App (website/).
Prüft:
  1. Alle Pflichtdateien & 35×2 WebP-Bilder + Regelheft-PDF existieren (keine alten R003/R004-Reste).
  2. Lokaler statischer HTTP-Server liefert überall HTTP 200 (0 fehlende Assets).
  3. Alle Pfade in website/data.js sind 100 % relativ (GitHub-Pages-kompatibel!).
  4. Keine alten /api/-Server-Aufrufe oder ../-Links in HTML/JS.
  5. Alle 30 Charakter-Codes (PRM-C001..PRM-C030) sind in website/engine.js vollständig abgebildet.
  6. Ausgewogene Syntax-Klammern in engine.js, p2p.js und app.js.
  7. Gesamtgröße von website/ bleibt mobilfreundlich (< 15 MB).
"""
from __future__ import annotations

import functools
import http.server
import json
import re
import socketserver
import sys
import threading
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "website"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        return


class QuietServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def handle_error(self, request, client_address) -> None:
        return


def check_js_delimiters(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    # Einfacher Lexer: ignoriert Strings, Template-Literale & Kommentare
    stack = []
    pairs = {")": "(", "]": "[", "}": "{"}
    i, n = 0, len(text)
    in_s = None
    in_line = False
    in_block = False
    in_regex = False
    in_rclass = False
    prev_sig = ""
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if in_line:
            if ch == "\n":
                in_line = False
        elif in_block:
            if ch == "*" and nxt == "/":
                in_block = False
                i += 1
        elif in_regex:
            if ch == "\\":
                i += 1
            elif ch == "[":
                in_rclass = True
            elif ch == "]":
                in_rclass = False
            elif ch == "/" and not in_rclass:
                in_regex = False
                prev_sig = ")"
        elif in_s:
            if ch == "\\":
                i += 1
            elif ch == in_s:
                in_s = None
                prev_sig = ")"
        else:
            if ch == "/" and nxt == "/":
                in_line = True
                i += 1
            elif ch == "/" and nxt == "*":
                in_block = True
                i += 1
            elif ch == "/" and prev_sig in ("", "(", ",", "=", ":", "[", "!", "&", "|", "?", ";", "{", "}", "return"):
                in_regex = True
                in_rclass = False
            elif ch in ("'", '"', "`"):
                in_s = ch
            elif ch in ("(", "[", "{"):
                stack.append((ch, i))
                prev_sig = ch
            elif ch in (")", "]", "}"):
                if not stack or stack[-1][0] != pairs[ch]:
                    line_no = text.count("\n", 0, i) + 1
                    raise AssertionError(f"Klammerfehler in {path.name}:{line_no} bei {ch!r}")
                stack.pop()
                prev_sig = ch
            elif not ch.isspace():
                prev_sig = ch
        i += 1
    assert not stack, f"Unclosed delimiters in {path.name}: {stack[-3:]}"


def main() -> None:
    print("=== Primordia v6.0 Web-App-Test (GitHub Pages & WebRTC-P2P) ===")

    core_files = [
        "index.html", "style.css", "data.js", "engine.js", "p2p.js", "app.js",
        "manifest.webmanifest", ".nojekyll", "downloads/primordia_rulebook.pdf",
    ]
    for rel in core_files:
        p = WEB / rel
        assert p.is_file() and (rel == ".nojekyll" or p.stat().st_size > 0), f"Fehlt: website/{rel}"

    # 1. data.js validieren (100 % relative Pfade)
    raw_data = (WEB / "data.js").read_text(encoding="utf-8")
    m = re.search(r"window\.PRIMORDIA_DATA\s*=\s*(\{.*\});", raw_data, re.S)
    assert m, "window.PRIMORDIA_DATA nicht in website/data.js gefunden!"
    data = json.loads(m.group(1))
    all_items = data["guardians"] + data["characters"] + data["resources"]
    assert len(all_items) == 35, f"Erwartete 35 Karten, fand {len(all_items)}"
    for stale in ("PRM-R003.webp", "PRM-R004.webp"):
        assert not (WEB / "cards" / stale).exists(), f"Veraltete Datei noch vorhanden: cards/{stale}"
        assert not (WEB / "thumbnails" / stale).exists(), f"Veraltete Datei noch vorhanden: thumbnails/{stale}"
    for it in all_items:
        for key in ("img", "thumb"):
            val = it[key]
            assert not val.startswith("/") and ".." not in val, f"Nicht-relativer Pfad in data.js: {it['code']}.{key}={val}"
            assert (WEB / val).is_file(), f"Bild fehlt: website/{val}"
    pdf_rel = data["meta"]["rulebookPdf"]
    assert not pdf_rel.startswith("/") and ".." not in pdf_rel and (WEB / pdf_rel).is_file()
    print("  OK data.js (35 Karten, 100 % relative WebP/PDF-Pfade, 0 Alt-Reste)")

    # 2. Keine Server-/API-Reste & gültige JS-Klammern
    for fname in ("index.html", "app.js", "engine.js", "p2p.js"):
        txt = (WEB / fname).read_text(encoding="utf-8")
        assert "/api/" not in txt, f"Unerlaubter Backend-Aufruf '/api/' in {fname}"
        assert "../" not in txt, f"Nicht-GitHub-Pages-tauglicher Pfad '../' in {fname}"
    for jsname in ("engine.js", "p2p.js", "app.js"):
        check_js_delimiters(WEB / jsname)
    print("  OK Kein Backend (/api/), keine '../'-Links & saubere JS-Syntax-Klammern")

    # 3. Vollständigkeit aller 30 Charaktere in engine.js
    eng_txt = (WEB / "engine.js").read_text(encoding="utf-8")
    for i in range(1, 31):
        code = f"PRM-C{i:03d}"
        cnt = eng_txt.count(code)
        min_expected = 2 if code == "PRM-C027" else 3  # Helicobacter hat passiven Start-Trigger + Abwurf + Evo
        assert cnt >= min_expected, f"{code} nur {cnt}× in engine.js (erwartet >= {min_expected})"
    print("  OK Alle 30 Charaktere (PRM-C001..C030) in engine.js abgebildet")

    # 4. Lokaler HTTP-Check für alle Assets
    handler = functools.partial(QuietHandler, directory=str(WEB))
    srv = QuietServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    base = f"http://127.0.0.1:{port}/"
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        urls = ["", "style.css", "data.js", "engine.js", "p2p.js", "app.js", "manifest.webmanifest", "downloads/primordia_rulebook.pdf"]
        urls += [it["img"] for it in all_items] + [it["thumb"] for it in all_items]
        for rel in urls:
            with urllib.request.urlopen(base + rel, timeout=5) as resp:
                assert resp.status == 200, f"HTTP {resp.status} für {rel}"
        print(f"  OK Statischer HTTP-Server: {len(urls)}/{len(urls)} Dateien -> HTTP 200")
    finally:
        srv.shutdown()
        srv.server_close()

    # 5. Accessibility & Card-Inspector-Checks
    html_txt = (WEB / "index.html").read_text(encoding="utf-8")
    css_txt = (WEB / "style.css").read_text(encoding="utf-8")
    app_txt = (WEB / "app.js").read_text(encoding="utf-8")
    for tok in ('aria-modal="true"', 'id="btn-toggle-font"', 'id="btn-open-help"', 'id="help-modal"', 'id="opp-last-turn"'):
        assert tok in html_txt, f"A11y-Element fehlt in index.html: {tok}"
    for tok in (":focus-visible", "body.large-text", "prefers-reduced-motion", ".card-zoom-btn"):
        assert tok in css_txt, f"A11y-Regel fehlt in style.css: {tok}"
    for tok in ('addEventListener("contextmenu"', 'addEventListener("pointerdown"', "resolveCardContext", "hashchange", "host_ready", "Verdrängung −"):
        assert tok in app_txt, f"Feature fehlt in app.js: {tok}"
    assert "gainRes(" in eng_txt and "firstActDiscountUsed" in eng_txt, "gainRes / firstActDiscountUsed fehlt in engine.js"
    for tok in ("p1StartingTakt", "shieldCards", "evolved", "replaceUid"):
        assert tok in eng_txt, f"v6.0-Token fehlt in engine.js: {tok}"
    for tok in ("tapped", "stat-shield", "Ersetzen"):
        assert tok in app_txt, f"v6.0-Token fehlt in app.js: {tok}"
    p2p_txt = (WEB / "p2p.js").read_text(encoding="utf-8")
    for tok in ('dc.readyState === "open"', "PRM[012]-", "onconnectionstatechange"):
        assert tok in p2p_txt, f"P2P-Fix fehlt in p2p.js: {tok}"
    print("  OK Accessibility, Card-Inspector & Multiplayer-Checks (Lokal 2P & WebRTC-P2P)")

    # 6. Gesamtgröße prüfen
    total_mb = sum(p.stat().st_size for p in WEB.rglob("*") if p.is_file()) / (1024 * 1024)
    print(f"  OK Gesamtgröße website/: {total_mb:.2f} MB (Ziel < 15 MB)")
    assert total_mb < 15.0, f"website/ zu groß: {total_mb:.2f} MB"
    print("=== ALLE WEB-APP-TESTS BESTANDEN ===")


if __name__ == "__main__":
    main()
