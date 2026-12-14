/* Pushes custom events to dataLayer for GTM-TX3VPNSL.
   GA4 (G-CW6NZWDRBD) loads only from the container, not from this file.

   Chat events are translated from the widget's own dataLayer events.
   Nothing here infers chat_open from resize, focus, or page load.
   The first inbx_web_chat_clicked_fab_openclose_widget per page view
   becomes chat_open. The first inbx_web_chat_clicked_send_message or
   inbx_web_chat_start_chat becomes chat_message_sent. The first
   inbx_web_chat_lead_captured becomes chat_lead.

   scroll_depth is measured on the element that actually scrolls (the
   document, or the largest overflow container when the document does not).
   Thresholds 25, 50, 75, and 90 each fire once per page view.
*/
(function () {
  window.dataLayer = window.dataLayer || [];

  function push(eventName, params) {
    var payload = { event: eventName };
    if (params) {
      Object.keys(params).forEach(function (key) {
        payload[key] = params[key];
      });
    }
    window.dataLayer.push(payload);
  }

  function textOf(el) {
    return (el.innerText || el.textContent || "").replace(/\s+/g, " ").trim();
  }

  function pageLocation() {
    return window.location.href;
  }

  document.addEventListener(
    "click",
    function (event) {
      var el = event.target && event.target.closest ? event.target.closest("a,button") : null;
      if (!el) return;
      var href = el.getAttribute("href") || "";
      var label = textOf(el);
      if (el.tagName === "A" && href.indexOf("tel:") === 0) {
        push("phone_click", {
          link_url: href,
          link_text: label,
          page_location: pageLocation(),
        });
        return;
      }
      if (el.tagName === "A" && href.indexOf("mailto:") === 0) {
        push("email_click", {
          link_url: href,
          link_text: label,
          page_location: pageLocation(),
        });
        return;
      }
      var isButton = el.classList && el.classList.contains("btn");
      var isPrimary =
        isButton &&
        /book|get started|packages|snapshot/i.test(label) &&
        href.indexOf("tel:") !== 0 &&
        href.indexOf("mailto:") !== 0;
      if (isPrimary) {
        push("cta_click", {
          button_text: label,
          link_url: href,
          page_location: pageLocation(),
        });
      }
    },
    true
  );

  document.addEventListener(
    "submit",
    function (event) {
      var form = event.target;
      if (!form || form.id !== "ts-form") return;
      push("form_submit", {
        form_name: "time-savings-calculator",
        form_id: "ts-form",
        page_location: pageLocation(),
      });
    },
    true
  );

  var path = window.location.pathname.replace(/\/+$/, "");
  if (path === "/thank-you" || path.endsWith("/thank-you.html")) {
    push("form_submit", {
      form_name: "snapshot",
      form_id: "snapshot",
      page_location: pageLocation(),
    });
  }

  var chatOpenFired = false;
  var chatMessageFired = false;
  var chatLeadFired = false;
  var scanned = 0;

  function translateChat(entry) {
    if (!entry || typeof entry !== "object") return;
    var name = entry.event;
    if (name === "inbx_web_chat_clicked_fab_openclose_widget") {
      if (chatOpenFired) return;
      chatOpenFired = true;
      push("chat_open", { page_location: pageLocation(), source_event: name });
      return;
    }
    if (name === "inbx_web_chat_clicked_send_message" || name === "inbx_web_chat_start_chat") {
      if (chatMessageFired) return;
      chatMessageFired = true;
      push("chat_message_sent", { page_location: pageLocation(), source_event: name });
      return;
    }
    if (name === "inbx_web_chat_lead_captured") {
      if (chatLeadFired) return;
      chatLeadFired = true;
      push("chat_lead", { page_location: pageLocation(), source_event: name });
    }
  }

  function scanChatEvents() {
    var layer = window.dataLayer;
    for (var i = scanned; i < layer.length; i++) translateChat(layer[i]);
    scanned = layer.length;
  }

  function hookDataLayer() {
    var layer = window.dataLayer;
    if (!layer || (layer.push && layer.push.__aaTracked)) return;
    var nativePush = layer.push.bind(layer);
    function trackedPush() {
      var result = nativePush.apply(layer, arguments);
      for (var i = 0; i < arguments.length; i++) translateChat(arguments[i]);
      scanned = layer.length;
      return result;
    }
    trackedPush.__aaTracked = true;
    layer.push = trackedPush;
  }

  hookDataLayer();
  scanChatEvents();
  window.setInterval(function () {
    hookDataLayer();
    scanChatEvents();
  }, 500);

  var scrollThresholds = [25, 50, 75, 90];
  var scrollFired = {};
  var innerScroller = null;

  function documentScrollPercent() {
    var root = document.scrollingElement || document.documentElement;
    var top = window.pageYOffset || 0;
    if (document.documentElement) top = Math.max(top, document.documentElement.scrollTop || 0);
    if (document.body) top = Math.max(top, document.body.scrollTop || 0);
    var view = window.innerHeight || (root && root.clientHeight) || 0;
    var height = 0;
    [root, document.documentElement, document.body].forEach(function (el) {
      if (el && el.scrollHeight > height) height = el.scrollHeight;
    });
    var range = height - view;
    if (range <= 1) return null;
    return (top / range) * 100;
  }

  function findInnerScroller() {
    var best = null;
    var bestRange = 0;
    var nodes = document.querySelectorAll("body *");
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (el === document.body) continue;
      var view = el.clientHeight;
      if (view < 120) continue;
      var range = el.scrollHeight - view;
      if (range <= bestRange) continue;
      var overflowY = window.getComputedStyle(el).overflowY;
      if (overflowY !== "auto" && overflowY !== "scroll" && overflowY !== "overlay") continue;
      best = el;
      bestRange = range;
    }
    return best;
  }

  function bindInnerScroller() {
    if (documentScrollPercent() !== null) return;
    var next = findInnerScroller();
    if (!next || next === innerScroller) return;
    if (innerScroller) innerScroller.removeEventListener("scroll", onScroll);
    innerScroller = next;
    innerScroller.addEventListener("scroll", onScroll, { passive: true });
  }

  function onScroll() {
    var percent = documentScrollPercent();
    if (percent === null) {
      bindInnerScroller();
      if (!innerScroller) return;
      var range = innerScroller.scrollHeight - innerScroller.clientHeight;
      if (range <= 1) return;
      percent = (innerScroller.scrollTop / range) * 100;
    }
    scrollThresholds.forEach(function (threshold) {
      if (scrollFired[threshold] || percent + 0.5 < threshold) return;
      scrollFired[threshold] = true;
      push("scroll_depth", {
        percent_scrolled: threshold,
        page_location: pageLocation(),
      });
    });
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  document.addEventListener("scroll", onScroll, { passive: true, capture: true });
  window.addEventListener("load", function () {
    bindInnerScroller();
    onScroll();
  });
  if (document.readyState === "complete") {
    bindInnerScroller();
    onScroll();
  }
})();
