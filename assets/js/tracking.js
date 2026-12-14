/* Pushes custom events to dataLayer for GTM-TX3VPNSL.
   GA4 (G-CW6NZWDRBD) loads only from the container, not from this file.

   chat_open fires once per page view, and only after a user action: a click
   on a control that calls openChat(), or a click that focuses the chat
   launcher iframe. Widget startup resizes are ignored.

   chat_message_sent and chat_lead fire only when the widget posts
   {type:"webchat:analytics"} with that event name, or with message_sent /
   chat_message / lead / lead_captured. The parent script already copies that
   payload onto dataLayer. It exposes sendMessage, fillMessage, and clear,
   and has no lead or message callback.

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

  var chatOpened = false;

  function markChatOpen() {
    if (chatOpened) return;
    chatOpened = true;
    push("chat_open", { page_location: pageLocation() });
  }

  function wrapOpenChat() {
    if (typeof window.openChat !== "function" || window.openChat.__tracked) return;
    var original = window.openChat;
    function wrapped() {
      markChatOpen();
      return original.apply(this, arguments);
    }
    wrapped.__tracked = true;
    window.openChat = wrapped;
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
      var onclick = el.getAttribute("onclick") || "";
      if (onclick.indexOf("openChat") !== -1) {
        markChatOpen();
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

  wrapOpenChat();
  document.addEventListener("DOMContentLoaded", wrapOpenChat);

  function isChatLauncher(node) {
    if (!node || node.nodeType !== 1) return false;
    if (node.tagName === "IFRAME") {
      var id = node.id || "";
      if (id.indexOf("webchat-floating-iframe-") === 0) return true;
      if (node.getAttribute("data-widget-id")) return true;
    }
    if (node.classList && node.classList.contains("chat-fab")) return true;
    return false;
  }

  document.addEventListener(
    "click",
    function (event) {
      var node = event.target;
      if (node && node.nodeType !== 1) node = node.parentElement;
      if (isChatLauncher(node) || (node && node.closest && isChatLauncher(node.closest("iframe, .chat-fab")))) {
        markChatOpen();
      }
    },
    true
  );

  document.addEventListener(
    "focusin",
    function (event) {
      if (isChatLauncher(event.target)) markChatOpen();
    },
    true
  );

  window.addEventListener("blur", function () {
    if (isChatLauncher(document.activeElement)) markChatOpen();
  });

  window.addEventListener("message", function (event) {
    var data = event.data;
    if (!data || typeof data !== "object" || data.type !== "webchat:analytics" || !data.detail) return;
    var frame = document.querySelector('iframe[id^="webchat-floating-iframe-"]');
    if (!frame || !frame.contentWindow || event.source !== frame.contentWindow) return;
    var name = String(data.detail.event || data.detail.event_name || "");
    var lower = name.toLowerCase();
    var mapped = "";
    if (lower === "chat_message_sent" || lower === "message_sent" || lower === "chat_message") {
      mapped = "chat_message_sent";
    } else if (lower === "chat_lead" || lower === "lead" || lower === "lead_captured") {
      mapped = "chat_lead";
    }
    if (!mapped || lower === mapped) return;
    push(mapped, { page_location: pageLocation(), source_event: name });
  });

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
