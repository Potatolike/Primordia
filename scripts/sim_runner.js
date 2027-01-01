#!/usr/bin/env node
/* Primordia v9.0 — Headless Tournament Simulator (einheitliche JS-Engine!)
 * Simuliert alle 6 Mono-Hüter-Presets (6×6 = 36 Matchups) + Splash + 6× Hüter-Evo A/B!
 * Nutzung: node scripts/sim_runner.js [gamesPerPair=25] [--splash] [--ab] [--json]
 */
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const ROOT = path.resolve(__dirname, "..");
const dataSrc = fs.readFileSync(path.join(ROOT, "website", "data.js"), "utf8");
const engineSrc = fs.readFileSync(path.join(ROOT, "website", "engine.js"), "utf8");

const sandbox = {
  console, Math, Date, Set, Map, Object, Array, JSON, Number, String, Boolean, Error, RegExp,
};
sandbox.window = sandbox;
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(dataSrc, sandbox, { filename: "website/data.js" });
vm.runInContext(engineSrc, sandbox, { filename: "website/engine.js" });

const DATA = sandbox.PRIMORDIA_DATA;
const ENG = sandbox.PrimordiaEngine;
const FACTIONS = ["Pilze", "Pflanzen", "Bakterien"];
const MONO_PRESETS = DATA.presets.filter(p => !p.splash);
const GUARD_MAP = Object.fromEntries(DATA.guardians.map(g => [g.code, g]));

const args = process.argv.slice(2);
const gamesPerPair = parseInt(args.find(a => /^\d+$/.test(a)) || "25", 10);
const runSplash = args.includes("--splash");
const runAb = args.includes("--ab");
const jsonOut = args.includes("--json");

