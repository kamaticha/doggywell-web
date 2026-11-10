// =============================================================
// DOGGYWELL — shared frontend helpers
// =============================================================
// Loaded by every LIFF page via <script src="../shared/api.js"></script>
// Exposes window.DW with { init, api, els, triage }
// =============================================================

(function (root) {
  const DW = {};

  // --------- CONFIG ---------
  // Default: same origin as the LIFF page is served from (Railway production).
  // Override with ?api=... (dev) or localStorage['dw.apiBase'] (debug).
  DW.API_BASE = (new URLSearchParams(location.search).get("api"))
    || localStorage.getItem("dw.apiBase")
    || location.origin;

  // The LIFF ID for the current page is set per-page before loading this script.
  // window.DW_LIFF_ID = "xxxxxxxxxx-xxxxxxxx";

  // --------- LIFF INIT ---------
  // The caller passes a page key: 'profile' | 'assessment' | 'history' | 'kb' | 'findvet'
  // Behavior:
  //   - If LIFF SDK is loaded + we're inside LIFF (URL has liff.state or in-LINE) → use LIFF profile
  //   - Otherwise → fall back to a per-device mock user (so Rich Menu → in-app browser still works)
  function _mockUser() {
    let uid = localStorage.getItem("dw.deviceId");
    if (!uid) {
      uid = "U-DEV-" + Math.random().toString(36).slice(2, 12);
      localStorage.setItem("dw.deviceId", uid);
    }
    return { userId: uid, displayName: "Guest" };
  }

  DW.init = async function (pageKey) {
    const useMock = new URLSearchParams(location.search).get("mock") === "1";

    if (useMock || typeof liff === "undefined") {
      DW.user = _mockUser();
      console.log("[DW] Mock mode, user=", DW.user.userId);
      return DW.user;
    }

    // Fetch LIFF IDs from backend (always try — even when opened directly
    // from Rich Menu URI pointing to onrender.com, LIFF SDK handles LINE
    // Login redirect flow to get the user's profile.)
    let liffId = window.DW_LIFF_ID;
    if (!liffId && pageKey) {
      try {
        const cfg = await fetch(DW.API_BASE + "/api/config/liff").then(r => r.json());
        liffId = cfg[pageKey];
      } catch (e) {
        console.error("[DW] failed to fetch LIFF config:", e);
      }
    }

    if (!liffId) {
      DW.user = _mockUser();
      return DW.user;
    }

    try {
      await liff.init({ liffId });
      if (!liff.isLoggedIn()) {
        // Inside LINE in-app browser → silent login; outside → OAuth redirect
        liff.login({ redirectUri: location.href });
        return;
      }
      const profile = await liff.getProfile();
      DW.user = profile;
      console.log("[DW] LIFF user =", profile.userId);
      return profile;
    } catch (err) {
      console.warn("[DW] liff.init failed → mock mode:", err);
      DW.user = _mockUser();
      return DW.user;
    }
  };

  // --------- API HELPER ---------
  async function request(method, path, body) {
    const headers = {
      "Content-Type": "application/json",
      "X-Line-User-Id": DW.user?.userId || "",
    };
    const opts = { method, headers };
    if (body !== undefined) opts.body = JSON.stringify(body);
    const res = await fetch(DW.API_BASE + path, opts);
    if (!res.ok) {
      const err = await res.text();
      throw new Error(`API ${method} ${path} → ${res.status}: ${err}`);
    }
    const ct = res.headers.get("content-type") || "";
    return ct.includes("application/json") ? res.json() : res.text();
  }
  DW.api = {
    get:  (p)        => request("GET", p),
    post: (p, body)  => request("POST", p, body),
    put:  (p, body)  => request("PUT", p, body),
    del:  (p)        => request("DELETE", p),
  };

  // --------- Element helpers ---------
  DW.els = {
    $:  (sel, parent = document) => parent.querySelector(sel),
    $$: (sel, parent = document) => [...parent.querySelectorAll(sel)],
    html(sel, html) { const el = DW.els.$(sel); if (el) el.innerHTML = html; return el; },
    on(sel, event, handler) { DW.els.$(sel)?.addEventListener(event, handler); },
  };

  // --------- Triage display meta ---------
  DW.triage = {
    RED:    { emoji: "🔴", label: "ฉุกเฉิน",      cls: "RED" },
    ORANGE: { emoji: "🟠", label: "เร่งด่วน",    cls: "ORANGE" },
    YELLOW: { emoji: "🟡", label: "ควรไปพบ",    cls: "YELLOW" },
    GREEN:  { emoji: "🟢", label: "ไม่เร่งด่วน", cls: "GREEN" },
    meta(level)   { return DW.triage[level] || DW.triage.GREEN; },
  };

  // --------- Date formatter (Thai Buddhist year) ---------
  DW.fmtDate = (iso) => {
    try {
      const d = new Date(iso);
      return d.toLocaleDateString("th-TH", { year: "numeric", month: "short", day: "numeric",
        hour: "2-digit", minute: "2-digit" });
    } catch { return iso; }
  };

  root.DW = DW;
})(window);
