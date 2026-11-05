// =============================================================
// DOGGYWELL — shared frontend helpers
// =============================================================
// Loaded by every LIFF page via <script src="../shared/api.js"></script>
// Exposes window.DW with { init, api, els, triage }
// =============================================================

(function (root) {
  const DW = {};

  // --------- CONFIG ---------
  // The backend base URL. In dev, this is where FastAPI runs.
  // In production, replace with the public (ngrok / Render) URL.
  DW.API_BASE = (new URLSearchParams(location.search).get("api"))
    || localStorage.getItem("dw.apiBase")
    || "http://localhost:8000";

  // The LIFF ID for the current page is set per-page before loading this script.
  // window.DW_LIFF_ID = "xxxxxxxxxx-xxxxxxxx";

  // --------- LIFF INIT ---------
  DW.init = async function () {
    const liffId = window.DW_LIFF_ID;
    const useMock = new URLSearchParams(location.search).get("mock") === "1";

    if (useMock || !liffId || typeof liff === "undefined") {
      // Mock mode: for pure browser development without LINE
      DW.user = { userId: "U-MOCK-" + (localStorage.getItem("dw.mockUser") || "dev"), displayName: "Dev User" };
      console.log("[DW] Mock mode active, user=", DW.user.userId);
      return DW.user;
    }

    await liff.init({ liffId });
    if (!liff.isLoggedIn()) {
      liff.login();
      return;
    }
    const profile = await liff.getProfile();
    DW.user = profile;
    return profile;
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
