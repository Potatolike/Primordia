/* Primordia v5.1 — Serverloses WebRTC Direct-P2P Modul
 * Verbindet zwei Browser direkt über einen verschlüsselten RTCDataChannel (ohne eigenen Server!).
 * Nutzt öffentliche STUN-Server + kompakte base64url/deflate-Signaling-Codes (per Link/WhatsApp/Discord teilbar).
 */
(() => {
  "use strict";

  const ICE_SERVERS = [
    { urls: "stun:stun.l.google.com:19302" },
    { urls: "stun:stun1.l.google.com:19302" },
    { urls: "stun:stun.cloudflare.com:3478" },
  ];

  // Base64URL Helfer
  function bytesToB64Url(bytes) {
    let bin = "";
    for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
    return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/g, "");
  }

  function b64UrlToBytes(str) {
    const b64 = str.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((str.length + 3) % 4);
    const bin = atob(b64);
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  async function encodeSignal(kind, sdp) {
    const payload = JSON.stringify({ t: kind, s: sdp });
    const raw = new TextEncoder().encode(payload);
    if (typeof CompressionStream !== "undefined") {
      try {
        const cs = new CompressionStream("deflate-raw");
        const w = cs.writable.getWriter();
        w.write(raw);
        w.close();
        const compressed = new Uint8Array(await new Response(cs.readable).arrayBuffer());
        const prefix = kind === "o" ? "PRM1-" : "PRM2-";
        return prefix + bytesToB64Url(compressed);
      } catch {
        // Fallback unkomprimiert
      }
    }
    return "PRM0-" + bytesToB64Url(raw);
  }

  async function decodeSignal(rawInput) {
    const rawStr = String(rawInput || "").trim();
    // 1. Falls kompletter Link mit #offer=... eingefügt wurde, Code extrahieren
    let candidate = rawStr;
    const hashIdx = rawStr.indexOf("#offer=");
    if (hashIdx >= 0) {
      const part = rawStr.slice(hashIdx + 7).split(/[&\s]/)[0];
      try { candidate = decodeURIComponent(part); } catch { candidate = part; }
    }
    // 2. PRM0/1/2-Code auch aus umschließendem Messenger-/Share-Text extrahieren
    const cleaned = candidate.replace(/\s+/g, "");
    const prmMatch = cleaned.match(/(PRM[012]-[A-Za-z0-9_-]+)/);
    const code = prmMatch ? prmMatch[1] : cleaned;

    if (code.startsWith("PRM1-") || code.startsWith("PRM2-")) {
      if (typeof DecompressionStream === "undefined") {
        throw new Error("Dieser Browser unterstützt keine deflate-Codes. Bitte aktuellen Chrome/Safari/Firefox nutzen.");
      }
      const bytes = b64UrlToBytes(code.slice(5));
      const ds = new DecompressionStream("deflate-raw");
      const w = ds.writable.getWriter();
      w.write(bytes);
      w.close();
      const out = new Uint8Array(await new Response(ds.readable).arrayBuffer());
      return JSON.parse(new TextDecoder().decode(out));
    }
    if (code.startsWith("PRM0-")) {
      const bytes = b64UrlToBytes(code.slice(5));
      return JSON.parse(new TextDecoder().decode(bytes));
    }
    // 3. Abwärtskompatibilität für rohes RTCSessionDescription-JSON
    if (code.startsWith("{")) {
      const obj = JSON.parse(code);
      if (obj && obj.sdp && obj.type) return { t: obj.type === "offer" ? "o" : "a", s: obj.sdp };
    }
    throw new Error("Ungültiger Einladungs- oder Antwort-Code.");
  }

  function waitIceComplete(pc, timeoutMs = 6000) {
    let candidateCount = 0;
    let hasPublic = false;
    return new Promise(resolve => {
      if (pc.iceGatheringState === "complete") {
        resolve({ hasPublic: (pc.localDescription?.sdp || "").includes(" typ srflx "), candidateCount: 0 });
        return;
      }
      let settled = false;
      let srflxTimer = null;
      const finish = () => {
        if (settled) return;
        settled = true;
        clearTimeout(maxTimer);
        clearTimeout(srflxTimer);
        pc.removeEventListener("icegatheringstatechange", onState);
        pc.removeEventListener("icecandidate", onCand);
        const sdp = pc.localDescription?.sdp || "";
        if (!hasPublic && (sdp.includes(" typ srflx ") || sdp.includes(" typ relay "))) hasPublic = true;
        resolve({ hasPublic, candidateCount });
      };
      const maxTimer = setTimeout(finish, timeoutMs);
      const onState = () => {
        if (pc.iceGatheringState === "complete") finish();
      };
      const onCand = ev => {
        if (!ev.candidate) { finish(); return; }
        candidateCount += 1;
        const c = ev.candidate.candidate || "";
        if (c.includes(" typ srflx") || c.includes(" typ relay")) {
          hasPublic = true;
          if (!srflxTimer) srflxTimer = setTimeout(finish, 700);
        }
      };
      pc.addEventListener("icegatheringstatechange", onState);
      pc.addEventListener("icecandidate", onCand);
    });
  }

  class P2PSession {
    constructor({ onStatus, onMessage } = {}) {
      this.onStatus = onStatus || (() => {});
      this.onMessage = onMessage || (() => {});
      this.pc = null;
      this.dc = null;
      this.role = null; // "host" | "guest"
      this._opened = false;
    }

    _ensureSupported() {
      if (typeof RTCPeerConnection === "undefined") {
        throw new Error("WebRTC wird von diesem Browser nicht unterstützt.");
      }
    }

    _setupPeer() {
      this.close();
      this._ensureSupported();
      const pc = new RTCPeerConnection({ iceServers: ICE_SERVERS });
      this.pc = pc;
      pc.oniceconnectionstatechange = () => {
        const s = pc.iceConnectionState;
        if (s === "connected" || s === "completed") this.onStatus("connected", "Direkt verbunden (P2P)");
        else if (s === "checking") this.onStatus("connecting", "Verbindung wird aufgebaut…");
        else if (s === "disconnected") this.onStatus("warn", "Verbindung unterbrochen…");
        else if (s === "failed") this.onStatus("error", "NAT-Blockade: Bitte beide ins WLAN wechseln oder neu verbinden.");
        else if (s === "closed") this.onStatus("closed", "Getrennt");
      };
      pc.onconnectionstatechange = () => {
        const s = pc.connectionState;
        if (s === "connected") this.onStatus("connected", "Direkt verbunden (P2P)");
        else if (s === "failed") this.onStatus("error", "Direktverbindung fehlgeschlagen (evtl. Mobilfunk-NAT).");
      };
      return pc;
    }

    _bindChannel(dc) {
      this.dc = dc;
      this._opened = false;
      const fireOpen = () => {
        if (this._opened) return;
        this._opened = true;
        this.onStatus("open", "Datenkanal offen — bereit!");
      };
      dc.onopen = fireOpen;
      dc.onclose = () => {
        this._opened = false;
        this.onStatus("closed", "Datenkanal geschlossen");
      };
      dc.onerror = () => this.onStatus("error", "Fehler im P2P-Datenkanal");
      dc.onmessage = ev => {
        try {
          this.onMessage(JSON.parse(ev.data));
        } catch {
          // Ungültiges Paket ignorieren
        }
      };
      // Race-Condition-Schutz: Kanal kann auf Gast-Seite bereits offen sein
      if (dc.readyState === "open") fireOpen();
    }

    async createOffer() {
      this.role = "host";
      const pc = this._setupPeer();
      const dc = pc.createDataChannel("primordia", { ordered: true });
      this._bindChannel(dc);
      this.onStatus("gathering", "Sammle Netzwerk-Infos (STUN)…");
      const offer = await pc.createOffer();
      await pc.setLocalDescription(offer);
      const { hasPublic, candidateCount } = await waitIceComplete(pc);
      const code = await encodeSignal("o", pc.localDescription.sdp);
      const isHttp = location.protocol === "http:" || location.protocol === "https:";
      const shareUrl = isHttp ? `${location.origin}${location.pathname}#offer=${encodeURIComponent(code)}` : code;
      const note = hasPublic ? "" : " (nur lokales Netz erkannt — STUN ggf. blockiert)";
      this.onStatus("waiting_answer", `Einladung bereit — warte auf Antwort-Code${note}`);
      return { code, shareUrl, hasPublic, candidateCount };
    }

    async acceptOffer(offerInput) {
      this.role = "guest";
      const parsed = await decodeSignal(offerInput);
      if (parsed.t !== "o") throw new Error("Das ist kein Einladungs-Code (Offer).");
      const pc = this._setupPeer();
      pc.ondatachannel = ev => this._bindChannel(ev.channel);
      this.onStatus("gathering", "Erzeuge Antwort-Code (STUN)…");
      await pc.setRemoteDescription({ type: "offer", sdp: parsed.s });
      const answer = await pc.createAnswer();
      await pc.setLocalDescription(answer);
      const { hasPublic, candidateCount } = await waitIceComplete(pc);
      const answerCode = await encodeSignal("a", pc.localDescription.sdp);
      const note = hasPublic ? "" : " (nur lokales Netz erkannt — STUN ggf. blockiert)";
      this.onStatus("waiting_host", `Antwort bereit — bitte an Host zurücksenden${note}`);
      return { answerCode, hasPublic, candidateCount };
    }

    async acceptAnswer(answerInput) {
      if (!this.pc || this.role !== "host") {
        throw new Error("Bitte zuerst Schritt 1 (Einladung erstellen) ausführen.");
      }
      const parsed = await decodeSignal(answerInput);
      if (parsed.t !== "a") throw new Error("Das ist kein Antwort-Code (Answer).");
      this.onStatus("connecting", "Verbinde direkt mit Mitspieler…");
      await this.pc.setRemoteDescription({ type: "answer", sdp: parsed.s });
    }

    send(obj) {
      if (this.dc && this.dc.readyState === "open") {
        this.dc.send(JSON.stringify(obj));
        return true;
      }
      return false;
    }

    isOpen() {
      return Boolean(this.dc && this.dc.readyState === "open");
    }

    close() {
      this._opened = false;
      try { if (this.dc) this.dc.close(); } catch {}
      try { if (this.pc) this.pc.close(); } catch {}
      this.dc = null;
      this.pc = null;
    }
  }

  window.PrimordiaP2P = { P2PSession, encodeSignal, decodeSignal };
})();
