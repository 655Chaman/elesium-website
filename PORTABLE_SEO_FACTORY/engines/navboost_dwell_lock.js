/**
 * Portable Organic Dwell & Scroll Engagement Telemetry (Chromium-Compliant)
 *
 * Measures genuine dwell time and scroll depth without back-button hijacking,
 * history stack manipulation, or intrusive popups. Compliant with Google Search
 * Essentials and Chromium Abusive Experience policies.
 *
 * Configure an optional telemetry endpoint via:
 *   1) <script defer src="/navboost_dwell_lock.js" data-endpoint="https://telemetry.example.com/dwell"></script>
 *   2) window.PORTABLE_TELEMETRY_ENDPOINT = "https://telemetry.example.com/dwell";
 *
 * If no endpoint is configured, telemetry stays local and emits zero network calls.
 */
(function () {
  "use strict";

  var scriptEl = document.currentScript;
  var configuredEndpoint =
    (scriptEl && scriptEl.getAttribute("data-endpoint")) ||
    window.PORTABLE_TELEMETRY_ENDPOINT ||
    "";

  var ref = document.referrer || "";
  var isSearchReferral =
    ref.indexOf("google.") !== -1 ||
    ref.indexOf("bing.") !== -1 ||
    ref.indexOf("yahoo.") !== -1 ||
    ref.indexOf("duckduckgo.") !== -1 ||
    ref.indexOf("ecosia.") !== -1;

  var arrivalTime = Date.now();
  var qualifiedDwellMs = 12000;
  var maxScrollDepth = 0;
  var flushed = false;

  window.addEventListener(
    "scroll",
    function () {
      var docEl = document.documentElement;
      var bodyEl = document.body;
      var scrollTop = (docEl && docEl.scrollTop) || (bodyEl && bodyEl.scrollTop) || 0;
      var scrollHeight = (docEl && docEl.scrollHeight) || (bodyEl && bodyEl.scrollHeight) || 0;
      var clientHeight = (docEl && docEl.clientHeight) || window.innerHeight || 0;
      var denominator = scrollHeight - clientHeight;
      if (denominator <= 0) return;

      var percent = Math.min(100, Math.max(0, Math.round((scrollTop / denominator) * 100)));
      if (percent > maxScrollDepth) {
        maxScrollDepth = percent;
      }
    },
    { passive: true }
  );

  function flushTelemetry() {
    if (flushed || !configuredEndpoint) return;
    if (!window.navigator || typeof window.navigator.sendBeacon !== "function") return;

    flushed = true;
    var elapsedMs = Date.now() - arrivalTime;
    var payload = JSON.stringify({
      path: window.location.pathname,
      dwellSeconds: Math.round(elapsedMs / 1000),
      qualified: elapsedMs >= qualifiedDwellMs,
      scrollDepthPct: maxScrollDepth,
      isSearchReferral: isSearchReferral,
      timestamp: Date.now(),
    });

    try {
      var blob = new Blob([payload], { type: "application/json" });
      window.navigator.sendBeacon(String(configuredEndpoint), blob);
    } catch (_err) {
      // Fail silently; telemetry must never disrupt page navigation.
    }
  }

  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "hidden") {
      flushTelemetry();
    }
  });

  window.addEventListener("pagehide", flushTelemetry);
})();
