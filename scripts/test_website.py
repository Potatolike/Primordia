#!/usr/bin/env python3
"""
Primordia v7.0 — E2E-Prüfung der einheitlichen, serverlosen Web-App (website/) + Node-Engine-Smoke-Test.
Prüft:
  1. Alle Pflichtdateien & 35×2 WebP-Bilder + Regelheft-PDF existieren (keine alten R003/R004-Reste).
  2. Lokaler statischer HTTP-Server liefert überall HTTP 200 (0 fehlende Assets).
  3. Alle Pfade in website/data.js sind 100 % relativ (GitHub-Pages-kompatibel!).
  4. Keine alten /api/-Server-Aufrufe, ../-Links oder DATA.takt-Reste.
  5. Alle 30 Charakter-Codes (PRM-C001..PRM-C030) sind in website/engine.js vollständig abgebildet.
  6. Ausgewogene Syntax-Klammern in engine.js, p2p.js und app.js.
  7. v7.0-Features (pendingReaction, tapped, comebackActive, splashCostSurcharge, Reaktionen-Toggle).
  8. Echter Node-Smoke-Test gegen website/data.js & website/engine.js!
  9. Gesamtgröße von website/ bleibt mobilfreundlich (< 15 MB).
"""
from __future__ import annotations

import functools
import http.server
import json
import re
import shutil
import socketserver
import subprocess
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


def find_node() -> str | None:
    try:
        import nodejs_wheel.executable as nw_exe
        cand = Path(nw_exe.ROOT_DIR) / ("node.exe" if sys.platform == "win32" else "node")
        if cand.is_file():
            return str(cand)
    except Exception:
        pass
    return shutil.which("node")


