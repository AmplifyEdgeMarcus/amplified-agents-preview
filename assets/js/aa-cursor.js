/**
 * Flying bot mouse cursor, shared by every page.
 * Fine pointers only (no custom cursor on touch / coarse pointers).
 * The native cursor shows over links, buttons, form fields and iframes
 * (including the Callie chat widget).
 */
(function () {
  if (window.__aaCursorBooted) return;
  window.__aaCursorBooted = true;

  var CSS = "@media (hover:hover) and (pointer:fine){\n html.aa-cursor-on,html.aa-cursor-on body{cursor:none}\n html.aa-cursor-on a,html.aa-cursor-on button,html.aa-cursor-on summary,html.aa-cursor-on label,html.aa-cursor-on [role=\"button\"],html.aa-cursor-on .yt-lite{cursor:pointer}\n html.aa-cursor-on input,html.aa-cursor-on textarea,html.aa-cursor-on select{cursor:text}\n}\n.aa-cursor{position:fixed;left:0;top:0;z-index:80;pointer-events:none;opacity:0}\n.aa-cursor.is-on{opacity:1}\n.aa-cursor.is-native,.aa-cursor.is-off{opacity:0}\n.aa-cursor-bot{position:fixed;left:0;top:0;width:48px;height:59px;pointer-events:none;transform-origin:16% 18%}\n.aa-cursor-bot svg{display:block;width:48px;height:59px}\n.aa-cursor-bot .aac-flame{transform-box:fill-box;transform-origin:center top;animation:aacFlicker .16s steps(2,end) infinite}\n.aa-cursor-bot .aac-flame-b{animation-duration:.12s;animation-delay:.04s}\n@keyframes aacFlicker{0%,100%{opacity:1;transform:scaleY(1)}50%{opacity:.45;transform:scaleY(.62)}}\n.aa-cursor-bot .aac-ring,.aa-cursor-bot .aac-core,.aa-cursor-bot .aac-glow{transform-box:fill-box;transform-origin:center}\n.aa-cursor-bot .aac-ring{animation:aacSpin 6s linear infinite}\n.aa-cursor-bot .aac-ring-rev{animation-direction:reverse;animation-duration:4.2s}\n.aa-cursor-bot .aac-core{animation:aacPulse 1.6s ease-in-out infinite}\n.aa-cursor-bot .aac-glow{animation:aacPulse 1.6s ease-in-out infinite}\n.aa-cursor.is-hot .aac-core,.aa-cursor.is-hot .aac-glow{opacity:1}\n@keyframes aacSpin{to{transform:rotate(360deg)}}\n@keyframes aacPulse{0%,100%{opacity:.62}50%{opacity:1}}\n.aa-cursor-dot{position:fixed;left:0;top:0;width:8px;height:8px;margin:-4px 0 0 -4px;border-radius:50%;background:#5FD3CB;box-shadow:0 0 8px #12A39A,0 0 2px #fff;pointer-events:none;opacity:0}\n.aa-cursor.is-idle .aa-cursor-dot{opacity:0 !important;transition:opacity .45s linear}\n@media (prefers-reduced-motion:reduce){\n .aa-cursor-dot{display:none}\n .aa-cursor-bot .aac-ring,.aa-cursor-bot .aac-core,.aa-cursor-bot .aac-glow,.aa-cursor-bot .aac-flame{animation:none}\n}\n@media (pointer:coarse){\n .aa-cursor{display:none}\n html.aa-cursor-on,html.aa-cursor-on body{cursor:auto}\n}";

  function boot() {
    var style = document.createElement("style");
    style.id = "aa-cursor-css";
    style.textContent = CSS;
    document.head.appendChild(style);
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    bootCursor(reduce);
  }

  function bootCursor(reduced) {
    var fine = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
    if (!fine) return;
    var count = reduced ? 0 : 12;
    var root = document.createElement("div");
    root.className = "aa-cursor";
    root.setAttribute("aria-hidden", "true");
    var dots = [];
    for (var i = 0; i < count; i++) {
      var dot = document.createElement("span");
      dot.className = "aa-cursor-dot";
      root.appendChild(dot);
      dots.push({ el: dot, x: 0, y: 0 });
    }
    var bot = document.createElement("div");
    bot.className = "aa-cursor-bot";
    bot.innerHTML = '<svg viewBox="0 0 180 220" aria-hidden="true"><g class="aac-fly" transform="rotate(-20 96 108)"><defs><linearGradient id="aacShell" x1="30" y1="20" x2="150" y2="190" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#E7F7F5"/></linearGradient><radialGradient id="aacUnder" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#12A39A" stop-opacity=".7"/><stop offset="1" stop-color="#12A39A" stop-opacity="0"/></radialGradient><radialGradient id="aacEye" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#F4FFFE"/><stop offset=".4" stop-color="#5FD3CB"/><stop offset="1" stop-color="#12A39A"/></radialGradient><radialGradient id="aacCore" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#F4FFFE"/><stop offset="1" stop-color="#5FD3CB"/></radialGradient><radialGradient id="aacArc" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#5FD3CB" stop-opacity=".95"/><stop offset=".55" stop-color="#12A39A" stop-opacity=".4"/><stop offset="1" stop-color="#12A39A" stop-opacity="0"/></radialGradient><linearGradient id="aacJet" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#5FD3CB"/><stop offset="1" stop-color="#12A39A" stop-opacity="0"/></linearGradient></defs><ellipse cx="104" cy="204" rx="46" ry="12" fill="url(#aacUnder)"/><path d="M126 126 L146 162" fill="none" stroke="url(#aacShell)" stroke-width="14" stroke-linecap="round"/><circle cx="150" cy="168" r="10" fill="#0E1A2B"/><circle cx="150" cy="168" r="5.5" fill="none" stroke="#5FD3CB" stroke-width="2.2"/><path d="M76 114 L34 46" fill="none" stroke="url(#aacShell)" stroke-width="14" stroke-linecap="round"/><circle cx="28" cy="38" r="11" fill="#0E1A2B"/><circle cx="28" cy="38" r="6" fill="none" stroke="#5FD3CB" stroke-width="2.2"/><g class="aac-jets"><ellipse class="aac-flame" cx="94" cy="202" rx="5" ry="16" fill="url(#aacJet)"/><ellipse class="aac-flame aac-flame-b" cx="116" cy="206" rx="4" ry="13" fill="url(#aacJet)"/></g><ellipse cx="104" cy="160" rx="34" ry="38" fill="url(#aacShell)" stroke="#0E1A2B" stroke-width="2"/><ellipse cx="92" cy="148" rx="12" ry="8" fill="#fff" opacity=".85"/><rect x="90" y="118" width="28" height="16" rx="7" fill="#0E1A2B"/><ellipse cx="104" cy="72" rx="60" ry="48" fill="url(#aacShell)" stroke="#0E1A2B" stroke-width="2"/><ellipse cx="82" cy="52" rx="22" ry="13" fill="#fff" opacity=".8"/><circle cx="46" cy="74" r="15" fill="#fff" stroke="#0E1A2B" stroke-width="2"/><circle cx="46" cy="74" r="7.5" fill="none" stroke="#12A39A" stroke-width="3"/><circle cx="162" cy="74" r="15" fill="#fff" stroke="#0E1A2B" stroke-width="2"/><circle cx="162" cy="74" r="7.5" fill="none" stroke="#12A39A" stroke-width="3"/><rect x="50" y="40" width="108" height="54" rx="20" fill="none" stroke="#5FD3CB" stroke-width="3.5"/><rect x="55" y="45" width="98" height="44" rx="16" fill="#0E1A2B"/><ellipse cx="86" cy="67" rx="8" ry="11" fill="url(#aacEye)"/><ellipse cx="122" cy="67" rx="8" ry="11" fill="url(#aacEye)"/><g class="aac-reactor" transform="translate(104 160)"><circle class="aac-glow" r="20" fill="url(#aacArc)"/><circle r="16.6" fill="none" stroke="#0E1A2B" stroke-width="1.7"/><circle class="aac-ring" r="14.2" fill="none" stroke="#5FD3CB" stroke-width="2.1" stroke-dasharray="5.4 5.8" stroke-linecap="round"/><circle class="aac-ring aac-ring-rev" r="10.4" fill="none" stroke="#12A39A" stroke-width="1.6" stroke-dasharray="8 6"/><circle class="aac-core" r="5.6" fill="url(#aacCore)"/></g></g></svg>';
    root.appendChild(bot);
    document.body.appendChild(root);
    document.documentElement.classList.add("aa-cursor-on");

    var mx = 0;
    var my = 0;
    var px = 0;
    var py = 0;
    var lastMx = 0;
    var bank = 0;
    var bx = 0;
    var by = 0;
    var ready = false;
    var lastMove = 0;
    var raf = 0;
    var interactive = "a, button, input, textarea, select, summary, label, iframe, [role='button']";

    function place(el, x, y, scale) {
      el.style.transform = "translate3d(" + x.toFixed(1) + "px," + y.toFixed(1) + "px,0)" + (scale ? " scale(" + scale + ")" : "");
    }

    function frame(now) {
      raf = requestAnimationFrame(frame);
      var ease = reduced ? 1 : 0.32;
      bx += (mx - bx) * ease;
      by += (my - by) * ease;
      var bob = reduced ? 0 : Math.sin(now / 420) * 1.5;
      var speed = Math.hypot(mx - px, my - py);
      var vx = mx - lastMx;
      lastMx = mx;
      px = mx;
      py = my;
      var targetBank = reduced ? 0 : Math.max(-16, Math.min(16, vx * 1.5));
      bank += (targetBank - bank) * (reduced ? 1 : 0.16);
      root.classList.toggle("is-hot", !reduced && speed > 16);
      bot.style.transform = "translate3d(" + bx.toFixed(1) + "px," + (by + bob).toFixed(1) + "px,0) rotate(" + bank.toFixed(1) + "deg)";
      if (!dots.length) return;
      var prevX = bx;
      var prevY = by;
      var idle = now - lastMove > 1000;
      root.classList.toggle("is-idle", idle);
      if (idle) return;
      for (var i = 0; i < dots.length; i++) {
        var dot = dots[i];
        var pull = speed > 14 ? 0.12 : 0.22;
        dot.x += (prevX - dot.x) * pull;
        dot.y += (prevY - dot.y) * pull;
        var scale = 1 - i / (dots.length + 1);
        place(dot.el, dot.x, dot.y, scale);
        dot.el.style.opacity = String((1 - i / dots.length) * 0.72);
        prevX = dot.x;
        prevY = dot.y;
      }
    }

    function onMove(e) {
      if (e.pointerType && e.pointerType !== "mouse") return;
      mx = e.clientX;
      my = e.clientY;
      lastMove = performance.now();
      if (!ready) {
        ready = true;
        bx = mx;
        by = my;
        dots.forEach(function (dot) { dot.x = mx; dot.y = my; });
      }
      root.classList.add("is-on");
      root.classList.remove("is-off", "is-idle");
      var node = e.target && e.target.closest ? e.target.closest(interactive) : null;
      root.classList.toggle("is-native", !!node);
      if (!raf) raf = requestAnimationFrame(frame);
    }

    document.addEventListener("pointermove", onMove, { passive: true });
    document.documentElement.addEventListener("pointerleave", function () {
      root.classList.add("is-off");
      root.classList.remove("is-on");
    });
  }

  if (document.body) boot();
  else document.addEventListener("DOMContentLoaded", boot);
})();
