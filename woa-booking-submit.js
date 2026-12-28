/* Keep booking requests on our page and report only confirmed provider success. */
(function () {
  "use strict";
  if (!window.fetch || !window.AbortController || !window.FormData) return;
  var root = document.getElementById("woa-booking-app");
  if (!root) return;
  var TIMEOUT_MS = 12000;
  var PHONE = "+17252241240";
  function clearPending(service) {
    try { window.sessionStorage.removeItem("woa_booking_pending_" + service); } catch (_) {}
  }
  function artistSlug(value) {
    var v = String(value || "").toLowerCase();
    if (v.includes("joshua")) return "joshua";
    if (v.includes("katelyn") || v.includes("katie")) return "katelyn";
    if (v.includes("teralyn")) return "teralyn";
    return "no_preference";
  }
  function addContact(status) {
    status.appendChild(document.createTextNode(" "));
    var link = document.createElement("a");
    link.href = "tel:" + PHONE;
    link.textContent = "Call (725) 224-1240";
    link.className = "text-secondary underline";
    status.appendChild(link);
    status.appendChild(document.createTextNode(" or "));
    var sms = document.createElement("a");
    sms.href = "sms:" + PHONE;
    sms.textContent = "text the studio";
    sms.className = "text-secondary underline";
    status.appendChild(sms);
    status.appendChild(document.createTextNode("."));
  }
  ["tattoo", "piercing"].forEach(function (service) {
    var form = document.getElementById("woa-form-" + service);
    if (!form || form.dataset.woaAsyncBooking === "1") return;
    var button = form.querySelector('button[type="submit"]');
    if (!button) return;
    var nativeAction = form.getAttribute("action") || "";
    if (!/^https:\/\/formsubmit\.co\/[^/]+$/.test(nativeAction)) return;
    var ajaxAction = nativeAction.replace("https://formsubmit.co/", "https://formsubmit.co/ajax/");
    form.dataset.woaAsyncBooking = "1";
    var status = document.createElement("div");
    status.className = "hidden rounded-sm border border-outline-variant/40 bg-background px-4 py-3 text-sm";
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");
    button.insertAdjacentElement("afterend", status);
    var originalLabel = button.textContent;
    var busy = false, sent = false;
    function show(message, contact) {
      status.textContent = message;
      status.classList.remove("hidden");
      if (contact) addContact(status);
    }
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      if (busy || sent) return;
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var data = new FormData(form);
      if (data.get("_woa_hp")) {
        show("We could not submit this request. Please contact the studio directly.", true);
        clearPending(service);
        return;
      }
      var payload = {};
      data.forEach(function (value, key) {
        if (key !== "_next" && key !== "_woa_hp") payload[key] = value;
      });
      busy = true;
      form.setAttribute("aria-busy", "true");
      button.disabled = true;
      button.textContent = "Sending request…";
      show("Sending your request. Please keep this page open.", false);
      var controller = new AbortController();
      var timer = window.setTimeout(function () { controller.abort(); }, TIMEOUT_MS);
      try {
        var response = await window.fetch(ajaxAction, {
          method: "POST",
          headers: {"Content-Type": "application/json", "Accept": "application/json"},
          body: JSON.stringify(payload),
          signal: controller.signal
        });
        if (!response.ok) throw new Error("Provider HTTP " + response.status);
        var result = await response.json();
        if (!result || (result.success !== true && result.success !== "true")) throw new Error("Provider did not confirm");
        sent = true;
        show("Thank you — your request was sent. We will reply shortly. This is a request, not a confirmed appointment.", false);
        button.textContent = "Request sent";
        var eventId = "formsubmit_ajax_" + service + "_" + Date.now() + "_" + Math.random().toString(36).slice(2, 10);
        document.dispatchEvent(new CustomEvent("woa_booking_submit_success", {detail: {
          conversion_origin: "ajax_success",
          form_id: form.id,
          form_name: form.id,
          event_id: eventId,
          submission_id: eventId,
          form_destination: "formsubmit",
          service_category: service,
          service_type: payload.piercing_type || payload.tattoo_request_type || service,
          artist: artistSlug(payload.preferred_piercer || payload.preferred_artist)
        }}));
      } catch (_) {
        show("We couldn't confirm delivery. Your details are still on this page. Your request may already have arrived; please contact us to confirm before sending it again.", true);
        button.textContent = originalLabel;
      } finally {
        window.clearTimeout(timer);
        clearPending(service);
        busy = false;
        form.removeAttribute("aria-busy");
        button.disabled = sent;
      }
    });
  });
})();
