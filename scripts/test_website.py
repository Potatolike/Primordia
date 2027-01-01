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
assert.strictEqual(D.meta.version, "9.0");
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

// Lähmung (Tappen) durch Symbiose hindurch!
const symTarget = { uid: "sym1", code: "PRM-C019", name: "Tee", faction: "Pflanzen", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 2, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
st.players[1].board = [symTarget];
st.players[1].hand = [];
st.players[0].hand.push({ uid: "zp1", code: "PRM-C010", name: "Zauberpilz", faction: "Pilze", rarity: "Rare", cost: 5, maxHp: 3, hp: 3, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false });
assert.strictEqual(E.applyAction(st, 0, { type: "discard", cardUid: "zp1", targetUid: "sym1" }).ok, true);
assert.strictEqual(symTarget.tapped, true, "Lähmung (Tappen) darf nicht von Symbiose geblockt werden");
assert.strictEqual(symTarget.symbiose, 2, "Symbiose darf durch Tappen nicht verbraucht werden");
E.applyAction(st, 0, { type: "end_turn" });
assert.strictEqual(E.applyAction(st, 1, { type: "activate", cardUid: "sym1" }).ok, false, "Getappter Charakter darf im nächsten Zug nicht aktivieren");
assert.strictEqual(E.applyAction(st, 1, { type: "evolve_char", cardUid: "sym1" }).ok, false, "Getappter Charakter darf sich im nächsten Zug nicht entwickeln");
E.applyAction(st, 1, { type: "end_turn" });
assert.strictEqual(symTarget.tapped, false, "Getappter Charakter enttappt sich am Ende seines eigenen Zuges");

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
// 4. Atomarer Kombi-Test: Fliegenpilz (1 Schaden + 2 Sporen) & chronologisches Log!
const fp = { uid: "fp1", code: "PRM-C001", name: "Fliegenpilz", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
const en1 = { uid: "en1", code: "PRM-C023", name: "Escherichia coli", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
st.players[0].board = [fp];
st.players[0].resPool = 10;
st.players[1].board = [en1];
st.players[1].hand = [];
const logStart1 = st.log.length;
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "fp1", targetUid: "en1" }).ok, true);
assert.strictEqual(en1.hp, 2, "Fliegenpilz muss 1 Schaden verursachen");
assert.strictEqual(en1.spores, 2, "Fliegenpilz muss 2 Sporen anlegen");
const logs1 = st.log.slice(logStart1);
assert.ok(logs1[0].includes("aktiviert Fliegenpilz"), "Aktivierung muss ZUERST geloggt werden: " + logs1.join(" | "));
assert.ok(logs1.some(l => l.includes("erleidet 1 Schaden")), "Schaden muss geloggt werden");
assert.ok(logs1.some(l => l.includes("+2 Sporen")), "Sporen müssen geloggt werden");

// 5. Atomarer Kombi-Test gegen 1 Symbiose: Schaden geblockt, +2 Sporen gehen TROTZDEM durch!
fp.tapped = false;
const en2 = { uid: "en2", code: "PRM-C019", name: "Tee", faction: "Pflanzen", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 1, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
st.players[1].board = [en2];
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "fp1", targetUid: "en2" }).ok, true);
assert.strictEqual(en2.hp, 3, "Symbiose blockt den 1 Schaden");
assert.strictEqual(en2.symbiose, 0, "1 Symbiose wird verbraucht");
assert.strictEqual(en2.spores, 2, "+2 Sporen müssen TROTZ geblocktem Schaden ankommen!");

// 6. Chronologie-Test bei geblocktem Mutterkorn (AI Akkermansia Reaktion!)
const mk = { uid: "mk1", code: "PRM-C003", name: "Mutterkorn", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 1, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
const en3 = { uid: "en3", code: "PRM-C024", name: "Clostridium botulinum", faction: "Bakterien", rarity: "Rare", cost: 5, maxHp: 2, hp: 2, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
st.players[0].board = [mk];
st.players[1].board = [en3];
st.players[1].hand = [{ uid: "ak1", code: "PRM-C029", name: "Akkermansia muciniphila", faction: "Bakterien", rarity: "Common", cost: 4, maxHp: 5, hp: 5, actCost: 1, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false }];
st.opts.interactiveReactions = false;
const logStart2 = st.log.length;
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "mk1", targetUid: "en3" }).ok, true);
const logs2 = st.log.slice(logStart2);
assert.ok(logs2[0].includes("aktiviert Mutterkorn"), "Mutterkorn-Aktivierung muss vor REAKTION stehen");
assert.ok(logs2[1].includes("REAKTION!") && logs2[1].includes("Mutterkorn (2 Schaden)") && logs2[1].includes("Clostridium botulinum"), "Reaktionslog muss Quelle & Ziel nennen: " + logs2.join(" | "));

