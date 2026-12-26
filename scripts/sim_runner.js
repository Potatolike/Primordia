#!/usr/bin/env node
/* Primordia v7.0 — Headless Tournament Simulator (einheitliche JS-Engine!)
 * Lädt EXAKT dieselbe website/data.js & website/engine.js wie die Browser-App!
 * Nutzung: node scripts/sim_runner.js [gamesPerPair=100] [--splash] [--ab] [--json]
 */
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const ROOT = path.resolve(__dirname, "..");
const dataSrc = fs.readFileSync(path.join(ROOT, "website", "data.js"), "utf8");
const engineSrc = fs.readFileSync(path.join(ROOT, "website", "engine.js"), "utf8");

// Lade data.js und engine.js in eine gemeinsame VM-Sandbox mit window = globalThis
const sandbox = {
  console,
  Math,
  Date,
  Set,
  Map,
  Object,
  Array,
  JSON,
  Number,
  String,
  Boolean,
  Error,
  RegExp,
};
sandbox.window = sandbox;
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(dataSrc, sandbox, { filename: "website/data.js" });
vm.runInContext(engineSrc, sandbox, { filename: "website/engine.js" });

const DATA = sandbox.PRIMORDIA_DATA;
const ENG = sandbox.PrimordiaEngine;
const FACTIONS = ["Pilze", "Pflanzen", "Bakterien"];
const GUARD_BY_FAC = Object.fromEntries(DATA.guardians.map(g => [g.faction, g]));

// CLI args
const args = process.argv.slice(2);
const gamesPerPair = parseInt(args.find(a => /^\d+$/.test(a)) || "100", 10);
const runSplash = args.includes("--splash");
const runAb = args.includes("--ab");
const jsonOut = args.includes("--json");

