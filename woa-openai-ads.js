/* Work of Art — ChatGPT Ads measurement (consent-first, commercial pages only). */
(function () {
  "use strict";
  if (window.__woaOpenAIAds) return;
  var tag = document.currentScript;
  var preferencesOnly = !!(tag && tag.getAttribute("data-preferences-only") === "1");
  var KEY = "woa_openai_ads_measurement_v1";
  var PIXEL = "KAdyjAXCdoiQRbncbijzc1";
  var choice = readChoice();
  var initialized = false;
  var viewed = false;
  var lastBookingClick = 0;
  var panel = null;
  var trigger = null;
  var allowedRoutes = [
    "/", "/appointments/", "/realism-tattoos-las-vegas/", "/cover-up-tattoos-las-vegas/",
    "/walk-in-tattoos-las-vegas/", "/studio_gallery/", "/healed_tattoo_gallery_las_vegas/",
    "/start_here/", "/artists/", "/artists/joshua-cole/", "/artists/katelyn-cole/",
    "/artists/teralyn/", "/official_location_hours_contact/", "/piercing-guide-las-vegas/"
  ];

  function readChoice() {
    try { return localStorage.getItem(KEY); } catch (_) { return null; }
  }
  function optedOut() {
    if (navigator.globalPrivacyControl === true) return true;
    try { return sessionStorage.getItem("woa_analytics_opt_out") === "1"; } catch (_) { return false; }
  }
  function pagePath() {
    return location.pathname.replace(/index\.html$/i, "").replace(/\/?$/, "/");
  }
  function safePage() {
    if (preferencesOnly || allowedRoutes.indexOf(pagePath()) === -1) return false;
    if (location.hostname !== "www.workofarttattoo.com" && location.hostname !== "workofarttattoo.com") return false;
    // Avoid sending potentially personal query parameters with page telemetry.
    var params = new URLSearchParams(location.search);
    var allowed = /^(?:oppref|utm_(?:source|medium|campaign|term|content|id)|service|guide_lead|sent|debug_analytics)$/;
    for (var key of params.keys()) {
      if (!allowed.test(key)) return false;
    }
    return true;
  }
  function canMeasure() {
    return choice === "granted" && !optedOut() && safePage();
  }
  function bootstrap() {
    if (initialized || !canMeasure()) return;
    if (!window.oaiq) {
      var q = function () { q.q.push(arguments); };
      q.q = []; window.oaiq = q;
      var sdk = document.createElement("script");
      sdk.async = true;
      sdk.src = "https://bzrcdn.openai.com/sdk/oaiq.min.js";
      document.head.appendChild(sdk);
    }
    window.oaiq("consent", true);
    window.oaiq("init", { pixelId: PIXEL, debug: new URLSearchParams(location.search).get("debug_analytics") === "1" });
    initialized = true;
  }
  function measure(name, type, options) {
    if (!canMeasure()) return;
    bootstrap();
    if (typeof window.oaiq !== "function") return;
    var eventOptions = Object.assign({ opt_out: true }, options || {});
    window.oaiq("measure", name, { type: type }, eventOptions);
  }
  function pageViewed() {
    if (viewed || !canMeasure()) return;
    viewed = true;
    measure("page_viewed", "contents");
  }
  function clearPixelCookies() {
    // Clear the two documented Pixel cookies on withdrawal; no network request.
    ["__oppref", "__obref"].forEach(function (name) {
      document.cookie = name + "=; Max-Age=0; Path=/; SameSite=Lax; Secure";
      document.cookie = name + "=; Max-Age=0; Path=/; Domain=workofarttattoo.com; SameSite=Lax; Secure";
    });
  }
  function setChoice(next) {
    choice = next === "granted" && !optedOut() ? "granted" : "denied";
    try { localStorage.setItem(KEY, choice); } catch (_) {}
    if (choice === "granted") {
      if (initialized && typeof window.oaiq === "function") window.oaiq("consent", true);
      pageViewed();
    } else {
      if (initialized && typeof window.oaiq === "function") window.oaiq("consent", false);
      clearPixelCookies();
    }
    if (panel) { panel.remove(); panel = null; }
    if (trigger) trigger.focus();
  }
  function openPreferences() {
    if (panel) return;
    panel = document.createElement("section");
    panel.setAttribute("role", "region");
    panel.setAttribute("aria-label", "Advertising measurement preferences");
    panel.style.cssText = "position:fixed;right:12px;bottom:88px;width:min(360px,calc(100vw - 24px));z-index:2147483000;padding:16px;border:1px solid #c5a04f;border-radius:12px;background:#171511;color:#f4efe4;box-shadow:0 8px 28px #0009;font:14px/1.5 system-ui,sans-serif;box-sizing:border-box;cursor:auto";
    var title = document.createElement("strong");
    title.textContent = "Optional ad measurement";
    title.style.cssText = "display:block;font-size:16px;margin-bottom:5px";
    var copy = document.createElement("p");
    copy.style.cssText = "margin:0 0 8px";
    copy.textContent = optedOut() ? "Your browser or session privacy preference disables this measurement." : "Allow OpenAI's advertising pixel to measure visits, booking-link clicks and completed lead forms. We do not send your form entries. You can change this preference anytime.";
    var policy = document.createElement("a");
    policy.href = "/privacy-policy/";
    policy.textContent = "Privacy policy";
    policy.style.cssText = "color:#ffe088;text-decoration:underline;cursor:pointer";
    var controls = document.createElement("div");
    controls.style.cssText = "display:flex;gap:8px;flex-wrap:wrap;margin-top:12px";
    function button(label, value, primary) {
      var b = document.createElement("button");
      b.type = "button"; b.textContent = label;
      b.style.cssText = "flex:1;padding:10px 12px;border:1px solid #c5a04f;border-radius:7px;font:600 14px system-ui,sans-serif;cursor:pointer;" + (primary ? "background:#e9c349;color:#171511" : "background:#25221e;color:#f4efe4");
      b.addEventListener("click", function () { setChoice(value); });
      return b;
    }
    controls.appendChild(button("Decline", "denied", false));
    if (!optedOut()) controls.appendChild(button("Allow", "granted", true));
    panel.appendChild(title); panel.appendChild(copy); panel.appendChild(policy); panel.appendChild(controls);
    document.body.appendChild(panel);
  }

  window.__woaOpenAIAds = {
    leadCreated: function () { measure("lead_created", "customer_action"); },
    preferences: openPreferences
  };

  if (!preferencesOnly && safePage()) {
    document.addEventListener("click", function (event) {
      var a = event.target && event.target.closest && event.target.closest("a[href]");
      if (!a || !canMeasure()) return;
      var link;
      try { link = new URL(a.href, location.href); } catch (_) { return; }
      if (link.hostname !== "jim.com" || !/^\/a\/(?:joshua-hendricks-cole|katelyn-delano-rose-morg)\/?$/.test(link.pathname)) return;
      var t = Date.now();
      if (t - lastBookingClick < 1200) return;
      lastBookingClick = t;
      measure("custom", "custom", { custom_event_name: "booking_link_clicked" });
    }, true);
    pageViewed();
  }
  function initUI() {
    var container = document.querySelector("footer") || document.querySelector("main") || document.body;
    trigger = document.createElement("button");
    trigger.type = "button";
    trigger.textContent = "Ad measurement preferences";
    trigger.style.cssText = "display:block;margin:12px 0;padding:0;border:0;background:transparent;font:inherit;color:#c5a04f;text-decoration:underline;cursor:pointer";
    trigger.addEventListener("click", openPreferences);
    container.appendChild(trigger);
    if (!preferencesOnly && safePage() && choice !== "granted" && choice !== "denied" && !optedOut()) openPreferences();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initUI, { once: true });
  else initUI();
})();