function makeSplashDeck(preset, seed) {
  let s = seed >>> 0;
  const rng = () => {
    s = (s + 0x6D2B79F5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const own = DATA.characters.filter(c => c.faction === preset.faction);
  const other = DATA.characters.filter(c => c.faction !== preset.faction);
  const deck = [];
  const counts = {};
  for (const sp of own) {
    if (deck.length >= 18) break;
    const n = sp.rarity === "Rare" ? 1 : 2;
    for (let i = 0; i < n && deck.length < 18; i++) {
      deck.push(sp.code);
      counts[sp.code] = (counts[sp.code] || 0) + 1;
    }
  }
  while (deck.length < 18) {
    const cands = own.filter(sp => (counts[sp.code] || 0) < 3);
    const pick = cands[Math.floor(rng() * cands.length)];
    deck.push(pick.code);
    counts[pick.code] = (counts[pick.code] || 0) + 1;
  }
  const pool = other.slice();
  for (let i = 0; i < 3; i++) {
    const idx = Math.floor(rng() * pool.length);
    const sp = pool.splice(idx, 1)[0];
    deck.push(sp.code, sp.code);
  }
  return { guardianCode: preset.guardianCode, deck };
}

function playOne(p0, p1, seed, opts = {}) {
  const d0 = opts.splash0 ? makeSplashDeck(p0, seed * 7 + 1) : { guardianCode: p0.guardianCode, deck: [...p0.deck] };
  const d1 = opts.splash1 ? makeSplashDeck(p1, seed * 7 + 2) : { guardianCode: p1.guardianCode, deck: [...p1.deck] };
  const st = ENG.newGame(d0.guardianCode, d0.deck, d1.guardianCode, d1.deck, p0.id, p1.id, seed, {
    interactiveReactions: false,
    allowGuardianEvo: opts.allowGuardianEvo || [true, true],
  });
  ENG.aiStep(st, 0);
  ENG.aiStep(st, 1);

  let guard = 0;
  while (st.phase === "main" && st.turnNumber <= 80 && guard < 1800) {
    guard += 1;
    ENG.aiStep(st, st.activePlayer);
  }
  if (st.phase !== "over") {
    return { winner: -1, winType: "draw", turns: st.turnNumber, stats: st.stats };
  }
  const winType = st.winReason.includes("Evolutionskarten") ? "evo" : "ko";
  return { winner: st.winner, winType, turns: st.turnNumber, stats: st.stats };
}

function runMono() {
  const totalGames = gamesPerPair * MONO_PRESETS.length * MONO_PRESETS.length;
  const facWins = { Pilze: 0, Pflanzen: 0, Bakterien: 0 };
  const facGames = { Pilze: 0, Pflanzen: 0, Bakterien: 0 };
  const gWins = {};
  const gGames = {};
  for (const p of MONO_PRESETS) { gWins[p.guardianCode] = 0; gGames[p.guardianCode] = 0; }
  const evoPerChar = {};
  for (const c of DATA.characters) evoPerChar[c.code] = 0;

  let p1Wins = 0, p2Wins = 0, draws = 0;
  let evoWins = 0, koWins = 0;
  let totalTurns = 0, totalSporePops = 0, totalDirect = 0, totalReactions = 0;
  const pairWins = {};
  const pairN = {};

  for (const p0 of MONO_PRESETS) {
    for (const p1 of MONO_PRESETS) {
      for (let i = 0; i < gamesPerPair; i++) {
        const seed = 10000 + MONO_PRESETS.indexOf(p0) * 1000 + MONO_PRESETS.indexOf(p1) * 100 + i;
        const r = playOne(p0, p1, seed);
        totalTurns += r.turns;
        totalSporePops += r.stats.sporePops;
        totalDirect += r.stats.directHits;
        totalReactions += r.stats.reactionsTriggered;
        for (const side of [0, 1]) {
          for (const [code, cnt] of Object.entries(r.stats.evoTriggered[side])) {
            evoPerChar[code] = (evoPerChar[code] || 0) + cnt;
          }
        }
        facGames[p0.faction] += 1; facGames[p1.faction] += 1;
        gGames[p0.guardianCode] += 1; gGames[p1.guardianCode] += 1;
        if (r.winner === 0) { p1Wins += 1; facWins[p0.faction] += 1; gWins[p0.guardianCode] += 1; }
        else if (r.winner === 1) { p2Wins += 1; facWins[p1.faction] += 1; gWins[p1.guardianCode] += 1; }
        else draws += 1;
        if (r.winType === "evo") evoWins += 1;
        else if (r.winType === "ko") koWins += 1;

        if (p0.faction !== p1.faction) {
          const [a, b] = [p0.faction, p1.faction].sort();
          const k = `${a} vs ${b}`;
          pairN[k] = (pairN[k] || 0) + 1;
          if ((r.winner === 0 && p0.faction === a) || (r.winner === 1 && p1.faction === a)) {
            pairWins[k] = (pairWins[k] || 0) + 1;
          }
        }
      }
    }
  }

  const combined = {};
  for (const [k, n] of Object.entries(pairN)) {
    combined[k] = +((pairWins[k] || 0) / n * 100).toFixed(1);
  }
  const activeEvos = DATA.characters.filter(c => evoPerChar[c.code] > 0).length;
  const zeroEvos = DATA.characters.filter(c => evoPerChar[c.code] === 0).map(c => c.name);
  const guardPct = Object.fromEntries(MONO_PRESETS.map(p => [
    p.guardianCode,
    +(gWins[p.guardianCode] / gGames[p.guardianCode] * 100).toFixed(1),
  ]));

  return {
    totalGames,
    avgTurns: +(totalTurns / totalGames).toFixed(1),
    p1Pct: +(p1Wins / totalGames * 100).toFixed(1),
    p2Pct: +(p2Wins / totalGames * 100).toFixed(1),
    drawPct: +(draws / totalGames * 100).toFixed(1),
    evoPct: +(evoWins / totalGames * 100).toFixed(1),
    koPct: +(koWins / totalGames * 100).toFixed(1),
    facPct: Object.fromEntries(FACTIONS.map(f => [f, +(facWins[f] / facGames[f] * 100).toFixed(1)])),
    guardPct,
    combined,
    sporePopsAvg: +(totalSporePops / totalGames).toFixed(2),
    directHitsAvg: +(totalDirect / totalGames).toFixed(2),
    reactionsAvg: +(totalReactions / totalGames).toFixed(2),
    activeEvos,
    totalChars: DATA.characters.length,
    zeroEvos,
  };
}

function runSplashSuite() {
  const nPer = 8;
  let splashWins = 0, monoWins = 0, total = 0;
  for (const sp of MONO_PRESETS) {
    for (const mp of MONO_PRESETS) {
      for (let i = 0; i < nPer; i++) {
        const sFirst = (i % 2 === 0);
        const r = sFirst
          ? playOne(sp, mp, 50000 + total, { splash0: true })
          : playOne(mp, sp, 50000 + total, { splash1: true });
        total += 1;
        if (r.winner === (sFirst ? 0 : 1)) splashWins += 1;
        else if (r.winner !== -1) monoWins += 1;
      }
    }
  }
  return { total, splashPct: +(splashWins / total * 100).toFixed(1), monoPct: +(monoWins / total * 100).toFixed(1) };
}

function runGuardianAb() {
  const nPerOpp = 12;
  const out = {};
  for (const p of MONO_PRESETS) {
    let aWins = 0, total = 0;
    for (const opp of MONO_PRESETS) {
      for (let i = 0; i < nPerOpp; i++) {
        const evoFirst = (i % 2 === 0);
        const r = evoFirst
          ? playOne(p, opp, 90000 + total, { allowGuardianEvo: [true, false] })
          : playOne(opp, p, 90000 + total, { allowGuardianEvo: [false, true] });
        total += 1;
        if (r.winner === (evoFirst ? 0 : 1)) aWins += 1;
      }
    }
    out[p.guardianCode] = { name: GUARD_MAP[p.guardianCode].name, total, withEvoPct: +(aWins / total * 100).toFixed(1) };
  }
  return out;
}

const mono = runMono();
const splash = runSplash ? runSplashSuite() : null;
const ab = runAb ? runGuardianAb() : null;

if (jsonOut) {
  console.log(JSON.stringify({ version: DATA.meta.version, mono, splash, ab }, null, 2));
  process.exit(0);
}

console.log(`=== Primordia v${DATA.meta.version} JS-Engine Simulator (${mono.totalGames} Mono-Partien, 6 Hüter) ===`);
console.log(`  Ø Züge: ${mono.avgTurns} | P1: ${mono.p1Pct}% / P2: ${mono.p2Pct}% | Remis: ${mono.drawPct}%`);
console.log(`  Siegart: Evo ${mono.evoPct}% | K.O. ${mono.koPct}%`);
console.log(`  Fraktionen: Pilze ${mono.facPct.Pilze}% | Pflanzen ${mono.facPct.Pflanzen}% | Bakterien ${mono.facPct.Bakterien}%`);
console.log(`  Sporen-Durchbrüche/Partie: ${mono.sporePopsAvg} | Direktangriffe: ${mono.directHitsAvg} | Reaktionen: ${mono.reactionsAvg}`);
console.log(`  Aktive Evos: ${mono.activeEvos}/${mono.totalChars} | Nie ausgelöst: ${mono.zeroEvos.join(", ") || "keine"}`);

console.log("\n--- Per-Hüter Winrates ---");
for (const p of MONO_PRESETS) {
  const pct = mono.guardPct[p.guardianCode];
  const g = GUARD_MAP[p.guardianCode];
  console.log(`  ${g.code} ${g.name.padEnd(22)} (${g.faction.padEnd(9)}): ${pct.toFixed(1)}%`);
}

console.log("\n--- Kombinierte Fraktions-Matchups ---");
for (const [k, v] of Object.entries(mono.combined)) {
  const flag = (v < 43 || v > 57) ? "  [OUT]" : "  [OK]";
  console.log(`  ${k.padEnd(24)} ${v.toFixed(1)}% / ${(100 - v).toFixed(1)}%${flag}`);
}

if (splash) {
  console.log(`\n--- Splash-Check (${splash.total} Partien) ---`);
  console.log(`  Splash: ${splash.splashPct}% | Mono: ${splash.monoPct}%`);
}

if (ab) {
  console.log("\n--- Hüter-Evo A/B (mit Evo vs. ohne Evo) ---");
  for (const [code, r] of Object.entries(ab)) {
    const flag = r.withEvoPct > 52 ? "  [OK]" : "  [LOW]";
    console.log(`  ${code} ${r.name.padEnd(22)} ${r.withEvoPct.toFixed(1)}% (${r.total} Partien)${flag}`);
  }
}