// 7. Tolypocladium inflatum (PRM-C004): wirkt mit UND ohne gegnerische Symbiose + Direktangriff + Abwurf
const toly = { uid: "tl1", code: "PRM-C004", name: "Tolypocladium inflatum", faction: "Pilze", rarity: "Rare", cost: 5, maxHp: 4, hp: 4, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
const tEnemyA = { uid: "ta1", code: "PRM-C023", name: "Escherichia coli", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
const tEnemyB = { uid: "tb1", code: "PRM-C025", name: "Lactobacillus rhamnosus", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
st.players[0].board = [toly];
st.players[0].resPool = 10;
st.players[1].board = [tEnemyA, tEnemyB];
st.players[1].hand = [];
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "tl1" }).ok, true);
assert.strictEqual(tEnemyA.hp, 2, "Tolypocladium muss bei 0 Symbiose 1 Schaden an Gegner A verursachen");
assert.strictEqual(tEnemyA.spores, 1, "Tolypocladium muss bei 0 Symbiose 1 Spore an Gegner A anlegen");
assert.strictEqual(tEnemyB.hp, 2, "Tolypocladium muss bei 0 Symbiose 1 Schaden an Gegner B verursachen");
assert.strictEqual(tEnemyB.spores, 1, "Tolypocladium muss bei 0 Symbiose 1 Spore an Gegner B anlegen");

// 7b. Gegen 2 Symbiose: erst alle Symbiose weg, dann 1 Schaden + 1 Spore
toly.tapped = false;
const tEnemySym = { uid: "ts1", code: "PRM-C019", name: "Tee", faction: "Pflanzen", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 0, symbiose: 2, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
st.players[1].board = [tEnemySym];
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "tl1" }).ok, true);
assert.strictEqual(tEnemySym.symbiose, 0, "Tolypocladium muss erst alle Symbiose entfernen");
assert.strictEqual(tEnemySym.hp, 3, "Tolypocladium muss danach 1 Schaden machen");
assert.strictEqual(tEnemySym.spores, 1, "Tolypocladium muss danach 1 Spore anlegen");

// 7c. Leeres gegnerisches Feld: 2 Direktschaden an Hüter
toly.tapped = false;
st.players[1].board = [];
const gHpBefore = st.players[1].guardianHp;
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "tl1" }).ok, true);
assert.strictEqual(st.players[1].guardianHp, gHpBefore - 2, "Tolypocladium muss bei leerem Feld 2 Direktschaden machen");

