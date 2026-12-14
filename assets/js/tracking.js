/* Pushes custom events to dataLayer for GTM-TX3VPNSL.
   GA4 (G-CW6NZWDRBD) loads only from the container, not from this file.

   Callie chat is a third-party iframe. Clicks inside that frame never reach
   this page. chat_open fires when a page control calls openChat(), or when
   the widget frame grows from the launcher into the open panel
   (webchat:resize height >= 160). chat_message_sent and chat_lead fire only
   when the widget posts {type:"webchat:analytics"} with that event name, or
   with message_sent / chat_message / lead / lead_captured. The parent script
   already copies that payload onto dataLayer, and it only exposes
   sendMessage, fillMessage, and clear. There is no lead or message callback.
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

  window.addEventListener("message", function (event) {
    var data = event.data;
    if (!data || typeof data !== "object") return;
    var frame = document.querySelector('iframe[id^="webchat-floating-iframe-"]');
    if (!frame || !frame.contentWindow || event.source !== frame.contentWindow) return;

    if (data.type === "webchat:resize" && data.detail) {
      var height = Number(data.detail.height || 0);
      if (height >= 160) markChatOpen();
      else if (height > 0 && height < 120) chatOpened = false;
      return;
    }

    if (data.type !== "webchat:analytics" || !data.detail) return;
    var name = String(data.detail.event || data.detail.event_name || "");
    var lower = name.toLowerCase();
    if (!lower || lower === "chat_open" || lower === "chat_message_sent" || lower === "chat_lead") {
      if (lower === "chat_open") markChatOpen();
      return;
    }
    var mapped = "";
    if (lower === "chat_opened" || lower === "widget_open" || lower === "webchat_open") {
      markChatOpen();
      return;
    }
    if (lower === "message_sent" || lower === "chat_message") mapped = "chat_message_sent";
    else if (lower === "lead" || lower === "lead_captured") mapped = "chat_lead";
    if (!mapped) return;
    push(mapped, { page_location: pageLocation(), source_event: name });
  });
})();
