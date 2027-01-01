/* Primordia v7.1 — Einheitliche Client-Side Web-App (KI · Lokal · WebRTC-P2P) */
(() => {
  "use strict";

  const DATA = window.PRIMORDIA_DATA;
  const ENG = window.PrimordiaEngine;
  const P2P = window.PrimordiaP2P;

  const CHAR_MAP = Object.fromEntries(DATA.characters.map(c => [c.code, c]));
  const GUARD_MAP = Object.fromEntries(DATA.guardians.map(g => [g.code, g]));
  const ALL_CARDS = Object.fromEntries([
    ...DATA.characters, ...DATA.guardians, ...DATA.resources,
  ].map(c => [c.code, c]));

  const LS_DECKS = "primordia_v4_decks";
  const LS_COL = "primordia_v4_collection";
  const LS_LARGE_TEXT = "primordia_a11y_large_text";
  const LS_REACT = "primordia_v7_reactions";
  let lastFocusedEl = null;
  let suppressClickUntil = 0;
  let aiTimer = null;

  const state = {
    tab: "home",
    deckName: DATA.presets[0].name,
    guardianCode: DATA.presets[0].guardianCode,
    deck: [...DATA.presets[0].deck],
    isSealed: false,
    reactionsOn: true,
    collection: loadJson(LS_COL, { counts: {}, packs: 0 }),
    sealedPool: null,
    sealedPick: [],
    // Game state
    mode: null, // "ai" | "local" | "p2p-host" | "p2p-guest"
    rawState: null, // nur bei ai / local / p2p-host
    view: null, // serializeForPlayer() Ansicht
    viewerIdx: 0,
    pendingTarget: null,
    mulliganSelected: new Set(),
    p2p: null,
    guestInfo: null, // { name, guardianCode, deck, sealed }
    lastConfig: null, // für Revanche
    galFilter: "ALL",
  };

  function loadJson(k, fb) { try { return JSON.parse(localStorage.getItem(k) || "null") || fb; } catch { return fb; } }
  function saveJson(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} }
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? "").replace(/[&<>"']/g, m => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));

  // ── Navigation ──
  function switchTab(tab) {
    state.tab = tab;
    document.querySelectorAll(".tab, .bnav").forEach(b => {
      const active = b.dataset.tab === tab;
      b.classList.toggle("active", active);
      b.setAttribute("aria-selected", active ? "true" : "false");
    });
    document.querySelectorAll(".tab-panel").forEach(p => p.classList.toggle("active", p.id === `tab-${tab}`));
    if (tab === "play") renderLobbySummary();
    if (tab === "deck") renderDeckbuilder();
    if (tab === "booster") renderBoosterView();
    if (tab === "gallery") renderGallery();
    window.scrollTo({ top: 0, behavior: "instant" });
  }
  document.querySelectorAll(".tab, .bnav").forEach(b => b.addEventListener("click", () => switchTab(b.dataset.tab)));
  document.querySelector("[data-nav='home']")?.addEventListener("click", () => switchTab("home"));

  // ── Zoom Modal & Universal Card Inspector (Rechtsklick, Halten, ?, Taste i) ──
  function resolveCardContext(target) {
    const el = target?.closest?.("[data-card-code]");
    if (!el) return null;
    const code = el.dataset.cardCode;
    if (!ALL_CARDS[code]) return null;
    const ctx = { code, el, uid: el.dataset.cardUid || null, side: el.dataset.cardSide || null, liveCard: null, livePlayer: null, isGuardian: false };
    if (state.view && ctx.side) {
      const pIdx = ctx.side === "self" ? state.view.viewerIdx : 1 - state.view.viewerIdx;
      const pl = state.view.players[pIdx];
      if (pl) {
        ctx.livePlayer = pl;
        if (ctx.uid) ctx.liveCard = pl.board.find(x => x.uid === ctx.uid) || null;
        else if (GUARD_MAP[code]) ctx.isGuardian = true;
      }
    }
    return ctx;
  }

  function syncModalBodyLock() {
    const anyOpen = ["zoom-modal", "help-modal", "mulligan-modal", "handoff-curtain", "win-modal"]
      .some(id => !$(id)?.classList.contains("hidden"));
    document.body.classList.toggle("modal-open", anyOpen);
  }

  function openZoom(code, liveCtx = null) {
    const c = ALL_CARDS[code];
    if (!c) return;
    if ($("zoom-modal").classList.contains("hidden")) lastFocusedEl = document.activeElement;
    const img = $("zoom-img");
    img.onerror = () => { img.onerror = null; img.src = c.thumb; };
    img.src = c.img;
    img.alt = c.name;
    $("zoom-title").textContent = c.name;

    // Live-Status im aktiven Spiel
    const liveEl = $("zoom-live");
    if (liveCtx?.liveCard && liveCtx?.livePlayer) {
      const lc = liveCtx.liveCard;
      const lp = liveCtx.livePlayer;
      const badges = [
        `<span class="stat-badge stat-hp">♥ ${lc.hp}/${lc.maxHp} HP</span>`,
      ];
      if (lc.shieldCards > 0) badges.push(`<span class="stat-badge stat-shield">🛡 ${lc.shieldCards} Schild</span>`);
      if (lc.spores > 0) badges.push(`<span class="stat-badge" style="border-color:#7f4e22;color:#7f4e22">● ${lc.spores}/3 Sporen</span>`);
      if (lc.symbiose > 0) badges.push(`<span class="stat-badge" style="border-color:var(--pflanzen);color:var(--pflanzen)">◆ ${lc.symbiose}/3 Symbiose</span>`);
      if (lc.infektion > 0) badges.push(`<span class="stat-badge stat-inf">▲ ${lc.infektion} Infektion</span>`);
      if (lc.tapped) badges.push(`<span class="stat-badge" style="border-color:#6b3d8f;color:#6b3d8f">↻ Getappt (90°)</span>`);
      if (lc.evolved) badges.push(`<span class="stat-badge stat-evo">🧬 Entw.</span>`);
      else if (lc.evoReady) badges.push(`<span class="stat-badge stat-ek">★ EVOLUTION BEREIT (+${lc.rarity === "Rare" ? 2 : 1} EK)</span>`);
      let note = "";
      if (lc.isPassive) note = "Passive Fähigkeit — kein Aktivieren nötig.";
      else if (lc.tapped) note = "Getappt (90°) — wird am Ende des eigenen Zuges wieder aufgerichtet.";
      else note = `Aktivierung aktuell: ${lc.freeReady ? "Gratis (0)" : `${lc.effActCost} ${lp.resType}`} (tappt den Charakter)`;
      liveEl.innerHTML = `<div class="zoom-live-title">Aktueller Spielstatus (${esc(lp.name)})</div><div class="zoom-live-badges">${badges.join("")}</div><div class="zoom-live-note">${esc(note)}</div>`;
      liveEl.classList.remove("hidden");
    } else if (liveCtx?.isGuardian && liveCtx?.livePlayer) {
      const lp = liveCtx.livePlayer;
      const badges = [
        `<span class="stat-badge stat-hp">♥ ${lp.guardianHp}/${lp.guardianMaxHp} HP</span>`,
        `<span class="stat-badge stat-ek">★ ${lp.ek}/10 EK</span>`,
        `<span class="stat-badge stat-res">${lp.resPool} ${lp.resType} (+${lp.resPerRound}/Zug)</span>`,
      ];
      if (lp.guardianEvolved) badges.push(`<span class="stat-badge stat-evo">ENTWICKELT</span>`);
      if (lp.guardianInfektion > 0) badges.push(`<span class="stat-badge stat-inf">▲ ${lp.guardianInfektion} Infektion</span>`);
      if (lp.guardianSpores > 0) badges.push(`<span class="stat-badge stat-sp">● ${lp.guardianSpores}/3 Sporen</span>`);
      if (lp.guardianShieldCards > 0) badges.push(`<span class="stat-badge stat-shield">🛡 ${lp.guardianShieldCards} Schild</span>`);
      if (lp.comebackActive) badges.push(`<span class="stat-badge stat-comeback">🔥 Unter Druck (+1)</span>`);
      liveEl.innerHTML = `<div class="zoom-live-title">Hüter-Status (${esc(lp.name)})</div><div class="zoom-live-badges">${badges.join("")}</div><div class="zoom-live-note">Deck: ${lp.deckCount} · Hand: ${lp.handCount} · Ablage: ${lp.discardCount}</div>`;
      liveEl.classList.remove("hidden");
    } else {
      liveEl.classList.add("hidden");
      liveEl.innerHTML = "";
    }

    // Strukturierte Regelblöcke
    const chips = [
      `<span class="pill pill-muted">${esc(c.code)}</span>`,
      `<span class="pill pill-muted">${esc(c.faction)}</span>`,
    ];
    if (c.rarity) chips.push(`<span class="pill ${c.rarity === "Rare" ? "pill-warn" : "pill-muted"}">${esc(c.rarity)}</span>`);
    if (c.role) chips.push(`<span class="role-tag ${c.role === "Kombo" ? "role-kombo" : "role-grundlage"}">${esc(c.role)}</span>`);
    if (typeof c.cost === "number") chips.push(`<span class="pill pill-olive">Kosten: ${c.cost} ${esc(DATA.factionResource[c.faction] || "")}</span>`);
    if (typeof c.hp === "number") chips.push(`<span class="pill pill-err">♥ ${c.hp} HP</span>`);

    let html = `<div class="zoom-badges">${chips.join("")}</div>`;
    if (c.scientificName) html += `<div class="small muted" style="font-style:italic">${esc(c.scientificName)}</div>`;
    if (c.ability) {
      const actLabel = GUARD_MAP[code] ? "Basis-Fähigkeit"
        : c.isPassive ? "Passive Fähigkeit"
        : `Aktive Fähigkeit (${c.actCost} ${DATA.factionResource[c.faction] || ""})`;
      html += `<div class="zoom-block"><strong>${esc(actLabel)} — ${esc(c.abilityName)}</strong>${esc(c.ability)}</div>`;
    }
    if (c.immediate) html += `<div class="zoom-block zb-cyan"><strong>⚡ Soforteffekt (Handkarte abwerfen)</strong>${esc(c.immediate)}</div>`;
    if (c.evoCondition) html += `<div class="zoom-block zb-gold"><strong>★ Evolution (${c.rarity === "Rare" ? "2 EK" : "1 EK"})</strong>${esc(c.evoCondition)}</div>`;
    if (c.evoAbility) html += `<div class="zoom-block zb-gold"><strong>★ Entwickelt — ${esc(c.evoAbilityName)}</strong>${esc(c.evoAbility)}</div>`;
    if (c.rule) html += `<div class="zoom-block"><strong>Regeltext</strong>${esc(c.rule).replace(/\n/g, "<br>")}</div>`;
    if (c.flavour) html += `<div class="zoom-block zb-flavour">„${esc(c.flavour)}“</div>`;
    $("zoom-meta").innerHTML = html;

    $("zoom-modal").classList.remove("hidden");
    syncModalBodyLock();
    $("zoom-close").focus({ preventScroll: true });
  }

  function closeZoom() {
    if ($("zoom-modal").classList.contains("hidden")) return;
    $("zoom-modal").classList.add("hidden");
    syncModalBodyLock();
    if (lastFocusedEl?.focus) { lastFocusedEl.focus({ preventScroll: true }); lastFocusedEl = null; }
  }

  function openHelp() {
    if ($("help-modal").classList.contains("hidden")) lastFocusedEl = document.activeElement;
    $("help-modal").classList.remove("hidden");
    syncModalBodyLock();
    $("help-close").focus({ preventScroll: true });
  }

  function closeHelp() {
    if ($("help-modal").classList.contains("hidden")) return;
    $("help-modal").classList.add("hidden");
    syncModalBodyLock();
    if (lastFocusedEl?.focus) { lastFocusedEl.focus({ preventScroll: true }); lastFocusedEl = null; }
  }

  $("zoom-close").addEventListener("click", closeZoom);
  $("zoom-modal").addEventListener("click", e => { if (e.target.id === "zoom-modal") closeZoom(); });
  $("help-close").addEventListener("click", closeHelp);
  $("help-modal").addEventListener("click", e => { if (e.target.id === "help-modal") closeHelp(); });
  $("btn-open-help").addEventListener("click", openHelp);

  function initA11y() {
    const applyLargeText = on => {
      document.body.classList.toggle("large-text", on);
      const btn = $("btn-toggle-font");
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.textContent = on ? "Aa+" : "Aa";
    };
    let large = false;
    try { large = localStorage.getItem(LS_LARGE_TEXT) === "1"; } catch {}
    applyLargeText(large);
    $("btn-toggle-font").addEventListener("click", () => {
      large = !large;
      applyLargeText(large);
      try { localStorage.setItem(LS_LARGE_TEXT, large ? "1" : "0"); } catch {}
    });

    const applyReact = on => {
      state.reactionsOn = on;
      const btn = $("btn-toggle-react");
      if (btn) {
        btn.setAttribute("aria-pressed", on ? "true" : "false");
        btn.textContent = on ? "Reaktionen: AN" : "Auto-Pass";
      }
      if (state.rawState?.opts?.reactionEnabled) {
        if (state.mode === "ai" || state.mode === "p2p-host") state.rawState.opts.reactionEnabled[0] = on;
        else if (state.mode === "local") state.rawState.opts.reactionEnabled = [on, on];
      }
    };
    let reactOn = true;
    try { const raw = localStorage.getItem(LS_REACT); if (raw === "0") reactOn = false; } catch {}
    applyReact(reactOn);
    $("btn-toggle-react")?.addEventListener("click", () => {
      reactOn = !reactOn;
      applyReact(reactOn);
      try { localStorage.setItem(LS_REACT, reactOn ? "1" : "0"); } catch {}
      toast(reactOn ? "Reaktionen im Gegnerzug aktiviert." : "Auto-Pass: Gegnerische Effekte laufen durch.");
    });

    $("help-glossary").innerHTML = DATA.glossary.map(g =>
      `<div class="g-item"><strong>${esc(g.term)}</strong>: ${esc(g.short)}</div>`
    ).join("");

    // Rechtsklick überall -> Karte vergrößern
    document.addEventListener("contextmenu", e => {
      const ctx = resolveCardContext(e.target);
      if (!ctx) return;
      e.preventDefault();
      e.stopPropagation();
      openZoom(ctx.code, ctx);
    });

    // Länger gedrückt halten (Touch & Maus) -> Karte vergrößern
    let pressTimer = null, visualTimer = null, pressEl = null, startX = 0, startY = 0;
    const clearPress = () => {
      clearTimeout(pressTimer); pressTimer = null;
      clearTimeout(visualTimer); visualTimer = null;
      if (pressEl) { pressEl.classList.remove("pressing"); pressEl = null; }
    };
    document.addEventListener("pointerdown", e => {
      if (e.pointerType === "mouse" && e.button !== 0) return;
      if (e.target.closest?.(".card-zoom-btn")) return;
      const ctx = resolveCardContext(e.target);
      if (!ctx) return;
      clearPress();
      startX = e.clientX;
      startY = e.clientY;
      pressEl = ctx.el;
      visualTimer = setTimeout(() => { if (pressEl) pressEl.classList.add("pressing"); }, 140);
      pressTimer = setTimeout(() => {
        const currentCtx = resolveCardContext(ctx.el) || ctx;
        clearPress();
        suppressClickUntil = Date.now() + 450;
        navigator.vibrate?.(15);
        openZoom(currentCtx.code, currentCtx);
      }, 420);
    }, { passive: true });
    document.addEventListener("pointermove", e => {
      if (!pressTimer) return;
      if (Math.hypot(e.clientX - startX, e.clientY - startY) > 10) clearPress();
    }, { passive: true });
    document.addEventListener("pointerup", clearPress, { passive: true });
    document.addEventListener("pointercancel", clearPress, { passive: true });

    // Klick nach erfolgreichem Langdruck unterdrücken (kein versehentliches Tauschen/Zielwählen)
    document.addEventListener("click", e => {
      if (Date.now() < suppressClickUntil) {
        e.preventDefault();
        e.stopPropagation();
        return;
      }
      const zb = e.target.closest?.(".card-zoom-btn");
      if (zb) {
        e.preventDefault();
        e.stopPropagation();
        const ctx = resolveCardContext(zb);
        if (ctx) openZoom(ctx.code, ctx);
        else if (zb.dataset.zoomBtn) openZoom(zb.dataset.zoomBtn);
      }
    }, true);

    // Tastatur: Escape schließt/bricht ab, "i" vergrößert fokussierte Karte
    document.addEventListener("keydown", e => {
      if (e.key === "Escape") {
        if (!$("zoom-modal").classList.contains("hidden")) { e.preventDefault(); closeZoom(); return; }
        if (!$("help-modal").classList.contains("hidden")) { e.preventDefault(); closeHelp(); return; }
        if (state.pendingTarget) { e.preventDefault(); state.pendingTarget = null; renderGame(); return; }
      } else if ((e.key === "i" || e.key === "I") && !e.ctrlKey && !e.metaKey && !e.altKey) {
        const tag = document.activeElement?.tagName;
        if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
        const ctx = resolveCardContext(document.activeElement);
        if (ctx) { e.preventDefault(); openZoom(ctx.code, ctx); }
      }
    });
  }

  let toastTimer = null;
  function toast(msg, isErr = false) {
    const el = $("toast-area");
    if (!el) return;
    el.textContent = msg;
    el.style.color = isErr ? "#ffb4b8" : "#ffe59e";
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { if (el.textContent === msg) el.textContent = ""; }, 3500);
  }

  // ═══════════ HOME ═══════════
  function initHome() {
    const b = DATA.balance;
    $("home-balance-strip").innerHTML =
      `<strong>Geprüftes Balancing (${b.monoGames} Mono-Partien):</strong> ` +
      `Pilze <strong>${b.pilzePct.toFixed(1).replace(".", ",")} %</strong> · ` +
      `Pflanzen <strong>${b.pflanzenPct.toFixed(1).replace(".", ",")} %</strong> · ` +
      `Bakterien <strong>${b.bakterienPct.toFixed(1).replace(".", ",")} %</strong> · ` +
      `Sieg: <strong>${b.evoWinPct.toFixed(1).replace(".", ",")} % Evo / ${b.koWinPct.toFixed(1).replace(".", ",")} % K.O.</strong> · Ø <strong>${b.avgTurns.toFixed(1).replace(".", ",")} Züge</strong>`;
    $("home-glossary").innerHTML = DATA.glossary.map(g =>
      `<div class="card-panel" style="margin:0"><h4 style="font-size:15px">${esc(g.term)}</h4><div class="small" style="color:var(--cyan);font-weight:700;margin-bottom:4px">${esc(g.short)}</div><p class="small muted" style="margin:0">${esc(g.detail)}</p></div>`
    ).join("");
    if (DATA.meta.rulebookKb) {
      $("home-pdf-link").textContent = `Regelheft PDF (${DATA.meta.rulebookKb} KB)`;
    }
    $("home-btn-ai").addEventListener("click", () => { switchTab("play"); });
    $("home-btn-p2p").addEventListener("click", () => {
      switchTab("play");
      setP2PRole("host");
      document.querySelector(".mode-card-p2p")?.scrollIntoView({ behavior: "smooth", block: "center" });
    });
  }

  // ═══════════ LOBBY & P2P ═══════════
  function setP2PRole(role) {
    $("p2p-tab-host").classList.toggle("active", role === "host");
    $("p2p-tab-guest").classList.toggle("active", role === "guest");
    $("p2p-host-box").classList.toggle("hidden", role !== "host");
    $("p2p-guest-box").classList.toggle("hidden", role !== "guest");
  }

  function setP2PStatus(kind, text) {
    const el = $("p2p-status");
    const cp = $("conn-pill");
    el.textContent = text;
    cp.textContent = `● ${text}`;
    const cls = (kind === "open" || kind === "connected") ? "pill-ok"
      : (kind === "error") ? "pill-err"
      : (kind === "warn" || kind === "waiting_answer" || kind === "waiting_host") ? "pill-warn"
      : "pill-muted";
    el.className = `pill ${cls}`;
    cp.className = `pill ${cls}`;
    $("btn-p2p-reset").classList.toggle("hidden", kind === "closed");
  }

  async function copyOrShare(text, shareTitle, isUrl = false, btn = null) {
    if (shareTitle && navigator.share) {
      try {
        await navigator.share(isUrl ? { title: shareTitle, url: text, text: "Primordia v7.1 Einladung" } : { title: shareTitle, text });
        return;
      } catch {
        // Fallback Zwischenablage
      }
    }
    try {
      await navigator.clipboard.writeText(text);
      if (btn) {
        const old = btn.textContent;
        btn.textContent = "Kopiert!";
        setTimeout(() => { btn.textContent = old; }, 1600);
      }
    } catch {
      prompt("Bitte kopieren:", text);
    }
  }

  function ensureP2P() {
    if (state.p2p) state.p2p.close();
    state.p2p = new P2P.P2PSession({
      onStatus: (kind, text) => {
        setP2PStatus(kind, text);
        if (kind === "open") {
          if (state.p2p.role === "host") {
            state.p2p.send({ type: "host_ready" });
          } else if (state.p2p.role === "guest") {
            state.p2p.send({ type: "hello", ...currentDeckInfo() });
          }
        }
      },
      onMessage: msg => handleP2PMessage(msg),
    });
    return state.p2p;
  }

  function handleP2PMessage(msg) {
    if (!msg || typeof msg !== "object") return;
    if (state.p2p.role === "host") {
      if (msg.type === "hello") {
        // Idempotent: falls Spiel schon läuft, aktuellen Zustand erneut senden
        if (state.rawState && state.mode === "p2p-host") {
          broadcastP2PState();
          return;
        }
        const v = ENG.validateDeck(msg.guardianCode, msg.deck, Boolean(msg.sealed));
        if (!v.ok) {
          state.p2p.send({ type: "error", message: `Ungültiges Gast-Deck: ${v.msg}` });
          toast(`Gast-Deck ungültig: ${v.msg}`, true);
          return;
        }
        state.guestInfo = {
          name: String(msg.name || "Spieler 2").slice(0, 24),
          guardianCode: msg.guardianCode,
          deck: msg.deck,
          sealed: Boolean(msg.sealed),
        };
        startP2PHostMatch();
      } else if (msg.type === "action" && state.rawState) {
        const res = ENG.applyAction(state.rawState, 1, msg.action);
        if (!res.ok) {
          state.p2p.send({ type: "error", message: res.error });
          return;
        }
        broadcastP2PState();
      } else if (msg.type === "rematch" && state.guestInfo) {
        startP2PHostMatch();
      }
    } else if (state.p2p.role === "guest") {
      if (msg.type === "host_ready" && !state.view) {
        state.p2p.send({ type: "hello", ...currentDeckInfo() });
      } else if (msg.type === "state" && msg.state) {
        state.mode = "p2p-guest";
        state.viewerIdx = 1;
        $("conn-pill").classList.remove("hidden");
        updateGameView(msg.state);
      } else if (msg.type === "error") {
        toast(msg.message || "Aktion abgelehnt.", true);
      }
    }
  }

  function stopAiPlayback() {
    if (aiTimer) { clearTimeout(aiTimer); aiTimer = null; }
  }

  function stepAiWithDelay() {
    stopAiPlayback();
    if (state.mode !== "ai" || !state.rawState) return;
    const st = state.rawState;
    if (st.phase === "over") return;
    if (st.pendingReaction && st.pendingReaction.defenderIdx === 0) {
      state.view = ENG.serializeForPlayer(st, 0);
      renderGame();
      return; // Pause — wartet auf menschliche Reaktion!
    }
    const needsAi = (st.phase === "mulligan" && !st.players[1].mulliganDone)
      || (st.phase === "main" && st.activePlayer === 1)
      || (st.pendingReaction && st.pendingReaction.defenderIdx === 1);
    if (!needsAi) return;
    aiTimer = setTimeout(() => {
      aiTimer = null;
      if (state.mode !== "ai" || !state.rawState) return;
      ENG.aiStep(state.rawState, 1);
      state.view = ENG.serializeForPlayer(state.rawState, 0);
      renderGame();
      stepAiWithDelay();
    }, 280);
  }

  function startP2PHostMatch() {
    stopAiPlayback();
    const me = currentDeckInfo();
    const g = state.guestInfo;
    state.mode = "p2p-host";
    state.viewerIdx = 0;
    state.mulliganSelected.clear();
    state.rawState = ENG.newGame(me.guardianCode, me.deck, g.guardianCode, g.deck, me.name, g.name, null, {
      interactiveReactions: true,
      reactionEnabled: [state.reactionsOn, true],
    });
    $("conn-pill").classList.remove("hidden");
    broadcastP2PState();
  }

  function updateGameView(view) {
    if ($("game-view").classList.contains("hidden")) {
      enterGameView(view);
    } else {
      state.view = view;
      renderGame();
    }
  }

  function broadcastP2PState() {
    if (!state.rawState) return;
    const v0 = ENG.serializeForPlayer(state.rawState, 0);
    const v1 = ENG.serializeForPlayer(state.rawState, 1);
    if (state.p2p && state.p2p.isOpen()) state.p2p.send({ type: "state", state: v1 });
    updateGameView(v0);
  }

  function currentDeckInfo() {
    return {
      name: $("player-name").value.trim() || "Spieler 1",
      guardianCode: state.guardianCode,
      deck: [...state.deck],
      sealed: state.isSealed,
    };
  }

  function initLobby() {
    const aiSel = $("ai-faction");
    if (aiSel) {
      const monoPresets = DATA.presets.filter(p => !p.splash);
      aiSel.innerHTML = monoPresets.map(p => `<option value="${p.id}">${esc(p.name)}</option>`).join("")
        + `<option value="random">Zufälliger Hüter</option>`;
    }

    const sel = $("local-p2-preset");
    sel.innerHTML = DATA.presets.map(p => `<option value="${p.id}">${esc(p.name)}</option>`).join("");
    sel.value = DATA.presets[2]?.id || DATA.presets[1].id;

    $("lobby-glossary").innerHTML = DATA.glossary.map(g =>
      `<div class="g-item"><strong>${esc(g.term)}</strong>: ${esc(g.short)}</div>`
    ).join("");

    $("btn-go-deck").addEventListener("click", () => switchTab("deck"));
    $("btn-start-ai").addEventListener("click", startAiGame);
    $("btn-start-local").addEventListener("click", startLocalGame);
    $("p2p-tab-host").addEventListener("click", () => setP2PRole("host"));
    $("p2p-tab-guest").addEventListener("click", () => setP2PRole("guest"));

    let lastOfferUrl = "", lastOfferCode = "", lastAnswerCode = "";
    $("btn-p2p-offer").addEventListener("click", async () => {
      const v = ENG.validateDeck(state.guardianCode, state.deck, state.isSealed);
      if (!v.ok) { alert(v.msg); return; }
      try {
        const s = ensureP2P();
        const { code, shareUrl } = await s.createOffer();
        lastOfferCode = code;
        lastOfferUrl = shareUrl;
        $("p2p-offer-out").value = shareUrl;
        $("p2p-host-step1").classList.remove("hidden");
      } catch (e) {
        setP2PStatus("error", e.message);
      }
    });
    $("btn-share-offer").addEventListener("click", () => copyOrShare(lastOfferUrl, "Primordia Einladung", true, $("btn-share-offer")));
    $("btn-copy-offer").addEventListener("click", () => copyOrShare(lastOfferCode, null, false, $("btn-copy-offer")));

    $("btn-p2p-finish").addEventListener("click", async () => {
      try {
        if (!state.p2p) throw new Error("Bitte zuerst Schritt 1 (Einladung erstellen) ausführen.");
        await state.p2p.acceptAnswer($("p2p-answer-in").value);
      } catch (e) {
        setP2PStatus("error", e.message);
      }
    });

    $("btn-p2p-accept").addEventListener("click", async () => {
      const v = ENG.validateDeck(state.guardianCode, state.deck, state.isSealed);
      if (!v.ok) { alert(v.msg); return; }
      try {
        const s = ensureP2P();
        const { answerCode } = await s.acceptOffer($("p2p-offer-in").value);
        lastAnswerCode = answerCode;
        $("p2p-answer-out").value = answerCode;
        $("p2p-guest-step2").classList.remove("hidden");
      } catch (e) {
        setP2PStatus("error", e.message);
      }
    });
    $("btn-share-answer").addEventListener("click", () => copyOrShare(lastAnswerCode, "Primordia Antwort-Code", false, $("btn-share-answer")));
    $("btn-copy-answer").addEventListener("click", () => copyOrShare(lastAnswerCode, null, false, $("btn-copy-answer")));

    $("btn-p2p-reset").addEventListener("click", () => {
      if (state.p2p) { state.p2p.close(); state.p2p = null; }
      $("p2p-host-step1").classList.add("hidden");
      $("p2p-guest-step2").classList.add("hidden");
      $("p2p-answer-in").value = "";
      $("p2p-offer-in").value = "";
      setP2PStatus("closed", "Getrennt");
    });

    // Auto-detect #offer=... Link (auch nachträglich bei hashchange)
    function applyOfferHash() {
      if (!location.hash.startsWith("#offer=")) return;
      const code = decodeURIComponent(location.hash.slice(7).split("&")[0]);
      switchTab("play");
      setP2PRole("guest");
      $("p2p-offer-in").value = code;
      setP2PStatus("warn", "Einladung erkannt — tippe auf „Antwort-Code erzeugen“");
    }
    window.addEventListener("hashchange", applyOfferHash);
    applyOfferHash();
    renderLobbySummary();
  }

  function renderLobbySummary() {
    const g = GUARD_MAP[state.guardianCode];
    const v = ENG.validateDeck(state.guardianCode, state.deck, state.isSealed);
    $("lobby-deck-title").textContent = `${state.deckName}${state.isSealed ? " [Sealed]" : ""}`;
    $("lobby-deck-meta").textContent = `${g.name} (${g.faction}) · ${v.msg}`;
  }

  function startAiGame() {
    stopAiPlayback();
    const v = ENG.validateDeck(state.guardianCode, state.deck, state.isSealed);
    if (!v.ok) { alert(v.msg); return; }
    let aiChoice = $("ai-faction").value;
    const monoPresets = DATA.presets.filter(p => !p.splash);
    const chosenPreset = monoPresets.find(p => p.id === aiChoice)
      || monoPresets.find(p => p.faction === aiChoice)
      || monoPresets[Math.floor(Math.random() * monoPresets.length)];
    const aiDeck = { guardianCode: chosenPreset.guardianCode, deck: [...chosenPreset.deck] };
    const me = currentDeckInfo();
    state.mode = "ai";
    state.lastConfig = { aiFac: chosenPreset.id };
    state.viewerIdx = 0;
    state.mulliganSelected.clear();
    state.rawState = ENG.newGame(me.guardianCode, me.deck, aiDeck.guardianCode, aiDeck.deck, me.name, `KI (${GUARD_MAP[chosenPreset.guardianCode].name})`, null, {
      interactiveReactions: true,
      reactionEnabled: [state.reactionsOn, false],
    });
    ENG.aiStep(state.rawState, 1); // KI-Mulligan sofort
    enterGameView(ENG.serializeForPlayer(state.rawState, 0));
  }

  function startLocalGame() {
    stopAiPlayback();
    const v = ENG.validateDeck(state.guardianCode, state.deck, state.isSealed);
    if (!v.ok) { alert(v.msg); return; }
    const p2 = DATA.presets.find(p => p.id === $("local-p2-preset").value) || DATA.presets[1];
    const me = currentDeckInfo();
    const p2Name = $("local-p2-name").value.trim() || "Spieler 2";
    state.mode = "local";
    state.lastConfig = { p2 };
    state.viewerIdx = 0;
    state.mulliganSelected.clear();
    state.rawState = ENG.newGame(me.guardianCode, me.deck, p2.guardianCode, p2.deck, me.name, p2Name, null, {
      interactiveReactions: true,
      reactionEnabled: [state.reactionsOn, state.reactionsOn],
    });
    enterGameView(ENG.serializeForPlayer(state.rawState, 0));
  }

  // ═══════════ SPIELTISCH AKTIONEN ═══════════
  function sendAction(action) {
    if (!state.view) return;
    if (state.mode === "ai") {
      const prevLogLen = state.rawState.log.length;
      const res = ENG.applyAction(state.rawState, 0, action);
      if (!res.ok) { toast(res.error || "Aktion nicht möglich.", true); return; }
      const newLogs = state.rawState.log.slice(prevLogLen);
      const blockMsg = newLogs.find(ln => ln.includes("REAKTION!") || ln.includes("Schildkarte fängt"));
      if (blockMsg) toast(blockMsg.replace(/^\[Z\d+\]\s*/, ""), true);
      state.pendingTarget = null;
      state.view = ENG.serializeForPlayer(state.rawState, 0);
      renderGame();
      stepAiWithDelay();
    } else if (state.mode === "local") {
      const prevViewer = state.viewerIdx;
      const res = ENG.applyAction(state.rawState, state.viewerIdx, action);
      if (!res.ok) { toast(res.error || "Aktion nicht möglich.", true); return; }
      state.pendingTarget = null;
      const st = state.rawState;
      const nextViewer = st.pendingReaction ? st.pendingReaction.defenderIdx
        : (st.phase === "mulligan" && st.players[0].mulliganDone && !st.players[1].mulliganDone)
          ? 1 : (st.phase === "mulligan" ? 0 : st.activePlayer);
      state.viewerIdx = nextViewer;
      state.view = ENG.serializeForPlayer(st, nextViewer);
      if (st.phase !== "over" && prevViewer !== nextViewer) {
        const reason = st.pendingReaction ? " (Reaktion!)" : "";
        $("handoff-text").textContent = `Gerät bitte an ${state.view.players[nextViewer].name} übergeben${reason}.`;
        $("handoff-curtain").classList.remove("hidden");
      }
      renderGame();
    } else if (state.mode === "p2p-host") {
      const res = ENG.applyAction(state.rawState, 0, action);
      if (!res.ok) { toast(res.error || "Aktion nicht möglich.", true); return; }
      state.pendingTarget = null;
      broadcastP2PState();
    } else if (state.mode === "p2p-guest") {
      if (!state.p2p || !state.p2p.isOpen()) {
        toast("P2P-Verbindung unterbrochen.", true);
        return;
      }
      state.pendingTarget = null;
      state.p2p.send({ type: "action", action });
    }
  }

  function enterGameView(view) {
    state.view = view;
    document.body.classList.add("in-game");
    $("lobby-view").classList.add("hidden");
    $("game-view").classList.remove("hidden");
    $("win-modal").classList.add("hidden");
    // Auf Mobilgeräten Protokoll standardmäßig einklappen
    if (window.innerWidth <= 1024) $("log-panel").classList.add("hidden");
    renderGame();
  }

  function leaveGame() {
    stopAiPlayback();
    document.body.classList.remove("in-game");
    state.mode = null; state.rawState = null; state.view = null; state.pendingTarget = null;
    $("game-view").classList.add("hidden");
    $("win-modal").classList.add("hidden");
    $("mulligan-modal").classList.add("hidden");
    $("handoff-curtain").classList.add("hidden");
    $("conn-pill").classList.add("hidden");
    $("lobby-view").classList.remove("hidden");
    syncModalBodyLock();
    renderLobbySummary();
  }

  $("btn-leave-game").addEventListener("click", leaveGame);
  $("btn-win-lobby").addEventListener("click", leaveGame);
  $("btn-rematch").addEventListener("click", () => {
    if (state.mode === "ai") startAiGame();
    else if (state.mode === "local") startLocalGame();
    else if (state.mode === "p2p-host" && state.guestInfo) startP2PHostMatch();
    else if (state.mode === "p2p-guest" && state.p2p?.isOpen()) state.p2p.send({ type: "rematch" });
  });
  $("btn-concede").addEventListener("click", () => { if (confirm("Partie wirklich aufgeben?")) sendAction({ type: "concede" }); });
  $("btn-toggle-log").addEventListener("click", () => $("log-panel").classList.toggle("hidden"));
  $("opp-last-turn").addEventListener("click", () => $("log-panel").classList.remove("hidden"));
  $("btn-close-log").addEventListener("click", () => $("log-panel").classList.add("hidden"));
  $("btn-cancel-target").addEventListener("click", () => { state.pendingTarget = null; renderGame(); });
  $("btn-handoff-ready").addEventListener("click", () => {
    $("handoff-curtain").classList.add("hidden");
    syncModalBodyLock();
  });
  $("btn-confirm-mulligan").addEventListener("click", () => {
    const replace = [...state.mulliganSelected];
    state.mulliganSelected.clear();
    $("mulligan-modal").classList.add("hidden");
    sendAction({ type: "mulligan", replace });
    syncModalBodyLock();
  });

  function beginTarget(prompt, validOwn, validOpp, makeAction, opts = null) {
    const g = state.view;
    const self = g.players[g.viewerIdx];
    const opp = g.players[1 - g.viewerIdx];
    let excl = new Set();
    let allowOppGuardian = false;
    let allowOwnGuardian = false;
    if (opts instanceof Set || Array.isArray(opts)) {
      excl = opts instanceof Set ? opts : new Set(opts);
    } else if (opts && typeof opts === "object") {
      excl = opts.excludeUids instanceof Set ? opts.excludeUids : new Set(opts.excludeUids || []);
      allowOppGuardian = Boolean(opts.allowOppGuardian);
      allowOwnGuardian = Boolean(opts.allowOwnGuardian);
    }
    const hasOwn = (validOwn && self.board.some(c => !excl.has(c.uid))) || (allowOwnGuardian && !excl.has(ENG.OWN_GUARDIAN_UID));
    const hasOpp = (validOpp && opp.board.some(c => !excl.has(c.uid))) || (allowOppGuardian && !excl.has(ENG.OPP_GUARDIAN_UID));
    if (!hasOwn && !hasOpp) { sendAction(makeAction(null)); return; }
    state.pendingTarget = { prompt, validOwn, validOpp, makeAction, excludeUids: excl, allowOppGuardian, allowOwnGuardian };
    renderGame();
  }

  function renderGame() {
    const g = state.view;
    if (!g) return;
    const selfIdx = g.viewerIdx;
    const self = g.players[selfIdx];
    const opp = g.players[1 - selfIdx];
    const isMyTurn = g.phase === "main" && g.activePlayer === selfIdx;

    $("mode-pill").textContent = state.mode === "ai" ? "vs KI" : state.mode === "local" ? "Lokal 2P" : "WebRTC P2P";
    $("turn-pill").textContent = `Zug ${g.turnNumber}`;
    $("turn-banner").textContent = g.phase === "mulligan"
      ? (self.mulliganDone ? `Warte auf ${opp.name} (Mulligan)…` : "Start-Mulligan")
      : g.phase === "over" ? "Partie beendet"
      : isMyTurn ? `Du bist am Zug (${self.name})`
      : `Zug von ${opp.name}…`;

    const tb = $("target-banner");
    const tl = $("table-layout");
    if (state.pendingTarget) {
      tb.classList.remove("hidden");
      $("target-prompt").textContent = state.pendingTarget.prompt;
      tl.classList.add("selecting-target");
    } else {
      tb.classList.add("hidden");
      tl.classList.remove("selecting-target");
    }

    renderGuardian($("opp-guardian"), opp, true, false);
    renderGuardian($("self-guardian"), self, false, isMyTurn && !g.pendingReaction);
    renderReactionBanner(g, opp);
    renderBoard($("opp-board"), opp, true, isMyTurn && !g.pendingReaction);
    renderBoard($("self-board"), self, false, isMyTurn && !g.pendingReaction);
    renderLastOppTurn(g, opp);
    renderActionButtons(self, opp, isMyTurn && !g.pendingReaction);
    renderHand(self, opp, isMyTurn && !g.pendingReaction);

    const logEl = $("game-log");
    logEl.innerHTML = g.log.map((ln, i) =>
      `<div class="log-line${i === g.log.length - 1 ? " latest" : ""}">${esc(ln)}</div>`
    ).join("");
    logEl.scrollTop = logEl.scrollHeight;

    const mm = $("mulligan-modal");
    if (g.phase === "mulligan" && !self.mulliganDone) {
      mm.classList.remove("hidden");
      $("mulligan-cards").innerHTML = self.hand.map(c => {
        const sel = state.mulliganSelected.has(c.uid);
        return `<div class="mul-card${sel ? " selected" : ""}" data-uid="${c.uid}" data-card-code="${c.code}" tabindex="0">
          <div class="card-thumb-wrap">
            <img src="${ALL_CARDS[c.code].thumb}" alt="${esc(c.name)}">
            <button type="button" class="card-zoom-btn" data-zoom-btn="${c.code}" aria-label="${esc(c.name)} vergrößern" title="Vergrößern">?</button>
          </div>
          <div class="mul-card-info"><strong>${esc(c.name)}</strong><span class="muted">${c.summonCost} ${self.resType}</span></div>
          ${sel ? '<span class="mul-badge">TAUSCHEN</span>' : ""}
        </div>`;
      }).join("");
      mm.querySelectorAll(".mul-card").forEach(el => {
        el.addEventListener("click", () => {
          const uid = el.dataset.uid;
          if (state.mulliganSelected.has(uid)) state.mulliganSelected.delete(uid);
          else state.mulliganSelected.add(uid);
          renderGame();
        });
      });
    } else mm.classList.add("hidden");

    const wm = $("win-modal");
    if (g.phase === "over") {
      wm.classList.remove("hidden");
      $("win-title").textContent = g.winner === selfIdx ? "Gewonnen!" : `${opp.name} gewinnt!`;
      $("win-reason").textContent = g.winReason || "";
    } else wm.classList.add("hidden");
    syncModalBodyLock();
  }

  function renderLastOppTurn(g, opp) {
    const bar = $("opp-last-turn");
    if (!bar) return;
    if (!g.log || !g.log.length || g.phase === "mulligan") { bar.classList.add("hidden"); return; }
    // Suche den letzten Zugblock des Gegners
    let startIdx = -1;
    let endIdx = g.log.length;
    for (let i = g.log.length - 1; i >= 0; i--) {
      const ln = g.log[i];
      if (ln.includes("───") || ln.startsWith("Zug ") || ln.includes(" ist am Zug")) {
        if (ln.includes(opp.name)) { startIdx = i; break; }
        endIdx = i;
      }
    }
    let items = [];
    if (startIdx >= 0) items = g.log.slice(startIdx + 1, endIdx).filter(Boolean);
    else items = g.log.filter(ln => ln.includes(opp.name) && !ln.includes("Mulligan"));
    if (!items.length) { bar.classList.add("hidden"); return; }
    const shown = items.slice(-3).join(" · ");
    bar.innerHTML = `<span class="last-turn-label">Letzter Zug (${esc(opp.name)}):</span><span class="last-turn-items">${esc(shown)}</span>`;
    bar.classList.remove("hidden");
  }

  function renderGuardian(container, pl, isOpp, isMyTurn = false) {
    const gc = GUARD_MAP[pl.guardianCode];
    const badges = [
      `<span class="stat-badge stat-hp" title="Lebenspunkte">♥ ${pl.guardianHp}/${pl.guardianMaxHp} HP</span>`,
      `<span class="stat-badge stat-ek" title="Evolutionskarten (10 = Sieg)">★ ${pl.ek}/10 EK</span>`,
      `<span class="stat-badge stat-res" title="Ressourcenpool (+${pl.resPerRound} pro Zug)">${pl.resPool} ${pl.resType} (+${pl.resPerRound})</span>`,
    ];
    if (pl.deckCount === 0) badges.push(`<span class="stat-badge stat-warn" title="Nächstes Ziehen mischt Ablage neu und kostet 2 HP">Deck leer (−2 HP)</span>`);
    if (pl.guardianEvolved) {
      badges.push(`<span class="stat-badge stat-evo">ENTW.</span>`);
    } else if (!isOpp) {
      if (pl.ek >= DATA.meta.evoGuardianCost && isMyTurn) {
        badges.push(`<button type="button" class="btn btn-sm btn-evo-pulse" id="btn-g-evo-strip" title="Kosten: 5 EK, sofort +6 ${pl.resType} und +7/Zug — Zug endet">🧬 HÜTER ENTWICKELN (5 EK → +6 ${pl.resType})</button>`);
      } else {
        badges.push(`<span class="stat-badge stat-evo-prog" title="Kosten: 5 EK, sofort +6 ${pl.resType} und +7/Zug — Zug endet">🧬 Hüter-Evo: ${pl.ek}/${DATA.meta.evoGuardianCost} EK</span>`);
      }
    }
    if (pl.guardianInfektion > 0) badges.push(`<span class="stat-badge stat-inf" title="1 Sch./Zug, dann −1">▲ ${pl.guardianInfektion} Inf.</span>`);
    if (pl.guardianSpores > 0) badges.push(`<span class="stat-badge stat-sp" title="3 Sporen = 4 Sch. am Hüter (5 mit ent. Paulina)">● ${pl.guardianSpores}/3 Sp</span>`);
    if (pl.guardianShieldCards > 0) badges.push(`<span class="stat-badge stat-shield" title="Verdeckte Schildkarte: fängt nächsten Schaden/Effekt ab">🛡 ${pl.guardianShieldCards} Schild</span>`);
    if (pl.comebackActive) badges.push(`<span class="stat-badge stat-comeback" title="Unter Druck: HP ≤ 8 oder Gegner hat 6+ EK & liegt vorn (+1 Res. zu Zugbeginn)">🔥 Unter Druck (+1)</span>`);
    const pt = state.pendingTarget;
    const canTargetG = Boolean(pt && ((isOpp && pt.allowOppGuardian && !pt.excludeUids.has(ENG.OPP_GUARDIAN_UID)) || (!isOpp && pt.allowOwnGuardian && !pt.excludeUids.has(ENG.OWN_GUARDIAN_UID))));
    container.classList.toggle("targetable", canTargetG);
    const gAbName = pl.guardianEvolved ? gc.evoAbilityName : gc.abilityName;
    const gAbText = pl.guardianEvolved ? gc.evoAbility : gc.ability;
    container.innerHTML = `
      ${canTargetG ? '<div class="target-pill">HÜTER WÄHLEN</div>' : ""}
      <div class="g-info" data-card-code="${pl.guardianCode}" data-card-side="${isOpp ? "opp" : "self"}" tabindex="0">
        <div class="card-thumb-wrap">
          <img class="g-thumb" src="${gc.thumb}" alt="${esc(pl.guardianName)}" data-zoom="${pl.guardianCode}">
        </div>
        <div>
          <strong>${esc(pl.name)}</strong>
          <div class="small muted">${esc(pl.guardianName)} · Deck: ${pl.deckCount} · Hand: ${pl.handCount} · Ablage: ${pl.discardCount}</div>
          <div class="g-ability-line" title="${esc(gAbText)}"><strong>${esc(gAbName)}:</strong> ${esc(gAbText.slice(0, 72))}${gAbText.length > 72 ? "…" : ""}</div>
        </div>
      </div>
      <div class="g-stats">${badges.join("")}</div>`;
    if (canTargetG) {
      container.onclick = () => {
        const gUid = isOpp ? ENG.OPP_GUARDIAN_UID : ENG.OWN_GUARDIAN_UID;
        const nextAct = pt.makeAction(gUid);
        if (nextAct) sendAction(nextAct);
      };
    } else {
      container.onclick = null;
    }
    container.querySelector("[data-zoom]").addEventListener("click", e => {
      if (canTargetG) return;
      e.stopPropagation();
      openZoom(pl.guardianCode, { code: pl.guardianCode, isGuardian: true, livePlayer: pl });
    });
    const evoStripBtn = container.querySelector("#btn-g-evo-strip");
    if (evoStripBtn) {
      evoStripBtn.addEventListener("click", () => {
        if (confirm("Hüter entwickeln? Kosten: 5 EK, sofort +6 " + pl.resType + " und Zug endet.")) {
          sendAction({ type: "evolve_guardian" });
        }
      });
    }
  }

  function renderReactionBanner(g, opp) {
    const rb = $("reaction-banner");
    if (!rb) return;
    const pr = g.pendingReaction;
    if (!pr) { rb.classList.add("hidden"); return; }
    rb.classList.remove("hidden");
    const cardsBox = $("reaction-cards");
    if (pr.waiting) {
      $("reaction-title").textContent = `⏳ Warte auf Reaktion von ${opp.name}…`;
      $("reaction-prompt").textContent = `${pr.sourceLabel} auf ${pr.targetName}`;
      cardsBox.innerHTML = "";
      return;
    }
    const kindTxt = pr.kind === "damage" ? `${pr.amount} Schaden`
      : pr.kind === "guardian_inf" ? `${pr.amount} Infektion`
      : pr.marker === "spores" ? `${pr.amount} ${pr.amount === 1 ? "Spore" : "Sporen"}`
      : pr.marker === "infektion" ? `${pr.amount} Infektion`
      : "Erschöpft (90°)";
    $("reaction-title").textContent = `⚡ Reaktion möglich!`;
    $("reaction-prompt").textContent = `${pr.sourceLabel} trifft ${pr.targetName} (${kindTxt}). Handkarte reaktiv abwerfen, um abzufangen?`;
    cardsBox.innerHTML = pr.validCards.map(vc =>
      `<button class="btn btn-sm btn-cyan" data-react-card="${vc.uid}" title="${esc(CHAR_MAP[vc.code].immediate)}">🛡 ${esc(vc.name)} abwerfen</button>`
    ).join("") + `<button class="btn btn-sm btn-ghost-light" id="btn-react-pass">Durchlassen</button>`;
    cardsBox.querySelectorAll("[data-react-card]").forEach(b =>
      b.addEventListener("click", () => sendAction({ type: "react_discard", cardUid: b.dataset.reactCard }))
    );
    $("btn-react-pass")?.addEventListener("click", () => sendAction({ type: "react_pass" }));
  }

  function renderBoard(container, pl, isOpp, isMyTurn) {
    const pt = state.pendingTarget;
    const isTargetSide = pt && ((isOpp && pt.validOpp) || (!isOpp && pt.validOwn));
    const cardsHtml = pl.board.map(c => {
      const meta = CHAR_MAP[c.code];
      const marks = [`<span class="mk mk-hp" title="Lebenspunkte">♥ ${c.hp}/${c.maxHp}</span>`];
      if (c.shieldCards > 0) marks.push(`<span class="mk mk-sh" title="Schildkarte: fängt nächsten Schaden/Effekt ab">🛡 ${c.shieldCards}</span>`);
      if (c.spores > 0) marks.push(`<span class="mk mk-sp" title="Sporen (3 = entfernt + 4 Sch. am Hüter)">● ${c.spores} Sp</span>`);
      if (c.symbiose > 0) marks.push(`<span class="mk mk-sy" title="Symbiose (blockt 1 Sch./neg. Marker)">◆ ${c.symbiose} Sy</span>`);
      if (c.infektion > 0) marks.push(`<span class="mk mk-in" title="Infektion (tickt 1 Sch./Zug, dann −1)">▲ ${c.infektion} In</span>`);
      if (c.tapped) marks.push(`<span class="mk mk-pa" title="Erschöpft (90° gedreht): negativer Effekt — richtet sich am eigenen Zugende auf oder per Reinigen entfernen">↻ Erschöpft</span>`);
      if (c.evolved) marks.push(`<span class="mk mk-ev" title="Entwickelt (EK liegt sichtbar darunter)">🧬 Entw.</span>`);
      const side = isOpp ? "opp" : "self";
      let btns = "";
      if (!isOpp && isMyTurn && !pt) {
        if (c.isPassive) {
          btns += `<span class="b-card-passive" title="${esc(meta.ability)}">Passiv aktiv</span>`;
        } else {
          const selfPlayer = state.view.players[state.view.viewerIdx];
          const selfPool = selfPlayer.resPool;
          const dis = c.tapped || selfPool < c.effActCost;
          const hasGuardDisc = selfPlayer.guardianCode === "PRM-G001" && selfPlayer.guardianEvolved && !selfPlayer.firstActDiscountUsed && !c.freeReady && c.actCost > 0 && c.effActCost < c.actCost;
          const btnLbl = c.tapped ? "↻ Erschöpft"
            : c.freeReady ? "⚡ Gratis (ersch.)"
            : hasGuardDisc ? (c.effActCost === 0 ? "⚡ Gratis* (ersch.)" : `⚡ ${c.effActCost} ${pl.resType}*`)
            : `⚡ ${c.effActCost} ${pl.resType}`;
          const tip = c.tapped ? "Erschöpft (90°) — richtet sich am Ende deines Zuges wieder auf oder kann gereinigt werden"
            : selfPool < c.effActCost ? `Braucht ${c.effActCost} ${pl.resType} (Pool: ${selfPool})`
            : hasGuardDisc ? `${meta.abilityName}: ${meta.ability} (Paulinas Sporenwolke: 1. Fähigkeit im Zug −1 MP)`
            : `${meta.abilityName}: ${meta.ability}`;
          btns += `<button class="btn btn-primary" data-act="${c.uid}" title="${esc(tip)}" ${dis ? "disabled" : ""}>${btnLbl}</button>`;
        }
        if (c.evoReady) btns += `<button class="btn btn-cyan" data-evo="${c.uid}" title="${esc(meta.evoCondition)} (erschöpft den Charakter)">★ Evo +${c.rarity === "Rare" ? "2" : "1"} EK</button>`;
      }
      const evoHint = c.evoReady && !isOpp
        ? `<div class="b-card-evo-hint ready">★ Evolution bereit (+${c.rarity === "Rare" ? "2" : "1"} EK · erschöpft!)</div>`
        : "";
      const isPicked = Boolean(pt && pt.excludeUids && pt.excludeUids.has(c.uid));
      const canTargetCard = Boolean(isTargetSide && !isPicked);
      return `<div class="b-card fac-${c.faction}${c.evoReady && !isOpp ? " evo-ready" : ""}${c.evolved ? " evolved" : ""}${c.tapped ? " tapped" : ""}${canTargetCard ? " targetable" : ""}${isPicked ? " target-picked" : ""}" data-uid="${c.uid}" data-card-code="${c.code}" data-card-uid="${c.uid}" data-card-side="${side}" tabindex="0">
        ${isPicked ? '<div class="target-pill picked">GEWÄHLT</div>' : canTargetCard ? '<div class="target-pill">ZIEL WÄHLEN</div>' : ""}
        <div class="b-card-top">
          <div class="card-thumb-wrap">
            <img src="${meta.thumb}" alt="${esc(c.name)}" data-zoom="${c.code}">
            <button type="button" class="card-zoom-btn" data-zoom-btn="${c.code}" aria-label="${esc(c.name)} vergrößern" title="Karte vergrößern">?</button>
          </div>
          <div class="b-card-meta">
            <div class="b-card-name">${esc(c.name)}</div>
            <div class="markers">${marks.join("")}</div>
          </div>
        </div>
        <div class="b-card-ability" title="${esc(meta.abilityName + ': ' + meta.ability)}"><strong>${esc(meta.abilityName)}:</strong> ${esc(meta.ability)}</div>
        ${evoHint}
        <div class="b-card-actions">${btns}</div>
      </div>`;
    }).join("");
    const empties = Array.from({ length: Math.max(0, 5 - pl.board.length) }, () => `<div class="slot-empty">Frei</div>`).join("");
    container.innerHTML = cardsHtml + empties;

    container.querySelectorAll("[data-zoom]").forEach(el => {
      el.addEventListener("click", e => {
        if (isTargetSide) return;
        e.stopPropagation();
        const card = pl.board.find(x => x.uid === el.closest("[data-card-uid]")?.dataset.cardUid);
        openZoom(el.dataset.zoom, { code: el.dataset.zoom, liveCard: card, livePlayer: pl });
      });
    });
    if (isTargetSide) {
      container.querySelectorAll(".b-card.targetable").forEach(el => el.addEventListener("click", () => {
        const cb = pt.makeAction;
        const nextAct = cb(el.dataset.uid);
        if (nextAct) sendAction(nextAct);
      }));
    }
    container.querySelectorAll("[data-act]").forEach(el => el.addEventListener("click", e => {
      e.stopPropagation();
      const c = pl.board.find(x => x.uid === el.dataset.act);
      if (!c) return;
      const oppBoard = state.view.players[1 - state.view.viewerIdx].board;
      const ownCodes = new Set(["PRM-C002", "PRM-C013", "PRM-C019", "PRM-C029"]);
      const ownCleanseCodes = new Set(["PRM-C002", "PRM-C013"]);
      const oppGuardianInfCodes = new Set(["PRM-C021", "PRM-C026", "PRM-C028", "PRM-C038"]);
      const twoOwnCodes = new Set(["PRM-C011"]);
      const twoOppCodes = new Set(["PRM-C004", "PRM-C024"]);
      const ownAndOppCodes = new Set(["PRM-C020"]);
      const noTargetCodes = new Set(["PRM-C007", "PRM-C008", "PRM-C009", "PRM-C018", "PRM-C023", "PRM-C025", "PRM-C030", "PRM-C033", "PRM-C039"]);
      if (noTargetCodes.has(c.code)) {
        sendAction({ type: "activate", cardUid: c.uid });
      } else if (c.code === "PRM-C022") {
        // Streptomyces: bis zu 2 Gegner ODER gegnerischer Hüter!
        if (oppBoard.length >= 2) {
          beginTarget(`${c.name}: 1. Ziel (Gegner oder Hüter)`, false, true, tid1 => {
            beginTarget(`${c.name}: 2. Ziel (Gegner oder Hüter)`, false, true, tid2 => ({ type: "activate", cardUid: c.uid, targetUids: [tid1, tid2] }), { excludeUids: [tid1], allowOppGuardian: true });
            return null;
          }, { allowOppGuardian: true });
        } else {
          beginTarget(`${c.name}: Ziel (Gegner oder Hüter)`, false, true, tid => ({ type: "activate", cardUid: c.uid, targetUid: tid }), { allowOppGuardian: true });
        }
      } else if (twoOwnCodes.has(c.code)) {
        if (pl.board.length >= 3) {
          beginTarget(`${c.name}: 1. eigenen Charakter wählen`, true, false, tid1 => {
            beginTarget(`${c.name}: 2. eigenen Charakter wählen`, true, false, tid2 => ({ type: "activate", cardUid: c.uid, targetUids: [tid1, tid2] }), [tid1]);
            return null;
          });
        } else {
          sendAction({ type: "activate", cardUid: c.uid });
        }
      } else if (twoOppCodes.has(c.code)) {
        if (oppBoard.length >= 3) {
          beginTarget(`${c.name}: 1. Gegner wählen`, false, true, tid1 => {
            beginTarget(`${c.name}: 2. Gegner wählen`, false, true, tid2 => ({ type: "activate", cardUid: c.uid, targetUids: [tid1, tid2] }), [tid1]);
            return null;
          });
        } else {
          sendAction({ type: "activate", cardUid: c.uid });
        }
      } else if (ownAndOppCodes.has(c.code)) {
        beginTarget(`${c.name}: Eigenes Ziel für +1 Symbiose`, true, false, ownTid => {
          if (oppBoard.length > 0) {
            beginTarget(`${c.name}: Gegner für Schaden wählen`, false, true, oppTid => ({ type: "activate", cardUid: c.uid, targetUid: ownTid, targetUid2: oppTid }));
            return null;
          }
          return { type: "activate", cardUid: c.uid, targetUid: ownTid };
        });
      } else if (ownCleanseCodes.has(c.code)) {
        beginTarget(`${c.name}: Eigenen Charakter oder eigenen Hüter reinigen`, true, false, tid => ({ type: "activate", cardUid: c.uid, targetUid: tid }), { allowOwnGuardian: true });
      } else if (ownCodes.has(c.code)) {
        beginTarget(`${c.name}: Eigenes Ziel`, true, false, tid => ({ type: "activate", cardUid: c.uid, targetUid: tid }));
      } else if (oppGuardianInfCodes.has(c.code)) {
        beginTarget(`${c.name}: Gegner oder gegnerischen Hüter wählen`, false, true, tid => ({ type: "activate", cardUid: c.uid, targetUid: tid }), { allowOppGuardian: true });
      } else {
        beginTarget(`${c.name}: Gegnerisches Ziel`, false, true, tid => ({ type: "activate", cardUid: c.uid, targetUid: tid }));
      }
    }));
    container.querySelectorAll("[data-evo]").forEach(el => el.addEventListener("click", e => {
      e.stopPropagation();
      sendAction({ type: "evolve_char", cardUid: el.dataset.evo });
    }));
  }

  function renderActionButtons(self, opp, isMyTurn) {
    const box = $("action-buttons");
    if (!isMyTurn) { box.innerHTML = `<span class="small">Warte auf Gegner… (Reaktionen sind aktiv)</span>`; return; }
    let html = "";
    const mySym = self.board.reduce((s, c) => s + c.symbiose, 0);
    if (self.guardianCode === "PRM-G001") {
      html += `<button class="btn btn-sm btn-primary" id="act-guard-1" title="Beliebig oft pro Zug (bei leerem Feld auf gegn. Hüter)" ${self.resPool < 3 ? "disabled" : ""}>Myzel-Netzwerk (3 MP): +1 Spore</button>`;
    } else if (self.guardianCode === "PRM-G002") {
      if (self.guardianEvolved) {
        if (!self.guardianUsed) {
          html += `<button class="btn btn-sm btn-primary" id="act-guard-heal" title="1× pro Zug: 2 HP heilen + 2 Schaden" ${self.resPool < 2 ? "disabled" : ""}>Wurzelgeflecht (2 WP, 1×)</button>`;
        } else {
          html += `<span class="small" style="opacity:.8">Wurzelgeflecht genutzt</span>`;
        }
      } else {
        html += `<span class="small" style="opacity:.85" title="Bettina Eichler: Dein erster gerufener Charakter pro Zug startet mit 1 Symbiose.">Hüter passiv (+1 Symbiose)</span>`;
      }
    } else if (self.guardianCode === "PRM-G003") {
      if (self.guardianEvolved && !self.guardianUsed) {
        html += `<button class="btn btn-sm btn-primary" id="act-guard-aoe" title="1× pro Zug: 1 Infektion auf alle Gegner und den gegn. Hüter" ${self.resPool < 2 ? "disabled" : ""}>Resistenz (2 ATP, 1×): alle</button>`;
      }
      html += `<button class="btn btn-sm btn-ghost-light" id="act-guard-inf" title="Beliebig oft pro Zug: Gegner oder gegn. Hüter" ${self.resPool < 3 ? "disabled" : ""}>Biofilm (3 ATP): +1 Infektion</button>`;
    } else if (self.guardianCode === "PRM-G004") {
      if (self.guardianEvolved) {
        if (!self.guardianUsed) {
          html += `<button class="btn btn-sm btn-primary" id="act-guard-mykos" title="1× pro Zug: 1 Spore auf bis zu 2 Gegner oder Hüter" ${self.resPool < 2 ? "disabled" : ""}>Myzel-Ausbruch (2 MP, 1×)</button>`;
        } else {
          html += `<span class="small" style="opacity:.8">Myzel-Ausbruch genutzt</span>`;
        }
      } else {
        html += `<span class="small" style="opacity:.85" title="Dr. Henrik Mykos: Nach jedem Sporen-Durchbruch 1 Karte ziehen & +2 MP.">Sporen-Echo passiv</span>`;
      }
    } else if (self.guardianCode === "PRM-G005") {
      if (self.guardianEvolved && !self.guardianUsed) {
        html += `<button class="btn btn-sm btn-primary" id="act-guard-crown" title="1× pro Zug: +1 Symbiose & Schaden = Symbiose (max. 5)" ${self.resPool < 2 ? "disabled" : ""}>Dornenkrone (2 WP, 1×)</button>`;
      }
      if (!self.guardianUsed) {
        html += `<button class="btn btn-sm btn-ghost-light" id="act-guard-sting" title="1× pro Zug: +1 Symbiose auf 1 eigenen Charakter" ${!self.board.length ? "disabled" : ""}>Blütenstachel (0 WP, 1×)</button>`;
      } else {
        html += `<span class="small" style="opacity:.8">Hüter genutzt</span>`;
      }
    } else if (self.guardianCode === "PRM-G006") {
      if (self.guardianEvolved) {
        if (!self.guardianUsed) {
          html += `<button class="btn btn-sm btn-primary" id="act-guard-kolon" title="1× pro Zug: Schaden = gegn. Hüter-Infektion (max. 4)" ${self.resPool < 2 || opp.guardianInfektion < 1 ? "disabled" : ""}>Sepsis-Schock (2 ATP, 1×)</button>`;
        } else {
          html += `<span class="small" style="opacity:.8">Sepsis-Schock genutzt</span>`;
        }
      } else {
        html += `<span class="small" style="opacity:.85" title="Dr. Viktor Kolon: Bei ≥3 Bakterien zu Zugbeginn +1 ATP & +1 Hüter-Infektion.">Quorum Sensing passiv</span>`;
      }
    }
    if (!self.guardianEvolved && self.ek >= DATA.meta.evoGuardianCost) {
      html += `<button class="btn btn-sm btn-evo-pulse" id="act-evo-g">🧬 Hüter entw. (5 EK)</button>`;
    }
    html += `<button class="btn btn-sm btn-danger" id="act-end" title="Zug beenden">Zug beenden</button>`;
    box.innerHTML = html;

    const bind = (id, fn) => { const e = $(id); if (e) e.addEventListener("click", fn); };
    bind("act-guard-1", () => {
      if (opp.board.length > 0) beginTarget("Myzel-Netzwerk: Gegner für 1 Spore", false, true, tid => ({ type: "guardian_ability", mode: "default", targetUid: tid }));
      else sendAction({ type: "guardian_ability", mode: "default", targetUid: ENG.OPP_GUARDIAN_UID });
    });
    bind("act-guard-heal", () => beginTarget("Wurzelgeflecht: Eigenes Ziel für +2 HP", true, false, ownTid => {
      if (opp.board.length > 0) {
        beginTarget("Wurzelgeflecht: Gegner für 2 Schaden", false, true, oppTid => ({ type: "guardian_ability", targetUid: ownTid, targetUid2: oppTid }));
        return null;
      }
      return { type: "guardian_ability", targetUid: ownTid };
    }));
    bind("act-guard-aoe", () => sendAction({ type: "guardian_ability", mode: "aoe" }));
    bind("act-guard-inf", () => beginTarget("Biofilm: Gegner oder gegn. Hüter für 1 Infektion", false, true, tid => ({ type: "guardian_ability", mode: "default", targetUid: tid }), { allowOppGuardian: true }));
    bind("act-guard-mykos", () => {
      if (opp.board.length >= 2) {
        beginTarget("Myzel-Ausbruch: 1. Gegner für 1 Spore", false, true, tid1 => {
          beginTarget("Myzel-Ausbruch: 2. Gegner für 1 Spore", false, true, tid2 => ({ type: "guardian_ability", targetUids: [tid1, tid2] }), [tid1]);
          return null;
        });
      } else {
        sendAction({ type: "guardian_ability", mode: "default" });
      }
    });
    bind("act-guard-sting", () => beginTarget("Blütenstachel: Eigenen Charakter für +1 Symbiose", true, false, ownTid => ({ type: "guardian_ability", mode: "sting", targetUid: ownTid })));
    bind("act-guard-crown", () => beginTarget("Dornenkrone: Eigenen Charakter für +1 Symbiose", true, false, ownTid => {
      if (opp.board.length > 0) {
        beginTarget("Dornenkrone: Gegner für Schaden", false, true, oppTid => ({ type: "guardian_ability", mode: "crown", targetUid: ownTid, targetUid2: oppTid }));
        return null;
      }
      return { type: "guardian_ability", mode: "crown", targetUid: ownTid };
    }));
    bind("act-guard-kolon", () => sendAction({ type: "guardian_ability", mode: "default" }));
    bind("act-evo-g", () => { if (confirm("Hüter entwickeln? Kosten: 5 EK, sofort +6 " + self.resType + " und Zug endet.")) sendAction({ type: "evolve_guardian" }); });
    bind("act-end", () => sendAction({ type: "end_turn" }));
  }

  function renderHand(self, opp, isMyTurn) {
    $("hand-info").textContent = `${self.hand.length} / ${DATA.meta.handLimit}`;
    const box = $("self-hand");
    box.innerHTML = self.hand.map(c => {
      const m = CHAR_MAP[c.code];
      const boardFull = self.board.length >= DATA.meta.boardLimit;
      const canPlay = isMyTurn && self.resPool >= c.summonCost;
      const isSp = c.faction !== self.faction;
      const rCls = m.role === "Kombo" ? "role-kombo" : "role-grundlage";
      const playLbl = boardFull ? `Ersetzen (${c.summonCost})` : `Rufen (${c.summonCost})`;
      const playTip = !isMyTurn ? "Erst in deinem Zug rufbar"
        : self.resPool < c.summonCost ? `Braucht ${c.summonCost} ${self.resType} (Pool: ${self.resPool})`
        : boardFull ? `Feld voll (5/5): ${c.name} rufen und 1 eigenen Charakter ersetzen`
        : `${c.name} rufen (${c.summonCost} ${self.resType})`;
      return `<div class="h-card ${canPlay ? "can-play" : "unaffordable"}" data-card-code="${c.code}" tabindex="0">
        <div class="card-thumb-wrap">
          <img src="${m.thumb}" alt="${esc(c.name)}" data-zoom="${c.code}">
          <button type="button" class="card-zoom-btn" data-zoom-btn="${c.code}" aria-label="${esc(c.name)} vergrößern" title="Karte vergrößern">?</button>
        </div>
        <div class="h-card-title"><span>${esc(c.name)}</span><span>${c.summonCost} ${self.resType}</span></div>
        <div class="h-card-meta-row">
          <span><span class="role-tag ${rCls}">${esc(m.role || "Grundlage")}</span>${isSp ? ' <span class="muted">[Splash]</span>' : ""}</span>
          <span class="h-card-hp">♥ ${c.maxHp} HP</span>
        </div>
        <div class="h-card-ability" title="${esc(m.abilityName + ': ' + m.ability)}"><strong>${esc(m.abilityName)}:</strong> ${esc(m.ability)}</div>
        <div class="h-card-discard" title="${esc(m.immediate)}">⚡ ${esc(m.immediateShort)}</div>
        <div class="h-card-btns">
          <button class="btn btn-primary" data-play="${c.uid}" data-full="${boardFull ? "1" : "0"}" title="${esc(playTip)}" ${canPlay ? "" : "disabled"}>${playLbl}</button>
          <button class="btn btn-cyan" data-disc="${c.uid}" title="${esc('Abwurf: ' + m.immediate)}">⚡ Abwurf</button>
        </div>
      </div>`;
    }).join("");
    box.querySelectorAll("[data-zoom]").forEach(el => el.addEventListener("click", () => openZoom(el.dataset.zoom)));
    box.querySelectorAll("[data-play]").forEach(el => el.addEventListener("click", () => {
      const uid = el.dataset.play;
      if (el.dataset.full === "1") {
        beginTarget("Feld voll (5/5): Wähle eigenen Charakter zum Ersetzen", true, false, tid => ({ type: "play", cardUid: uid, replaceUid: tid }));
      } else {
        sendAction({ type: "play", cardUid: uid });
      }
    }));
    box.querySelectorAll("[data-disc]").forEach(el => el.addEventListener("click", () => {
      const c = self.hand.find(x => x.uid === el.dataset.disc);
      if (!c) return;
      const ownCleanse = new Set(["PRM-C002", "PRM-C013", "PRM-C025"]);
      const ownTgt = new Set(["PRM-C003", "PRM-C005", "PRM-C011", "PRM-C016", "PRM-C020", "PRM-C029", "PRM-C034", "PRM-C036"]);
      const oppInfTgt = new Set(["PRM-C021"]);
      const oppTgt = new Set(["PRM-C004", "PRM-C008", "PRM-C010", "PRM-C012", "PRM-C022", "PRM-C024", "PRM-C026", "PRM-C028", "PRM-C031", "PRM-C032", "PRM-C035"]);
      if (ownCleanse.has(c.code)) beginTarget(`Abwurf ${c.name}: Eigenen Charakter oder Hüter reinigen`, true, false, tid => ({ type: "discard", cardUid: c.uid, targetUid: tid }), { allowOwnGuardian: true });
      else if (oppInfTgt.has(c.code)) beginTarget(`Abwurf ${c.name}: Gegner oder gegn. Hüter`, false, true, tid => ({ type: "discard", cardUid: c.uid, targetUid: tid }), { allowOppGuardian: true });
      else if (ownTgt.has(c.code) && self.board.length > 0) beginTarget(`Abwurf ${c.name}: Eigenes Ziel`, true, false, tid => ({ type: "discard", cardUid: c.uid, targetUid: tid }));
      else if (oppTgt.has(c.code) && opp.board.length > 0) beginTarget(`Abwurf ${c.name}: Gegnerisches Ziel`, false, true, tid => ({ type: "discard", cardUid: c.uid, targetUid: tid }), c.code === "PRM-C032" ? { allowOppGuardian: opp.guardianSpores > 0 } : null);
      else sendAction({ type: "discard", cardUid: c.uid });
    }));
  }

  // ═══════════ DECKBUILDER ═══════════
  function initDeckbuilder() {
    $("preset-bar").innerHTML = DATA.presets.map(p =>
      `<button class="btn btn-outline btn-xs" data-preset="${p.id}">${esc(p.name)}</button>`
    ).join("");
    $("preset-bar").querySelectorAll("[data-preset]").forEach(b => b.addEventListener("click", () => {
      const p = DATA.presets.find(x => x.id === b.dataset.preset);
      state.deckName = p.name; state.guardianCode = p.guardianCode; state.deck = [...p.deck]; state.isSealed = false;
      renderDeckbuilder();
    }));
    ["deck-search", "filter-faction", "filter-rarity", "filter-role"].forEach(id => $(id).addEventListener("input", renderDeckCatalog));
    $("deck-name").addEventListener("input", e => { state.deckName = e.target.value; });
    $("btn-use-deck").addEventListener("click", () => switchTab("play"));
    $("mdb-play").addEventListener("click", () => switchTab("play"));
    $("btn-clear-deck").addEventListener("click", () => { state.deck = []; state.isSealed = false; renderDeckbuilder(); });
    $("btn-save-deck").addEventListener("click", () => {
      const saved = loadJson(LS_DECKS, []);
      saved.unshift({ name: state.deckName || "Deck", guardianCode: state.guardianCode, deck: [...state.deck], sealed: state.isSealed, ts: Date.now() });
      saveJson(LS_DECKS, saved.slice(0, 12));
      renderSavedDecks();
    });
    $("btn-export-deck").addEventListener("click", () => {
      const code = JSON.stringify({ n: state.deckName, g: state.guardianCode, d: state.deck, s: state.isSealed });
      prompt("Deck-Code kopieren:", code);
    });
    $("btn-import-deck").addEventListener("click", () => {
      const raw = prompt("Deck-JSON-Code einfügen:");
      if (!raw) return;
      try {
        const obj = JSON.parse(raw);
        if (!GUARD_MAP[obj.g] || !Array.isArray(obj.d)) throw new Error();
        state.deckName = String(obj.n || "Importiert"); state.guardianCode = obj.g;
        state.deck = obj.d.filter(x => CHAR_MAP[x]); state.isSealed = Boolean(obj.s);
        renderDeckbuilder();
      } catch { alert("Ungültiger Deck-Code."); }
    });
  }

  function renderDeckbuilder() {
    $("deck-name").value = state.deckName;
    $("sealed-tag").classList.toggle("hidden", !state.isSealed);
    $("guardian-picker").innerHTML = DATA.guardians.map(g =>
      `<div class="g-pick${g.code === state.guardianCode ? " selected" : ""}" data-g="${g.code}">
        <img src="${g.thumb}" alt="${esc(g.name)}">
        <div><strong>${esc(g.name)}</strong><div class="small muted">${esc(g.faction)} · ${g.hp} HP · +${g.resPerRound} ${g.resType}</div><div class="small">${esc(g.abilityName)}</div></div>
      </div>`
    ).join("");
    $("guardian-picker").querySelectorAll("[data-g]").forEach(el => el.addEventListener("click", () => {
      state.guardianCode = el.dataset.g; renderDeckbuilder();
    }));
    renderDeckCatalog(); renderDeckSidebar(); renderSavedDecks();
  }

  function renderDeckCatalog() {
    const q = $("deck-search").value.trim().toLowerCase();
    const fac = $("filter-faction").value;
    const rar = $("filter-rarity").value;
    const role = $("filter-role") ? $("filter-role").value : "ALL";
    const gf = GUARD_MAP[state.guardianCode].faction;
    const cnt = {};
    state.deck.forEach(c => cnt[c] = (cnt[c] || 0) + 1);
    const list = DATA.characters.filter(c => {
      if (fac !== "ALL" && c.faction !== fac) return false;
      if (rar !== "ALL" && c.rarity !== rar) return false;
      if (role !== "ALL" && c.role !== role) return false;
      if (q && !(c.name + c.scientificName + c.ability + c.immediate + c.abilityName).toLowerCase().includes(q)) return false;
      return true;
    });
    $("catalog-grid").innerHTML = list.map(c => {
      const sc = ENG.splashCost(c, gf);
      const isSp = c.faction !== gf;
      const n = cnt[c.code] || 0;
      const dis = n >= DATA.meta.maxCopies || state.deck.length >= DATA.meta.deckSize;
      const rCls = c.role === "Kombo" ? "role-kombo" : "role-grundlage";
      return `<div class="cat-card${isSp ? " splash" : ""}" data-card-code="${c.code}" tabindex="0">
        <img src="${c.thumb}" alt="${esc(c.name)}" loading="lazy" data-zoom="${c.code}">
        <div class="cat-top"><span>${esc(c.name)}</span><span>${n}/3</span></div>
        <div class="cat-meta"><span class="role-tag ${rCls}">${esc(c.role || "Grundlage")}</span> · ${sc} ${DATA.factionResource[gf]}${isSp ? " (Sp)" : ""}</div>
        <div class="cat-foot">
          <button class="btn btn-outline btn-xs" data-rem="${c.code}" ${n === 0 ? "disabled" : ""}>−</button>
          <button class="btn btn-primary btn-xs" data-add="${c.code}" ${dis ? "disabled" : ""}>+ Deck</button>
        </div>
      </div>`;
    }).join("");
    $("catalog-grid").querySelectorAll("[data-zoom]").forEach(el => el.addEventListener("click", () => openZoom(el.dataset.zoom)));
    $("catalog-grid").querySelectorAll("[data-add]").forEach(el => el.addEventListener("click", () => {
      state.deck.push(el.dataset.add); renderDeckCatalog(); renderDeckSidebar();
    }));
    $("catalog-grid").querySelectorAll("[data-rem]").forEach(el => el.addEventListener("click", () => {
      const i = state.deck.indexOf(el.dataset.rem);
      if (i >= 0) state.deck.splice(i, 1);
      renderDeckCatalog(); renderDeckSidebar();
    }));
  }

  function renderDeckSidebar() {
    const gf = GUARD_MAP[state.guardianCode].faction;
    const v = ENG.validateDeck(state.guardianCode, state.deck, state.isSealed);
    const vp = $("deck-validation");
    vp.textContent = v.msg; vp.className = `val-pill ${v.ok ? "val-ok" : "val-err"}`;
    const cnt = {}; let rares = 0, splash = 0; const curve = [0, 0, 0, 0, 0];
    state.deck.forEach(code => {
      const c = CHAR_MAP[code]; cnt[code] = (cnt[code] || 0) + 1;
      if (c.rarity === "Rare") rares++;
      if (c.faction !== gf) splash++;
      const sc = ENG.splashCost(c, gf);
      const bucket = Math.min(4, Math.max(0, sc - 2)); // 2, 3, 4, 5, 6+
      curve[bucket]++;
    });
    $("ds-count").textContent = `${state.deck.length}/24`;
    $("ds-splash").textContent = state.isSealed ? `${splash}/∞` : `${splash}/6`;
    $("ds-rare").textContent = rares;
    $("mdb-info").innerHTML = `<strong>${state.deck.length}/24</strong> · ${splash} Splash · ${v.ok ? "Bereit ✓" : "Unvollständig"}`;
    const maxC = Math.max(1, ...curve);
    const lbls = ["2", "3", "4", "5", "6+"];
    $("cost-curve").innerHTML = curve.map((val, i) =>
      `<div class="curve-col"><div class="curve-bar" style="height:${Math.max(4, Math.round(val / maxC * 36))}px"></div><span class="curve-lbl">${lbls[i]} (${val})</span></div>`
    ).join("");
    const rows = Object.entries(cnt).sort((a, b) => CHAR_MAP[a[0]].cost - CHAR_MAP[b[0]].cost);
    $("deck-list").innerHTML = rows.map(([code, n]) => {
      const c = CHAR_MAP[code]; const sp = c.faction !== gf;
      return `<div class="deck-row${sp ? " splash" : ""}">
        <span><strong>${n}×</strong> ${esc(c.name)} <span class="muted">(${ENG.splashCost(c, gf)})</span></span>
        <span class="deck-row-btns">
          <button class="btn btn-ghost btn-xs" data-drem="${code}">−</button>
          <button class="btn btn-ghost btn-xs" data-dadd="${code}" ${n >= 3 || state.deck.length >= 24 ? "disabled" : ""}>+</button>
        </span>
      </div>`;
    }).join("") || `<div class="small muted">Noch keine Karten gewählt.</div>`;
    $("deck-list").querySelectorAll("[data-drem]").forEach(el => el.addEventListener("click", () => {
      const i = state.deck.indexOf(el.dataset.drem); if (i >= 0) state.deck.splice(i, 1);
      renderDeckCatalog(); renderDeckSidebar();
    }));
    $("deck-list").querySelectorAll("[data-dadd]").forEach(el => el.addEventListener("click", () => {
      state.deck.push(el.dataset.dadd); renderDeckCatalog(); renderDeckSidebar();
    }));
  }

  function renderSavedDecks() {
    const saved = loadJson(LS_DECKS, []);
    $("saved-deck-list").innerHTML = saved.map((d, i) =>
      `<div class="saved-row"><span>${esc(d.name)} <span class="muted">(${d.deck.length})</span></span>
        <span><button class="btn btn-ghost btn-xs" data-sload="${i}">Laden</button><button class="btn btn-ghost btn-xs" data-sdel="${i}">×</button></span></div>`
    ).join("") || `<span class="small muted">Noch keine gespeichert.</span>`;
    $("saved-deck-list").querySelectorAll("[data-sload]").forEach(el => el.addEventListener("click", () => {
      const d = saved[+el.dataset.sload];
      state.deckName = d.name; state.guardianCode = d.guardianCode; state.deck = [...d.deck]; state.isSealed = Boolean(d.sealed);
      renderDeckbuilder();
    }));
    $("saved-deck-list").querySelectorAll("[data-sdel]").forEach(el => el.addEventListener("click", () => {
      saved.splice(+el.dataset.sdel, 1); saveJson(LS_DECKS, saved); renderSavedDecks();
    }));
  }

  // ═══════════ BOOSTER & SEALED ═══════════
  function rollPack(packIndex = 0) {
    const pickN = (pool, n, used) => {
      const copy = pool.filter(x => !used.has(x));
      for (let i = copy.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [copy[i], copy[j]] = [copy[j], copy[i]]; }
      return copy.slice(0, n);
    };
    const used = new Set(); const pack = [];
    pickN(DATA.pools.common, 4, used).forEach(c => { pack.push(c); used.add(c); });
    pickN(DATA.pools.uncommon, 2, used).forEach(c => { pack.push(c); used.add(c); });
    const slot7 = pickN((packIndex % 3) === 2 ? DATA.pools.guardian : DATA.pools.rare, 1, used)[0];
    pack.push(slot7); used.add(slot7);
    const facs = new Set(pack.filter(x => CHAR_MAP[x]).map(x => CHAR_MAP[x].faction));
    if (facs.size < 2) {
      const only = [...facs][0];
      const alt = DATA.pools.common.find(x => !used.has(x) && CHAR_MAP[x].faction !== only);
      if (alt) { used.delete(pack[0]); pack[0] = alt; used.add(alt); }
    }
    pack.push("PRM-R001", "PRM-R001", "PRM-R002");
    return pack;
  }

  function addToCollection(codes) {
    const newly = new Set();
    codes.forEach(c => { if (!state.collection.counts[c]) newly.add(c); state.collection.counts[c] = (state.collection.counts[c] || 0) + 1; });
    state.collection.packs = (state.collection.packs || 0) + 1;
    saveJson(LS_COL, state.collection);
    return newly;
  }

  function initBooster() {
    $("btn-open-pack").addEventListener("click", () => {
      const pack = rollPack(state.collection.packs || 0);
      renderBoosterView(pack, addToCollection(pack));
    });
    $("btn-gen-sealed").addEventListener("click", () => {
      const packs = [];
      for (let i = 0; i < 6; i++) { const p = rollPack(i); addToCollection(p); packs.push(...p); }
      state.sealedPool = packs.filter(c => CHAR_MAP[c]);
      const guards = [...new Set(packs.filter(c => GUARD_MAP[c]))];
      state.sealedPick = [];
      const opts = guards.length ? guards : DATA.guardians.map(g => g.code);
      $("sealed-guardian").innerHTML = opts.map(gc => `<option value="${gc}">${esc(GUARD_MAP[gc].name)} (${GUARD_MAP[gc].faction})</option>`).join("");
      $("sealed-panel").classList.remove("hidden");
      renderBoosterView(packs.slice(0, 10), new Set());
      renderSealedPool();
    });
    $("btn-reset-col").addEventListener("click", () => {
      if (!confirm("Lokale Sammlung zurücksetzen?")) return;
      state.collection = { counts: {}, packs: 0 }; saveJson(LS_COL, state.collection); renderBoosterView([], new Set());
    });
    $("btn-sealed-auto").addEventListener("click", () => {
      if (!state.sealedPool) return;
      const gf = GUARD_MAP[$("sealed-guardian").value].faction;
      state.sealedPick = state.sealedPool
        .map((code, i) => ({ i, m: CHAR_MAP[code].faction === gf ? 0 : 1, c: CHAR_MAP[code].cost }))
        .sort((a, b) => a.m - b.m || a.c - b.c).slice(0, 24).map(x => x.i);
      renderSealedPool();
    });
    $("btn-sealed-play").addEventListener("click", () => {
      if (!state.sealedPool || state.sealedPick.length !== 24) { alert("Bitte genau 24 Karten wählen (oder Auto-24er)."); return; }
      state.deckName = "Sealed 6-Booster"; state.guardianCode = $("sealed-guardian").value;
      state.deck = state.sealedPick.map(i => state.sealedPool[i]); state.isSealed = true;
      switchTab("play");
    });
  }

  function renderBoosterView(reveal = [], newly = new Set()) {
    const owned = Object.keys(state.collection.counts).length;
    const totalCards = DATA.meta.cardCountTotal || (DATA.characters.length + DATA.guardians.length + DATA.resources.length);
    $("col-progress").textContent = `${owned} / ${totalCards}`;
    $("packs-opened").textContent = `${state.collection.packs || 0} Booster geöffnet`;
    $("col-bar").style.width = `${Math.round(owned / totalCards * 100)}%`;
    if (reveal.length) {
      $("pack-reveal").innerHTML = reveal.map((code, i) => {
        const c = ALL_CARDS[code];
        const cls = GUARD_MAP[code] ? "guardian" : c.rarity === "Rare" ? "rare" : "";
        return `<div class="rev-card ${cls}" style="animation-delay:${i * 35}ms" data-zoom="${code}" data-card-code="${code}" tabindex="0">
          <img src="${c.thumb}" alt="${esc(c.name)}">${newly.has(code) ? '<span class="rev-tag">NEU</span>' : ""}</div>`;
      }).join("");
      $("pack-reveal").querySelectorAll("[data-zoom]").forEach(el => el.addEventListener("click", () => openZoom(el.dataset.zoom)));
    }
  }

  function renderSealedPool() {
    if (!state.sealedPool) return;
    $("sealed-status").textContent = `${state.sealedPick.length} / 24 gewählt (aus ${state.sealedPool.length} Charakterkarten)`;
    const picked = new Set(state.sealedPick);
    $("sealed-pool-grid").innerHTML = state.sealedPool.map((code, idx) => {
      const c = CHAR_MAP[code]; const on = picked.has(idx);
      return `<div class="cat-card${on ? " splash" : ""}" style="${on ? "background:#e3f2fa" : ""}" data-card-code="${code}" tabindex="0">
        <img src="${c.thumb}" alt="${esc(c.name)}" loading="lazy" data-zoom="${code}">
        <div class="cat-top"><span>${esc(c.name)}</span><span>${c.cost}</span></div>
        <div class="cat-meta">${c.faction} · ${c.rarity}</div>
        <button class="btn btn-xs ${on ? "btn-cyan" : "btn-outline"}" data-spick="${idx}">${on ? "Gewählt ✓" : "Auswählen"}</button>
      </div>`;
    }).join("");
    $("sealed-pool-grid").querySelectorAll("[data-zoom]").forEach(el => el.addEventListener("click", () => openZoom(el.dataset.zoom)));
    $("sealed-pool-grid").querySelectorAll("[data-spick]").forEach(el => el.addEventListener("click", () => {
      const idx = +el.dataset.spick; const pos = state.sealedPick.indexOf(idx);
      if (pos >= 0) state.sealedPick.splice(pos, 1);
      else if (state.sealedPick.length < 24) state.sealedPick.push(idx);
      renderSealedPool();
    }));
  }

  // ═══════════ KARTENGALERIE ═══════════
  function initGallery() {
    $("gal-pills").querySelectorAll(".pill-btn").forEach(b => b.addEventListener("click", () => {
      $("gal-pills").querySelectorAll(".pill-btn").forEach(x => x.classList.remove("active"));
      b.classList.add("active");
      state.galFilter = b.dataset.gf;
      renderGallery();
    }));
    $("gal-search").addEventListener("input", renderGallery);
  }

  function renderGallery() {
    const q = $("gal-search").value.trim().toLowerCase();
    const f = state.galFilter;
    const all = [
      ...DATA.guardians.map(x => ({ ...x, kind: "Hüter", search: x.name + x.ability + x.evoAbility })),
      ...DATA.characters.map(x => ({ ...x, kind: x.rarity, search: x.name + x.scientificName + x.ability + x.immediate + x.flavour })),
      ...DATA.resources.map(x => ({ ...x, kind: "Ressource", search: x.name + x.subtitle + x.rule })),
    ];
    const list = all.filter(c => {
      if (f === "Hüter" && c.kind !== "Hüter") return false;
      else if (f === "Ressource" && c.kind !== "Ressource") return false;
      else if (!["ALL", "Hüter", "Ressource"].includes(f) && (c.faction !== f || c.kind === "Ressource")) return false;
      if (q && !c.search.toLowerCase().includes(q)) return false;
      return true;
    });
    $("gallery-grid").innerHTML = list.map(c => {
      const rBadge = c.role ? ` <span class="role-tag ${c.role === "Kombo" ? "role-kombo" : "role-grundlage"}">${esc(c.role)}</span>` : "";
      return `<div class="cat-card" data-zoom="${c.code}" data-card-code="${c.code}" tabindex="0">
        <img src="${c.thumb}" alt="${esc(c.name)}" loading="lazy">
        <div class="cat-top"><span>${esc(c.name)}</span></div>
        <div class="cat-meta">${esc(c.faction)} · ${esc(c.kind)}${rBadge}</div>
      </div>`;
    }).join("");
    $("gallery-grid").querySelectorAll("[data-zoom]").forEach(el => el.addEventListener("click", () => openZoom(el.dataset.zoom)));
  }

  // Boot
  initA11y();
  initHome();
  initLobby();
  initDeckbuilder();
  initBooster();
  initGallery();
})();