// 7d. Abwurf ohne & mit Symbiose
const tDisc0 = { uid: "td0", code: "PRM-C004", name: "Tolypocladium inflatum", faction: "Pilze", rarity: "Rare", cost: 5, maxHp: 4, hp: 4, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
const tDiscTarget0 = { uid: "tt0", code: "PRM-C023", name: "Escherichia coli", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
st.players[0].hand.push(tDisc0);
st.players[1].board = [tDiscTarget0];
assert.strictEqual(E.applyAction(st, 0, { type: "discard", cardUid: "td0", targetUid: "tt0" }).ok, true);
assert.strictEqual(tDiscTarget0.spores, 1, "Abwurf muss auch bei 0 Symbiose 1 Sporen anlegen");

const tDisc1 = { uid: "td1", code: "PRM-C004", name: "Tolypocladium inflatum", faction: "Pilze", rarity: "Rare", cost: 5, maxHp: 4, hp: 4, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
const tDiscTarget1 = { uid: "tt1", code: "PRM-C019", name: "Tee", faction: "Pflanzen", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 2, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
st.players[0].hand.push(tDisc1);
st.players[1].board = [tDiscTarget1];
assert.strictEqual(E.applyAction(st, 0, { type: "discard", cardUid: "td1", targetUid: "tt1" }).ok, true);
assert.strictEqual(tDiscTarget1.symbiose, 0, "Abwurf muss alle Symbiose entfernen");
assert.strictEqual(tDiscTarget1.spores, 1, "Abwurf muss nach Symbiose-Entfernung 1 Sporen anlegen");

// 8. Sofort-Evolution im Beschwörungszug erlaubt + Hüter-Evo kostet exakt 5 EK!
const bhAlly = { uid: "bh1", code: "PRM-C009", name: "Backhefe", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const mkHand = { uid: "mk2", code: "PRM-C003", name: "Mutterkorn", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 1, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const evoEnemy = { uid: "ee1", code: "PRM-C023", name: "Escherichia coli", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
st.players[0].board = [bhAlly];
st.players[0].hand = [mkHand];
st.players[0].resPool = 10;
st.players[1].board = [evoEnemy];
st.players[1].hand = [];
st.activePlayer = 0;
assert.strictEqual(E.applyAction(st, 0, { type: "play", cardUid: "mk2" }).ok, true);
assert.strictEqual(E.serializeForPlayer(st, 0).players[0].board.find(c => c.uid === "mk2").evoReady, true, "evoReady muss sofort im Beschwörungszug true sein");
assert.strictEqual(E.applyAction(st, 0, { type: "evolve_char", cardUid: "mk2" }).ok, true, "Mutterkorn muss sich sofort im Beschwörungszug entwickeln können");
assert.strictEqual(mkHand.tapped, true, "Entwicklung erschöpft Mutterkorn");

// 8b. Schlafmohn (PRM-C014, Bedingung: 3+ Charaktere) darf sich ebenfalls sofort entwickeln!
const schlaf = { uid: "sm1", code: "PRM-C014", name: "Schlafmohn", faction: "Pflanzen", rarity: "Rare", cost: 6, maxHp: 5, hp: 5, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
st.players[0].hand = [schlaf];
st.players[0].resPool = 10;
assert.strictEqual(E.applyAction(st, 0, { type: "play", cardUid: "sm1" }).ok, true);
assert.strictEqual(st.players[0].board.length, 3, "Bedingung 3+ Charaktere ist erfüllt");
assert.strictEqual(E.serializeForPlayer(st, 0).players[0].board.find(c => c.uid === "sm1").evoReady, true, "Schlafmohn evoReady muss sofort true sein");
assert.strictEqual(E.applyAction(st, 0, { type: "evolve_char", cardUid: "sm1" }).ok, true, "Schlafmohn darf sich sofort entwickeln");

// 8c. Hüter-Evolution kostet genau 5 EK (0 bleiben liegen)
const gEvoSt = E.newGame(p0.guardianCode, p0.deck, p1.guardianCode, p1.deck, "G1", "G2", 99);
E.applyAction(gEvoSt, 0, { type: "mulligan", replace: [] });
E.applyAction(gEvoSt, 1, { type: "mulligan", replace: [] });
gEvoSt.players[0].ek = 5;
assert.strictEqual(E.applyAction(gEvoSt, 0, { type: "evolve_guardian" }).ok, true);
assert.strictEqual(gEvoSt.players[0].ek, 0, "Hüter-Evolution muss exakt 5 EK kosten");
assert.strictEqual(gEvoSt.players[0].ekUnderGuardian, 0, "0 EK bleiben unter dem Hüter liegen");
assert.strictEqual(gEvoSt.players[0].guardianEvolved, true);

// 9. Ramp-Skala (Tee +2, Lactobacillus +2) & Weide-Reinigung (+1 Symbiose, kein WP!)
const tee = { uid: "te1", code: "PRM-C019", name: "Tee", faction: "Pflanzen", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const weide = { uid: "wd1", code: "PRM-C013", name: "Weide", faction: "Pflanzen", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const lacto = { uid: "lc1", code: "PRM-C025", name: "Lactobacillus rhamnosus", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
st.players[0].board = [tee, weide, lacto];
st.players[0].guardianInfektion = 0;
st.players[0].resPool = 0;
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "te1", targetUid: "te1" }).ok, true);
assert.strictEqual(st.players[0].resPool, 2, "Tee-Fähigkeit muss +2 WP geben");
assert.strictEqual(tee.tapped, true, "Tee ist nach Nutzung erschöpft");
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "wd1", targetUid: "te1" }).ok, true);
assert.strictEqual(st.players[0].resPool, 0, "Weide kostet 2 WP und gibt keine WP mehr");
assert.strictEqual(tee.tapped, false, "Weide muss Erschöpft als negativen Effekt entfernen");
assert.strictEqual(tee.symbiose, 1, "Weide muss +1 Symbiose geben");
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "lc1" }).ok, true);
assert.strictEqual(st.players[0].resPool, 2, "Lactobacillus-Fähigkeit muss +2 ATP geben");

// 10. Abwurf-Zieh-Karten (Reishi & Schlafmohn) kosten −2 HP (Selbstkosten, umgehen Schild)
const rCard = { uid: "rs1", code: "PRM-C007", name: "Reishi", faction: "Pilze", rarity: "Uncommon", cost: 4, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const sCard = { uid: "sm2", code: "PRM-C014", name: "Schlafmohn", faction: "Pflanzen", rarity: "Rare", cost: 6, maxHp: 5, hp: 5, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const deckFiller1 = { uid: "df1", code: "PRM-C009", name: "Backhefe", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const deckFiller2 = { uid: "df2", code: "PRM-C009", name: "Backhefe", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
st.players[0].hand = [rCard, sCard];
st.players[0].deck = [deckFiller1, deckFiller2];
st.players[0].guardianHp = 15;
st.players[0].guardianShieldCards = 1;
const handBefore = st.players[0].hand.length;
assert.strictEqual(E.applyAction(st, 0, { type: "discard", cardUid: "rs1" }).ok, true);
assert.strictEqual(st.players[0].hand.length, handBefore, "Reishi-Abwurf muss 1 Karte nachziehen");
assert.strictEqual(st.players[0].guardianHp, 13, "Reishi-Abwurf muss 2 HP kosten");
assert.strictEqual(st.players[0].guardianShieldCards, 1, "Selbstkosten (−2 HP) dürfen keine Schildkarte verbrauchen");
assert.strictEqual(E.applyAction(st, 0, { type: "discard", cardUid: "sm2" }).ok, true);
assert.strictEqual(st.players[0].hand.length, handBefore, "Schlafmohn-Abwurf muss 1 Karte nachziehen");
assert.strictEqual(st.players[0].guardianHp, 11, "Schlafmohn-Abwurf muss 2 HP kosten (keine Heilung mehr)");

// 11. Schimmel (2 MP) reinigt Erschöpft + Marker & heilt 1 HP
const schim = { uid: "sc1", code: "PRM-C002", name: "Schimmel (A. Fleming)", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const hurtAlly = { uid: "ha1", code: "PRM-C009", name: "Backhefe", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 3, hp: 2, actCost: 0, isPassive: false, spores: 1, symbiose: 0, infektion: 1, tapped: true, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
st.players[0].board = [schim, hurtAlly];
st.players[0].resPool = 5;
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "sc1", targetUid: "ha1" }).ok, true);
assert.strictEqual(st.players[0].resPool, 3, "Schimmel kostet 2 MP");
assert.strictEqual(hurtAlly.spores, 0, "Schimmel entfernt Sporen");
assert.strictEqual(hurtAlly.infektion, 0, "Schimmel entfernt Infektion");
assert.strictEqual(hurtAlly.tapped, false, "Schimmel entfernt Erschöpft");
assert.strictEqual(hurtAlly.hp, 3, "Schimmel heilt 1 HP");

// 12. Neues Lovastatin (Aspergillus terreus PRM-C005): immer +1 Spore; lagen schon Sporen darauf -> zusätzlich 2 Schaden
const asp = { uid: "as1", code: "PRM-C005", name: "Aspergillus terreus", faction: "Pilze", rarity: "Uncommon", cost: 4, maxHp: 3, hp: 3, actCost: 1, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const eNoSp = { uid: "ns1", code: "PRM-C023", name: "Escherichia coli", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const eWithSp = { uid: "ws1", code: "PRM-C025", name: "Lactobacillus rhamnosus", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 1, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
st.players[0].board = [asp];
st.players[0].resPool = 10;
st.players[1].board = [eNoSp, eWithSp];
st.players[1].hand = [];
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "as1", targetUid: "ns1" }).ok, true);
assert.strictEqual(eNoSp.hp, 4, "Lovastatin macht keinen Schaden ohne vorherige Sporen");
assert.strictEqual(eNoSp.spores, 1, "Lovastatin legt immer 1 Spore");
asp.tapped = false;
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "as1", targetUid: "ws1" }).ok, true);
assert.strictEqual(eWithSp.hp, 2, "Lovastatin macht zusätzlich 2 Schaden, wenn schon Sporen lagen");
assert.strictEqual(eWithSp.spores, 2, "Lovastatin legt auch dann +1 Spore");

// 12b. Shiitake (1 Spore + 3 HP), Staphylococcus aureus (1 Schaden + 1 Infektion), Streptomyces griseus (2 ATP, je 1 Schaden + 1 Infektion)
const shi = { uid: "sh1", code: "PRM-C006", name: "Shiitake", faction: "Pilze", rarity: "Uncommon", cost: 4, maxHp: 4, hp: 4, actCost: 1, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const stp = { uid: "st1", code: "PRM-C021", name: "Staphylococcus aureus", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 1, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const str = { uid: "sg1", code: "PRM-C022", name: "Streptomyces griseus", faction: "Bakterien", rarity: "Uncommon", cost: 4, maxHp: 4, hp: 4, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const rbA = { uid: "rbA", code: "PRM-C019", name: "Tee A", faction: "Pflanzen", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const rbB = { uid: "rbB", code: "PRM-C019", name: "Tee B", faction: "Pflanzen", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 0, symbiose: 1, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
st.players[0].board = [shi, stp, str];
st.players[0].guardianHp = 10;
st.players[0].guardianMaxHp = 19;
st.players[0].resPool = 10;
st.players[1].board = [rbA, rbB];
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "sh1", targetUid: "rbA" }).ok, true);
assert.strictEqual(st.players[0].guardianHp, 13, "Shiitake heilt 3 HP");
assert.strictEqual(rbA.spores, 1, "Shiitake legt 1 Spore");
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "st1", targetUid: "rbA" }).ok, true);
assert.strictEqual(rbA.hp, 3, "Staphylococcus macht 1 Schaden");
assert.strictEqual(rbA.infektion, 1, "Staphylococcus legt 1 Infektion");
const poolPreStr = st.players[0].resPool;
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "sg1" }).ok, true);
assert.strictEqual(st.players[0].resPool, poolPreStr - 2, "Streptomyces kostet 2 ATP");
assert.strictEqual(rbA.hp, 2, "Streptomyces macht 1 Schaden an rbA");
assert.strictEqual(rbA.infektion, 2, "Streptomyces legt 1 Infektion an rbA");
assert.strictEqual(rbB.symbiose, 0, "Streptomyces entfernt Symbiose von rbB");
assert.strictEqual(rbB.hp, 3, "Streptomyces macht 1 Schaden an rbB");
assert.strictEqual(rbB.infektion, 1, "Streptomyces legt 1 Infektion an rbB");

