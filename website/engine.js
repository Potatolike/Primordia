/* Primordia v6.0 — Reine JavaScript-Spiel-Engine & Taktische KI (100 % Browser-lokal)
 * 1:1 Portierung der Primordia v6.0 Regeln: Fair-Start (P1=1T / P2=2T), Direktangriff bei leerem Feld,
 * Verdrängung max. 1 HP, Schildkarten (verdeckt unterlegen), 90° Tappen, Bleib-auf-Feld-Evolution (1x/Char.),
 * 5/5-Ersetzen, Splash-Anti-Ramp (gainRes nur eigene Fraktion), 2-HP-Deckerschöpfung & Geheimhand-Serialisierung.
 */
(() => {
  "use strict";

  const DATA = window.PRIMORDIA_DATA;
  const META = DATA.meta;
  const TAKT = DATA.takt;
  const CHAR_MAP = Object.fromEntries(DATA.characters.map(c => [c.code, c]));
  const GUARD_MAP = Object.fromEntries(DATA.guardians.map(g => [g.code, g]));
  const GUARD_BY_FAC = Object.fromEntries(DATA.guardians.map(g => [g.faction, g]));

  // Seedable PRNG (Mulberry32)
  function mulberry32(seed) {
    let a = seed >>> 0;
    return () => {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function shuffle(arr, rng) {
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(rng() * (i + 1));
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    return arr;
  }

  function makePresetDeck(faction, splash = false) {
    const p = DATA.presets.find(x => x.faction === faction && Boolean(x.splash) === Boolean(splash));
    if (p) return { guardianCode: p.guardianCode, deck: [...p.deck] };
    const g = GUARD_BY_FAC[faction];
    const deck = [];
    for (const spec of DATA.characters) {
      if (spec.faction !== faction) continue;
      const n = spec.rarity === "Common" ? 3 : 2;
      for (let i = 0; i < n; i++) deck.push(spec.code);
    }
    return { guardianCode: g.code, deck };
  }

  function validateDeck(guardianCode, deckCodes, sealed = false) {
    const g = GUARD_MAP[guardianCode];
    if (!g) return { ok: false, msg: "Ungültiger Hüter.", splash: 0 };
    if (!Array.isArray(deckCodes) || deckCodes.length !== META.deckSize) {
      const len = Array.isArray(deckCodes) ? deckCodes.length : 0;
      return { ok: false, msg: `Deck braucht genau ${META.deckSize} Karten (${len}/${META.deckSize}).`, splash: 0 };
    }
    const cnt = {};
    let splash = 0;
    for (const code of deckCodes) {
      const c = CHAR_MAP[code];
      if (!c) return { ok: false, msg: `Unbekannte Karte: ${code}`, splash };
      cnt[code] = (cnt[code] || 0) + 1;
      if (cnt[code] > META.maxCopies) {
        return { ok: false, msg: `Max. ${META.maxCopies}× ${c.name} erlaubt.`, splash };
      }
      if (c.faction !== g.faction) splash++;
    }
    if (!sealed && splash > META.maxSplash) {
      return { ok: false, msg: `Max. ${META.maxSplash} Fremdkarten erlaubt (${splash}).`, splash };
    }
    return {
      ok: true,
      splash,
      msg: sealed ? `Gültiges Sealed-Deck (${splash} Splash)` : `Gültiges Deck (${deckCodes.length}/${META.deckSize} · ${splash} Splash)`,
    };
  }

  function splashCost(charCard, guardianFaction) {
    if (charCard.faction === guardianFaction) return charCard.cost;
    return (Math.ceil(charCard.cost / TAKT[charCard.faction]) + 1) * TAKT[guardianFaction];
  }

  function summonCost(p, c) {
    if (c.faction === p.faction) return c.cost;
    return (Math.ceil(c.cost / TAKT[c.faction]) + 1) * TAKT[p.faction];
  }

  function gainRes(p, sourceFaction, rawAmt) {
    // Splash-Anti-Ramp: Ressourcen-Effekte (+MP/+WP/+ATP) wirken nur für die eigene Fraktion
    if (p.faction !== sourceFaction) return 0;
    p.resPool += rawAmt;
    return rawAmt;
  }

  function effectiveActCost(p, c) {
    if (c.freeActivationReady) return 0;
    const base = c.faction === p.faction
      ? c.actCost
      : Math.ceil(c.actCost / TAKT[c.faction]) * TAKT[p.faction];
    const discount = (p.faction === "Pilze" && p.guardianEvolved && !p.firstActDiscountUsed && base > 0) ? 1 : 0;
    return Math.max(0, base - discount) + (c.infektion >= 2 ? TAKT[p.faction] : 0);
  }

  function addLog(st, msg) {
    st.log.push(`[Z${st.turnNumber}] ${msg}`);
    if (st.log.length > 160) st.log = st.log.slice(-160);
  }

  function makeCard(st, code) {
    const s = CHAR_MAP[code];
    st.uidSeq += 1;
    return {
      uid: `c${st.uidSeq}`,
      code,
      name: s.name,
      faction: s.faction,
      rarity: s.rarity,
      cost: s.cost,
      maxHp: s.hp,
      hp: s.hp,
      actCost: s.actCost,
      isPassive: s.isPassive,
      spores: 0,
      symbiose: 0,
      infektion: 0,
      paralyzed: false, // 90° getappt
      shieldCards: 0,
      evolved: false,
      activatedThisTurn: false,
      freeActivationReady: false,
      dealtDmgWithInf: false,
    };
  }

  function addShieldG(p, cnt = 1) {
    const cap = META.shieldCardCap || 2;
    const before = p.guardianShieldCards;
    p.guardianShieldCards = Math.min(cap, p.guardianShieldCards + cnt);
    return p.guardianShieldCards - before;
  }

  function addShieldC(c, cnt = 1) {
    const cap = META.shieldCardCap || 2;
    const before = c.shieldCards;
    c.shieldCards = Math.min(cap, c.shieldCards + cnt);
    return c.shieldCards - before;
  }

  function newGame(guard0, deck0, guard1, deck1, name0 = "Spieler 1", name1 = "Spieler 2", seed = null) {
    const s = seed === null ? (Date.now() ^ Math.floor(Math.random() * 0xFFFFFFFF)) : seed;
    const rng = mulberry32(s);
    const st = {
      players: [],
      turnNumber: 1,
      activePlayer: 0,
      phase: "mulligan",
      winner: null,
      winReason: "",
      log: [],
      uidSeq: 0,
      rng,
    };
    const setups = [
      { idx: 0, gc: guard0, dc: deck0, nm: name0, startTakt: META.p1StartingTakt ?? 1 },
      { idx: 1, gc: guard1, dc: deck1, nm: name1, startTakt: META.p2StartingTakt ?? 2 },
    ];
    for (const { idx, gc, dc, nm, startTakt } of setups) {
      const g = GUARD_MAP[gc];
      const cards = shuffle(dc.map(code => makeCard(st, code)), rng);
      const rdeck = Array(30).fill("RES");
      st.players.push({
        idx,
        name: nm,
        faction: g.faction,
        guardianCode: gc,
        guardianName: g.name,
        guardianHp: g.hp,
        guardianMaxHp: g.hp,
        resType: g.resType,
        resPerRound: g.resPerRound,
        evoResBonus: g.evoResBonus,
        evoBurst: g.evoBurst,
        resPool: TAKT[g.faction] * startTakt,
        guardianEvolved: false,
        guardianUsed: false,
        ek: 0,
        ekUnderGuardian: 0,
        guardianInfektion: 0,
        guardianShieldCards: 0,
        bonusNextDamage: 0,
        dmgBoostAll: 0,
        firstSummonDone: false,
        firstActDiscountUsed: false,
        mulliganDone: false,
        deck: cards,
        hand: [],
        board: [],
        discard: [],
        resDeck: rdeck,
        resDiscard: [],
        resSpentTurn: 0,
        markersRemovedTurn: 0,
        hpHealedTurn: 0,
        abilitiesUsedTurn: 0,
        dmgDealtTurn: 0,
        oppKilledTurn: false,
        oppSporePoppedTurn: false,
        turnCount: 0,
      });
    }
    for (const p of st.players) drawCards(st, p, META.openingHand);
    addLog(st, `Partie gestartet: ${name0} (${st.players[0].faction}) vs. ${name1} (${st.players[1].faction}).`);
    return st;
  }

  function findCard(list, uid) {
    if (!uid) return null;
    return list.find(c => c.uid === uid) || null;
  }

  function removeFromList(list, item) {
    const idx = list.indexOf(item);
    if (idx >= 0) list.splice(idx, 1);
  }

  function checkWin(st) {
    if (st.phase === "over" || st.players.length < 2) return;
    const [p0, p1] = st.players;
    if (p0.ek >= META.evoToWin) {
      st.phase = "over"; st.winner = 0; st.winReason = "10 Evolutionskarten gesammelt!";
    } else if (p1.ek >= META.evoToWin) {
      st.phase = "over"; st.winner = 1; st.winReason = "10 Evolutionskarten gesammelt!";
    } else if (p1.guardianHp <= 0) {
      st.phase = "over"; st.winner = 0; st.winReason = `${p1.guardianName} auf 0 HP!`;
    } else if (p0.guardianHp <= 0) {
      st.phase = "over"; st.winner = 1; st.winReason = `${p0.guardianName} auf 0 HP!`;
    }
    if (st.phase === "over") addLog(st, `SIEG für ${st.players[st.winner].name}: ${st.winReason}`);
  }

  function drawCards(st, p, n = 1) {
    for (let i = 0; i < n; i++) {
      if (p.deck.length === 0 && p.discard.length > 0) {
        p.deck = p.discard.slice();
        p.discard = [];
        for (const x of p.deck) {
          x.hp = x.maxHp; x.spores = 0; x.symbiose = 0; x.infektion = 0;
          x.paralyzed = false; x.shieldCards = 0; x.evolved = false;
          x.activatedThisTurn = false; x.freeActivationReady = false;
          x.dealtDmgWithInf = false;
        }
        shuffle(p.deck, st.rng);
        p.guardianHp -= META.reshufflePenalty;
        addLog(st, `${p.name} mischt den Ablagestapel neu (−${META.reshufflePenalty} HP Erschöpfung).`);
      }
      if (p.deck.length > 0) {
        p.hand.push(p.deck.shift());
      } else {
        p.guardianHp -= META.emptyPenalty;
        addLog(st, `${p.name}: Deck & Ablage leer (−${META.emptyPenalty} HP).`);
      }
    }
    checkWin(st);
  }

  function revealRes(st, p) {
    const amt = p.resPerRound + (p.guardianEvolved ? p.evoResBonus : 0);
    for (let i = 0; i < amt; i++) {
      if (p.resDeck.length === 0) {
        p.resDeck = p.resDiscard;
        p.resDiscard = [];
        shuffle(p.resDeck, st.rng);
      }
      if (p.resDeck.length > 0) {
        p.resDiscard.push(p.resDeck.shift());
        p.resPool += 1;
      }
    }
    addLog(st, `${p.name} deckt +${amt} ${p.resType} auf (Pool: ${p.resPool}).`);
  }

  function dmgGuardian(st, att, df, amount, ignoreEff = false, isDot = false, isDirect = false) {
    let amt = amount;
    if (amt <= 0) return 0;
    if (att && !isDot) {
      if (att.bonusNextDamage > 0) { amt += att.bonusNextDamage; att.bonusNextDamage = 0; }
      amt += att.dmgBoostAll;
    }
    if (!isDot && !ignoreEff && df.guardianShieldCards > 0) {
      df.guardianShieldCards -= 1;
      addLog(st, `Schildkarte fängt ${amt} Schaden an ${df.guardianName} komplett ab!`);
      return 0;
    }
    if (amt <= 0) return 0;
    df.guardianHp -= amt;
    if (att) att.dmgDealtTurn += amt;
    if (isDirect) addLog(st, `Direktangriff! −${amt} HP an ${df.guardianName}.`);
    checkWin(st);
    return amt;
  }

  function dmgChar(st, att, df, t, amount, ignoreSym = false, overflow = false, isDot = false) {
    let amt = amount;
    if (!df.board.includes(t) || amt <= 0) return 0;
    if (att && !isDot) {
      if (att.bonusNextDamage > 0) { amt += att.bonusNextDamage; att.bonusNextDamage = 0; }
      amt += att.dmgBoostAll;
    }
    if (!isDot && !ignoreSym && t.shieldCards > 0) {
      t.shieldCards -= 1;
      addLog(st, `Schildkarte fängt ${amt} Schaden an ${t.name} komplett ab!`);
      return 0;
    }
    if (!ignoreSym && t.symbiose > 0) {
      const b = Math.min(t.symbiose, amt);
      t.symbiose -= b; amt -= b;
    }
    if (amt <= 0) return 0;
    const hpBefore = t.hp;
    t.hp -= amt;
    if (att) att.dmgDealtTurn += amt;
    if (t.hp <= 0) {
      const ov = Math.max(0, amt - hpBefore);
      removeFromList(df.board, t);
      t.shieldCards = 0; t.evolved = false;
      df.discard.push(t);
      if (att) att.oppKilledTurn = true;
      addLog(st, `${t.name} wurde besiegt.`);
      if (overflow && ov > 0 && att) dmgGuardian(st, att, df, ov);
    }
    return amt;
  }

  function addMarker(st, att, df, t, marker, cnt = 1, ignoreSym = false, ignoreImm = false) {
    if (!df.board.includes(t) || cnt <= 0) return 0;
    if ((marker === "spores" || marker === "infektion" || marker === "paralyzed") && !ignoreSym && !ignoreImm && t.shieldCards > 0) {
      t.shieldCards -= 1;
      addLog(st, `Schildkarte blockt negativen Effekt auf ${t.name}!`);
      return 0;
    }
    let applied = 0;
    for (let i = 0; i < cnt; i++) {
      if (!df.board.includes(t)) break;
      if ((marker === "spores" || marker === "infektion" || marker === "paralyzed") && !ignoreSym && t.symbiose > 0) {
        t.symbiose -= 1;
        continue;
      }
      if (marker === "symbiose") {
        if (t.symbiose < 3) { t.symbiose += 1; applied += 1; }
      } else if (marker === "spores") {
        t.spores += 1; applied += 1;
        if (t.spores >= 3) {
          if (df.faction === "Bakterien" && df.guardianEvolved && t.faction === "Bakterien") {
            t.spores = 0;
            dmgChar(st, att, df, t, 2, true);
            addLog(st, `Resistenz! ${t.name} überlebt 3 Sporen (−2 HP).`);
          } else {
            removeFromList(df.board, t);
            t.shieldCards = 0; t.evolved = false;
            df.discard.push(t);
            att.oppKilledTurn = true;
            att.oppSporePoppedTurn = true;
            let dmg = META.sporeBreakthroughDmg;
            if (att.faction === "Pilze" && att.guardianEvolved) {
              dmg += 1;
              att.resPool += 1;
            }
            addLog(st, `Sporen-Durchbruch! ${t.name} entfernt → −${dmg} HP an ${df.guardianName}.`);
            dmgGuardian(st, att, df, dmg);
          }
          break;
        }
      } else if (marker === "infektion") {
        t.infektion += 1; applied += 1;
      } else if (marker === "paralyzed") {
        t.paralyzed = true; applied += 1;
      }
    }
    return applied;
  }

  function addGInf(st, df, cnt = 1, ignoreImm = false) {
    if (!ignoreImm && df.guardianShieldCards > 0) {
      df.guardianShieldCards -= 1;
      addLog(st, `Schildkarte blockt Infektion auf ${df.guardianName}!`);
      return 0;
    }
    const add = Math.min(cnt, Math.max(0, META.guardianInfCap - df.guardianInfektion));
    df.guardianInfektion += add;
    return add;
  }

  function healG(p, amt) {
    if (amt >= 2 && p.guardianInfektion > 0) {
      p.guardianInfektion -= 1;
      p.markersRemovedTurn += 1;
    }
    const before = p.guardianHp;
    p.guardianHp = Math.min(p.guardianMaxHp, p.guardianHp + amt);
    const h = p.guardianHp - before;
    p.hpHealedTurn += h;
    return h;
  }

  function healC(p, c, amt, capExtra = 0) {
    const before = c.hp;
    c.hp = Math.min(c.maxHp + capExtra, c.hp + amt);
    const h = c.hp - before;
    p.hpHealedTurn += h;
    return h;
  }

  function cleanseC(p, c, maxR = 99) {
    let rem = 0;
    while (c.spores > 0 && rem < maxR) { c.spores -= 1; rem += 1; }
    while (c.infektion > 0 && rem < maxR) { c.infektion -= 1; rem += 1; }
    if (c.paralyzed && rem < maxR) { c.paralyzed = false; rem += 1; }
    p.markersRemovedTurn += rem;
    return rem;
  }

  function startTurn(st, pIdx) {
    const p = st.players[pIdx];
    const opp = st.players[1 - pIdx];
    st.activePlayer = pIdx;
    p.turnCount += 1;
    p.resSpentTurn = 0; p.markersRemovedTurn = 0; p.hpHealedTurn = 0;
    p.abilitiesUsedTurn = 0; p.dmgDealtTurn = 0;
    p.oppKilledTurn = false; p.oppSporePoppedTurn = false;
    p.guardianUsed = false; p.firstSummonDone = false; p.firstActDiscountUsed = false;
    p.bonusNextDamage = 0; p.dmgBoostAll = 0;
    for (const c of p.board) {
      c.activatedThisTurn = false;
      c.freeActivationReady = false;
    }

    if (p.guardianInfektion > 0) {
      dmgGuardian(st, opp, p, p.guardianInfektion, true, true);
      p.guardianInfektion = Math.max(0, p.guardianInfektion - 1);
    }
    for (const c of p.board.slice()) {
      if (c.infektion > 0) {
        dmgChar(st, opp, p, c, c.infektion, true, false, true);
        if (p.board.includes(c)) c.infektion = Math.max(0, c.infektion - 1);
      }
    }
    if (st.phase === "over") return;
    for (const c of p.board.slice()) {
      if (c.code === "PRM-C027") {
        dmgGuardian(st, p, opp, 1);
        gainRes(p, "Bakterien", 1);
        addLog(st, `Helicobacter pylori: −1 HP an ${opp.guardianName}, +1 ATP.`);
      }
    }
    if (st.phase === "over") return;
    if (!(pIdx === 0 && p.turnCount === 1)) drawCards(st, p, 1);
    if (st.phase === "over") return;
    revealRes(st, p);
  }

  function endTurn(st, skipCrowd = false) {
    const p = st.players[st.activePlayer];
    const opp = st.players[1 - st.activePlayer];
    if (!skipCrowd && st.turnNumber >= 2 && p.board.length > opp.board.length) {
      const dmg = Math.min(META.crowdDamageCap, p.board.length - opp.board.length);
      dmgGuardian(st, p, opp, dmg);
      addLog(st, `Verdrängung: −${dmg} HP an ${opp.guardianName}.`);
    }
    while (p.hand.length > META.handLimit) {
      p.discard.push(p.hand.pop());
    }
    for (const c of p.board) {
      c.paralyzed = false;
    }
    if (st.phase === "over") return;
    const nxt = 1 - st.activePlayer;
    if (nxt === 0) st.turnNumber += 1;
    startTurn(st, nxt);
  }

  function checkEvoReady(st, pIdx, c) {
    const p = st.players[pIdx];
    const opp = st.players[1 - pIdx];
    switch (c.code) {
      case "PRM-C001": return opp.board.some(o => o.spores >= 2) || p.oppSporePoppedTurn;
      case "PRM-C002": return p.markersRemovedTurn >= 1 || p.hpHealedTurn >= 2;
      case "PRM-C003": return p.dmgDealtTurn >= 2 || (p.hpHealedTurn >= 1 && p.board.length >= 2);
      case "PRM-C004": return opp.board.filter(o => o.spores >= 1).length >= 2;
      case "PRM-C005": return p.abilitiesUsedTurn >= 2;
      case "PRM-C006": return p.board.length >= 3;
      case "PRM-C007": return c.hp >= 5 && c.symbiose >= 1;
      case "PRM-C008": return opp.board.reduce((s, o) => s + o.spores, 0) >= 3 || p.oppSporePoppedTurn;
      case "PRM-C009": return p.resSpentTurn >= 3;
      case "PRM-C010": return opp.board.some(o => o.paralyzed) && p.board.length >= 2;
      case "PRM-C011": return p.board.reduce((s, x) => s + x.symbiose, 0) >= 3;
      case "PRM-C012": return p.oppKilledTurn;
      case "PRM-C013": return p.markersRemovedTurn >= 1 || p.board.filter(x => x.symbiose >= 1).length >= 2;
      case "PRM-C014": return p.board.length >= 3 || (p.board.reduce((s, x) => s + x.symbiose, 0) >= 2 && opp.board.some(o => o.paralyzed));
      case "PRM-C015": return (p.guardianHp >= 18 || p.hpHealedTurn >= 3) && p.board.length >= 2;
      case "PRM-C016": return opp.board.some(o => o.paralyzed) || p.guardianShieldCards >= 1;
      case "PRM-C017": return p.dmgDealtTurn >= 3;
      case "PRM-C018": return false;
      case "PRM-C019": return p.resSpentTurn >= 6;
      case "PRM-C020": return p.board.reduce((s, x) => s + x.symbiose, 0) >= 3 || p.guardianShieldCards >= 1;
      case "PRM-C021": return opp.board.some(o => o.infektion >= 2) || p.oppKilledTurn;
      case "PRM-C022": return opp.board.reduce((s, o) => s + o.infektion, 0) + opp.guardianInfektion >= 3;
      case "PRM-C023": return p.hpHealedTurn >= 2 || p.resSpentTurn >= 6;
      case "PRM-C024": return opp.board.filter(o => o.paralyzed).length >= 2 || (opp.board.length > 0 && opp.board.every(o => o.paralyzed));
      case "PRM-C025": return p.board.filter(x => x.faction === "Bakterien").length >= 2;
      case "PRM-C026": return c.dealtDmgWithInf;
      case "PRM-C027": return opp.guardianHp <= 15 || opp.guardianInfektion >= 1;
      case "PRM-C028": return p.oppKilledTurn || opp.board.some(o => o.infektion >= 2);
      case "PRM-C029": return c.hp >= 4 && (c.symbiose >= 1 || c.shieldCards >= 1);
      case "PRM-C030": return opp.guardianInfektion >= 2;
      default: return false;
    }
  }

  function doDiscard(st, p, opp, hc, isOwn, tid) {
    const code = hc.code;
    if ((code === "PRM-C009" || code === "PRM-C019" || code === "PRM-C023") && !isOwn) {
      return { ok: false, error: "Dieser Soforteffekt ist nur im eigenen Zug nutzbar." };
    }
    removeFromList(p.hand, hc);
    p.discard.push(hc);
    const ownT = findCard(p.board, tid) || p.board[0] || null;
    const oppT = findCard(opp.board, tid) || opp.board[0] || null;
    switch (code) {
      case "PRM-C001":
        if (isOwn) gainRes(p, "Pilze", 1);
        else if (oppT) addMarker(st, p, opp, oppT, "spores", 1);
        break;
      case "PRM-C002":
        if (ownT && (ownT.spores + ownT.infektion + (ownT.paralyzed ? 1 : 0)) > 0) cleanseC(p, ownT, 1);
        else gainRes(p, "Pilze", 1);
        break;
      case "PRM-C003":
        if (findCard(p.board, tid)) addShieldC(findCard(p.board, tid), 1);
        else addShieldG(p, 1);
        break;
      case "PRM-C009": gainRes(p, "Pilze", 2); break;
      case "PRM-C005":
        if (ownT) {
          if (ownT.hp < ownT.maxHp) healC(p, ownT, 2);
          else addShieldC(ownT, 1);
        }
        break;
      case "PRM-C006": healG(p, 2); break;
      case "PRM-C007": drawCards(st, p, 1); break;
      case "PRM-C004":
        if (isOwn) gainRes(p, "Pilze", 1);
        else if (oppT && oppT.symbiose > 0) oppT.symbiose -= 1;
        break;
      case "PRM-C008":
        if (oppT) {
          dmgChar(st, p, opp, oppT, 1);
          if (opp.board.includes(oppT)) addMarker(st, p, opp, oppT, "spores", 1);
        } else {
          dmgGuardian(st, p, opp, 1, false, false, true);
        }
        break;
      case "PRM-C010": if (oppT) addMarker(st, p, opp, oppT, "paralyzed", 1); break;
      case "PRM-C011": if (ownT) addMarker(st, p, p, ownT, "symbiose", 1); break;
      case "PRM-C013": if (ownT) cleanseC(p, ownT, 99); break;
      case "PRM-C015":
        if (p.guardianHp < p.guardianMaxHp) healG(p, 2);
        else gainRes(p, "Pflanzen", 2);
        break;
      case "PRM-C019": gainRes(p, "Pflanzen", 2); break;
      case "PRM-C016":
        if (findCard(p.board, tid)) addShieldC(findCard(p.board, tid), 1);
        else addShieldG(p, 1);
        break;
      case "PRM-C017": p.bonusNextDamage += 2; break;
      case "PRM-C020":
        if (ownT) { cleanseC(p, ownT, 1); addShieldC(ownT, 1); }
        else addShieldG(p, 1);
        break;
      case "PRM-C012":
        if (oppT) dmgChar(st, p, opp, oppT, 2);
        else dmgGuardian(st, p, opp, 2, false, false, true);
        break;
      case "PRM-C014": drawCards(st, p, 1); healG(p, 2); break;
      case "PRM-C018":
        if (opp.board.length > 0) for (const t of opp.board.slice()) dmgChar(st, p, opp, t, 1);
        else dmgGuardian(st, p, opp, 1, false, false, true);
        break;
      case "PRM-C021":
        if (oppT && !isOwn) addMarker(st, p, opp, oppT, "infektion", 1);
        else gainRes(p, "Bakterien", 3);
        break;
      case "PRM-C023": gainRes(p, "Bakterien", 3); break;
      case "PRM-C025": if (ownT) cleanseC(p, ownT, 2); break;
      case "PRM-C029": if (ownT) { healC(p, ownT, 2); addShieldC(ownT, 1); } break;
      case "PRM-C022": if (oppT) oppT.symbiose = 0; break;
      case "PRM-C027": dmgGuardian(st, p, opp, 2); break;
      case "PRM-C028":
        if (oppT) {
          dmgChar(st, p, opp, oppT, 2);
          if (opp.board.includes(oppT)) addMarker(st, p, opp, oppT, "infektion", 1);
        } else {
          dmgGuardian(st, p, opp, 2, false, false, true);
        }
        break;
      case "PRM-C024":
        if (oppT) addMarker(st, p, opp, oppT, "paralyzed", 1);
        drawCards(st, p, 1);
        break;
      case "PRM-C026":
        if (oppT) dmgChar(st, p, opp, oppT, 2, true);
        else dmgGuardian(st, p, opp, 2, true);
        break;
      case "PRM-C030": addGInf(st, opp, 1); break;
    }
    addLog(st, `${p.name} wirft ${hc.name} ab (Soforteffekt).`);
    return { ok: true, error: null };
  }

  function spendAct(p, c, cost) {
    if (p.faction === "Pilze" && p.guardianEvolved && !p.firstActDiscountUsed && !c.freeActivationReady && c.actCost > 0) {
      p.firstActDiscountUsed = true;
    }
    p.resPool -= cost;
    p.resSpentTurn += cost;
    c.activatedThisTurn = true;
    c.freeActivationReady = false;
    p.abilitiesUsedTurn += 1;
  }

  function doAbility(st, p, opp, c, cost, tid) {
    const code = c.code;
    const ownT = findCard(p.board, tid) || p.board[0] || null;
    const oppT = findCard(opp.board, tid) || opp.board[0] || null;
    switch (code) {
      case "PRM-C001":
        spendAct(p, c, cost);
        if (oppT) {
          dmgChar(st, p, opp, oppT, 1);
          if (opp.board.includes(oppT)) addMarker(st, p, opp, oppT, "spores", 2);
        } else {
          dmgGuardian(st, p, opp, 1, false, false, true);
        }
        break;
      case "PRM-C002":
        spendAct(p, c, cost);
        if (ownT && (ownT.spores + ownT.infektion + (ownT.paralyzed ? 1 : 0)) > 0) { cleanseC(p, ownT); healC(p, ownT, 1); }
        else if (p.guardianInfektion > 0) { p.guardianInfektion = 0; p.markersRemovedTurn += 1; healG(p, 1); }
        else if (ownT && ownT.hp < ownT.maxHp) healC(p, ownT, 2);
        else healG(p, 2);
        break;
      case "PRM-C003":
        spendAct(p, c, cost); healG(p, 2);
        if (oppT) dmgChar(st, p, opp, oppT, 2);
        else dmgGuardian(st, p, opp, 2, false, false, true);
        break;
      case "PRM-C009":
        spendAct(p, c, cost); gainRes(p, "Pilze", 1);
        if (ownT) cleanseC(p, ownT, 1);
        break;
      case "PRM-C005": {
        const others = p.board.filter(x => x !== c);
        const other = findCard(others, tid) || others.find(x => !x.isPassive) || null;
        if (!other) return { ok: false, error: "Kein anderer eigener Charakter." };
        spendAct(p, c, cost);
        healC(p, other, 1, 1);
        other.activatedThisTurn = false; other.freeActivationReady = true;
        break;
      }
      case "PRM-C006":
        spendAct(p, c, cost);
        healG(p, (p.faction === "Pilze" && p.guardianEvolved) ? 4 : 3);
        if (ownT) healC(p, ownT, 1, 1);
        if (oppT) addMarker(st, p, opp, oppT, "spores", 1);
        break;
      case "PRM-C007":
        spendAct(p, c, cost); c.hp = Math.min(7, c.hp + 1); c.symbiose = Math.min(3, c.symbiose + 1);
        if (c.hp >= 5) drawCards(st, p, 1);
        break;
      case "PRM-C004":
        spendAct(p, c, cost);
        if (opp.board.length > 0) {
          for (const t of opp.board.slice(0, 2)) {
            t.symbiose = 0;
            dmgChar(st, p, opp, t, 1);
            if (opp.board.includes(t)) addMarker(st, p, opp, t, "spores", 1);
          }
        } else {
          dmgGuardian(st, p, opp, 1, false, false, true);
        }
        break;
      case "PRM-C008":
        spendAct(p, c, cost);
        if (opp.board.length > 0) {
          for (const t of opp.board.slice()) {
            const extra = t.spores >= 2 ? 1 : 0;
            dmgChar(st, p, opp, t, 1);
            if (opp.board.includes(t)) addMarker(st, p, opp, t, "spores", 1 + extra);
          }
        } else {
          dmgGuardian(st, p, opp, 1, false, false, true);
        }
        break;
      case "PRM-C010": {
        if (!oppT) return { ok: false, error: "Kein gegnerisches Ziel." };
        const combo = oppT.paralyzed || oppT.spores > 0;
        spendAct(p, c, cost); addMarker(st, p, opp, oppT, "paralyzed", 1);
        if (opp.board.includes(oppT)) addMarker(st, p, opp, oppT, "spores", 1);
        if (combo) { drawCards(st, p, 1); dmgGuardian(st, p, opp, 1); }
        break;
      }
      case "PRM-C011": {
        spendAct(p, c, cost);
        const cands = p.board.filter(x => x.symbiose < 3);
        if (ownT && cands.includes(ownT)) {
          removeFromList(cands, ownT);
          cands.unshift(ownT);
        }
        for (const x of cands.slice(0, 2)) x.symbiose += 1;
        if (p.board.reduce((s, x) => s + x.symbiose, 0) >= 3) {
          if (opp.board.length > 0) dmgChar(st, p, opp, opp.board[0], 1);
          else dmgGuardian(st, p, opp, 1, false, false, true);
        }
        break;
      }
      case "PRM-C013": {
        spendAct(p, c, cost);
        let rem = 0;
        if (ownT) { const r = cleanseC(p, ownT, 2); healC(p, ownT, r); rem += r; }
        for (const x of p.board) {
          if (rem >= 2) break;
          const r = cleanseC(p, x, 2 - rem); healC(p, x, r); rem += r;
        }
        if (rem === 0) gainRes(p, "Pflanzen", 1);
        break;
      }
      case "PRM-C015":
        spendAct(p, c, cost); healG(p, 3);
        if (ownT) cleanseC(p, ownT, 1);
        if (oppT) dmgChar(st, p, opp, oppT, 1);
        else dmgGuardian(st, p, opp, 1, false, false, true);
        break;
      case "PRM-C019":
        spendAct(p, c, cost); gainRes(p, "Pflanzen", 2);
        if (ownT) {
          if (ownT.hp < ownT.maxHp) healC(p, ownT, 1);
          else addShieldC(ownT, 1);
        }
        break;
      case "PRM-C016":
        spendAct(p, c, cost); addShieldG(p, 1);
        if (oppT) addMarker(st, p, opp, oppT, "paralyzed", 1);
        if (p.guardianShieldCards >= 1) drawCards(st, p, 1);
        break;
      case "PRM-C017":
        spendAct(p, c, cost);
        if (oppT) dmgChar(st, p, opp, oppT, 2);
        else dmgGuardian(st, p, opp, 2, false, false, true);
        p.dmgBoostAll += 1;
        break;
      case "PRM-C020": {
        spendAct(p, c, cost); addShieldG(p, 1);
        if (ownT && ownT.symbiose < 3) ownT.symbiose += 1;
        const bDmg = Math.floor(p.board.reduce((s, x) => s + x.symbiose, 0) / 2);
        if (bDmg > 0) {
          if (oppT) dmgChar(st, p, opp, oppT, bDmg);
          else dmgGuardian(st, p, opp, bDmg, false, false, true);
        }
        break;
      }
      case "PRM-C012":
        spendAct(p, c, cost);
        if (oppT) dmgChar(st, p, opp, oppT, 4, false, true);
        else dmgGuardian(st, p, opp, 4, false, false, true);
        break;
      case "PRM-C014":
        spendAct(p, c, cost); addShieldG(p, 1);
        if (oppT) addMarker(st, p, opp, oppT, "paralyzed", 1);
        drawCards(st, p, 1);
        break;
      case "PRM-C018": {
        spendAct(p, c, cost);
        const hits = opp.board.length;
        removeFromList(p.board, c);
        p.discard.push(c);
        for (const t of opp.board.slice()) dmgChar(st, p, opp, t, 3);
        dmgGuardian(st, p, opp, 3);
        if (hits >= 2) p.ek += META.rareEvoEk;
        addLog(st, `Sporenexplosion! ${hits} Gegner getroffen.`);
        return { ok: true, error: null };
      }
      case "PRM-C021":
        spendAct(p, c, cost);
        if (oppT) {
          dmgChar(st, p, opp, oppT, 1);
          if (opp.board.includes(oppT)) addMarker(st, p, opp, oppT, "infektion", 1);
        } else {
          dmgGuardian(st, p, opp, 1, false, false, true);
        }
        break;
      case "PRM-C023":
        spendAct(p, c, cost); healG(p, 2);
        if (p.hand.length < META.handLimit) drawCards(st, p, 1);
        else gainRes(p, "Bakterien", 2);
        break;
      case "PRM-C025":
        spendAct(p, c, cost); gainRes(p, "Bakterien", 3);
        if (ownT) cleanseC(p, ownT, 1);
        break;
      case "PRM-C029":
        spendAct(p, c, cost);
        if (ownT) { if (ownT.symbiose < 3) ownT.symbiose += 1; healC(p, ownT, 2); }
        if (oppT) dmgChar(st, p, opp, oppT, 1);
        else dmgGuardian(st, p, opp, 1, false, false, true);
        break;
      case "PRM-C022":
        spendAct(p, c, cost);
        if (opp.board.length > 0) {
          for (const t of opp.board.slice(0, 2)) {
            t.symbiose = 0;
            dmgChar(st, p, opp, t, 1);
            if (opp.board.includes(t)) addMarker(st, p, opp, t, "infektion", 1);
          }
        } else {
          dmgGuardian(st, p, opp, 1, false, false, true);
        }
        break;
      case "PRM-C028":
        spendAct(p, c, cost);
        if (oppT) {
          dmgChar(st, p, opp, oppT, 3);
          if (opp.board.includes(oppT)) addMarker(st, p, opp, oppT, "infektion", 1);
        } else {
          dmgGuardian(st, p, opp, 3, false, false, true);
        }
        break;
      case "PRM-C024": {
        spendAct(p, c, cost);
        if (opp.board.length > 0) {
          const ts = opp.board.slice(0, 2);
          for (const t of ts) {
            addMarker(st, p, opp, t, "paralyzed", 1);
            if (opp.board.includes(t)) dmgChar(st, p, opp, t, 1);
          }
          if (ts.length >= 2) drawCards(st, p, 1);
        } else {
          dmgGuardian(st, p, opp, 1, false, false, true);
        }
        break;
      }
      case "PRM-C026":
        spendAct(p, c, cost);
        if (oppT) {
          const d1 = dmgChar(st, p, opp, oppT, 3, true);
          const i1 = opp.board.includes(oppT) ? addMarker(st, p, opp, oppT, "infektion", 1, true, true) : 1;
          if (d1 > 0 && i1 > 0) c.dealtDmgWithInf = true;
        } else {
          dmgGuardian(st, p, opp, 3, true);
          addGInf(st, opp, 1, true);
          c.dealtDmgWithInf = true;
        }
        break;
      case "PRM-C030":
        spendAct(p, c, cost);
        if (opp.guardianInfektion >= 2) dmgGuardian(st, p, opp, 2);
        else addGInf(st, opp, 1);
        for (const t of opp.board.slice()) dmgChar(st, p, opp, t, 1);
        break;
      default:
        return { ok: false, error: "Passive Fähigkeit." };
    }
    addLog(st, `${p.name} aktiviert ${c.name} (${CHAR_MAP[code].abilityName}).`);
    return { ok: true, error: null };
  }

  function applyAction(st, pIdx, action) {
    const kind = (action && action.type) || "";
    const p = st.players[pIdx];
    const opp = st.players[1 - pIdx];
    if (!p || !opp) return { ok: false, error: "Ungültiger Spieler." };

    if (kind === "concede") {
      st.phase = "over"; st.winner = 1 - pIdx; st.winReason = `${p.name} hat aufgegeben.`;
      addLog(st, st.winReason);
      return { ok: true, error: null };
    }
    if (st.phase === "over") return { ok: false, error: "Partie ist bereits beendet." };

    if (st.phase === "mulligan") {
      if (kind !== "mulligan") return { ok: false, error: "Erst Mulligan abschließen." };
      if (p.mulliganDone) return { ok: false, error: "Mulligan bereits erledigt." };
      const replaceSet = new Set(action.replace || []);
      if (replaceSet.size > 0) {
        const kept = [], back = [];
        for (const c of p.hand) (replaceSet.has(c.uid) ? back : kept).push(c);
        p.hand = kept;
        p.deck.push(...back);
        shuffle(p.deck, st.rng);
        drawCards(st, p, back.length);
        addLog(st, `${p.name} tauscht ${back.length} Startkarten (Mulligan).`);
      } else {
        addLog(st, `${p.name} behält die Starthand.`);
      }
      p.mulliganDone = true;
      if (st.players.every(pl => pl.mulliganDone)) {
        st.phase = "main";
        startTurn(st, 0);
      }
      return { ok: true, error: null };
    }

    if (kind === "discard") {
      const hc = findCard(p.hand, action.cardUid);
      if (!hc) return { ok: false, error: "Handkarte nicht gefunden." };
      const res = doDiscard(st, p, opp, hc, st.activePlayer === pIdx, action.targetUid);
      checkWin(st);
      return res;
    }

    if (st.activePlayer !== pIdx) return { ok: false, error: "Du bist nicht am Zug." };

    if (kind === "play") {
      const hc = findCard(p.hand, action.cardUid);
      if (!hc) return { ok: false, error: "Handkarte nicht gefunden." };
      const cost = summonCost(p, hc);
      if (p.resPool < cost) return { ok: false, error: `Nicht genug ${p.resType} (benötigt ${cost}).` };
      if (p.board.length >= META.boardLimit) {
        const rep = findCard(p.board, action.replaceUid);
        if (!rep) return { ok: false, error: "Feld voll (5/5) — wähle einen eigenen Charakter zum Ersetzen." };
        removeFromList(p.board, rep);
        rep.shieldCards = 0; rep.evolved = false;
        p.discard.push(rep);
        addLog(st, `${p.name} ersetzt ${rep.name} (Feld 5/5).`);
      }
      p.resPool -= cost; p.resSpentTurn += cost;
      removeFromList(p.hand, hc); p.board.push(hc);
      if (p.faction === "Pflanzen" && !p.firstSummonDone) {
        hc.symbiose = Math.min(3, hc.symbiose + 1);
        p.firstSummonDone = true;
      }
      addLog(st, `${p.name} beschwört ${hc.name} (−${cost} ${p.resType}).`);
      return { ok: true, error: null };
    }

    if (kind === "activate") {
      const c = findCard(p.board, action.cardUid);
      if (!c || c.isPassive || c.paralyzed || c.activatedThisTurn) {
        return { ok: false, error: "Fähigkeit aktuell nicht nutzbar." };
      }
      const cost = effectiveActCost(p, c);
      if (p.resPool < cost) return { ok: false, error: `Benötigt ${cost} ${p.resType}.` };
      const res = doAbility(st, p, opp, c, cost, action.targetUid);
      checkWin(st);
      return res;
    }

    if (kind === "guardian_ability") {
      if (p.guardianUsed) return { ok: false, error: "Hüter-Fähigkeit bereits genutzt." };
      const mode = action.mode || "default";
      const tid = action.targetUid;
      if (p.faction === "Pilze") {
        if (p.resPool < 1) return { ok: false, error: "Benötigt 1 MP." };
        if (mode === "draw" && p.board.length >= 3) {
          p.resPool -= 1; p.resSpentTurn += 1; p.guardianUsed = true;
          drawCards(st, p, 1); addLog(st, `${p.guardianName}: zieht 1 Karte.`);
          return { ok: true, error: null };
        }
        const t = findCard(opp.board, tid) || opp.board[0] || null;
        if (!t) return { ok: false, error: "Kein gegnerisches Ziel." };
        p.resPool -= 1; p.resSpentTurn += 1; p.guardianUsed = true;
        addMarker(st, p, opp, t, "spores", 1);
        addLog(st, `${p.guardianName}: 1 Sporen auf ${t.name}.`);
        checkWin(st);
        return { ok: true, error: null };
      }
      if (p.faction === "Pflanzen" && p.guardianEvolved) {
        if (p.resPool < 2) return { ok: false, error: "Benötigt 2 WP." };
        p.resPool -= 2; p.resSpentTurn += 2; p.guardianUsed = true;
        const t = findCard(p.board, tid);
        if (t) {
          cleanseC(p, t); healC(p, t, 2);
        } else {
          if (p.guardianInfektion > 0) { p.guardianInfektion = 0; p.markersRemovedTurn += 1; }
          healG(p, 2);
        }
        const dt = opp.board.length ? opp.board.reduce((a, b) => a.hp <= b.hp ? a : b) : null;
        if (dt) dmgChar(st, p, opp, dt, 2);
        else dmgGuardian(st, p, opp, 2, false, false, true);
        addLog(st, `Wurzelgeflecht: reinigt & heilt${dt ? ` + 2 Sch. an ${dt.name}` : " + 2 Sch. direkt an Hüter"}.`);
        checkWin(st);
        return { ok: true, error: null };
      }
      if (p.faction === "Bakterien") {
        if (p.resPool < 3 || opp.board.length === 0) return { ok: false, error: "Benötigt 3 ATP & gegnerisches Ziel." };
        p.resPool -= 3; p.resSpentTurn += 3; p.guardianUsed = true;
        if (p.guardianEvolved && mode === "aoe") {
          for (const t of opp.board.slice()) addMarker(st, p, opp, t, "infektion", 1);
          addLog(st, `${p.guardianName}: 1 Infektion auf alle gegn. Charaktere.`);
        } else {
          const t = findCard(opp.board, tid) || opp.board[0];
          addMarker(st, p, opp, t, "infektion", 1);
          addLog(st, `${p.guardianName}: 1 Infektion auf ${t.name}.`);
        }
        return { ok: true, error: null };
      }
      return { ok: false, error: "Keine aktive Hüter-Fähigkeit verfügbar." };
    }

    if (kind === "basic_action") {
      const takt = TAKT[p.faction];
      if (p.resPool < takt) return { ok: false, error: `Benötigt ${takt} ${p.resType}.` };
      const mode = action.mode || "default";
      const tid = action.targetUid;
      if (p.faction === "Pilze") {
        const t = findCard(opp.board, tid) || opp.board[0] || null;
        if (!t) return { ok: false, error: "Kein gegnerisches Ziel." };
        p.resPool -= 1; p.resSpentTurn += 1;
        addMarker(st, p, opp, t, "spores", 1);
        addLog(st, `${p.name} nutzt 1 MP: +1 Sporen auf ${t.name}.`);
      } else if (p.faction === "Pflanzen") {
        if (mode === "damage") {
          const t = findCard(opp.board, tid) || opp.board[0] || null;
          p.resPool -= 2; p.resSpentTurn += 2;
          if (t) {
            dmgChar(st, p, opp, t, 1);
            addLog(st, `${p.name} nutzt 2 WP: 1 Schaden an ${t.name}.`);
          } else {
            dmgGuardian(st, p, opp, 1, false, false, true);
            addLog(st, `${p.name} nutzt 2 WP: 1 Direktschaden an ${opp.guardianName}.`);
          }
        } else {
          const t = findCard(p.board, tid) || p.board[0] || null;
          if (!t || t.symbiose >= 3) return { ok: false, error: "Kein gültiges eigenes Ziel." };
          p.resPool -= 2; p.resSpentTurn += 2;
          t.symbiose += 1;
          addLog(st, `${p.name} nutzt 2 WP: +1 Symbiose auf ${t.name}.`);
        }
      } else {
        const t = findCard(opp.board, tid) || opp.board[0] || null;
        if (!t) return { ok: false, error: "Kein gegnerisches Ziel." };
        p.resPool -= 3; p.resSpentTurn += 3;
        addMarker(st, p, opp, t, "infektion", 1);
        addLog(st, `${p.name} nutzt 3 ATP: +1 Infektion auf ${t.name}.`);
      }
      checkWin(st);
      return { ok: true, error: null };
    }

    if (kind === "evolve_char") {
      const c = findCard(p.board, action.cardUid);
      if (!c || c.evolved || !checkEvoReady(st, pIdx, c)) {
        return { ok: false, error: c?.evolved ? "Charakter bereits entwickelt." : "Evolutionsbedingung noch nicht erfüllt." };
      }
      const evoCost = TAKT[p.faction] * (META.charEvoCostTakt || 0);
      if (p.resPool < evoCost) return { ok: false, error: `Benötigt ${evoCost} ${p.resType}.` };
      p.resPool -= evoCost;
      p.resSpentTurn += evoCost;
      c.evolved = true;
      const gain = c.rarity === "Rare" ? META.rareEvoEk : 1;
      p.ek += gain;
      addLog(st, `${p.name} entwickelt ${c.name} » +${gain} EK (bleibt auf dem Feld, Gesamt: ${p.ek}).`);
      checkWin(st);
      return { ok: true, error: null };
    }

    if (kind === "evolve_guardian") {
      if (p.guardianEvolved || p.ek < META.evoGuardianCost) {
        return { ok: false, error: "Benötigt 5 EK (1× pro Spiel)." };
      }
      p.ek = p.ek - META.evoGuardianCost + META.evoGuardianKeep;
      p.ekUnderGuardian = 1;
      p.guardianEvolved = true;
      p.resPool += p.evoBurst;
      addLog(st, `${p.guardianName} ENTWICKELT! Burst +${p.evoBurst} ${p.resType}, 1 EK bleibt liegen. Zug endet.`);
      endTurn(st, true);
      return { ok: true, error: null };
    }

    if (kind === "end_turn") {
      endTurn(st, false);
      return { ok: true, error: null };
    }

    return { ok: false, error: `Unbekannte Aktion: ${kind}` };
  }

  function serializeForPlayer(st, viewerIdx) {
    function pubCard(c, extra) {
      return {
        uid: c.uid, code: c.code, name: c.name, faction: c.faction, rarity: c.rarity,
        cost: c.cost, maxHp: c.maxHp, hp: c.hp, actCost: c.actCost,
        isPassive: c.isPassive, spores: c.spores, symbiose: c.symbiose, infektion: c.infektion,
        paralyzed: c.paralyzed, shieldCards: c.shieldCards, evolved: c.evolved,
        activated: c.activatedThisTurn, freeReady: c.freeActivationReady, ...extra,
      };
    }
    function pubPlayer(p, isSelf) {
      return {
        idx: p.idx, name: p.name, faction: p.faction,
        guardianCode: p.guardianCode, guardianName: p.guardianName,
        guardianHp: p.guardianHp, guardianMaxHp: p.guardianMaxHp,
        resType: p.resType,
        resPerRound: p.resPerRound + (p.guardianEvolved ? p.evoResBonus : 0),
        resPool: p.resPool, guardianEvolved: p.guardianEvolved,
        guardianUsed: p.guardianUsed, firstActDiscountUsed: p.firstActDiscountUsed,
        dmgBoostAll: p.dmgBoostAll, ek: p.ek, ekUnderGuardian: p.ekUnderGuardian,
        guardianInfektion: p.guardianInfektion,
        guardianShieldCards: p.guardianShieldCards,
        mulliganDone: p.mulliganDone,
        deckCount: p.deck.length, discardCount: p.discard.length,
        handCount: p.hand.length,
        hand: isSelf ? p.hand.map(c => pubCard(c, { summonCost: summonCost(p, c) })) : [],
        board: p.board.map(c => pubCard(c, {
          effActCost: effectiveActCost(p, c),
          evoReady: isSelf ? (!c.evolved && checkEvoReady(st, p.idx, c)) : false,
        })),
        discardTop: p.discard.length > 0 ? p.discard[p.discard.length - 1].code : null,
      };
    }
    return {
      phase: st.phase,
      activePlayer: st.activePlayer,
      turnNumber: st.turnNumber,
      viewerIdx,
      winner: st.winner,
      winReason: st.winReason,
      players: [pubPlayer(st.players[0], viewerIdx === 0), pubPlayer(st.players[1], viewerIdx === 1)],
      log: st.log.slice(-40),
    };
  }

  function aiTakeAction(st, aiIdx) {
    if (st.phase === "over") return;
    const p = st.players[aiIdx];
    const opp = st.players[1 - aiIdx];
    if (st.phase === "mulligan") {
      if (!p.mulliganDone) {
        const tooExp = p.hand.filter(c => summonCost(p, c) > p.resPerRound * 3).map(c => c.uid).slice(0, 2);
        applyAction(st, aiIdx, { type: "mulligan", replace: tooExp });
      }
      return;
    }
    if (st.activePlayer !== aiIdx) return;

    // 1. Beschwören (bei 5/5: freiwilliges Ersetzen eines schwächeren/entw. Char.)
    for (let i = 0; i < 5; i++) {
      const aff = p.hand.filter(c => summonCost(p, c) <= p.resPool);
      if (aff.length === 0) break;
      aff.sort((a, b) => (b.rarity === "Rare" ? 1 : 0) - (a.rarity === "Rare" ? 1 : 0) || b.cost - a.cost);
      const pick = aff[0];
      if (p.board.length >= META.boardLimit) {
        const victims = p.board.slice().sort((a, b) =>
          (a.evolved === b.evolved ? 0 : a.evolved ? -1 : 1) ||
          ((a.rarity === "Rare") === (b.rarity === "Rare") ? 0 : a.rarity === "Rare" ? 1 : -1) ||
          a.cost - b.cost || a.hp - b.hp
        );
        const worst = victims[0];
        const worth = (pick.rarity === "Rare" && worst.rarity !== "Rare") ||
          (worst.evolved && pick.cost >= worst.cost) ||
          (pick.cost >= worst.cost + TAKT[p.faction]);
        if (!worth) break;
        applyAction(st, aiIdx, { type: "play", cardUid: pick.uid, replaceUid: worst.uid });
      } else {
        applyAction(st, aiIdx, { type: "play", cardUid: pick.uid });
      }
    }

    // 2. Fähigkeiten (Brett zuerst aufbauen, keine sinnlose Voll-HP-Heilung)
    const takt = TAKT[p.faction];
    const minHandCost = p.hand.length ? Math.min(...p.hand.map(x => summonCost(p, x))) : 0;
    const savingForBoard = p.board.length < 2 && p.hand.length > 0 && p.resPool < minHandCost;
    if (!savingForBoard) {
      for (const c of p.board.slice()) {
        if (st.phase === "over") return;
        if (p.board.includes(c) && !c.isPassive && !c.paralyzed && !c.activatedThisTurn) {
          const cost = effectiveActCost(p, c);
          if (p.resPool >= cost) {
            if (c.code === "PRM-C002" && p.guardianHp >= p.guardianMaxHp && p.guardianInfektion === 0) {
              const needsHelp = p.board.some(x => (x.spores + x.infektion + (x.paralyzed ? 1 : 0)) > 0 || x.hp < x.maxHp);
              if (!needsHelp) continue;
            }
            if (c.code === "PRM-C011" && p.board.every(x => x.symbiose >= 3)) continue;
            const tgt = opp.board[0]?.uid || p.board[0]?.uid || null;
            applyAction(st, aiIdx, { type: "activate", cardUid: c.uid, targetUid: tgt });
          }
        }
      }
    }

    // 3. Hüter-Fähigkeit
    if (st.phase !== "over" && !p.guardianUsed &&
        (p.board.length >= 2 || p.hand.length === 0 || p.resPool >= minHandCost + takt)) {
      if (p.faction === "Pilze" && opp.board.length > 0) {
        applyAction(st, aiIdx, { type: "guardian_ability", mode: "default", targetUid: opp.board[0].uid });
      } else if (p.faction === "Pflanzen" && p.guardianEvolved &&
          (opp.board.length > 0 || p.guardianHp < p.guardianMaxHp || p.guardianInfektion > 0)) {
        applyAction(st, aiIdx, { type: "guardian_ability", targetUid: p.board[0]?.uid || null });
      } else if (p.faction === "Bakterien" && opp.board.length > 0) {
        applyAction(st, aiIdx, {
          type: "guardian_ability",
          mode: p.guardianEvolved ? "aoe" : "default",
          targetUid: opp.board[0].uid,
        });
      }
    }

    // 4. Charakter-Evolution (bleibt auf dem Feld, 1x/Char.)
    for (const c of p.board.slice()) {
      if (st.phase === "over") return;
      if (p.board.includes(c) && !c.evolved && checkEvoReady(st, aiIdx, c)) {
        applyAction(st, aiIdx, { type: "evolve_char", cardUid: c.uid });
      }
    }

    // 5. Basisaktion mit Überschuss (inkl. Direktangriff 2 WP bei leerem Feld!)
    const reserve = p.hand.length ? Math.min(...p.hand.map(x => summonCost(p, x))) : takt * 2;
    let guard = 0;
    while (st.phase !== "over" && p.resPool >= reserve + takt && guard < 6) {
      guard += 1;
      let res;
      if (p.faction === "Pflanzen" && opp.board.length === 0) {
        res = applyAction(st, aiIdx, { type: "basic_action", mode: "damage", targetUid: null });
      } else if (p.faction === "Pflanzen" && p.board.some(x => x.symbiose < 2)) {
        res = applyAction(st, aiIdx, { type: "basic_action", mode: "symbiose", targetUid: p.board[0].uid });
      } else if (opp.board.length > 0) {
        res = applyAction(st, aiIdx, {
          type: "basic_action",
          mode: p.faction === "Pflanzen" ? "damage" : "default",
          targetUid: opp.board[0].uid,
        });
      } else {
        break;
      }
      if (!res.ok) break;
    }

    // 6. Hüter entwickeln am Ende der Aktionsphase (5 EK -> 1 bleibt, Zug endet sofort)
    if (st.phase !== "over" && !p.guardianEvolved && p.ek >= META.evoGuardianCost &&
        p.ek <= META.evoToWin - 2 && opp.ek <= META.evoToWin - 2 && opp.guardianHp > 3) {
      applyAction(st, aiIdx, { type: "evolve_guardian" });
      return;
    }

    if (st.phase !== "over") applyAction(st, aiIdx, { type: "end_turn" });
  }

  function runAiTurns(st, aiIdx) {
    if (st.phase === "mulligan" && !st.players[aiIdx].mulliganDone) aiTakeAction(st, aiIdx);
    let guard = 0;
    while (st.phase === "main" && st.activePlayer === aiIdx && guard < 12) {
      guard += 1;
      aiTakeAction(st, aiIdx);
    }
  }

  window.PrimordiaEngine = {
    makePresetDeck,
    validateDeck,
    splashCost,
    summonCost,
    effectiveActCost,
    newGame,
    applyAction,
    serializeForPlayer,
    checkEvoReady,
    aiTakeAction,
    runAiTurns,
  };
})();