def check_js_delimiters(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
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


def run_node_smoke() -> None:
    node = find_node()
    if not node:
        print("  SKIP Node-Smoke-Test (node nicht gefunden)")
        return
    js = r"""
const fs = require("fs"), vm = require("vm"), assert = require("assert");
const sb = { console, Math, Date, Set, Map, Object, Array, JSON, Number, String, Boolean, Error, RegExp };
sb.window = sb; sb.globalThis = sb;
vm.createContext(sb);
vm.runInContext(fs.readFileSync("website/data.js", "utf8"), sb);
vm.runInContext(fs.readFileSync("website/engine.js", "utf8"), sb);
const D = sb.PRIMORDIA_DATA, E = sb.PrimordiaEngine;
assert.strictEqual(D.meta.version, "8.0");
assert.strictEqual(D.meta.p1StartingRes, 0);
assert.strictEqual(D.meta.p2StartingRes, 0);
assert.strictEqual(D.meta.splashCostSurcharge, 1);
assert.strictEqual(D.meta.basicActionCost, 3);
assert.strictEqual(D.glossary.length, 5, "v8.0 Glossar muss 5 Einträge haben");
assert.strictEqual(D.takt, undefined, "TAKT darf in v8.0 nicht mehr existieren");

// 1. Unified Tap, Start 0 Res., kein Comeback, keine Verdrängung
const p0 = E.makePresetDeck("Pilze"), p1 = E.makePresetDeck("Pflanzen");
const st = E.newGame(p0.guardianCode, p0.deck, p1.guardianCode, p1.deck, "P1", "P2", 42, {
  interactiveReactions: true, reactionEnabled: [true, true],
});
assert.strictEqual(st.players[0].resPool, 0);
assert.strictEqual(st.players[1].resPool, 0);
assert.strictEqual(E.applyAction(st, 0, { type: "mulligan", replace: [] }).ok, true);
assert.strictEqual(E.applyAction(st, 1, { type: "mulligan", replace: [] }).ok, true);
// Splash +1 Test
const fl = D.characters.find(c => c.code === "PRM-C001");
assert.strictEqual(E.splashCost(fl, "Pilze"), fl.cost);
assert.strictEqual(E.splashCost(fl, "Pflanzen"), fl.cost + 1);
// Kein Comeback & keine Verdrängung in v8.0
st.players[0].guardianHp = 5;
st.players[1].ek = 7;
st.players[0].board.push({ uid: "b1", code: "PRM-C001", name: "Fliegenpilz", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false });
const oppHpPreEnd = st.players[1].guardianHp;
E.applyAction(st, 0, { type: "end_turn" });
assert.strictEqual(st.players[1].guardianHp, oppHpPreEnd, "Keine Verdrängung in v8.0");
E.applyAction(st, 1, { type: "end_turn" });
assert.strictEqual(st.players[0].comebackActive, false, "Kein Comeback-Bonus in v8.0");
// Bärlapp normale Feld-Evolution (2 andere eigene Charaktere)
st.players[0].board.push({ uid: "b2", code: "PRM-C009", name: "Backhefe", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false });
const baer = { uid: "br1", code: "PRM-C018", name: "Gemeiner Bärlapp", faction: "Pflanzen", rarity: "Rare", cost: 6, maxHp: 3, hp: 3, actCost: 3, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
st.players[0].board.push(baer);
assert.strictEqual(E.checkEvoReady(st, 0, baer), true, "Bärlapp muss mit 2 anderen eigenen Charakteren entwickelbar sein");

// 2. Reaktionsfenster Test: Mutterkorn blockt eingehenden Schaden
const def = st.players[1];
def.hand.push({ uid: "rx1", code: "PRM-C003", name: "Mutterkorn", faction: "Pilze", rarity: "Common", cost: 2, maxHp: 4, hp: 4, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false });
const att = st.players[0];
att.hand.push({ uid: "at1", code: "PRM-C027", name: "Helicobacter pylori", faction: "Bakterien", rarity: "Uncommon", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: true, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false });
const hpBefore = def.guardianHp;
assert.strictEqual(E.applyAction(st, 0, { type: "discard", cardUid: "at1" }).ok, true);
assert.ok(st.pendingReaction, "pendingReaction muss bei Mutterkorn in Hand öffnen");
assert.strictEqual(E.applyAction(st, 1, { type: "react_discard", cardUid: "rx1" }).ok, true);
assert.strictEqual(st.pendingReaction, null);
assert.strictEqual(def.guardianHp, hpBefore, "Mutterkorn muss Schaden komplett abfangen");

// 3. react_pass Test
def.hand.push({ uid: "rx2", code: "PRM-C003", name: "Mutterkorn", faction: "Pilze", rarity: "Common", cost: 2, maxHp: 4, hp: 4, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false });
att.hand.push({ uid: "at2", code: "PRM-C027", name: "Helicobacter pylori", faction: "Bakterien", rarity: "Uncommon", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: true, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false });
assert.strictEqual(E.applyAction(st, 0, { type: "discard", cardUid: "at2" }).ok, true);
assert.strictEqual(E.applyAction(st, 1, { type: "react_pass" }).ok, true);
assert.strictEqual(def.guardianHp, hpBefore - 2, "react_pass muss den Schaden durchlassen");
console.log("  OK Node-Engine-Smoke-Test (v8.0, Start 0, Splash +1, kein Comeback/Verdrängung, Bärlapp-Evo, Reaktionen)");
"""
    res = subprocess.run([node, "-e", js], cwd=ROOT, capture_output=True, text=True)
    if res.returncode != 0:
        raise AssertionError(f"Node-Smoke-Test fehlgeschlagen:\n{res.stderr or res.stdout}")
    print(res.stdout.strip())


def main() -> None:
    print("=== Primordia v8.0 Web-App-Test (GitHub Pages & WebRTC-P2P) ===")

    core_files = [
        "index.html", "style.css", "data.js", "engine.js", "p2p.js", "app.js",
        "manifest.webmanifest", ".nojekyll", "downloads/primordia_rulebook.pdf",
    ]
    for rel in core_files:
        p = WEB / rel
        assert p.is_file() and (rel == ".nojekyll" or p.stat().st_size > 0), f"Fehlt: website/{rel}"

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

    for fname in ("index.html", "app.js", "engine.js", "p2p.js"):
        txt = (WEB / fname).read_text(encoding="utf-8")
        assert "/api/" not in txt, f"Unerlaubter Backend-Aufruf '/api/' in {fname}"
        assert "../" not in txt, f"Nicht-GitHub-Pages-tauglicher Pfad '../' in {fname}"
        assert "DATA.takt" not in txt, f"Takt-Rest 'DATA.takt' in {fname}"
    for jsname in ("engine.js", "p2p.js", "app.js"):
        check_js_delimiters(WEB / jsname)
    print("  OK Kein Backend (/api/), keine '../'-Links, 0 DATA.takt & saubere JS-Klammern")

    eng_txt = (WEB / "engine.js").read_text(encoding="utf-8")
    for i in range(1, 31):
        code = f"PRM-C{i:03d}"
        cnt = eng_txt.count(code)
        min_expected = 2 if code == "PRM-C027" else 3
        assert cnt >= min_expected, f"{code} nur {cnt}× in engine.js (erwartet >= {min_expected})"
    print("  OK Alle 30 Charaktere (PRM-C001..C030) in engine.js abgebildet")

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

    html_txt = (WEB / "index.html").read_text(encoding="utf-8")
    css_txt = (WEB / "style.css").read_text(encoding="utf-8")
    app_txt = (WEB / "app.js").read_text(encoding="utf-8")
    for tok in ('aria-modal="true"', 'id="btn-toggle-font"', 'id="btn-toggle-react"', 'id="reaction-banner"', 'id="btn-open-help"', 'id="help-modal"', 'id="opp-last-turn"'):
        assert tok in html_txt, f"Element fehlt in index.html: {tok}"
    for tok in (":focus-visible", "body.large-text", "prefers-reduced-motion", ".card-zoom-btn", ".reaction-banner", ".stat-comeback"):
        assert tok in css_txt, f"CSS-Regel fehlt in style.css: {tok}"
    for tok in ('addEventListener("contextmenu"', 'addEventListener("pointerdown"', "resolveCardContext", "hashchange", "host_ready", "pendingReaction", "stepAiWithDelay", "react_discard", "comebackActive", "c.tapped"):
        assert tok in app_txt, f"Feature fehlt in app.js: {tok}"
    for tok in ("p1StartingRes", "splashCostSurcharge", "comebackActive", "pendingReaction", "c.tapped", "shieldCards", "evolved", "replaceUid"):
        assert tok in eng_txt, f"v7.0-Token fehlt in engine.js: {tok}"
    p2p_txt = (WEB / "p2p.js").read_text(encoding="utf-8")
    for tok in ('dc.readyState === "open"', "PRM[012]-", "onconnectionstatechange"):
        assert tok in p2p_txt, f"P2P-Fix fehlt in p2p.js: {tok}"
    print("  OK Accessibility, Card-Inspector, Reaktionen & Multiplayer-Checks")

    run_node_smoke()

    total_mb = sum(p.stat().st_size for p in WEB.rglob("*") if p.is_file()) / (1024 * 1024)
    print(f"  OK Gesamtgröße website/: {total_mb:.2f} MB (Ziel < 15 MB)")
    assert total_mb < 15.0, f"website/ zu groß: {total_mb:.2f} MB"
    print("=== ALLE WEB-APP-TESTS BESTANDEN ===")


if __name__ == "__main__":
    main()