// 13. Bärlappexplosion (PRM-C018) trifft ALLE 4 Gegner + Hüter (auch mit aktiver reactionQueue!)
const brExp = { uid: "bx1", code: "PRM-C018", name: "Gemeiner Bärlapp", faction: "Pflanzen", rarity: "Rare", cost: 6, maxHp: 3, hp: 3, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const qEnemies = [0, 1, 2, 3].map(i => ({ uid: "qe" + i, code: "PRM-C023", name: "B" + i, faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false }));
st.players[0].board = [brExp];
st.players[0].resPool = 5;
st.players[1].board = qEnemies;
st.players[1].guardianHp = 15;
st.players[1].guardianShieldCards = 0;
st.players[1].hand = [{ uid: "qr1", code: "PRM-C029", name: "Akkermansia", faction: "Bakterien", rarity: "Common", cost: 4, maxHp: 5, hp: 5, actCost: 1, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false }];
st.opts.interactiveReactions = true;
st.opts.reactionEnabled = [true, true];
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "bx1" }).ok, true);
assert.ok(st.pendingReaction, "Bärlappexplosion muss Reaktion öffnen");
// Verteidiger wirft die einzige Reaktionskarte auf qe0 -> alle restlichen 3 Gegner + Hüter werden sauber aufgelöst!
assert.strictEqual(E.applyAction(st, 1, { type: "react_discard", cardUid: "qr1" }).ok, true);
assert.strictEqual(st.pendingReaction, null, "Keine hängende Reaktion mehr");
assert.strictEqual(qEnemies[0].hp, 4, "qe0 wurde per Reaktion geblockt");
assert.strictEqual(qEnemies[1].hp, 1, "qe1 muss 3 Schaden erhalten");
assert.strictEqual(qEnemies[2].hp, 1, "qe2 muss 3 Schaden erhalten");
assert.strictEqual(qEnemies[3].hp, 1, "qe3 muss 3 Schaden erhalten");
assert.strictEqual(st.players[1].guardianHp, 12, "Gegnerischer Hüter muss 3 Schaden erhalten");

