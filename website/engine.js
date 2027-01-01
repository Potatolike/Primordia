/* Primordia v9.0 — Clean Playtest JS-Engine & Taktische KI
 * Eine einzige Wahrheit für Browser-App (KI, Lokal, WebRTC-P2P) UND Headless-Simulator (scripts/sim_runner.js)!
 * Kernmechaniken v9.0:
 *  - 47 Karten: 39 Charaktere (13/Fraktion), 6 Hüter (2/Fraktion), 2 Ressourcen-/EK-Karten
 *  - Hüter-Dispatch strikt über p.guardianCode (nie p.faction!)
 *  - Infektion IMMER auch direkt auf den gegnerischen Hüter zielbar ("__OPP_GUARDIAN__")
 *  - Sporen bei leerem gegnerischem Feld auf den gegnerischen Hüter erlaubt (3 Sporen = Durchbruch!)
 *  - Reinigen wirkt auch auf den eigenen Hüter ("__OWN_GUARDIAN__": Infektion & Sporen weg)
 *  - Paulina Agarims exklusiver −1 MP Rabatt (nur PRM-G001 entwickelt, 1×/Zug)
 */
(() => {
  "use strict";

  const DATA = (typeof window !== "undefined" && window.PRIMORDIA_DATA)
    || (typeof globalThis !== "undefined" && globalThis.PRIMORDIA_DATA);
  const META = DATA.meta;
  const CHAR_MAP = Object.fromEntries(DATA.characters.map(c => [c.code, c]));
  const GUARD_MAP = Object.fromEntries(DATA.guardians.map(g => [g.code, g]));
  const GUARD_BY_FAC = {};
  for (const g of DATA.guardians) {
    if (!GUARD_BY_FAC[g.faction]) GUARD_BY_FAC[g.faction] = g;
  }
  const OPP_GUARDIAN_UID = "__OPP_GUARDIAN__";
  const OWN_GUARDIAN_UID = "__OWN_GUARDIAN__";

  // Karten, die im Gegnerzug reaktiv gegen eingehenden Schaden/Effekt abgeworfen werden können
  const REACTIVE_SHIELD_CODES = new Set([
    "PRM-C003", // Mutterkorn: Schildkarte unterlegen
    "PRM-C016", // Rauwolfia: Schildkarte unterlegen
    "PRM-C020", // Mariendistel: 1 neg. Marker weg + Schildkarte
    "PRM-C029", // Akkermansia: +2 HP + Schildkarte (nur Charakter)
    "PRM-C005", // Aspergillus: +2 HP / Schildkarte (nur Charakter)
  ]);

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

  function makePresetDeck(factionOrId, splash = false) {
    const byId = DATA.presets.find(x => x.id === factionOrId);
    if (byId) return { guardianCode: byId.guardianCode, deck: [...byId.deck] };
    const byGuard = DATA.presets.find(x => x.guardianCode === factionOrId);
    if (byGuard) return { guardianCode: byGuard.guardianCode, deck: [...byGuard.deck] };
    const p = DATA.presets.find(x => x.faction === factionOrId && Boolean(x.splash) === Boolean(splash));
    if (p) return { guardianCode: p.guardianCode, deck: [...p.deck] };
    const g = GUARD_BY_FAC[factionOrId];
    const deck = [];
    for (const spec of DATA.characters) {
      if (spec.faction !== factionOrId) continue;
      if (deck.length >= META.deckSize) break;
      const n = spec.rarity === "Common" ? 2 : 2;
      for (let i = 0; i < n && deck.length < META.deckSize; i++) deck.push(spec.code);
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
    return charCard.cost + (META.splashCostSurcharge ?? 1);
  }

  function summonCost(p, c) {
    return splashCost(c, p.faction);
  }

  function gainRes(p, rawAmt) {
    p.resPool += rawAmt;
    return rawAmt;
  }

  function effectiveActCost(p, c) {
    if (c.freeActivationReady) return 0;
    const base = c.actCost;
    // Ausschließlich entwickelte Paulina Agarim (PRM-G001) gewährt −1 MP auf die 1. Charakter-Fähigkeit pro Zug!
    const discount = (p.guardianCode === "PRM-G001" && p.guardianEvolved && !p.firstActDiscountUsed && base > 0) ? 1 : 0;
    return Math.max(0, base - discount);
  }

  function addLog(st, msg) {
    st.log.push(`[Z${st.turnNumber}] ${msg}`);
    if (st.log.length > 180) st.log = st.log.slice(-180);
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
      tapped: false, // Einziger Zustand (90°): Fähigkeit genutzt, entwickelt ODER gelähmt!
      summonedThisTurn: false,
      shieldCards: 0,
      evolved: false,
      freeActivationReady: false,
      dealtDmgWithInf: false,
    };
  }

  function addShieldG(p, cnt = 1) {
    p.guardianShieldCards += cnt;
    return cnt;
  }

  function addShieldC(c, cnt = 1) {
    c.shieldCards += cnt;
    return cnt;
  }

  function newGame(guard0, deck0, guard1, deck1, name0 = "Spieler 1", name1 = "Spieler 2", seed = null, opts = {}) {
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
      pendingReaction: null,
      reactionQueue: [],
      stats: {
        sporePops: 0,
        directHits: 0,
        reactionsTriggered: 0,
        comebackTurns: [0, 0],
        evoTriggered: [{}, {}],
        guardianEvoTurns: [null, null],
      },
      opts: {
        interactiveReactions: Boolean(opts.interactiveReactions),
        reactionEnabled: Array.isArray(opts.reactionEnabled) ? opts.reactionEnabled.slice() : [false, false],
        allowGuardianEvo: opts.allowGuardianEvo ? opts.allowGuardianEvo.slice() : [true, true],
      },
    };
    const setups = [
      { idx: 0, gc: guard0, dc: deck0, nm: name0, startRes: META.p1StartingRes ?? 0 },
      { idx: 1, gc: guard1, dc: deck1, nm: name1, startRes: META.p2StartingRes ?? 0 },
    ];
    for (const { idx, gc, dc, nm, startRes } of setups) {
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
        guardianAbilityCost: g.abilityCost ?? 2,
        resPool: startRes,
        guardianEvolved: false,
        guardianUsed: false,
        ek: 0,
        ekUnderGuardian: 0,
        guardianInfektion: 0,
        guardianSpores: 0,
        guardianShieldCards: 0,
        bonusNextDamage: 0,
        dmgBoostAll: 0,
        comebackActive: false,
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
    if (st.phase === "over") {
      st.pendingReaction = null;
      st.reactionQueue = [];
      addLog(st, `SIEG für ${st.players[st.winner].name}: ${st.winReason}`);
    }
  }

  function drawCards(st, p, n = 1) {
    for (let i = 0; i < n; i++) {
      if (p.deck.length === 0 && p.discard.length > 0) {
        p.deck = p.discard.slice();
        p.discard = [];
        for (const x of p.deck) {
          x.hp = x.maxHp; x.spores = 0; x.symbiose = 0; x.infektion = 0;
          x.tapped = false; x.summonedThisTurn = false; x.shieldCards = 0; x.evolved = false;
          x.freeActivationReady = false; x.dealtDmgWithInf = false;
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

  // ── Reaktive Handkarten-Hilfsfunktionen (alle 5 Schildkarten identisch!) ──
  function getValidReactiveCards(df, _targetType) {
    return df.hand.filter(hc => REACTIVE_SHIELD_CODES.has(hc.code));
  }

  function shouldAiReact(df, kind, targetType, targetCard, amount, followUp = null) {
    const cands = getValidReactiveCards(df, targetType);
    if (cands.length === 0) return null;
    const isCritical = kind === "damage"
      ? (targetType === "guardian"
          ? (df.guardianHp - amount <= 10 || amount >= 3)
          : (targetCard && (
              targetCard.hp <= amount
              || (followUp && followUp.marker === "spores" && (targetCard.spores + followUp.count >= 3 || targetCard.rarity === "Rare"))
              || (followUp && followUp.marker === "infektion" && targetCard.rarity === "Rare")
            )))
      : kind === "guardian_inf"
        ? (df.guardianHp <= 12 || df.guardianInfektion >= 1)
      : kind === "guardian_spores"
        ? (df.guardianHp <= 12 || df.guardianSpores + amount >= 3)
        : (kind === "marker" && targetCard && (targetCard.spores >= 2 || targetCard.rarity === "Rare"));
    if (!isCritical) return null;
    const pref = ["PRM-C003", "PRM-C029", "PRM-C005", "PRM-C020", "PRM-C016"];
    cands.sort((a, b) => pref.indexOf(a.code) - pref.indexOf(b.code));
    return cands[0];
  }

  function applyReactiveEffect(st, df, hc, targetType, targetCard, sourceLabel) {
    removeFromList(df.hand, hc);
    df.discard.push(hc);
    st.stats.reactionsTriggered += 1;
    const tName = targetType === "guardian" ? df.guardianName : (targetCard ? targetCard.name : "Ziel");
    addLog(st, `REAKTION! ${df.name} wirft ${hc.name} ab und blockt ${sourceLabel || "den Effekt"} auf ${tName}!`);
  }

  function resolveQueuedEffect(st, pr) {
    const att = st.players[pr.attackerIdx];
    const df = st.players[pr.defenderIdx];
    const tCard = pr.targetType === "char" ? findCard(df.board, pr.targetUid) : null;
    if (pr.kind === "damage") {
      if (pr.targetType === "guardian") _dmgGuardianCore(st, att, df, pr.amount, pr.sourceLabel === "Direktangriff");
      else if (tCard) {
        _dmgCharCore(st, att, df, tCard, pr.amount, pr.ignoreSym, pr.overflow);
        if (pr.followUp && df.board.includes(tCard)) {
          _addMarkerCore(st, att, df, tCard, pr.followUp.marker, pr.followUp.count, Boolean(pr.followUp.ignoreSym));
        }
      }
    } else if (pr.kind === "marker" && tCard) {
      _addMarkerCore(st, att, df, tCard, pr.marker, pr.amount, pr.ignoreSym);
    } else if (pr.kind === "guardian_inf") {
      df.guardianInfektion += pr.amount;
      addLog(st, `+${pr.amount} Infektion auf ${df.guardianName} (${df.guardianInfektion} Infektion).`);
    } else if (pr.kind === "guardian_spores") {
      _addGSporeCore(st, att, df, pr.amount);
    }
  }

  function advanceReactionQueue(st) {
    while (!st.pendingReaction && st.reactionQueue.length > 0 && st.phase !== "over") {
      const next = st.reactionQueue.shift();
      const df = st.players[next.defenderIdx];
      const tCard = next.targetType === "char" ? findCard(df.board, next.targetUid) : null;
      if (next.targetType === "char" && !tCard) continue;
      const valid = getValidReactiveCards(df, next.targetType);
      if (valid.length > 0 && st.opts.interactiveReactions && st.opts.reactionEnabled[df.idx]) {
        next.validCardUids = valid.map(c => c.uid);
        st.pendingReaction = next;
        return;
      }
      resolveQueuedEffect(st, next);
      checkWin(st);
    }
  }

  function maybeOpenReaction(st, att, df, kind, targetType, targetCard, amount, marker, ignoreSym, overflow, sourceLabel, followUp = null) {
    if (st.phase === "over") return false;
    if (!att || df.idx === st.activePlayer) return false;
    const valid = getValidReactiveCards(df, targetType);
    if (valid.length === 0) return false;

    if (st.opts.interactiveReactions && st.opts.reactionEnabled[df.idx]) {
      const item = {
        defenderIdx: df.idx,
        attackerIdx: att.idx,
        kind,
        targetType,
        targetUid: targetCard ? targetCard.uid : null,
        targetName: targetType === "guardian" ? df.guardianName : (targetCard ? targetCard.name : ""),
        amount: amount || 0,
        marker: marker || null,
        ignoreSym: Boolean(ignoreSym),
        overflow: Boolean(overflow),
        sourceLabel: sourceLabel || "Gegnerischer Effekt",
        followUp: followUp || null,
        validCardUids: valid.map(c => c.uid),
      };
      if (!st.pendingReaction) st.pendingReaction = item;
      else st.reactionQueue.push(item);
      return true; // Pausiert oder eingereiht — wartet auf react_discard / react_pass!
    }

    // Headless / Auto-AI-Reaktion
    const pick = shouldAiReact(df, kind, targetType, targetCard, amount || 0, followUp);
    if (pick) {
      applyReactiveEffect(st, df, pick, targetType, targetCard, sourceLabel);
      return true;
    }
    return false;
  }

  function _dmgGuardianCore(st, att, df, amt, isDirect) {
    if (amt <= 0) return 0;
    df.guardianHp -= amt;
    if (att) att.dmgDealtTurn += amt;
    if (isDirect) {
      st.stats.directHits += 1;
      addLog(st, `Direktangriff! −${amt} HP an ${df.guardianName}.`);
    }
    checkWin(st);
    return amt;
  }

  function _dmgCharCore(st, att, df, t, amt, ignoreSym, overflow) {
    if (!df.board.includes(t) || amt <= 0) return 0;
    if (!ignoreSym && t.symbiose > 0) {
      const b = Math.min(t.symbiose, amt);
      t.symbiose -= b; amt -= b;
      if (b > 0) addLog(st, `Symbiose auf ${t.name} blockt ${b} Schaden!`);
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
    } else {
      addLog(st, `${t.name} erleidet ${amt} Schaden (${t.hp}/${t.maxHp} HP).`);
    }
    return amt;
  }

  function dmgGuardian(st, att, df, amount, ignoreEff = false, isDot = false, isDirect = false, sourceName = null) {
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
    if (!isDot && !ignoreEff && amt > 0) {
      const src = isDirect ? "Direktangriff" : `${sourceName || (att ? att.name : "Gegner")} (${amt} Schaden)`;
      const pausedOrBlocked = maybeOpenReaction(
        st, att, df, "damage", "guardian", null, amt, null, false, false, src
      );
      if (pausedOrBlocked) return 0;
    }
    return _dmgGuardianCore(st, att, df, amt, isDirect);
  }

  function dmgChar(st, att, df, t, amount, ignoreSym = false, overflow = false, isDot = false, followUp = null, sourceName = null) {
    let amt = amount;
    if (!df.board.includes(t) || amt <= 0) return 0;
    if (att && !isDot) {
      if (att.bonusNextDamage > 0) { amt += att.bonusNextDamage; att.bonusNextDamage = 0; }
      amt += att.dmgBoostAll;
    }
    const fuTxt = followUp
      ? ` + ${followUp.count} ${followUp.marker === "spores" ? "Sporen" : followUp.marker === "infektion" ? "Infektion" : "Lähmung"}`
      : "";
    const srcLbl = `${sourceName || (att ? att.name : "Gegner")} (${amt} Schaden${fuTxt})`;
    if (!isDot && !ignoreSym && t.shieldCards > 0) {
      t.shieldCards -= 1;
      addLog(st, `Schildkarte fängt ${srcLbl} auf ${t.name} komplett ab!`);
      return 0;
    }
    if (!isDot && !ignoreSym && amt > 0) {
      const postSym = Math.max(0, amt - t.symbiose);
      if (postSym > 0 || followUp) {
        const pausedOrBlocked = maybeOpenReaction(
          st, att, df, "damage", "char", t, amt, null, ignoreSym, overflow,
          srcLbl, followUp
        );
        if (pausedOrBlocked) return 0;
      }
    }
    const dealt = _dmgCharCore(st, att, df, t, amt, ignoreSym, overflow);
    if (followUp && df.board.includes(t)) {
      _addMarkerCore(st, att, df, t, followUp.marker, followUp.count, Boolean(followUp.ignoreSym));
    }
    return dealt;
  }

  function _addMarkerCore(st, att, df, t, marker, cnt, ignoreSym) {
    if (!df.board.includes(t) || cnt <= 0) return 0;
    let applied = 0;
    for (let i = 0; i < cnt; i++) {
      if (!df.board.includes(t)) break;
      if ((marker === "spores" || marker === "infektion") && !ignoreSym && t.symbiose > 0) {
        t.symbiose -= 1;
        addLog(st, `Symbiose auf ${t.name} blockt 1 ${marker === "spores" ? "Spore" : "Infektion"}!`);
        continue;
      }
      if (marker === "symbiose") {
        t.symbiose += 1; applied += 1;
      } else if (marker === "spores") {
        t.spores += 1; applied += 1;
        if (t.spores >= 3) {
          if (df.guardianCode === "PRM-G003" && df.guardianEvolved && t.faction === "Bakterien") {
            t.spores = 0;
            _dmgCharCore(st, att, df, t, 2, true, false);
            addLog(st, `Resistenz! ${t.name} überlebt 3 Sporen (−2 HP).`);
          } else {
            removeFromList(df.board, t);
            t.shieldCards = 0; t.evolved = false;
            df.discard.push(t);
            att.oppKilledTurn = true;
            att.oppSporePoppedTurn = true;
            st.stats.sporePops += 1;
            let dmg = META.sporeBreakthroughDmg;
            if (att.guardianCode === "PRM-G001" && att.guardianEvolved) {
              dmg += 1;
            }
            addLog(st, `Sporen-Durchbruch! ${t.name} entfernt — −${dmg} HP an ${df.guardianName}.`);
            dmgGuardian(st, att, df, dmg);
            if (att.guardianCode === "PRM-G004" && st.phase !== "over") {
              drawCards(st, att, 1);
              gainRes(att, 2);
              healG(att, 2);
              addLog(st, `Sporen-Echo! ${att.name} zieht 1 Karte, erhält 2 MP und heilt 2 HP.`);
            }
          }
          break;
        }
      } else if (marker === "infektion") {
        t.infektion += 1; applied += 1;
      } else if (marker === "paralyzed") {
        t.tapped = true; applied += 1;
        addLog(st, `${t.name} wird erschöpft (90° gedreht)!`);
      }
    }
    if (applied > 0 && df.board.includes(t)) {
      if (marker === "spores") addLog(st, `+${applied} ${applied === 1 ? "Spore" : "Sporen"} auf ${t.name} (${t.spores} ${t.spores === 1 ? "Spore" : "Sporen"}).`);
      else if (marker === "infektion") addLog(st, `+${applied} Infektion auf ${t.name} (${t.infektion} Infektion).`);
    }
    return applied;
  }

  function addMarker(st, att, df, t, marker, cnt = 1, ignoreSym = false, ignoreImm = false) {
    if (!df.board.includes(t) || cnt <= 0) return 0;
    const isNeg = marker === "spores" || marker === "infektion" || marker === "paralyzed";
    if (isNeg && !ignoreSym && !ignoreImm && t.shieldCards > 0) {
      t.shieldCards -= 1;
      addLog(st, `Schildkarte blockt negativen Effekt auf ${t.name}!`);
      return 0;
    }
    if (isNeg && !ignoreSym && !ignoreImm) {
      const mLabel = marker === "spores" ? `${cnt} ${cnt === 1 ? "Spore" : "Sporen"}` : marker === "infektion" ? `${cnt} Infektion` : "Erschöpft (90°)";
      const pausedOrBlocked = maybeOpenReaction(
        st, att, df, "marker", "char", t, cnt, marker, ignoreSym, false,
        `${att ? att.name : "Gegner"} (${mLabel})`
      );
      if (pausedOrBlocked) return 0;
    }
    return _addMarkerCore(st, att, df, t, marker, cnt, ignoreSym);
  }

  function addGInf(st, att, df, cnt = 1, ignoreImm = false) {
    if (!ignoreImm && df.guardianShieldCards > 0) {
      df.guardianShieldCards -= 1;
      addLog(st, `Schildkarte blockt Infektion auf ${df.guardianName}!`);
      return 0;
    }
    if (!ignoreImm && att) {
      const pausedOrBlocked = maybeOpenReaction(
        st, att, df, "guardian_inf", "guardian", null, cnt, "infektion", false, false,
        `${att.name} (${cnt} Infektion)`
      );
      if (pausedOrBlocked) return 0;
    }
    df.guardianInfektion += cnt;
    addLog(st, `+${cnt} Infektion auf ${df.guardianName} (${df.guardianInfektion} Infektion).`);
    return cnt;
  }

  function _addGSporeCore(st, att, df, cnt) {
    if (cnt <= 0) return 0;
    let applied = 0;
    for (let i = 0; i < cnt; i++) {
      if (st.phase === "over") break;
      df.guardianSpores += 1;
      applied += 1;
      if (df.guardianSpores >= 3) {
        df.guardianSpores -= 3;
        if (att) att.oppSporePoppedTurn = true;
        st.stats.sporePops += 1;
        let dmg = META.sporeBreakthroughDmg;
        if (att && att.guardianCode === "PRM-G001" && att.guardianEvolved) dmg += 1;
        addLog(st, `Sporen-Durchbruch an ${df.guardianName}! −${dmg} HP.`);
        _dmgGuardianCore(st, att, df, dmg, false);
        if (att && att.guardianCode === "PRM-G004" && st.phase !== "over") {
          drawCards(st, att, 1);
          gainRes(att, 2);
          healG(att, 2);
          addLog(st, `Sporen-Echo! ${att.name} zieht 1 Karte, erhält 2 MP und heilt 2 HP.`);
        }
      }
    }
    if (applied > 0 && df.guardianSpores > 0) {
      addLog(st, `+${applied} ${applied === 1 ? "Spore" : "Sporen"} auf ${df.guardianName} (${df.guardianSpores} ${df.guardianSpores === 1 ? "Spore" : "Sporen"}).`);
    }
    return applied;
  }

  function addGSpores(st, att, df, cnt = 1, ignoreImm = false) {
    if (cnt <= 0) return 0;
    if (!ignoreImm && df.guardianShieldCards > 0) {
      df.guardianShieldCards -= 1;
      addLog(st, `Schildkarte blockt ${cnt === 1 ? "1 Spore" : `${cnt} Sporen`} auf ${df.guardianName}!`);
      return 0;
    }
    if (!ignoreImm && att) {
      const sLbl = cnt === 1 ? "1 Spore" : `${cnt} Sporen`;
      const pausedOrBlocked = maybeOpenReaction(
        st, att, df, "guardian_spores", "guardian", null, cnt, "spores", false, false,
        `${att.name} (${sLbl})`
      );
      if (pausedOrBlocked) return 0;
    }
    return _addGSporeCore(st, att, df, cnt);
  }

  function cleanseG(st, p) {
    const rem = p.guardianInfektion + p.guardianSpores;
    if (rem > 0) {
      p.guardianInfektion = 0;
      p.guardianSpores = 0;
      p.markersRemovedTurn += rem;
      addLog(st, `${p.guardianName} wird gereinigt (${rem} negative Marker entfernt).`);
    }
    return rem;
  }

  function resolveOwnCleanse(st, p, tid, healAmt = 0, addSymOnChar = false) {
    if (tid === OWN_GUARDIAN_UID) {
      cleanseG(st, p);
      if (healAmt > 0) healG(p, healAmt);
      return;
    }
    const ownT = findCard(p.board, tid);
    if (ownT) {
      cleanseC(p, ownT, 99);
      if (healAmt > 0) healC(p, ownT, healAmt);
      if (addSymOnChar) ownT.symbiose += 1;
      return;
    }
    if (p.guardianInfektion > 0 || p.guardianSpores > 0) {
      cleanseG(st, p);
      if (healAmt > 0) healG(p, healAmt);
    } else if (p.board[0]) {
      cleanseC(p, p.board[0], 99);
      if (healAmt > 0) healC(p, p.board[0], healAmt);
      if (addSymOnChar) p.board[0].symbiose += 1;
    }
  }

  function totalSym(p) {
    return p.board.reduce((s, x) => s + x.symbiose, 0);
  }

  function totalOppSpores(opp) {
    return opp.board.reduce((s, o) => s + o.spores, 0) + opp.guardianSpores;
  }

  function removeOwnSymbiose(p, count, preferUid = null) {
    let removed = 0;
    const pref = preferUid ? findCard(p.board, preferUid) : null;
    if (pref) {
      while (pref.symbiose > 0 && removed < count) { pref.symbiose -= 1; removed += 1; }
    }
    const ordered = p.board.slice().sort((a, b) => b.symbiose - a.symbiose);
    for (const c of ordered) {
      while (c.symbiose > 0 && removed < count) { c.symbiose -= 1; removed += 1; }
    }
    if (removed > 0) p.markersRemovedTurn += removed;
    return removed;
  }

  function healG(p, amt) {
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
    if (c.tapped && rem < maxR) { c.tapped = false; rem += 1; }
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
      c.freeActivationReady = false;
    }

    if (p.guardianInfektion > 0) {
      _dmgGuardianCore(st, opp, p, p.guardianInfektion, false);
      p.guardianInfektion = Math.max(0, p.guardianInfektion - 1);
    }
    for (const c of p.board.slice()) {
      if (c.infektion > 0) {
        _dmgCharCore(st, opp, p, c, c.infektion, true, false);
        if (p.board.includes(c)) c.infektion = Math.max(0, c.infektion - 1);
      }
    }
    if (st.phase === "over") return;
    if (p.guardianCode === "PRM-G006" && p.board.filter(c => c.faction === "Bakterien").length >= 3) {
      addGInf(st, p, opp, 1, false);
      addLog(st, `Quorum Sensing (${p.guardianName}): +1 Infektion auf ${opp.guardianName}.`);
    }
    if (st.phase === "over") return;
    for (const c of p.board.slice()) {
      if (c.code === "PRM-C027") {
        _dmgGuardianCore(st, p, opp, 2, false);
        gainRes(p, 1);
        addLog(st, `Helicobacter pylori: −2 HP an ${opp.guardianName}, +1 ATP.`);
      }
    }
    if (st.phase === "over") return;
    if (!(pIdx === 0 && p.turnCount === 1)) drawCards(st, p, 1);
    if (st.phase === "over") return;
    revealRes(st, p);
    p.comebackActive = false;
  }

  function endTurn(st, _skipCrowd = false) {
    const p = st.players[st.activePlayer];
    while (p.hand.length > META.handLimit) {
      p.discard.push(p.hand.pop());
    }
    // Einheitliches Enttappen am Ende des eigenen Zuges!
    for (const c of p.board) {
      c.tapped = false;
      c.summonedThisTurn = false;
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
      case "PRM-C001": return opp.board.some(o => o.spores >= 2) || opp.guardianSpores >= 2;
      case "PRM-C002": return p.board.filter(x => x.spores === 0 && x.infektion === 0 && !x.tapped).length >= 2;
      case "PRM-C003": return p.board.length >= 2;
      case "PRM-C004": return opp.board.filter(o => o.spores >= 1).length + (opp.guardianSpores >= 1 ? 1 : 0) >= 2;
      case "PRM-C005": return p.board.filter(x => x.tapped).length >= 2;
      case "PRM-C006": return p.board.length >= 3;
      case "PRM-C007": return c.hp >= 5;
      case "PRM-C008": return totalOppSpores(opp) >= 3;
      case "PRM-C009": return p.resPool >= 4;
      case "PRM-C010": return opp.board.some(o => o.tapped);
      case "PRM-C011": return totalSym(p) >= 4;
      case "PRM-C012": return opp.board.some(o => o.hp <= 2) || opp.board.length === 0;
      case "PRM-C013": return p.board.length >= 3;
      case "PRM-C014": return p.board.length >= 3;
      case "PRM-C015": return p.guardianHp >= 15 && p.board.length >= 3;
      case "PRM-C016": return opp.board.some(o => o.tapped) || p.guardianShieldCards >= 1 || p.board.some(x => x.shieldCards >= 1);
      case "PRM-C017": return opp.board.some(o => o.hp <= 2);
      case "PRM-C018": return p.board.length >= 3;
      case "PRM-C019": return p.resPool >= 6;
      case "PRM-C020": return totalSym(p) >= 3 || p.guardianShieldCards >= 1 || p.board.some(x => x.shieldCards >= 1);
      case "PRM-C021": return opp.board.some(o => o.infektion >= 1) || opp.guardianInfektion >= 1;
      case "PRM-C022": return opp.board.reduce((s, o) => s + o.infektion, 0) + opp.guardianInfektion >= 2;
      case "PRM-C023": return p.hand.length >= 4;
      case "PRM-C024": return opp.board.filter(o => o.tapped).length >= 2;
      case "PRM-C025": return p.board.filter(x => x.faction === "Bakterien").length >= 2;
      case "PRM-C026": return opp.board.some(o => o.infektion >= 1) || opp.guardianInfektion >= 1;
      case "PRM-C027": return opp.guardianHp <= 15;
      case "PRM-C028": return opp.board.some(o => o.infektion >= 1) || opp.guardianInfektion >= 1;
      case "PRM-C029": return c.hp >= 4 && (c.symbiose >= 1 || c.shieldCards >= 1);
      case "PRM-C030": return opp.guardianInfektion >= 1;
      // v9.0 Erweiterung
      case "PRM-C031": return totalOppSpores(opp) >= 1;
      case "PRM-C032": return totalOppSpores(opp) >= 2;
      case "PRM-C033": return p.oppSporePoppedTurn || totalOppSpores(opp) >= 3;
      case "PRM-C034": return c.symbiose >= 2;
      case "PRM-C035": return totalSym(p) >= 3;
      case "PRM-C036": return totalSym(p) >= 3 || opp.board.some(o => o.tapped);
      case "PRM-C037": return p.board.filter(x => x.faction === "Bakterien").length >= 3;
      case "PRM-C038": return p.board.filter(x => x.faction === "Bakterien").length >= 3 || opp.guardianInfektion >= 1;
      case "PRM-C039": return opp.guardianInfektion >= 2;
      default: return false;
    }
  }

  function doDiscard(st, p, opp, hc, _isOwn, tid) {
    const code = hc.code;
    removeFromList(p.hand, hc);
    p.discard.push(hc);
    addLog(st, `${p.name} wirft ${hc.name} ab (Soforteffekt).`);
    const ownT = findCard(p.board, tid) || p.board[0] || null;
    const oppT = findCard(opp.board, tid) || opp.board[0] || null;
    switch (code) {
      case "PRM-C001":
      case "PRM-C015":
        gainRes(p, 2); break;
      case "PRM-C002":
      case "PRM-C013":
      case "PRM-C025":
        resolveOwnCleanse(st, p, tid, 0, false);
        break;
      case "PRM-C003":
      case "PRM-C005":
      case "PRM-C016":
      case "PRM-C020":
      case "PRM-C029":
        if (findCard(p.board, tid)) addShieldC(findCard(p.board, tid), 1);
        else addShieldG(p, 1);
        break;
      case "PRM-C009":
      case "PRM-C019":
      case "PRM-C023":
        gainRes(p, 3); break;
      case "PRM-C006":
        healG(p, 2); break;
      case "PRM-C007":
      case "PRM-C014":
        p.guardianHp -= 2;
        addLog(st, `${p.name} zahlt 2 HP für ${hc.name}-Abwurf (${p.guardianHp}/${p.guardianMaxHp} HP).`);
        checkWin(st);
        if (st.phase !== "over") drawCards(st, p, 1);
        break;
      case "PRM-C004":
        if (oppT) {
          if (oppT.symbiose > 0) {
            addLog(st, `${hc.name} entfernt ${oppT.symbiose} Symbiose von ${oppT.name}!`);
            oppT.symbiose = 0;
          }
          addMarker(st, p, opp, oppT, "spores", 1);
        } else {
          addGSpores(st, p, opp, 1);
        }
        break;
      case "PRM-C022":
        if (oppT && oppT.symbiose > 0) {
          addLog(st, `${hc.name} entfernt ${oppT.symbiose} Symbiose von ${oppT.name}!`);
          oppT.symbiose = 0;
        }
        break;
      case "PRM-C008":
        if (oppT) addMarker(st, p, opp, oppT, "spores", 1);
        else addGSpores(st, p, opp, 1);
        break;
      case "PRM-C010":
      case "PRM-C024":
        if (oppT) addMarker(st, p, opp, oppT, "paralyzed", 1);
        break;
      case "PRM-C011":
        if (ownT) addMarker(st, p, p, ownT, "symbiose", 1);
        break;
      case "PRM-C017": p.bonusNextDamage += 2; break;
      case "PRM-C012":
      case "PRM-C028":
        if (oppT) dmgChar(st, p, opp, oppT, 2, false, false, false, null, hc.name);
        else dmgGuardian(st, p, opp, 2, false, false, true);
        break;
      case "PRM-C018":
        if (opp.board.length > 0) for (const t of opp.board.slice()) dmgChar(st, p, opp, t, 1, false, false, false, null, hc.name);
        else dmgGuardian(st, p, opp, 1, false, false, true);
        break;
      case "PRM-C021":
        if (tid === OPP_GUARDIAN_UID || !oppT) addGInf(st, p, opp, 1);
        else addMarker(st, p, opp, oppT, "infektion", 1);
        break;
      case "PRM-C027": dmgGuardian(st, p, opp, 2); break;
      case "PRM-C026":
        if (oppT) dmgChar(st, p, opp, oppT, 2, true, false, false, null, hc.name);
        else dmgGuardian(st, p, opp, 2, true);
        break;
      case "PRM-C030": addGInf(st, p, opp, 1); break;
      // v9.0 Erweiterung — Abwurfeffekte
      case "PRM-C031":
        if (oppT) addMarker(st, p, opp, oppT, "spores", 1);
        else addGSpores(st, p, opp, 1);
        break;
      case "PRM-C032": {
        if (tid === OPP_GUARDIAN_UID || !oppT) {
          if (opp.guardianSpores > 0) dmgGuardian(st, p, opp, opp.guardianSpores * 2, false, false, false, hc.name);
        } else if (oppT.spores > 0) {
          dmgChar(st, p, opp, oppT, oppT.spores * 2, false, false, false, null, hc.name);
        } else {
          const spChar = opp.board.find(o => o.spores > 0);
          if (spChar) dmgChar(st, p, opp, spChar, spChar.spores * 2, false, false, false, null, hc.name);
          else if (opp.guardianSpores > 0) dmgGuardian(st, p, opp, opp.guardianSpores * 2, false, false, false, hc.name);
        }
        break;
      }
      case "PRM-C033":
        if (opp.board.length > 0) {
          for (const t of opp.board.slice()) addMarker(st, p, opp, t, "spores", 1);
        } else {
          addGSpores(st, p, opp, 2);
        }
        break;
      case "PRM-C034":
        if (ownT) addMarker(st, p, p, ownT, "symbiose", 1);
        if (oppT) dmgChar(st, p, opp, oppT, 1, false, false, false, null, hc.name);
        else dmgGuardian(st, p, opp, 1, false, false, true, hc.name);
        break;
      case "PRM-C035": {
        const spent = removeOwnSymbiose(p, 1);
        const dmg = spent > 0 ? 3 : 1;
        if (oppT) dmgChar(st, p, opp, oppT, dmg, false, false, false, null, hc.name);
        else dmgGuardian(st, p, opp, dmg, false, false, true, hc.name);
        break;
      }
      case "PRM-C036":
        if (ownT) addMarker(st, p, p, ownT, "symbiose", 2);
        break;
      case "PRM-C037":
        gainRes(p, 2);
        break;
      case "PRM-C038":
        addGInf(st, p, opp, 1);
        break;
      case "PRM-C039":
        addGInf(st, p, opp, 1);
        if (st.phase !== "over") dmgGuardian(st, p, opp, 1, false, false, false, hc.name);
        break;
    }
    return { ok: true, error: null };
  }

  function spendAct(st, p, c, cost) {
    if (p.guardianCode === "PRM-G001" && p.guardianEvolved && !p.firstActDiscountUsed && !c.freeActivationReady && c.actCost > 0) {
      p.firstActDiscountUsed = true;
    }
    p.resPool -= cost;
    p.resSpentTurn += cost;
    c.tapped = true; // Aktivieren tappt den Charakter (90°)!
    c.freeActivationReady = false;
    p.abilitiesUsedTurn += 1;
    addLog(st, `${p.name} aktiviert ${c.name} (${CHAR_MAP[c.code].abilityName}) — erschöpft.`);
  }

  function resolveTargets(board, tids, fallbackSortFn) {
    if (Array.isArray(tids) && tids.length > 0) {
      const seen = new Set();
      const chosen = [];
      for (const id of tids) {
        if (seen.has(id)) continue;
        const found = findCard(board, id);
        if (found) { seen.add(id); chosen.push(found); }
        if (chosen.length >= 2) break;
      }
      if (chosen.length > 0) return chosen;
    }
    const list = board.slice();
    if (fallbackSortFn) list.sort(fallbackSortFn);
    return list.slice(0, 2);
  }

  function resolveOppTargets(opp, tids, fallbackSortFn) {
    return resolveTargets(opp.board, tids, fallbackSortFn);
  }

  function doAbility(st, p, opp, c, cost, tid, tid2 = null, tids = null) {
    const code = c.code;
    const ownT = findCard(p.board, tid) || p.board[0] || null;
    const oppT = findCard(opp.board, tid) || opp.board[0] || null;
    const oppT2 = findCard(opp.board, tid2) || opp.board[0] || null;
    switch (code) {
      case "PRM-C001":
        spendAct(st, p, c, cost);
        if (oppT) {
          dmgChar(st, p, opp, oppT, 1, false, false, false, { marker: "spores", count: 2, ignoreSym: false }, c.name);
        } else {
          dmgGuardian(st, p, opp, 1, false, false, true, c.name);
          if (st.phase !== "over") addGSpores(st, p, opp, 2);
        }
        break;
      case "PRM-C002":
        spendAct(st, p, c, cost);
        resolveOwnCleanse(st, p, tid, 1, false);
        break;
      case "PRM-C003":
        spendAct(st, p, c, cost); healG(p, 1);
        if (oppT) dmgChar(st, p, opp, oppT, 2, false, false, false, null, c.name);
        else dmgGuardian(st, p, opp, 2, false, false, true);
        break;
      case "PRM-C009":
        spendAct(st, p, c, cost); gainRes(p, 2);
        break;
      case "PRM-C005":
        spendAct(st, p, c, cost);
        if (oppT) {
          const hadSpores = oppT.spores >= 1;
          if (hadSpores && oppT.spores >= 2) {
            addMarker(st, p, opp, oppT, "spores", 1);
            if (opp.board.includes(oppT)) dmgChar(st, p, opp, oppT, 2, false, false, false, null, c.name);
          } else if (hadSpores) {
            dmgChar(st, p, opp, oppT, 2, false, false, false, { marker: "spores", count: 1, ignoreSym: false }, c.name);
          } else {
            addMarker(st, p, opp, oppT, "spores", 1);
          }
        } else {
          const hadGS = opp.guardianSpores >= 1;
          addGSpores(st, p, opp, 1);
          if (hadGS && st.phase !== "over") dmgGuardian(st, p, opp, 2, false, false, true, c.name);
        }
        break;
      case "PRM-C006":
        spendAct(st, p, c, cost);
        healG(p, 3);
        if (oppT) addMarker(st, p, opp, oppT, "spores", 1);
        else addGSpores(st, p, opp, 1);
        break;
      case "PRM-C007":
        spendAct(st, p, c, cost);
        c.hp = Math.min(7, c.hp + 1);
        c.symbiose += 1;
        if (c.hp >= 5) drawCards(st, p, 1);
        break;
      case "PRM-C004":
        spendAct(st, p, c, cost);
        if (opp.board.length > 0) {
          const targets = resolveOppTargets(opp, tids, (a, b) => b.symbiose - a.symbiose || b.spores - a.spores || a.hp - b.hp);
          for (const t of targets) {
            if (t.symbiose > 0) {
              addLog(st, `Immunsuppression entfernt ${t.symbiose} Symbiose von ${t.name}!`);
              t.symbiose = 0;
            }
            dmgChar(st, p, opp, t, 1, false, false, false, { marker: "spores", count: 1, ignoreSym: false }, c.name);
          }
        } else {
          dmgGuardian(st, p, opp, 2, false, false, true, c.name);
          if (st.phase !== "over") addGSpores(st, p, opp, 1);
        }
        break;
      case "PRM-C008":
        spendAct(st, p, c, cost);
        if (opp.board.length > 0) {
          for (const t of opp.board.slice()) {
            dmgChar(st, p, opp, t, 1, false, false, false, { marker: "spores", count: 1, ignoreSym: false }, c.name);
          }
        } else {
          dmgGuardian(st, p, opp, 1, false, false, true, c.name);
          if (st.phase !== "over") addGSpores(st, p, opp, 1);
        }
        break;
      case "PRM-C010":
        spendAct(st, p, c, cost);
        if (oppT) {
          addMarker(st, p, opp, oppT, "paralyzed", 1);
          if (opp.board.includes(oppT)) addMarker(st, p, opp, oppT, "spores", 1);
        } else {
          addGSpores(st, p, opp, 1);
        }
        drawCards(st, p, 1);
        break;
      case "PRM-C011": {
        spendAct(st, p, c, cost);
        const targets = resolveTargets(p.board, tids, (a, b) => (a.hp < a.maxHp ? 0 : 1) - (b.hp < b.maxHp ? 0 : 1) || a.symbiose - b.symbiose);
        for (const t of targets) {
          t.symbiose += 1;
          healC(p, t, 1);
        }
        break;
      }
      case "PRM-C013":
        spendAct(st, p, c, cost);
        resolveOwnCleanse(st, p, tid, 0, true);
        break;
      case "PRM-C015":
        spendAct(st, p, c, cost); healG(p, 3);
        if (oppT) dmgChar(st, p, opp, oppT, 1, false, false, false, null, c.name);
        else dmgGuardian(st, p, opp, 1, false, false, true);
        break;
      case "PRM-C019":
        spendAct(st, p, c, cost); gainRes(p, 2);
        if (ownT) healC(p, ownT, 1);
        break;
      case "PRM-C016":
        spendAct(st, p, c, cost);
        if (oppT) addMarker(st, p, opp, oppT, "paralyzed", 1);
        drawCards(st, p, 1);
        break;
      case "PRM-C017":
        spendAct(st, p, c, cost);
        if (oppT) dmgChar(st, p, opp, oppT, 3, false, false, false, null, c.name);
        else dmgGuardian(st, p, opp, 3, false, false, true);
        break;
      case "PRM-C020":
        spendAct(st, p, c, cost);
        if (ownT) ownT.symbiose += 1;
        if (oppT2) dmgChar(st, p, opp, oppT2, 2, false, false, false, null, c.name);
        else dmgGuardian(st, p, opp, 2, false, false, true);
        break;
      case "PRM-C012":
        spendAct(st, p, c, cost);
        if (oppT) dmgChar(st, p, opp, oppT, 4, false, true, false, null, c.name);
        else dmgGuardian(st, p, opp, 4, false, false, true);
        break;
      case "PRM-C014":
        spendAct(st, p, c, cost);
        if (oppT) {
          addMarker(st, p, opp, oppT, "paralyzed", 1);
          if (opp.board.includes(oppT)) dmgChar(st, p, opp, oppT, 2, false, false, false, null, c.name);
        } else {
          dmgGuardian(st, p, opp, 2, false, false, true);
        }
        break;
      case "PRM-C018":
        spendAct(st, p, c, cost);
        removeFromList(p.board, c);
        p.discard.push(c);
        for (const t of opp.board.slice()) dmgChar(st, p, opp, t, 3, false, false, false, null, c.name);
        dmgGuardian(st, p, opp, 3, false, false, false, c.name);
        addLog(st, `Sporenexplosion! ${c.name} abgelegt.`);
        return { ok: true, error: null };
      case "PRM-C021":
        spendAct(st, p, c, cost);
        if (tid === OPP_GUARDIAN_UID || !oppT) {
          dmgGuardian(st, p, opp, 1, false, false, tid !== OPP_GUARDIAN_UID, c.name);
          if (st.phase !== "over") addGInf(st, p, opp, 1);
        } else {
          dmgChar(st, p, opp, oppT, 1, false, false, false, { marker: "infektion", count: 1, ignoreSym: false }, c.name);
        }
        break;
      case "PRM-C023":
        spendAct(st, p, c, cost);
        drawCards(st, p, 1);
        healG(p, 1);
        break;
      case "PRM-C025":
        spendAct(st, p, c, cost);
        gainRes(p, 2);
        break;
      case "PRM-C029":
        spendAct(st, p, c, cost);
        if (ownT) { ownT.symbiose += 1; healC(p, ownT, 2); }
        break;
      case "PRM-C022":
        spendAct(st, p, c, cost);
        if (Array.isArray(tids) && tids.length > 0) {
          const seen = new Set();
          for (const id of tids) {
            if (seen.has(id) || seen.size >= 2) continue;
            seen.add(id);
            if (id === OPP_GUARDIAN_UID) {
              dmgGuardian(st, p, opp, 1, false, false, false, c.name);
              if (st.phase !== "over") addGInf(st, p, opp, 1);
            } else {
              const t = findCard(opp.board, id);
              if (t) {
                if (t.symbiose > 0) {
                  addLog(st, `Antibiose entfernt ${t.symbiose} Symbiose von ${t.name}!`);
                  t.symbiose = 0;
                }
                dmgChar(st, p, opp, t, 1, false, false, false, { marker: "infektion", count: 1, ignoreSym: false }, c.name);
              }
            }
          }
        } else if (tid === OPP_GUARDIAN_UID) {
          dmgGuardian(st, p, opp, 1, false, false, false, c.name);
          if (st.phase !== "over") addGInf(st, p, opp, 1);
        } else if (opp.board.length > 0) {
          const targets = resolveOppTargets(opp, tids, (a, b) => b.symbiose - a.symbiose || a.hp - b.hp);
          for (const t of targets) {
            if (t.symbiose > 0) {
              addLog(st, `Antibiose entfernt ${t.symbiose} Symbiose von ${t.name}!`);
              t.symbiose = 0;
            }
            dmgChar(st, p, opp, t, 1, false, false, false, { marker: "infektion", count: 1, ignoreSym: false }, c.name);
          }
        } else {
          dmgGuardian(st, p, opp, 1, false, false, true, c.name);
          if (st.phase !== "over") addGInf(st, p, opp, 1);
        }
        break;
      case "PRM-C028":
        spendAct(st, p, c, cost);
        if (tid === OPP_GUARDIAN_UID && opp.board.length > 0) {
          addGInf(st, p, opp, 2);
        } else if (tid === OPP_GUARDIAN_UID || !oppT) {
          dmgGuardian(st, p, opp, 3, false, false, true, c.name);
          if (st.phase !== "over") addGInf(st, p, opp, 1);
        } else {
          dmgChar(st, p, opp, oppT, 3, false, false, false, { marker: "infektion", count: 1, ignoreSym: false }, c.name);
        }
        break;
      case "PRM-C024":
        spendAct(st, p, c, cost);
        if (opp.board.length > 0) {
          const targets = resolveOppTargets(opp, tids, (a, b) => (a.tapped === b.tapped ? 0 : a.tapped ? 1 : -1) || b.cost - a.cost);
          for (const t of targets) {
            addMarker(st, p, opp, t, "paralyzed", 1);
            if (opp.board.includes(t)) dmgChar(st, p, opp, t, 1, false, false, false, null, c.name);
          }
        } else {
          dmgGuardian(st, p, opp, 1, false, false, true);
        }
        break;
      case "PRM-C026":
        spendAct(st, p, c, cost);
        if (tid === OPP_GUARDIAN_UID && opp.board.length > 0) {
          addGInf(st, p, opp, 2, true);
        } else if (tid === OPP_GUARDIAN_UID || !oppT) {
          _dmgGuardianCore(st, p, opp, 3 + p.dmgBoostAll, false);
          if (st.phase !== "over") addGInf(st, p, opp, 1, true);
        } else {
          dmgChar(st, p, opp, oppT, 3, true, false, false, null, c.name);
          if (opp.board.includes(oppT)) addMarker(st, p, opp, oppT, "infektion", 1, true, true);
        }
        break;
      case "PRM-C030":
        spendAct(st, p, c, cost);
        addGInf(st, p, opp, 1);
        for (const t of opp.board.slice()) dmgChar(st, p, opp, t, 2, false, false, false, null, c.name);
        break;
      // ══════════════ ERWEITERUNGSWELLE v9.0 ══════════════
      case "PRM-C031": // Austernseitling: +1 Spore, bei >=2 Sporen ziehe 1 Karte
        spendAct(st, p, c, cost);
        if (oppT) {
          addMarker(st, p, opp, oppT, "spores", 1);
          if (!opp.board.includes(oppT) || oppT.spores >= 2) drawCards(st, p, 1);
        } else {
          addGSpores(st, p, opp, 1);
          if (opp.guardianSpores >= 2) drawCards(st, p, 1);
        }
        break;
      case "PRM-C032": // Schopftintling: 1 + Sporen Schaden, dann +1 Spore
        spendAct(st, p, c, cost);
        if (oppT) {
          const dmg = 1 + oppT.spores;
          dmgChar(st, p, opp, oppT, dmg, false, false, false, { marker: "spores", count: 1, ignoreSym: false }, c.name);
        } else {
          const dmg = 1 + opp.guardianSpores;
          dmgGuardian(st, p, opp, dmg, false, false, true, c.name);
          if (st.phase !== "over") addGSpores(st, p, opp, 1);
        }
        break;
      case "PRM-C033": { // Grüner Knollenblätterpilz: 2 Sch./Spore auf alle, sonst 2 Sporen auf 1 Ziel
        spendAct(st, p, c, cost);
        const anySp = totalOppSpores(opp) > 0;
        if (anySp) {
          for (const t of opp.board.slice()) {
            if (t.spores > 0) dmgChar(st, p, opp, t, t.spores * 2, false, false, false, null, c.name);
          }
          if (opp.guardianSpores > 0 && st.phase !== "over") {
            dmgGuardian(st, p, opp, opp.guardianSpores * 2, false, false, false, c.name);
          }
        } else if (oppT) {
          addMarker(st, p, opp, oppT, "spores", 2);
        } else {
          addGSpores(st, p, opp, 2);
        }
        break;
      }
      case "PRM-C034": { // Große Brennnessel: 2 + Symbiose auf Brennnessel (max 4)
        spendAct(st, p, c, cost);
        const dmg = Math.min(4, 2 + c.symbiose);
        if (oppT) dmgChar(st, p, opp, oppT, dmg, false, false, false, null, c.name);
        else dmgGuardian(st, p, opp, dmg, false, false, true, c.name);
        break;
      }
      case "PRM-C035": { // Venusfliegenfalle: 2 Sch., bei >=2 Symbiose auf Feld 4 Sch. + 1 Karte
        spendAct(st, p, c, cost);
        const boosted = totalSym(p) >= 2;
        const dmg = boosted ? 4 : 2;
        if (oppT) dmgChar(st, p, opp, oppT, dmg, false, false, false, null, c.name);
        else dmgGuardian(st, p, opp, dmg, false, false, true, c.name);
        if (boosted && st.phase !== "over") drawCards(st, p, 1);
        break;
      }
      case "PRM-C036": { // Schwarze Tollkirsche: entferne bis zu 2 Symbiose, 2 + 2×entfernt Schaden + Erschöpft
        spendAct(st, p, c, cost);
        const spent = removeOwnSymbiose(p, 2);
        const dmg = 2 + spent * 2;
        if (oppT) {
          dmgChar(st, p, opp, oppT, dmg, false, false, false, null, c.name);
          if (opp.board.includes(oppT)) addMarker(st, p, opp, oppT, "paralyzed", 1);
        } else {
          dmgGuardian(st, p, opp, dmg, false, false, true, c.name);
        }
        break;
      }
      case "PRM-C037": { // Vibrio fischeri: 1 Sch.; bei >=3 Bakterien +1 Infektion auf gegn. Hüter
        spendAct(st, p, c, cost);
        if (oppT) dmgChar(st, p, opp, oppT, 1, false, false, false, null, c.name);
        else dmgGuardian(st, p, opp, 1, false, false, true, c.name);
        if (p.board.filter(x => x.faction === "Bakterien").length >= 3 && st.phase !== "over") {
          addGInf(st, p, opp, 1);
        }
        break;
      }
      case "PRM-C038": { // Pseudomonas aeruginosa: Schaden = Bakterienzahl (max 4) + 1 Infektion, oder 2 Inf. auf Hüter
        spendAct(st, p, c, cost);
        const dmg = Math.min(4, p.board.filter(x => x.faction === "Bakterien").length);
        if (tid === OPP_GUARDIAN_UID && opp.board.length > 0) {
          addGInf(st, p, opp, 2);
        } else if (tid === OPP_GUARDIAN_UID || !oppT) {
          dmgGuardian(st, p, opp, dmg, false, false, true, c.name);
          if (st.phase !== "over") addGInf(st, p, opp, 1);
        } else {
          dmgChar(st, p, opp, oppT, dmg, false, false, false, { marker: "infektion", count: 1, ignoreSym: false }, c.name);
        }
        break;
      }
      case "PRM-C039": { // Yersinia pestis: +1 Inf. auf Hüter; lagen schon welche, sofort 2 Schaden
        spendAct(st, p, c, cost);
        const hadInf = opp.guardianInfektion > 0;
        addGInf(st, p, opp, 1);
        if (hadInf && st.phase !== "over") {
          addLog(st, `Schwarzer Tod! ${opp.guardianName} erleidet sofort 2 Infektions-Schaden.`);
          dmgGuardian(st, p, opp, 2, false, false, false, c.name);
        }
        break;
      }
      default:
        return { ok: false, error: "Passive Fähigkeit." };
    }
    return { ok: true, error: null };
  }

  function applyAction(st, pIdx, action) {
    const kind = (action && action.type) || "";
    const p = st.players[pIdx];
    const opp = st.players[1 - pIdx];
    if (!p || !opp) return { ok: false, error: "Ungültiger Spieler." };

    if (kind === "concede") {
      st.phase = "over"; st.winner = 1 - pIdx; st.winReason = `${p.name} hat aufgegeben.`;
      st.pendingReaction = null;
      st.reactionQueue = [];
      addLog(st, st.winReason);
      return { ok: true, error: null };
    }
    if (st.phase === "over") return { ok: false, error: "Partie ist bereits beendet." };

    // ── Echtes Reaktionsfenster im Gegnerzug ──
    if (st.pendingReaction) {
      if (pIdx !== st.pendingReaction.defenderIdx) {
        return { ok: false, error: "Warte auf die Reaktion des Gegners." };
      }
      const pr = st.pendingReaction;
      if (kind === "react_discard") {
        const hc = findCard(p.hand, action.cardUid);
        if (!hc || !pr.validCardUids.includes(hc.uid)) {
          return { ok: false, error: "Keine gültige Reaktionskarte." };
        }
        const tCard = pr.targetType === "char" ? findCard(p.board, pr.targetUid) : null;
        st.pendingReaction = null;
        applyReactiveEffect(st, p, hc, pr.targetType, tCard, pr.sourceLabel);
        checkWin(st);
        advanceReactionQueue(st);
        return { ok: true, error: null };
      }
      if (kind === "react_pass") {
        st.pendingReaction = null;
        resolveQueuedEffect(st, pr);
        addLog(st, `${p.name} lässt den Effekt durch.`);
        checkWin(st);
        advanceReactionQueue(st);
        return { ok: true, error: null };
      }
      return { ok: false, error: "Bitte zuerst auf den gegnerischen Effekt reagieren." };
    }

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
        rep.shieldCards = 0; rep.evolved = false; rep.tapped = false; rep.summonedThisTurn = false;
        p.discard.push(rep);
        addLog(st, `${p.name} ersetzt ${rep.name} (Feld 5/5).`);
      }
      p.resPool -= cost; p.resSpentTurn += cost;
      removeFromList(p.hand, hc);
      hc.summonedThisTurn = true;
      p.board.push(hc);
      if (p.guardianCode === "PRM-G002" && !p.firstSummonDone) {
        hc.symbiose += 1;
        p.firstSummonDone = true;
      }
      addLog(st, `${p.name} beschwört ${hc.name} (−${cost} ${p.resType}).`);
      return { ok: true, error: null };
    }

    if (kind === "activate") {
      const c = findCard(p.board, action.cardUid);
      if (!c || c.isPassive || c.tapped) {
        return { ok: false, error: "Fähigkeit aktuell nicht nutzbar (erschöpft oder passiv)." };
      }
      const cost = effectiveActCost(p, c);
      if (p.resPool < cost) return { ok: false, error: `Benötigt ${cost} ${p.resType}.` };
      const res = doAbility(st, p, opp, c, cost, action.targetUid, action.targetUid2 || null, action.targetUids || null);
      checkWin(st);
      return res;
    }

    if (kind === "guardian_ability") {
      const gCost = p.guardianAbilityCost;
      const mode = action.mode || "default";
      const tid = action.targetUid;
      const tid2 = action.targetUid2 || null;
      const tids = action.targetUids || null;

      if (p.guardianCode === "PRM-G001") {
        // Paulina Agarim: Myzel-Netzwerk — beliebig oft für 3 MP! (Bei leerem Feld auf gegn. Hüter)
        if (p.resPool < gCost) return { ok: false, error: `Benötigt ${gCost} MP.` };
        const t = findCard(opp.board, tid) || opp.board[0] || null;
        p.resPool -= gCost; p.resSpentTurn += gCost;
        if (t) {
          addLog(st, `${p.guardianName} (Myzel-Netzwerk): 1 Spore auf ${t.name}.`);
          addMarker(st, p, opp, t, "spores", 1);
        } else {
          addLog(st, `${p.guardianName} (Myzel-Netzwerk): 1 Spore auf ${opp.guardianName}.`);
          addGSpores(st, p, opp, 1);
        }
        checkWin(st);
        return { ok: true, error: null };
      }
      if (p.guardianCode === "PRM-G002" && p.guardianEvolved) {
        if (p.guardianUsed) return { ok: false, error: "Wurzelgeflecht diesen Zug bereits genutzt." };
        const wCost = 2;
        if (p.resPool < wCost) return { ok: false, error: `Benötigt ${wCost} WP.` };
        p.resPool -= wCost; p.resSpentTurn += wCost; p.guardianUsed = true;
        const t = findCard(p.board, tid);
        if (t) healC(p, t, 2);
        else healG(p, 2);
        const dt = findCard(opp.board, tid2) || (opp.board.length ? opp.board.reduce((a, b) => a.hp <= b.hp ? a : b) : null);
        addLog(st, `Wurzelgeflecht: heilt 2 HP${dt ? ` und fügt ${dt.name} 2 Schaden zu.` : " und fügt dem Hüter 2 Schaden zu."}`);
        if (dt) dmgChar(st, p, opp, dt, 2, false, false, false, null, "Wurzelgeflecht");
        else dmgGuardian(st, p, opp, 2, false, false, true, "Wurzelgeflecht");
        checkWin(st);
        return { ok: true, error: null };
      }
      if (p.guardianCode === "PRM-G003") {
        if (p.guardianEvolved && mode === "aoe") {
          if (p.guardianUsed) return { ok: false, error: "Resistenz diesen Zug bereits genutzt." };
          const aCost = 2;
          if (p.resPool < aCost) return { ok: false, error: `Benötigt ${aCost} ATP.` };
          p.resPool -= aCost; p.resSpentTurn += aCost; p.guardianUsed = true;
          addLog(st, `${p.guardianName} (Resistenz): 1 Infektion auf alle Gegner.`);
          if (opp.board.length > 0) {
            for (const t of opp.board.slice()) addMarker(st, p, opp, t, "infektion", 1);
          } else {
            addGInf(st, p, opp, 1);
          }
          checkWin(st);
          return { ok: true, error: null };
        }
        // Staphylus Basis: Biofilm — beliebig oft für 3 ATP! (immer auch auf gegn. Hüter zielbar)
        const bCost = 3;
        if (p.resPool < bCost) return { ok: false, error: `Benötigt ${bCost} ATP.` };
        p.resPool -= bCost; p.resSpentTurn += bCost;
        if (tid === OPP_GUARDIAN_UID || opp.board.length === 0) {
          addLog(st, `${p.guardianName} (Biofilm): 1 Infektion auf ${opp.guardianName}.`);
          addGInf(st, p, opp, 1);
        } else {
          const t = findCard(opp.board, tid) || opp.board[0];
          addLog(st, `${p.guardianName} (Biofilm): 1 Infektion auf ${t.name}.`);
          addMarker(st, p, opp, t, "infektion", 1);
        }
        checkWin(st);
        return { ok: true, error: null };
      }
      if (p.guardianCode === "PRM-G004" && p.guardianEvolved) {
        // Dr. Henrik Mykos entwickelt: Myzel-Ausbruch (1×/Zug, 2 MP)
        if (p.guardianUsed) return { ok: false, error: "Myzel-Ausbruch diesen Zug bereits genutzt." };
        const mCost = 2;
        if (p.resPool < mCost) return { ok: false, error: `Benötigt ${mCost} MP.` };
        p.resPool -= mCost; p.resSpentTurn += mCost; p.guardianUsed = true;
        if (opp.board.length > 0) {
          const targets = resolveOppTargets(opp, tids, (a, b) => b.spores - a.spores || a.symbiose - b.symbiose);
          addLog(st, `${p.guardianName} (Myzel-Ausbruch): 1 Schaden & 1 Spore auf ${targets.map(t => t.name).join(" & ")}.`);
          for (const t of targets) dmgChar(st, p, opp, t, 1, false, false, false, { marker: "spores", count: 1, ignoreSym: false }, "Myzel-Ausbruch");
        } else {
          addLog(st, `${p.guardianName} (Myzel-Ausbruch): 2 Sporen auf ${opp.guardianName}.`);
          addGSpores(st, p, opp, 2);
        }
        checkWin(st);
        return { ok: true, error: null };
      }
      if (p.guardianCode === "PRM-G005") {
        if (p.guardianEvolved && mode === "crown") {
          // Prof. Clara Vernalis entwickelt: Dornenkrone (1×/Zug, 2 WP)
          if (p.guardianUsed) return { ok: false, error: "Dornenkrone diesen Zug bereits genutzt." };
          const cCost = 2;
          if (p.resPool < cCost) return { ok: false, error: `Benötigt ${cCost} WP.` };
          p.resPool -= cCost; p.resSpentTurn += cCost; p.guardianUsed = true;
          const ownT = findCard(p.board, tid) || p.board[0] || null;
          if (ownT) ownT.symbiose += 1;
          const dmg = Math.min(5, Math.max(1, totalSym(p)));
          const oppT = findCard(opp.board, tid2) || opp.board[0] || null;
          addLog(st, `${p.guardianName} (Dornenkrone): +1 Symbiose, ${dmg} Schaden${oppT ? ` an ${oppT.name}` : ` an ${opp.guardianName}`}.`);
          if (oppT) dmgChar(st, p, opp, oppT, dmg, false, false, false, null, "Dornenkrone");
          else dmgGuardian(st, p, opp, dmg, false, false, true, "Dornenkrone");
          if (st.phase !== "over") drawCards(st, p, 1);
          checkWin(st);
          return { ok: true, error: null };
        }
        // Prof. Clara Vernalis Basis: Blütenstachel (1×/Zug, 0 WP)
        if (p.guardianUsed) return { ok: false, error: "Blütenstachel diesen Zug bereits genutzt." };
        if (p.board.length < 1) return { ok: false, error: "Benötigt mindestens 1 eigenen Charakter auf dem Feld." };
        p.guardianUsed = true;
        const ownT = findCard(p.board, tid) || p.board.slice().sort((a, b) => b.symbiose - a.symbiose)[0];
        ownT.symbiose += 1;
        addLog(st, `${p.guardianName} (Blütenstachel): +1 Symbiose auf ${ownT.name}.`);
        checkWin(st);
        return { ok: true, error: null };
      }
      if (p.guardianCode === "PRM-G006" && p.guardianEvolved) {
        // Dr. Viktor Kolon entwickelt: Sepsis-Schock (1×/Zug, 2 ATP)
        if (p.guardianUsed) return { ok: false, error: "Sepsis-Schock diesen Zug bereits genutzt." };
        const kCost = 2;
        if (p.resPool < kCost) return { ok: false, error: `Benötigt ${kCost} ATP.` };
        if (opp.guardianInfektion < 1) return { ok: false, error: "Gegnerischer Hüter trägt keine Infektion." };
        p.resPool -= kCost; p.resSpentTurn += kCost; p.guardianUsed = true;
        const dmg = Math.min(3, opp.guardianInfektion);
        addLog(st, `${p.guardianName} (Sepsis-Schock): ${opp.guardianName} erleidet ${dmg} Schaden.`);
        dmgGuardian(st, p, opp, dmg, false, false, false, "Sepsis-Schock");
        checkWin(st);
        return { ok: true, error: null };
      }
      return { ok: false, error: "Keine aktive Hüter-Fähigkeit verfügbar." };
    }

    if (kind === "basic_action") {
      const bCost = META.basicActionCost ?? 3;
      if (p.resPool < bCost) return { ok: false, error: `Benötigt ${bCost} ${p.resType}.` };
      const mode = action.mode || "default";
      const tid = action.targetUid;
      if (p.faction === "Pilze") {
        const t = findCard(opp.board, tid) || opp.board[0] || null;
        if (!t) return { ok: false, error: "Kein gegnerisches Ziel." };
        p.resPool -= bCost; p.resSpentTurn += bCost;
        addMarker(st, p, opp, t, "spores", 1);
        addLog(st, `${p.name} nutzt ${bCost} MP: +1 Sporen auf ${t.name}.`);
      } else if (p.faction === "Pflanzen") {
        const t = findCard(p.board, tid) || p.board[0] || null;
        if (!t) return { ok: false, error: "Kein gültiges eigenes Ziel." };
        p.resPool -= bCost; p.resSpentTurn += bCost;
        t.symbiose += 1;
        addLog(st, `${p.name} nutzt ${bCost} WP: +1 Symbiose auf ${t.name}.`);
      } else {
        const t = findCard(opp.board, tid) || opp.board[0] || null;
        if (!t) return { ok: false, error: "Kein gegnerisches Ziel." };
        p.resPool -= bCost; p.resSpentTurn += bCost;
        addMarker(st, p, opp, t, "infektion", 1);
        addLog(st, `${p.name} nutzt ${bCost} ATP: +1 Infektion auf ${t.name}.`);
      }
      checkWin(st);
      return { ok: true, error: null };
    }

    if (kind === "evolve_char") {
      const c = findCard(p.board, action.cardUid);
      if (!c || c.evolved || c.tapped || !checkEvoReady(st, pIdx, c)) {
        return {
          ok: false,
          error: c?.evolved ? "Charakter bereits entwickelt."
            : c?.tapped ? "Erschöpfte Charaktere können sich diesen Zug nicht entwickeln."
            : "Evolutionsbedingung noch nicht erfüllt.",
        };
      }
      c.evolved = true;
      c.tapped = true; // Einheitliche Regel: Entwicklung erschöpft den Charakter (90°)!
      const gain = c.rarity === "Rare" ? META.rareEvoEk : 1;
      p.ek += gain;
      st.stats.evoTriggered[pIdx][c.code] = (st.stats.evoTriggered[pIdx][c.code] || 0) + 1;
      addLog(st, `${p.name} entwickelt ${c.name} (erschöpft) — +${gain} EK (Gesamt: ${p.ek}).`);
      checkWin(st);
      return { ok: true, error: null };
    }

    if (kind === "evolve_guardian") {
      if (p.guardianEvolved || p.ek < META.evoGuardianCost) {
        return { ok: false, error: "Benötigt 5 EK (1× pro Spiel)." };
      }
      p.ek = p.ek - META.evoGuardianCost + (META.evoGuardianKeep || 0);
      p.ekUnderGuardian = META.evoGuardianKeep || 0;
      p.guardianEvolved = true;
      p.resPool += p.evoBurst;
      st.stats.guardianEvoTurns[pIdx] = st.turnNumber;
      addLog(st, `${p.guardianName} ENTWICKELT! (−5 EK, Burst +${p.evoBurst} ${p.resType}). Zug endet.`);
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
        tapped: c.tapped, summonedThisTurn: Boolean(c.summonedThisTurn), shieldCards: c.shieldCards, evolved: c.evolved,
        freeReady: c.freeActivationReady, ...extra,
      };
    }
    function pubPlayer(p, isSelf) {
      return {
        idx: p.idx, name: p.name, faction: p.faction,
        guardianCode: p.guardianCode, guardianName: p.guardianName,
        guardianHp: p.guardianHp, guardianMaxHp: p.guardianMaxHp,
        resType: p.resType,
        resPerRound: p.resPerRound + (p.guardianEvolved ? p.evoResBonus : 0),
        guardianAbilityCost: p.guardianAbilityCost,
        resPool: p.resPool, guardianEvolved: p.guardianEvolved,
        guardianUsed: p.guardianUsed, firstActDiscountUsed: p.firstActDiscountUsed,
        dmgBoostAll: p.dmgBoostAll, comebackActive: p.comebackActive,
        ek: p.ek, ekUnderGuardian: p.ekUnderGuardian,
        guardianInfektion: p.guardianInfektion,
        guardianSpores: p.guardianSpores,
        guardianShieldCards: p.guardianShieldCards,
        mulliganDone: p.mulliganDone,
        deckCount: p.deck.length, discardCount: p.discard.length,
        handCount: p.hand.length,
        hand: isSelf ? p.hand.map(c => pubCard(c, { summonCost: summonCost(p, c) })) : [],
        board: p.board.map(c => pubCard(c, {
          effActCost: effectiveActCost(p, c),
          evoReady: isSelf ? (!c.evolved && !c.tapped && checkEvoReady(st, p.idx, c)) : false,
        })),
        discardTop: p.discard.length > 0 ? p.discard[p.discard.length - 1].code : null,
      };
    }
    let pubReaction = null;
    if (st.pendingReaction) {
      const pr = st.pendingReaction;
      if (viewerIdx === pr.defenderIdx) {
        const df = st.players[pr.defenderIdx];
        pubReaction = {
          defenderIdx: pr.defenderIdx,
          waiting: false,
          kind: pr.kind,
          targetType: pr.targetType,
          targetName: pr.targetName,
          amount: pr.amount,
          marker: pr.marker,
          sourceLabel: pr.sourceLabel,
          validCards: df.hand.filter(hc => pr.validCardUids.includes(hc.uid)).map(hc => ({
            uid: hc.uid, code: hc.code, name: hc.name, immediateShort: CHAR_MAP[hc.code].immediateShort,
          })),
        };
      } else {
        pubReaction = {
          defenderIdx: pr.defenderIdx,
          waiting: true,
          targetName: pr.targetName,
          sourceLabel: pr.sourceLabel,
        };
      }
    }
    return {
      phase: st.phase,
      activePlayer: st.activePlayer,
      turnNumber: st.turnNumber,
      viewerIdx,
      winner: st.winner,
      winReason: st.winReason,
      pendingReaction: pubReaction,
      players: [pubPlayer(st.players[0], viewerIdx === 0), pubPlayer(st.players[1], viewerIdx === 1)],
      log: st.log.slice(-45),
    };
  }

  // ── Taktische KI (v8.1: proaktiv, interaktiv & zielgenau!) ──
  const AI_THREATS = new Set([
    "PRM-C001", "PRM-C005", "PRM-C009", "PRM-C012", "PRM-C017", "PRM-C019",
    "PRM-C004", "PRM-C008", "PRM-C010", "PRM-C014", "PRM-C018", "PRM-C022",
    "PRM-C024", "PRM-C026", "PRM-C030",
    "PRM-C032", "PRM-C033", "PRM-C035", "PRM-C036", "PRM-C038", "PRM-C039",
  ]);
  const AI_PASSIVE_EVO_FIRST = new Set([
    "PRM-C002", "PRM-C007", "PRM-C009", "PRM-C013", "PRM-C019", "PRM-C023", "PRM-C025", "PRM-C029",
  ]);
  function pickBestOppTarget(opp, kind) {
    if (!opp.board.length) return null;
    const list = opp.board.slice();
    const thr = c => (c.rarity === "Rare" ? 3 : 0) + (AI_THREATS.has(c.code) ? 2 : 0);
    if (kind === "tap") {
      list.sort((a, b) =>
        (a.tapped === b.tapped ? 0 : a.tapped ? 1 : -1) ||
        (a.isPassive === b.isPassive ? 0 : a.isPassive ? 1 : -1) ||
        thr(b) - thr(a) || b.cost - a.cost
      );
    } else if (kind === "spores") {
      list.sort((a, b) =>
        (b.spores === 2 ? 1 : 0) - (a.spores === 2 ? 1 : 0) ||
        b.spores - a.spores || a.symbiose - b.symbiose || thr(b) - thr(a)
      );
    } else if (kind === "infektion") {
      list.sort((a, b) => a.symbiose - b.symbiose || b.hp - a.hp || thr(b) - thr(a));
    } else {
      // damage / kill
      list.sort((a, b) => (a.hp + a.symbiose) - (b.hp + b.symbiose) || thr(b) - thr(a));
    }
    return list[0];
  }

  function pickAiNextAction(st, aiIdx) {
    if (st.phase === "over" || st.pendingReaction) return null;
    const p = st.players[aiIdx];
    const opp = st.players[1 - aiIdx];
    if (st.phase === "mulligan") {
      if (!p.mulliganDone) {
        const tooExp = p.hand.filter(c => summonCost(p, c) > p.resPerRound * 2).map(c => c.uid).slice(0, 2);
        return { type: "mulligan", replace: tooExp };
      }
      return null;
    }
    if (st.activePlayer !== aiIdx) return null;

    // 1. Beschwören (bei 5/5: freiwilliges Ersetzen eines schwächeren/entw. Char.)
    const aff = p.hand.filter(c => summonCost(p, c) <= p.resPool);
    if (aff.length > 0) {
      aff.sort((a, b) => (b.rarity === "Rare" ? 1 : 0) - (a.rarity === "Rare" ? 1 : 0) || b.cost - a.cost);
      const pick = aff[0];
      if (p.board.length < META.boardLimit) {
        return { type: "play", cardUid: pick.uid };
      }
      const victims = p.board.slice().sort((a, b) =>
        (a.evolved === b.evolved ? 0 : a.evolved ? -1 : 1) ||
        ((a.rarity === "Rare") === (b.rarity === "Rare") ? 0 : a.rarity === "Rare" ? 1 : -1) ||
        a.cost - b.cost || a.hp - b.hp
      );
      const worst = victims[0];
      const worth = (pick.rarity === "Rare" && worst.rarity !== "Rare") ||
        (worst.evolved && pick.cost >= worst.cost) ||
        (pick.cost >= worst.cost + 2);
      if (worth) return { type: "play", cardUid: pick.uid, replaceUid: worst.uid };
    }

    // 1b. Ramp-Abwurf, wenn wir dadurch sofort eine starke Karte (4+ Kosten / Rare) rufen können
    const rampCards = p.hand.filter(c => c.code === "PRM-C001" || c.code === "PRM-C009" || c.code === "PRM-C015" || c.code === "PRM-C019" || c.code === "PRM-C023");
    if (rampCards.length > 0 && p.board.length < META.boardLimit) {
      for (const rc of rampCards) {
        const gain = (rc.code === "PRM-C001" || rc.code === "PRM-C015") ? 2 : 3;
        const big = p.hand.find(x => x !== rc && (x.rarity === "Rare" || x.cost >= 4) &&
          summonCost(p, x) > p.resPool && summonCost(p, x) <= p.resPool + gain);
        if (big) return { type: "discard", cardUid: rc.uid };
      }
    }

    // 2. Sofort-Sieg per Evolution
    const evoReadyList = p.board.filter(c => !c.evolved && !c.tapped && checkEvoReady(st, aiIdx, c));
    const winningEvo = evoReadyList.find(c => p.ek + (c.rarity === "Rare" ? META.rareEvoEk : 1) >= META.evoToWin);
    if (winningEvo) return { type: "evolve_char", cardUid: winningEvo.uid };

    // 3. Proaktive & interaktive Fähigkeiten vor passiven Evolutionen!
    const minHandCost = p.hand.length ? Math.min(...p.hand.map(x => summonCost(p, x))) : 0;
    const savingForBoard = p.board.length < 2 && p.hand.length > 0 && p.resPool < minHandCost;
    if (!savingForBoard) {
      const actPrio = c => {
        if (c.freeActivationReady || effectiveActCost(p, c) === 0) return 0;
        if (c.rarity === "Rare") return 1;
        if (c.code === "PRM-C029" || c.code === "PRM-C015") return 3;
        return 2;
      };
      const sortedBoard = p.board.slice().sort((a, b) => actPrio(a) - actPrio(b));
      for (const c of sortedBoard) {
        if (c.isPassive || c.tapped) continue;
        // Nur passive Engine-/Utility-Karten für Evolution aufheben — Kämpfer agieren!
        if (!c.evolved && checkEvoReady(st, aiIdx, c) && AI_PASSIVE_EVO_FIRST.has(c.code)) {
          continue;
        }
        const cost = effectiveActCost(p, c);
        if (p.resPool < cost) continue;
        if ((c.code === "PRM-C002" || c.code === "PRM-C013") && p.guardianInfektion === 0 && p.guardianSpores === 0) {
          const needsHelp = p.board.some(x => (x.spores + x.infektion) > 0 || x.tapped || (c.code === "PRM-C002" && x.hp < x.maxHp));
          if (!needsHelp && c.code === "PRM-C002") continue;
        }
        if (c.code === "PRM-C036" && totalSym(p) < 1 && opp.board.length === 0) continue;
        if (c.code === "PRM-C018" && opp.board.length < 2 && opp.guardianHp > 3) continue;
        if (c.code === "PRM-C010" && opp.board.length === 0) continue;
        if (c.code === "PRM-C016" && opp.board.every(x => x.tapped) && p.hand.length >= META.handLimit) continue;
        if (c.code === "PRM-C002" || c.code === "PRM-C013") {
          if (p.guardianInfektion >= 2 || p.guardianSpores >= 2) {
            return { type: "activate", cardUid: c.uid, targetUid: OWN_GUARDIAN_UID };
          }
        }
        const ownCodes = new Set(["PRM-C002", "PRM-C009", "PRM-C011", "PRM-C013", "PRM-C019", "PRM-C020", "PRM-C023", "PRM-C025", "PRM-C029"]);
        if (ownCodes.has(c.code)) {
          const ownT = (c.code === "PRM-C002" || c.code === "PRM-C013")
            ? (p.board.find(x => x.spores + x.infektion > 0 || x.tapped) || p.board.find(x => x.hp < x.maxHp) || p.board[0])
            : (c.code === "PRM-C019" || c.code === "PRM-C029")
              ? (p.board.find(x => x.hp < x.maxHp) || p.board[0])
              : p.board[0];
          if (c.code === "PRM-C011") {
            return { type: "activate", cardUid: c.uid };
          }
          if (c.code === "PRM-C020") {
            const oppT2 = pickBestOppTarget(opp, "damage");
            return { type: "activate", cardUid: c.uid, targetUid: ownT?.uid || null, targetUid2: oppT2?.uid || null };
          }
          return { type: "activate", cardUid: c.uid, targetUid: ownT?.uid || null };
        }
        // Infektions-Finisher / Hüter-Fokus für Bakterien
        if (c.code === "PRM-C021" || c.code === "PRM-C028" || c.code === "PRM-C026" || c.code === "PRM-C038") {
          if (opp.board.length === 0 || (c.code === "PRM-C038" && opp.guardianInfektion === 0 && p.board.filter(x => x.faction === "Bakterien").length < 3)) {
            return { type: "activate", cardUid: c.uid, targetUid: OPP_GUARDIAN_UID };
          }
        }
        const tKind = (c.code === "PRM-C010" || c.code === "PRM-C014" || c.code === "PRM-C016" || c.code === "PRM-C024") ? "tap"
          : (c.code === "PRM-C001" || c.code === "PRM-C005" || c.code === "PRM-C006" || c.code === "PRM-C008" || c.code === "PRM-C031" || c.code === "PRM-C032" || c.code === "PRM-C033") ? "spores"
          : (c.code === "PRM-C021" || c.code === "PRM-C028" || c.code === "PRM-C026" || c.code === "PRM-C038") ? "infektion"
          : "damage";
        const oppT = pickBestOppTarget(opp, tKind);
        return { type: "activate", cardUid: c.uid, targetUid: oppT?.uid || null };
      }
    }

    // 4. Übrige Charakter-Evolutionen auslösen (erschöpft, bringt EK!)
    if (evoReadyList.length > 0) {
      evoReadyList.sort((a, b) => (b.rarity === "Rare" ? 1 : 0) - (a.rarity === "Rare" ? 1 : 0));
      return { type: "evolve_char", cardUid: evoReadyList[0].uid };
    }

    // 5. Einheitliche Hüter-Fähigkeit (Dispatch über guardianCode!)
    const gReserve = p.hand.length ? Math.min(...p.hand.map(x => summonCost(p, x))) : 0;
    const canSpendGuardian = (cost) => p.resPool >= cost && (p.board.length >= 1 || p.hand.length === 0 || p.resPool >= gReserve + cost);
    if (p.guardianCode === "PRM-G001" && canSpendGuardian(3)) {
      const oppT = pickBestOppTarget(opp, "spores");
      return { type: "guardian_ability", mode: "default", targetUid: oppT?.uid || OPP_GUARDIAN_UID };
    } else if (p.guardianCode === "PRM-G002" && p.guardianEvolved && !p.guardianUsed && p.resPool >= 2 &&
        (opp.board.length > 0 || p.guardianHp < p.guardianMaxHp)) {
      const ownT = p.board.find(x => x.hp < x.maxHp) || p.board[0] || null;
      const oppT2 = pickBestOppTarget(opp, "damage");
      return { type: "guardian_ability", targetUid: ownT?.uid || null, targetUid2: oppT2?.uid || null };
    } else if (p.guardianCode === "PRM-G003") {
      if (p.guardianEvolved && !p.guardianUsed && p.resPool >= 2) {
        return { type: "guardian_ability", mode: "aoe" };
      }
      if (canSpendGuardian(3)) {
        const oppT = (opp.guardianHp <= 8 || opp.board.length === 0) ? null : pickBestOppTarget(opp, "infektion");
        return { type: "guardian_ability", mode: "default", targetUid: oppT?.uid || OPP_GUARDIAN_UID };
      }
    } else if (p.guardianCode === "PRM-G004" && p.guardianEvolved && !p.guardianUsed && p.resPool >= 2) {
      return { type: "guardian_ability", mode: "default" };
    } else if (p.guardianCode === "PRM-G005" && !p.guardianUsed) {
      if (p.guardianEvolved && p.resPool >= 2 && p.board.length > 0) {
        const ownT = p.board[0];
        const oppT2 = pickBestOppTarget(opp, "damage");
        return { type: "guardian_ability", mode: "crown", targetUid: ownT?.uid || null, targetUid2: oppT2?.uid || null };
      }
      if (p.board.length > 0) {
        const ownSym = p.board.slice().sort((a, b) => b.symbiose - a.symbiose)[0];
        return { type: "guardian_ability", mode: "sting", targetUid: ownSym?.uid || null };
      }
    } else if (p.guardianCode === "PRM-G006" && p.guardianEvolved && !p.guardianUsed && p.resPool >= 2 &&
        (opp.guardianInfektion >= 2 || (opp.guardianInfektion >= 1 && opp.guardianHp <= opp.guardianInfektion))) {
      return { type: "guardian_ability", mode: "default" };
    }

    // 5b. Proaktive offensive & defensive Abwurfeffekte!
    if (p.hand.length > 0) {
      if (p.guardianInfektion >= 2 || p.guardianSpores >= 2) {
        const cl = p.hand.find(hc => hc.code === "PRM-C002" || hc.code === "PRM-C013" || hc.code === "PRM-C025");
        if (cl) return { type: "discard", cardUid: cl.uid, targetUid: OWN_GUARDIAN_UID };
      }
      const finG = p.hand.find(hc => hc.code === "PRM-C027" && opp.guardianHp <= 2);
      if (finG) return { type: "discard", cardUid: finG.uid };
      const popSpSym = p.hand.find(hc => hc.code === "PRM-C004");
      const twoSpAny = opp.board.find(o => o.spores === 2);
      if (popSpSym && twoSpAny) return { type: "discard", cardUid: popSpSym.uid, targetUid: twoSpAny.uid };
      const popSp = p.hand.find(hc => hc.code === "PRM-C008");
      const twoSp = opp.board.find(o => o.spores === 2 && o.symbiose === 0);
      if (popSp && twoSp) return { type: "discard", cardUid: popSp.uid, targetUid: twoSp.uid };
      const dmgDisc = p.hand.find(hc => hc.code === "PRM-C012" || hc.code === "PRM-C028" || hc.code === "PRM-C026");
      if (dmgDisc) {
        const lethal = opp.board.find(o => (dmgDisc.code === "PRM-C026" ? o.hp <= 2 : o.hp + o.symbiose <= 2));
        if (lethal) return { type: "discard", cardUid: dmgDisc.uid, targetUid: lethal.uid };
      }
      const aoeDisc = p.hand.find(hc => hc.code === "PRM-C018");
      if (aoeDisc && opp.board.filter(o => o.hp + o.symbiose <= 1).length >= 2) {
        return { type: "discard", cardUid: aoeDisc.uid };
      }
      const tapDisc = p.hand.find(hc => hc.code === "PRM-C010" || hc.code === "PRM-C024");
      if (tapDisc && p.hand.length >= 5) {
        const keyOpp = pickBestOppTarget(opp, "tap");
        if (keyOpp && !keyOpp.tapped && (keyOpp.rarity === "Rare" || AI_THREATS.has(keyOpp.code))) {
          return { type: "discard", cardUid: tapDisc.uid, targetUid: keyOpp.uid };
        }
      }
    }

    // 6. Hüter entwickeln am Zugende (Kosten: 5 EK, Zug endet sofort)
    if (st.opts.allowGuardianEvo[aiIdx] && !p.guardianEvolved && p.ek >= META.evoGuardianCost &&
        p.ek <= META.evoToWin - 2 && opp.ek <= META.evoToWin - 2 && opp.guardianHp > 3) {
      return { type: "evolve_guardian" };
    }

    return { type: "end_turn" };
  }

  function aiStep(st, aiIdx) {
    if (st.phase === "over") return false;
    if (st.pendingReaction) {
      // Nur automatisch beantworten, wenn der KI-Spieler selbst verteidigt
      if (st.pendingReaction.defenderIdx === aiIdx) {
        const df = st.players[aiIdx];
        const pr = st.pendingReaction;
        const tCard = pr.targetType === "char" ? findCard(df.board, pr.targetUid) : null;
        const pick = shouldAiReact(df, pr.kind, pr.targetType, tCard, pr.amount);
        if (pick && pr.validCardUids.includes(pick.uid)) {
          applyAction(st, aiIdx, { type: "react_discard", cardUid: pick.uid });
        } else {
          applyAction(st, aiIdx, { type: "react_pass" });
        }
        return true;
      }
      return false; // Warten auf menschliche Reaktion!
    }
    const act = pickAiNextAction(st, aiIdx);
    if (!act) return false;
    const res = applyAction(st, aiIdx, act);
    if (!res.ok) {
      if (act.type !== "end_turn") applyAction(st, aiIdx, { type: "end_turn" });
      return false;
    }
    return true;
  }

  function runAiTurns(st, aiIdx) {
    let guard = 0;
    while (st.phase !== "over" && guard < 40) {
      if (st.pendingReaction) {
        if (st.pendingReaction.defenderIdx !== aiIdx) break; // Pause für Mensch!
        aiStep(st, aiIdx);
        guard += 1;
        continue;
      }
      if (st.phase === "mulligan") {
        if (st.players[aiIdx].mulliganDone) break;
        aiStep(st, aiIdx);
        guard += 1;
        continue;
      }
      if (st.activePlayer !== aiIdx) break;
      if (!aiStep(st, aiIdx)) break;
      guard += 1;
    }
  }

  const API = {
    OPP_GUARDIAN_UID,
    OWN_GUARDIAN_UID,
    REACTIVE_SHIELD_CODES: [...REACTIVE_SHIELD_CODES],
    makePresetDeck,
    validateDeck,
    splashCost,
    summonCost,
    effectiveActCost,
    newGame,
    applyAction,
    serializeForPlayer,
    checkEvoReady,
    aiStep,
    aiTakeAction: runAiTurns,
    runAiTurns,
  };

  if (typeof window !== "undefined") window.PrimordiaEngine = API;
  if (typeof globalThis !== "undefined") globalThis.PrimordiaEngine = API;
  if (typeof module !== "undefined" && module.exports) module.exports = API;
})();