// Seeded helper for splash decks
function makeSplashDeck(faction, seed) {
  let s = seed >>> 0;
  const rng = () => {
    s = (s + 0x6D2B79F5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const own = DATA.characters.filter(c => c.faction === faction);
  const other = DATA.characters.filter(c => c.faction !== faction);
  const deck = [];
  const counts = {};
  for (const sp of own) {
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
  return { guardianCode: GUARD_BY_FAC[faction].code, deck };
}

function playOne(fac0, fac1, seed, opts = {}) {
  const d0 = opts.splash0 ? makeSplashDeck(fac0, seed * 7 + 1) : ENG.makePresetDeck(fac0, false);
  const d1 = opts.splash1 ? makeSplashDeck(fac1, seed * 7 + 2) : ENG.makePresetDeck(fac1, false);
  const st = ENG.newGame(d0.guardianCode, d0.deck, d1.guardianCode, d1.deck, fac0, fac1, seed, {
    interactiveReactions: false,
    allowGuardianEvo: opts.allowGuardianEvo || [true, true],
  });
  // Mulligan
  ENG.aiStep(st, 0);
  ENG.aiStep(st, 1);

  let guard = 0;
  const maxTurns = 80;
  while (st.phase === "main" && st.turnNumber <= maxTurns && guard < 1600) {
    guard += 1;
    const active = st.activePlayer;
    ENG.aiStep(st, active);
  }
  if (st.phase !== "over") {
    return {
      winner: -1,
      winType: "draw",
      turns: st.turnNumber,
      stats: st.stats,
      gEvo: [st.players[0].guardianEvolved, st.players[1].guardianEvolved],
    };
  }
  const winType = st.winReason.includes("Evolutionskarten") ? "evo" : "ko";
  return {
    winner: st.winner,
    winType,
    turns: st.turnNumber,
    stats: st.stats,
    gEvo: [st.players[0].guardianEvolved, st.players[1].guardianEvolved],
  };
}

function runMono() {
  const totalGames = gamesPerPair * 9;
  const facWins = { Pilze: 0, Pflanzen: 0, Bakterien: 0 };
  const facGames = { Pilze: 0, Pflanzen: 0, Bakterien: 0 };
  const matrix = {};
  const mirrorStats = {};
  const evoPerChar = {};
  for (const c of DATA.characters) evoPerChar[c.code] = 0;

  let p1Wins = 0, p2Wins = 0, draws = 0;
  let evoWins = 0, koWins = 0;
  let totalTurns = 0, totalSporePops = 0, totalDirect = 0, totalReactions = 0;
  let comebackGames = 0;

  for (const f0 of FACTIONS) {
    matrix[f0] = {};
    for (const f1 of FACTIONS) {
      let w0 = 0, w1 = 0, evo = 0, ko = 0;
      for (let i = 0; i < gamesPerPair; i++) {
        const seed = 10000 + FACTIONS.indexOf(f0) * 1000 + FACTIONS.indexOf(f1) * 200 + i;
        const r = playOne(f0, f1, seed);
        totalTurns += r.turns;
        totalSporePops += r.stats.sporePops;
        totalDirect += r.stats.directHits;
        totalReactions += r.stats.reactionsTriggered;
        if (r.stats.comebackTurns[0] > 0 || r.stats.comebackTurns[1] > 0) comebackGames += 1;
        for (const side of [0, 1]) {
          for (const [code, cnt] of Object.entries(r.stats.evoTriggered[side])) {
            evoPerChar[code] = (evoPerChar[code] || 0) + cnt;
          }
        }
        facGames[f0] += 1;
        facGames[f1] += 1;
        if (r.winner === 0) { w0 += 1; p1Wins += 1; facWins[f0] += 1; }
        else if (r.winner === 1) { w1 += 1; p2Wins += 1; facWins[f1] += 1; }
        else draws += 1;
        if (r.winType === "evo") { evo += 1; evoWins += 1; }
        else if (r.winType === "ko") { ko += 1; koWins += 1; }
      }
      matrix[f0][f1] = { w0, w1, n: gamesPerPair, p0Pct: +(w0 / gamesPerPair * 100).toFixed(1), evoPct: +(evo / gamesPerPair * 100).toFixed(1) };
      if (f0 === f1) mirrorStats[f0] = { p1Pct: +(w0 / gamesPerPair * 100).toFixed(1), evoPct: +(evo / gamesPerPair * 100).toFixed(1), koPct: +(ko / gamesPerPair * 100).toFixed(1) };
    }
  }

  // Kombinierte Matchups (A vs B über beide Sitzpositionen gemittelt)
  const combined = {};
  for (let i = 0; i < FACTIONS.length; i++) {
    for (let j = i + 1; j < FACTIONS.length; j++) {
      const a = FACTIONS[i], b = FACTIONS[j];
      const aWins = matrix[a][b].w0 + matrix[b][a].w1;
      const tot = matrix[a][b].n + matrix[b][a].n;
      combined[`${a} vs ${b}`] = +(aWins / tot * 100).toFixed(1);
    }
  }

  const activeEvos = DATA.characters.filter(c => evoPerChar[c.code] > 0).length;
  const zeroEvos = DATA.characters.filter(c => evoPerChar[c.code] === 0).map(c => c.name);

  return {
    totalGames,
    avgTurns: +(totalTurns / totalGames).toFixed(1),
    p1Pct: +(p1Wins / totalGames * 100).toFixed(1),
    p2Pct: +(p2Wins / totalGames * 100).toFixed(1),
    drawPct: +(draws / totalGames * 100).toFixed(1),
    evoPct: +(evoWins / totalGames * 100).toFixed(1),
    koPct: +(koWins / totalGames * 100).toFixed(1),
    facPct: Object.fromEntries(FACTIONS.map(f => [f, +(facWins[f] / facGames[f] * 100).toFixed(1)])),
    matrix,
    combined,
    mirrorStats,
    sporePopsAvg: +(totalSporePops / totalGames).toFixed(2),
    directHitsAvg: +(totalDirect / totalGames).toFixed(2),
    reactionsAvg: +(totalReactions / totalGames).toFixed(2),
    comebackPct: +(comebackGames / totalGames * 100).toFixed(1),
    activeEvos,
    zeroEvos,
    evoPerChar,
  };
}

function runSplashSuite() {
  const nPer = 33;
  let splashWins = 0, monoWins = 0, total = 0;
  for (const sf of FACTIONS) {
    for (const mf of FACTIONS) {
      for (let i = 0; i < nPer; i++) {
        const sFirst = (i % 2 === 0);
        const r = sFirst
          ? playOne(sf, mf, 50000 + total, { splash0: true })
          : playOne(mf, sf, 50000 + total, { splash1: true });
        total += 1;
        if (r.winner === (sFirst ? 0 : 1)) splashWins += 1;
        else if (r.winner !== -1) monoWins += 1;
      }
    }
  }
  return {
    total,
    splashPct: +(splashWins / total * 100).toFixed(1),
    monoPct: +(monoWins / total * 100).toFixed(1),
  };
}

function runGuardianAb() {
  const nPerOpp = 30;
  const out = {};
  for (const f of FACTIONS) {
    let aWins = 0, total = 0;
    for (const opp of FACTIONS) {
      for (let i = 0; i < nPerOpp; i++) {
        const evoFirst = (i % 2 === 0);
        const r = evoFirst
          ? playOne(f, opp, 90000 + total, { allowGuardianEvo: [true, false] })
          : playOne(opp, f, 90000 + total, { allowGuardianEvo: [false, true] });
        total += 1;
        if (r.winner === (evoFirst ? 0 : 1)) aWins += 1;
      }
    }
    out[f] = { total, withEvoPct: +(aWins / total * 100).toFixed(1) };
  }
  return out;
}

const mono = runMono();
const splash = runSplashSuite ? (runSplash ? runSplashSuite() : null) : null;
const ab = runAb ? runGuardianAb() : null;

if (jsonOut) {
  console.log(JSON.stringify({ version: DATA.meta.version, mono, splash, ab }, null, 2));
  process.exit(0);
}

console.log(`=== Primordia v${DATA.meta.version} JS-Engine Simulator (${mono.totalGames} Mono-Partien) ===`);
console.log(`  Ø Züge: ${mono.avgTurns} | P1: ${mono.p1Pct}% / P2: ${mono.p2Pct}% | Remis: ${mono.drawPct}%`);
console.log(`  Siegart: Evo ${mono.evoPct}% | K.O. ${mono.koPct}%`);
console.log(`  Fraktionen: Pilze ${mono.facPct.Pilze}% | Pflanzen ${mono.facPct.Pflanzen}% | Bakterien ${mono.facPct.Bakterien}%`);
console.log(`  Sporen-Durchbrüche/Partie: ${mono.sporePopsAvg} | Direktangriffe: ${mono.directHitsAvg} | Reaktionen: ${mono.reactionsAvg} | Comeback-Spiele: ${mono.comebackPct}%`);
console.log(`  Aktive Evos: ${mono.activeEvos}/30 | Nie ausgelöst: ${mono.zeroEvos.join(", ") || "keine"}`);

console.log("\n--- Kombinierte Matchups (beide Sitzpositionen) ---");
for (const [k, v] of Object.entries(mono.combined)) {
  const flag = (v < 43 || v > 57) ? "  [OUT]" : "  [OK]";
  console.log(`  ${k.padEnd(24)} ${v.toFixed(1)}% / ${(100 - v).toFixed(1)}%${flag}`);
}

console.log("\n--- Mirrors (P1% | Evo% | K.O.%) ---");
for (const [f, m] of Object.entries(mono.mirrorStats)) {
  const flag = (m.p1Pct < 44 || m.p1Pct > 56) ? "  [OUT]" : "  [OK]";
  console.log(`  ${f.padEnd(10)} P1 ${m.p1Pct.toFixed(1)}% | Evo ${m.evoPct.toFixed(1)}% | K.O. ${m.koPct.toFixed(1)}%${flag}`);
}

if (splash) {
  console.log(`\n--- Splash-Check (${splash.total} Partien) ---`);
  console.log(`  Splash: ${splash.splashPct}% | Mono: ${splash.monoPct}%`);
}

if (ab) {
  console.log("\n--- Hüter-Evo A/B (mit Evo vs. ohne Evo) ---");
  for (const [f, r] of Object.entries(ab)) {
    const flag = r.withEvoPct > 52 ? "  [OK]" : "  [LOW]";
    console.log(`  ${f.padEnd(10)} ${r.withEvoPct.toFixed(1)}% (${r.total} Partien)${flag}`);
  }
}