// 14. Freie 2-Ziel-Wahl (Tolypocladium [u1, u3] & Holunder own+opp2)
const tPick = { uid: "tp1", code: "PRM-C004", name: "Tolypocladium inflatum", faction: "Pilze", rarity: "Rare", cost: 5, maxHp: 4, hp: 4, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const z1 = { uid: "z1", code: "PRM-C023", name: "Z1", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const z2 = { uid: "z2", code: "PRM-C023", name: "Z2", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const z3 = { uid: "z3", code: "PRM-C023", name: "Z3", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
st.players[0].board = [tPick];
st.players[0].resPool = 10;
st.players[1].board = [z1, z2, z3];
st.players[1].hand = [];
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "tp1", targetUids: ["z1", "z3"] }).ok, true);
assert.strictEqual(z1.spores, 1);
assert.strictEqual(z2.spores, 0, "Nicht gewähltes Ziel z2 muss unberührt bleiben");
assert.strictEqual(z3.spores, 1);

const hol = { uid: "hl1", code: "PRM-C011", name: "Holunder", faction: "Pflanzen", rarity: "Common", cost: 3, maxHp: 4, hp: 3, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const hl2 = { uid: "hl2", code: "PRM-C019", name: "Tee", faction: "Pflanzen", rarity: "Common", cost: 3, maxHp: 4, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
const hl3 = { uid: "hl3", code: "PRM-C012", name: "Fingerhut", faction: "Pflanzen", rarity: "Rare", cost: 6, maxHp: 4, hp: 2, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
st.players[0].board = [hol, hl2, hl3];
assert.strictEqual(E.applyAction(st, 0, { type: "activate", cardUid: "hl1", targetUids: ["hl1", "hl3"] }).ok, true);
assert.strictEqual(hol.symbiose, 1, "Holunder legt 1 Symbiose auf gewähltes eigenes Ziel hl1");
assert.strictEqual(hol.hp, 4, "Holunder heilt hl1 um 1 HP");
assert.strictEqual(hl2.symbiose, 0, "Nicht gewähltes eigenes Ziel hl2 bleibt unberührt");
assert.strictEqual(hl3.symbiose, 1, "Holunder legt 1 Symbiose auf gewähltes eigenes Ziel hl3");
assert.strictEqual(hl3.hp, 3, "Holunder heilt hl3 um 1 HP");

// 14b. Chinarinde (+2 WP Abwurf, 1 WP Akt.), Mariendistel (1 WP Akt.), Tee & Fingerhut (4 HP)
const chData = D.characters.find(c => c.code === "PRM-C015");
const mdData = D.characters.find(c => c.code === "PRM-C020");
const teData = D.characters.find(c => c.code === "PRM-C019");
const fhData = D.characters.find(c => c.code === "PRM-C012");
assert.strictEqual(chData.actCost, 1);
assert.strictEqual(mdData.actCost, 1);
assert.strictEqual(teData.hp, 4);
assert.strictEqual(fhData.hp, 4);
const chDisc = { uid: "chd1", code: "PRM-C015", name: "Chinarinde", faction: "Pflanzen", rarity: "Common", cost: 5, maxHp: 5, hp: 5, actCost: 1, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false, summonedThisTurn: false };
st.players[0].hand.push(chDisc);
const preChPool = st.players[0].resPool;
assert.strictEqual(E.applyAction(st, 0, { type: "discard", cardUid: "chd1" }).ok, true);
assert.strictEqual(st.players[0].resPool, preChPool + 2, "Chinarinde-Abwurf muss +2 WP geben");

// 15. Unlimitierte Hüterfähigkeit (Paulina PRM-G001, 3 MP: 2× im selben Zug!)
st.players[0].faction = "Pilze";
st.players[0].guardianCode = "PRM-G001";
st.players[0].resPool = 6;
assert.strictEqual(E.applyAction(st, 0, { type: "guardian_ability", targetUid: "z2" }).ok, true);
assert.strictEqual(E.applyAction(st, 0, { type: "guardian_ability", targetUid: "z2" }).ok, true);
assert.strictEqual(z2.spores, 2, "Paulina muss 2× im selben Zug 1 Spore legen können");
assert.strictEqual(st.players[0].resPool, 0);

// 16. v9.0: Infektion IMMER auf gegnerischen Hüter zielbar (trotz Gegner auf Feld!) + Cleanse auf eigenen Hüter
const gInfSt = E.newGame("PRM-G003", E.makePresetDeck("bakterien_staphylus").deck, "PRM-G001", E.makePresetDeck("pilze_paulina").deck, "B", "P", 77, { interactiveReactions: false });
E.applyAction(gInfSt, 0, { type: "mulligan", replace: [] });
E.applyAction(gInfSt, 1, { type: "mulligan", replace: [] });
const blocker = { uid: "blk1", code: "PRM-C009", name: "Backhefe", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
gInfSt.players[1].board = [blocker];
gInfSt.players[1].hand = [];
gInfSt.players[0].resPool = 10;
assert.strictEqual(E.applyAction(gInfSt, 0, { type: "guardian_ability", mode: "default", targetUid: E.OPP_GUARDIAN_UID }).ok, true);
assert.strictEqual(gInfSt.players[1].guardianInfektion, 1, "Biofilm muss Infektion direkt auf gegn. Hüter legen können (trotz Blocker)");
const sa1 = { uid: "sa1", code: "PRM-C021", name: "Staphylococcus aureus", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 1, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
gInfSt.players[0].board = [sa1];
assert.strictEqual(E.applyAction(gInfSt, 0, { type: "activate", cardUid: "sa1", targetUid: E.OPP_GUARDIAN_UID }).ok, true);
assert.strictEqual(gInfSt.players[1].guardianInfektion, 2, "Staphylococcus muss Infektion direkt auf gegn. Hüter legen können");
const stry = { uid: "str1", code: "PRM-C022", name: "Streptomyces griseus", faction: "Bakterien", rarity: "Uncommon", cost: 4, maxHp: 4, hp: 4, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
gInfSt.players[0].board.push(stry);
assert.strictEqual(E.applyAction(gInfSt, 0, { type: "activate", cardUid: "str1", targetUids: ["blk1", E.OPP_GUARDIAN_UID] }).ok, true);
assert.strictEqual(gInfSt.players[1].guardianInfektion, 3, "Streptomyces muss gegn. Hüter als 1 der 2 Ziele wählen können");
// Cleanse auf eigenen Hüter (entfernt Infektion UND Sporen!)
gInfSt.players[1].guardianSpores = 2;
gInfSt.players[1].hand = [{ uid: "sch1", code: "PRM-C002", name: "Schimmel", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false }];
E.applyAction(gInfSt, 1, { type: "discard", cardUid: "sch1", targetUid: E.OWN_GUARDIAN_UID });
assert.strictEqual(gInfSt.players[1].guardianInfektion, 0, "Schimmel-Abwurf reinigt Hüter-Infektion");
assert.strictEqual(gInfSt.players[1].guardianSpores, 0, "Schimmel-Abwurf reinigt Hüter-Sporen");

// 17. v9.0: Sporen auf gegnerischen Hüter bei leerem Feld -> Durchbruch!
const gSpSt = E.newGame("PRM-G001", E.makePresetDeck("pilze_paulina").deck, "PRM-G002", E.makePresetDeck("pflanzen_bettina").deck, "P", "Pf", 88, { interactiveReactions: false });
E.applyAction(gSpSt, 0, { type: "mulligan", replace: [] });
E.applyAction(gSpSt, 1, { type: "mulligan", replace: [] });
gSpSt.players[1].board = [];
gSpSt.players[1].hand = [];
gSpSt.players[0].resPool = 10;
const preSpHp = gSpSt.players[1].guardianHp;
const fpSp = { uid: "fpS", code: "PRM-C001", name: "Fliegenpilz", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 3, hp: 3, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
gSpSt.players[0].board = [fpSp];
assert.strictEqual(E.applyAction(gSpSt, 0, { type: "activate", cardUid: "fpS" }).ok, true);
assert.strictEqual(gSpSt.players[1].guardianSpores, 2, "Fliegenpilz legt 2 Sporen auf gegn. Hüter bei leerem Feld");
assert.strictEqual(E.applyAction(gSpSt, 0, { type: "guardian_ability", targetUid: E.OPP_GUARDIAN_UID }).ok, true);
assert.strictEqual(gSpSt.players[1].guardianSpores, 0, "3. Spore löst Hüter-Durchbruch aus");
assert.strictEqual(gSpSt.players[1].guardianHp, preSpHp - 1 - 4, "Fliegenpilz (1 Sch.) + Durchbruch (4 Sch.) = 5 Sch.");

// 18. v9.0: Dr. Henrik Mykos (PRM-G004) Sporen-Echo & Myzel-Ausbruch
const mySt = E.newGame("PRM-G004", E.makePresetDeck("pilze_mykos").deck, "PRM-G002", E.makePresetDeck("pflanzen_bettina").deck, "M", "Pf", 99, { interactiveReactions: false });
E.applyAction(mySt, 0, { type: "mulligan", replace: [] });
E.applyAction(mySt, 1, { type: "mulligan", replace: [] });
mySt.players[1].board = [{ uid: "mv1", code: "PRM-C019", name: "Tee", faction: "Pflanzen", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 2, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false }];
mySt.players[1].hand = [];
mySt.players[0].guardianEvolved = true;
mySt.players[0].resPool = 5;
const preMyHand = mySt.players[0].hand.length;
assert.strictEqual(E.applyAction(mySt, 0, { type: "guardian_ability", targetUids: ["mv1"] }).ok, true);
assert.strictEqual(mySt.players[0].hand.length, preMyHand + 1, "Mykos Sporen-Echo zieht 1 Karte nach Durchbruch");
assert.strictEqual(mySt.players[0].resPool, 5, "Mykos zahlt 2 MP, erhält +2 MP durch Sporen-Echo");

// 19. v9.0.1: Prof. Clara Vernalis (PRM-G005) Blütenstachel & Dornenkrone
const vSt = E.newGame("PRM-G005", E.makePresetDeck("pflanzen_vernalis").deck, "PRM-G001", E.makePresetDeck("pilze_paulina").deck, "V", "P", 101, { interactiveReactions: false });
E.applyAction(vSt, 0, { type: "mulligan", replace: [] });
E.applyAction(vSt, 1, { type: "mulligan", replace: [] });
const vOwn = { uid: "vo1", code: "PRM-C011", name: "Holunder", faction: "Pflanzen", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 2, isPassive: false, spores: 0, symbiose: 1, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
const vOpp = { uid: "ve1", code: "PRM-C002", name: "Schimmel", faction: "Pilze", rarity: "Common", cost: 3, maxHp: 5, hp: 5, actCost: 2, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false };
vSt.players[0].board = [vOwn]; vSt.players[1].board = [vOpp]; vSt.players[1].hand = []; vSt.players[0].resPool = 5;
assert.strictEqual(E.applyAction(vSt, 0, { type: "guardian_ability", mode: "sting", targetUid: "vo1" }).ok, true);
assert.strictEqual(vOwn.symbiose, 2, "Blütenstachel legt +1 Symbiose auf eigenen Charakter");
assert.strictEqual(vOpp.hp, 5, "Blütenstachel fügt keinen Direktschaden mehr zu");
vSt.players[0].guardianUsed = false; vSt.players[0].guardianEvolved = true;
assert.strictEqual(E.applyAction(vSt, 0, { type: "guardian_ability", mode: "crown", targetUid: "vo1", targetUid2: "ve1" }).ok, true);
assert.strictEqual(vOwn.symbiose, 3, "Dornenkrone legt +1 Symbiose");
assert.strictEqual(vOpp.hp, 2, "Dornenkrone fügt 3 Schaden zu (5 -> 2 HP)");

// 20. v9.0.1: Dr. Viktor Kolon (PRM-G006) Quorum Sensing & Sepsis-Schock
const kSt = E.newGame("PRM-G006", E.makePresetDeck("bakterien_kolon").deck, "PRM-G001", E.makePresetDeck("pilze_paulina").deck, "K", "P", 102, { interactiveReactions: false });
E.applyAction(kSt, 0, { type: "mulligan", replace: [] });
E.applyAction(kSt, 1, { type: "mulligan", replace: [] });
kSt.players[0].board = [
  { uid: "kb1", code: "PRM-C037", name: "Vibrio", faction: "Bakterien", rarity: "Common", cost: 2, maxHp: 3, hp: 3, actCost: 1, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false },
  { uid: "kb2", code: "PRM-C023", name: "E. coli", faction: "Bakterien", rarity: "Common", cost: 3, maxHp: 4, hp: 4, actCost: 0, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false },
  { uid: "kb3", code: "PRM-C038", name: "Pseudomonas", faction: "Bakterien", rarity: "Uncommon", cost: 4, maxHp: 4, hp: 4, actCost: 1, isPassive: false, spores: 0, symbiose: 0, infektion: 0, tapped: false, shieldCards: 0, evolved: false, freeActivationReady: false, dealtDmgWithInf: false },
];
kSt.players[1].hand = [];
E.applyAction(kSt, 0, { type: "end_turn" });
E.applyAction(kSt, 1, { type: "end_turn" });
assert.strictEqual(kSt.players[1].guardianInfektion, 1, "Quorum Sensing legt zu Zugbeginn bei ≥3 Bakterien 1 Hüter-Infektion");
kSt.players[0].guardianEvolved = true;
kSt.players[0].resPool = 4;
kSt.players[1].guardianInfektion = 3;
const preKHp = kSt.players[1].guardianHp;
assert.strictEqual(E.applyAction(kSt, 0, { type: "guardian_ability", mode: "default" }).ok, true);
assert.strictEqual(kSt.players[1].guardianInfektion, 3, "Sepsis-Schock legt keine Extra-Infektion mehr");
assert.strictEqual(kSt.players[1].guardianHp, preKHp - 3, "Sepsis-Schock fügt Schaden = Hüter-Infektionen zu (max 4)");

// 21. v9.0: Alle 9 neuen Charaktere (C031..C039) + Paulina-Rabatt-Exklusivität
assert.strictEqual(E.effectiveActCost(mySt.players[0], { actCost: 2, freeActivationReady: false }), 2, "Mykos darf NICHT Paulinas −1 MP Rabatt bekommen!");
const newCodes = ["PRM-C031", "PRM-C032", "PRM-C033", "PRM-C034", "PRM-C035", "PRM-C036", "PRM-C037", "PRM-C038", "PRM-C039"];
for (const code of newCodes) {
  assert.ok(D.characters.some(c => c.code === code), `${code} fehlt in data.js`);
}
// 22. v9.0: Alle 7 Preset-Decks valide (24 Karten)
for (const p of D.presets) {
  const vr = E.validateDeck(p.guardianCode, p.deck, false);
  assert.strictEqual(vr.ok, true, `Preset ${p.id} ungültig: ${vr.msg}`);
}

console.log("  OK Node-Engine-Smoke-Test (v9.0, 47 Karten, 6 Hüter, Hüter-Infektion, Hüter-Sporen, Cleanse, 7 Presets)");
"""
    res = subprocess.run([node, "-"], input=js, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if res.returncode != 0:
        raise AssertionError(f"Node-Smoke-Test fehlgeschlagen:\n{res.stderr or res.stdout}")
    print(res.stdout.strip())


def main() -> None:
    print("=== Primordia v9.0 Web-App-Test (GitHub Pages & WebRTC-P2P) ===")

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
    assert len(all_items) == 47, f"Erwartete 47 Karten, fand {len(all_items)}"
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
    print("  OK data.js (47 Karten, 100 % relative WebP/PDF-Pfade, 0 Alt-Reste)")

    for fname in ("index.html", "app.js", "engine.js", "p2p.js"):
        txt = (WEB / fname).read_text(encoding="utf-8")
        assert "/api/" not in txt, f"Unerlaubter Backend-Aufruf '/api/' in {fname}"
        assert "../" not in txt, f"Nicht-GitHub-Pages-tauglicher Pfad '../' in {fname}"
        assert "DATA.takt" not in txt, f"Takt-Rest 'DATA.takt' in {fname}"
    for jsname in ("engine.js", "p2p.js", "app.js"):
        check_js_delimiters(WEB / jsname)
    print("  OK Kein Backend (/api/), keine '../'-Links, 0 DATA.takt & saubere JS-Klammern")

    eng_txt = (WEB / "engine.js").read_text(encoding="utf-8")
    for i in range(1, 40):
        code = f"PRM-C{i:03d}"
        cnt = eng_txt.count(code)
        min_expected = 2 if code == "PRM-C027" else 3
        assert cnt >= min_expected, f"{code} nur {cnt}× in engine.js (erwartet >= {min_expected})"
    print("  OK Alle 39 Charaktere (PRM-C001..C039) in engine.js abgebildet")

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
