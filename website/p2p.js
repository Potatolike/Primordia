/* Primordia v5.0 — Serverloses WebRTC Direct-P2P Modul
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
    const trimmed = String(rawInput || "").trim().replace(/\s+/g, "");
    // Falls kompletter Link mit #offer=... eingefügt wurde, Code extrahieren
    let code = trimmed;
    const hashIdx = trimmed.indexOf("#offer=");
    if (hashIdx >= 0) {
      code = decodeURIComponent(trimmed.slice(hashIdx + 7).split("&")[0]);
    }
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
    // Abwärtskompatibilität für rohes RTCSessionDescription-JSON
    if (code.startsWith("{")) {
      const obj = JSON.parse(code);
      if (obj && obj.sdp && obj.type) return { t: obj.type === "offer" ? "o" : "a", s: obj.sdp };
    }
    throw new Error("Ungültiger Einladungs- oder Antwort-Code.");
  }

  function waitIceComplete(pc, timeoutMs = 3500) {
    if (pc.iceGatheringState === "complete") return Promise.resolve();
    return new Promise(resolve => {
      const timer = setTimeout(() => { cleanup(); resolve(); }, timeoutMs);
      const onChange = () => {
        if (pc.iceGatheringState === "complete") { cleanup(); resolve(); }
      };
      const cleanup = () => {
        clearTimeout(timer);
        pc.removeEventListener("icegatheringstatechange", onChange);
      };
      pc.addEventListener("icegatheringstatechange", onChange);
    });
  }

  class P2PSession {
    constructor({ onStatus, onMessage } = {}) {
      this.onStatus = onStatus || (() => {});
      this.onMessage = onMessage || (() => {});
      this.pc = null;
      this.dc = null;
      this.role = null; // "host" | "guest"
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
        else if (s === "failed") this.onStatus("error", "NAT-Blockade: Bitte WLAN wechseln oder neu verbinden.");
        else if (s === "closed") this.onStatus("closed", "Getrennt");
      };
      return pc;
    }

    _bindChannel(dc) {
      this.dc = dc;
      dc.onopen = () => this.onStatus("open", "Datenkanal offen — bereit!");
      dc.onclose = () => this.onStatus("closed", "Datenkanal geschlossen");
      dc.onerror = () => this.onStatus("error", "Fehler im P2P-Datenkanal");
      dc.onmessage = ev => {
        try {
          this.onMessage(JSON.parse(ev.data));
        } catch {
          // Ungültiges Paket ignorieren
        }
      };
    }

    async createOffer() {
      this.role = "host";
      const pc = this._setupPeer();
      const dc = pc.createDataChannel("primordia", { ordered: true });
      this._bindChannel(dc);
      this.onStatus("gathering", "Sammle Netzwerk-Infos (STUN)…");
      const offer = await pc.createOffer();
      await pc.setLocalDescription(offer);
      await waitIceComplete(pc);
      const code = await encodeSignal("o", pc.localDescription.sdp);
      const base = `${location.origin}${location.pathname}`;
      const shareUrl = `${base}#offer=${encodeURIComponent(code)}`;
      this.onStatus("waiting_answer", "Einladung bereit — warte auf Antwort-Code");
      return { code, shareUrl };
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
      await waitIceComplete(pc);
      const answerCode = await encodeSignal("a", pc.localDescription.sdp);
      this.onStatus("waiting_host", "Antwort bereit — bitte an Host zurücksenden");
      return { answerCode };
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
      try { if (this.dc) this.dc.close(); } catch {}
      try { if (this.pc) this.pc.close(); } catch {}
      this.dc = null;
      this.pc = null;
    }
  }

  window.PrimordiaP2P = { P2PSession, encodeSignal, decodeSignal };
})();
