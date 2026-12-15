/**
 * Homepage-only 3D scene and scroll depth.
 * Loaded from index.html. Other pages do not include this file.
 * Three.js r170 is vendored at /assets/js/vendor/three.module.min.js (MIT).
 */
(function () {
  hideVendorCredit();
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var mobileQuery = window.matchMedia("(max-width: 900px)");
  var root = document.getElementById("hm-scene");
  var main = document.querySelector("main.hm");

  if (main) bootPops(main, reduce);
  bootRotator(reduce);
  bootCursor(reduce);

  if (!root) return;
  if (reduce || !webglOk()) return;

  var started = false;
  if ("IntersectionObserver" in window) {
    var watch = new IntersectionObserver(function (entries) {
      if (!entries.some(function (entry) { return entry.isIntersecting; })) return;
      watch.disconnect();
      startScene();
    }, { rootMargin: "240px" });
    watch.observe(root);
  } else {
    startScene();
  }

  function startScene() {
    if (started) return;
    started = true;
    import("/assets/js/vendor/three.module.min.js").then(function (THREE) {
      return build(THREE);
    }).catch(function () {
      showStill();
    });
  }

  var AGENTS = [
    { id: "callie", name: "Callie", role: "Chat Receptionist", src: "/assets/chat-256.webp" },
    { id: "piper", name: "Piper", role: "Voice Receptionist", src: "/assets/piper-256.webp" },
    { id: "sunny", name: "Sunny", role: "Social and content", src: "/assets/sunny-256.webp" },
    { id: "reggie", name: "Reggie", role: "Reputation", src: "/assets/reggie-256.webp" },
    { id: "jeb", name: "Jeb", role: "Sales follow-up", src: "/assets/jeb-256.webp" },
    { id: "magnus", name: "Magnus", role: "Search and AI answers", src: "/assets/magnus-256.webp" },
    { id: "wes", name: "Wes", role: "Websites and reports", src: "/assets/wes-256.webp" }
  ];

  function build(THREE) {
    var mobile = mobileQuery.matches;
    var canvas = root.querySelector("canvas");
    var still = root.querySelector(".hm-stage3d-still");
    var caption = document.getElementById("hm-scene-name");
    var labelLayer = document.createElement("div");
    labelLayer.className = "hm-orbit-labels";
    labelLayer.setAttribute("aria-hidden", "true");
    root.appendChild(labelLayer);

    var renderer;
    try {
      renderer = new THREE.WebGLRenderer({
        canvas: canvas,
        antialias: !mobile,
        alpha: false,
        powerPreference: mobile ? "low-power" : "default",
        failIfMajorPerformanceCaveat: false
      });
    } catch (err) {
      showStill();
      return;
    }
    if (!renderer.getContext()) {
      showStill();
      return;
    }

    var cap = mobile ? 1.25 : 1.5;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, cap));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.setClearColor(0x0e1a2b, 1);

    var scene = new THREE.Scene();
    scene.background = gradientTexture(THREE);
    var camera = new THREE.PerspectiveCamera(36, 1, 0.1, 40);
    camera.position.set(0, 0.35, 6.35);

    var pivot = new THREE.Group();
    var orbit = new THREE.Group();
    orbit.rotation.x = 0.72;
    pivot.add(orbit);
    scene.add(pivot);

    var radius = 2.12;
    var agents = AGENTS.map(function (info, i) {
      var ang = -Math.PI / 2 + (i / AGENTS.length) * Math.PI * 2;
      var label = document.createElement("span");
      label.textContent = info.name;
      labelLayer.appendChild(label);
      return {
        info: info,
        ang: ang,
        baseY: 0,
        phase: i * 0.9,
        mesh: null,
        glow: null,
        label: label,
        closeness: 0
      };
    });

    var ring = new THREE.Mesh(
      new THREE.TorusGeometry(radius, 0.012, mobile ? 6 : 10, mobile ? 64 : 96),
      new THREE.MeshBasicMaterial({ color: 0x12a39a, transparent: true, opacity: 0.55 })
    );
    ring.rotation.x = Math.PI / 2;
    orbit.add(ring);

    var linePositions = new Float32Array(AGENTS.length * 2 * 3);
    var lineGeo = new THREE.BufferGeometry();
    lineGeo.setAttribute("position", new THREE.BufferAttribute(linePositions, 3));
    var lines = new THREE.LineSegments(
      lineGeo,
      new THREE.LineBasicMaterial({ color: 0x7ee8e1, transparent: true, opacity: 0.8 })
    );
    orbit.add(lines);

    var particleCount = mobile ? 28 : 80;
    var particles = makeParticles(THREE, particleCount);
    scene.add(particles);

    var glowTex = makeGlow(THREE);
    var pickables = [];
    var world = new THREE.Vector3();
    var ndc = new THREE.Vector3();
    var pointer = new THREE.Vector2(0, 0);
    var aim = { x: 0, y: 0 };
    var hovered = null;
    var visible = true;
    var raf = 0;
    var spin = 0;
    var captionText = "";
    var clock = new THREE.Clock();

    function place(agent) {
      agent.mesh.position.set(Math.cos(agent.ang) * radius, agent.baseY, Math.sin(agent.ang) * radius);
    }

    function resize() {
      var w = root.clientWidth;
      var h = root.clientHeight;
      if (!w || !h) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, mobileQuery.matches ? 1.25 : 1.5));
      renderer.setSize(w, h, false);
    }

    function setCaption(text) {
      if (!caption || text === captionText) return;
      captionText = text;
      caption.textContent = text;
    }

    function updateLines() {
      var arr = lineGeo.attributes.position.array;
      var p = 0;
      for (var i = 0; i < agents.length; i++) {
        var a = agents[i].mesh.position;
        arr[p++] = a.x; arr[p++] = a.y; arr[p++] = a.z;
        arr[p++] = 0; arr[p++] = 0; arr[p++] = 0;
      }
      lineGeo.attributes.position.needsUpdate = true;
    }

    function frame() {
      raf = 0;
      if (!visible || document.hidden) return;
      var dt = Math.min(clock.getDelta(), 0.05);
      var t = clock.elapsedTime;
      var speed = hovered ? 0.12 : 0.28;
      spin += dt * speed;
      orbit.rotation.y = spin;
      aim.x += (pointer.x - aim.x) * 0.08;
      aim.y += (pointer.y - aim.y) * 0.08;
      var rect = root.getBoundingClientRect();
      var mid = (rect.top + rect.height * 0.5) / (window.innerHeight || 1);
      var scrollTilt = (mid - 0.42) * 0.42;
      pivot.rotation.y += (aim.x * 0.4 - pivot.rotation.y) * 0.08;
      pivot.rotation.x += (aim.y * -0.22 + scrollTilt - pivot.rotation.x) * 0.08;

      for (var i = 0; i < agents.length; i++) {
        var agent = agents[i];
        agent.baseY = Math.sin(t * 1.3 + agent.phase) * 0.07;
        place(agent);
        var hot = agent === hovered;
        var s = hot ? 0.62 : 0.5;
        agent.mesh.scale.setScalar(s);
        agent.glow.position.copy(agent.mesh.position);
        agent.glow.position.z -= 0.02;
        agent.glow.scale.setScalar(hot ? 1.7 : 1.25);
        agent.glow.material.opacity = hot ? 0.95 : 0.55;
        agent.mesh.lookAt(camera.position);
      }
      updateLines();

      particles.rotation.y = t * 0.04;
      var positions = particles.geometry.attributes.position;
      for (var n = 0; n < particleCount; n++) {
        var y = positions.getY(n) + Math.sin(t * 0.6 + n) * 0.0015;
        if (y > 3.2) y = -3.2;
        positions.setY(n, y);
      }
      positions.needsUpdate = true;

      var width = root.clientWidth;
      var height = root.clientHeight;
      var front = agents[0];
      var frontZ = -Infinity;
      for (var k = 0; k < agents.length; k++) {
        agents[k].mesh.getWorldPosition(world);
        var cz = world.clone().applyMatrix4(camera.matrixWorldInverse).z;
        agents[k].closeness = cz;
        if (cz > frontZ) {
          frontZ = cz;
          front = agents[k];
        }
        ndc.copy(world).project(camera);
        var lx = (ndc.x * 0.5 + 0.5) * width;
        var ly = (-ndc.y * 0.5 + 0.5) * height + (mobile ? 22 : 30);
        agents[k].lx = lx;
        agents[k].ly = ly;
        agents[k].label.style.transform = "translate(" + lx.toFixed(1) + "px," + ly.toFixed(1) + "px) translate(-50%, 0)";
      }
      var ranked = agents.slice().sort(function (a, b) { return b.closeness - a.closeness; });
      var show = mobile ? 1 : 3;
      var whoNow = hovered || front;
      ranked.forEach(function (agent, index) {
        var fits = agent.lx > 56 && agent.lx < width - 56 && agent.ly > 24 && agent.ly < height - 58;
        var on = index < show && agent !== whoNow && agent.closeness > -8 && fits;
        agent.label.style.opacity = on ? "0.92" : "0";
      });

      var who = hovered || front;
      setCaption(who.info.name + " · " + who.info.role);

      renderer.render(scene, camera);
      raf = requestAnimationFrame(frame);
    }

    function go() {
      if (!raf && visible && !document.hidden) raf = requestAnimationFrame(frame);
    }

    Promise.all(agents.map(function (agent) {
      return loadImage(agent.info.src).then(function (img) {
        return circleTexture(THREE, img);
      }).catch(function () {
        return circleTexture(THREE, null, agent.info.name.charAt(0));
      });
    })).then(function (textures) {
      agents.forEach(function (agent, i) {
        var mesh = new THREE.Mesh(
          new THREE.CircleGeometry(1, mobile ? 32 : 48),
          new THREE.MeshBasicMaterial({ map: textures[i] })
        );
        agent.mesh = mesh;
        mesh.userData.agent = agent;
        place(agent);
        orbit.add(mesh);
        pickables.push(mesh);
        var glow = new THREE.Sprite(new THREE.SpriteMaterial({
          map: glowTex,
          transparent: true,
          depthWrite: false,
          blending: THREE.AdditiveBlending,
          opacity: 0.55
        }));
        agent.glow = glow;
        glow.position.copy(mesh.position);
        orbit.add(glow);
      });
      updateLines();
      resize();
      renderer.render(scene, camera);
      root.classList.add("is-live");
      if (still) {
        still.setAttribute("aria-hidden", "true");
        still.alt = "";
      }
      if (caption) caption.removeAttribute("aria-hidden");
      go();
    }).catch(function () {
      showStill();
    });

    var raycaster = new THREE.Raycaster();
    root.addEventListener("pointermove", function (event) {
      var rect = root.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
      pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
      if (!pickables.length) return;
      raycaster.setFromCamera(pointer, camera);
      var hits = raycaster.intersectObjects(pickables);
      hovered = hits.length ? hits[0].object.userData.agent : null;
    });
    root.addEventListener("pointerleave", function () {
      pointer.set(0, 0);
      hovered = null;
    });

    if ("ResizeObserver" in window) new ResizeObserver(resize).observe(root);
    else window.addEventListener("resize", resize);

    var seen = new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting;
      if (visible) {
        clock.getDelta();
        go();
      }
    });
    seen.observe(root);
    document.addEventListener("visibilitychange", function () {
      if (!document.hidden) {
        clock.getDelta();
        go();
      }
    });
    canvas.addEventListener("webglcontextlost", function (event) {
      event.preventDefault();
      visible = false;
      showStill();
    }, false);

    resize();
  }

  function hideVendorCredit() {
    function sweep(root) {
      if (!root || !root.querySelectorAll) return;
      root.querySelectorAll("a, span, p, div").forEach(function (el) {
        var text = "";
        for (var i = 0; i < el.childNodes.length; i++) {
          if (el.childNodes[i].nodeType === 3) text += el.childNodes[i].nodeValue;
        }
        if (/amplify\s*edge/i.test(text)) el.style.display = "none";
      });
    }
    function pass() {
      sweep(document);
      document.querySelectorAll("iframe").forEach(function (frame) {
        try { sweep(frame.contentDocument); } catch (err) {}
      });
    }
    pass();
    var ticks = 0;
    var timer = setInterval(function () {
      pass();
      if (++ticks > 20) clearInterval(timer);
    }, 500);
  }

  function bootRotator(reduced) {
    var root = document.getElementById("hm-rot");
    if (!root) return;
    var items = [
      { line: "Piper just answered a\u00A0call", role: "Voice Receptionist", src: "/assets/piper-256.webp" },
      { line: "Reggie just replied to a\u00A0review", role: "Reputation", src: "/assets/reggie-256.webp" },
      { line: "Sunny just posted to Facebook", role: "Social and content", src: "/assets/sunny-256.webp" },
      { line: "Callie just answered a\u00A0chat", role: "Chat Receptionist", src: "/assets/chat-256.webp" },
      { line: "Jeb just followed\u00A0up", role: "Sales follow-up", src: "/assets/jeb-256.webp" },
      { line: "Magnus just checked how you show\u00A0up", role: "Search and AI answers", src: "/assets/magnus-256.webp" },
      { line: "Wes just updated a\u00A0page", role: "Websites and reports", src: "/assets/wes-256.webp" }
    ];
    var texts = root.querySelectorAll(".hm-rot-live .hm-rot-text");
    var line = texts[0];
    var role = texts[1];
    var faces = [
      root.querySelectorAll(".hm-rot-live .hm-rot-face img"),
      document.querySelectorAll(".hm-hero-portrait img")
    ];
    if (!line || !role || faces[0].length < 2) return;
    var index = 0;
    var slot = 0;
    var timer = 0;
    var busy = false;
    items.forEach(function (item) {
      var preload = new Image();
      preload.src = item.src;
    });
    function paint(item) {
      line.textContent = item.line;
      role.textContent = item.role;
      faces.forEach(function (pair) {
        if (pair.length < 2) return;
        var next = pair[slot ^ 1];
        var prev = pair[slot];
        next.src = item.src;
        next.classList.add("is-on");
        prev.classList.remove("is-on");
      });
      slot ^= 1;
    }
    function show(item, animate) {
      if (!animate) {
        paint(item);
        return;
      }
      busy = true;
      line.classList.add("is-out");
      role.classList.add("is-out");
      window.setTimeout(function () {
        line.classList.remove("is-out");
        role.classList.remove("is-out");
        line.classList.add("is-prep");
        role.classList.add("is-prep");
        paint(item);
        void line.offsetWidth;
        line.classList.remove("is-prep");
        role.classList.remove("is-prep");
        busy = false;
      }, 400);
    }
    function step() {
      if (busy || document.hidden) return;
      index = (index + 1) % items.length;
      show(items[index], true);
    }
    function start() {
      if (timer || reduced || document.hidden) return;
      timer = window.setInterval(step, 3200);
    }
    function stop() {
      window.clearInterval(timer);
      timer = 0;
    }
    if (reduced) return;
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) stop();
      else start();
    });
    root.addEventListener("pointerenter", stop);
    root.addEventListener("pointerleave", start);
    var stage = document.querySelector(".hm-hero-portrait");
    if (stage) {
      stage.addEventListener("pointerenter", stop);
      stage.addEventListener("pointerleave", start);
    }
    start();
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

  function bootPops(mainEl, reduced) {
    var nodes = [].slice.call(mainEl.querySelectorAll(".hm-pop"));
    if (reduced || !("IntersectionObserver" in window)) {
      nodes.forEach(function (el) { el.classList.add("is-in"); });
      return;
    }
    var parents = [];
    nodes.forEach(function (el) {
      if (parents.indexOf(el.parentElement) === -1) parents.push(el.parentElement);
    });
    parents.forEach(function (parent) {
      var list = [].slice.call(parent.children).filter(function (el) {
        return el.classList && el.classList.contains("hm-pop");
      });
      list.forEach(function (el, index) {
        if (list.length > 1) el.style.setProperty("--d", (index * 40) + "ms");
      });
    });
    function show(el) { el.classList.add("is-in"); }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        show(entry.target);
        io.unobserve(entry.target);
      });
    }, { threshold: 0, rootMargin: "0px 0px 25% 0px" });
    nodes.forEach(function (el) { io.observe(el); });
    function sweep() {
      var vh = window.innerHeight || 1;
      nodes.forEach(function (el) {
        if (el.classList.contains("is-in")) return;
        var rect = el.getBoundingClientRect();
        if (rect.top < vh * 1.25 && rect.bottom > 0) show(el);
      });
    }
    requestAnimationFrame(sweep);
    window.addEventListener("load", sweep);
    setTimeout(function () { nodes.forEach(show); }, 8000);
  }

  function showStill() {
    root.classList.remove("is-live");
  }

  function webglOk() {
    try {
      var test = document.createElement("canvas");
      return !!(test.getContext("webgl2") || test.getContext("webgl"));
    } catch (err) {
      return false;
    }
  }

  function loadImage(src) {
    return new Promise(function (resolve, reject) {
      var img = new Image();
      img.onload = function () { resolve(img); };
      img.onerror = reject;
      img.src = src;
    });
  }

  function circleTexture(THREE, img, letter) {
    var size = 256;
    var c = document.createElement("canvas");
    c.width = c.height = size;
    var g = c.getContext("2d");
    g.beginPath();
    g.arc(size / 2, size / 2, size / 2 - 1, 0, Math.PI * 2);
    g.closePath();
    g.clip();
    if (img) {
      var scale = Math.max(size / img.width, size / img.height);
      var w = img.width * scale;
      var h = img.height * scale;
      g.drawImage(img, (size - w) / 2, (size - h) / 2 - size * 0.04, w, h);
    } else {
      g.fillStyle = "#12A39A";
      g.fillRect(0, 0, size, size);
      g.fillStyle = "#ffffff";
      g.font = "700 120px sans-serif";
      g.textAlign = "center";
      g.textBaseline = "middle";
      g.fillText(letter || "", size / 2, size / 2);
    }
    g.beginPath();
    g.arc(size / 2, size / 2, size / 2 - 8, 0, Math.PI * 2);
    g.lineWidth = 10;
    g.strokeStyle = "#5FD3CB";
    g.stroke();
    var tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 4;
    return tex;
  }

  function makeGlow(THREE) {
    var c = document.createElement("canvas");
    c.width = c.height = 128;
    var g = c.getContext("2d");
    var grd = g.createRadialGradient(64, 64, 8, 64, 64, 64);
    grd.addColorStop(0, "rgba(95,211,203,0.95)");
    grd.addColorStop(0.45, "rgba(18,163,154,0.35)");
    grd.addColorStop(1, "rgba(18,163,154,0)");
    g.fillStyle = grd;
    g.fillRect(0, 0, 128, 128);
    var tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  function gradientTexture(THREE) {
    var c = document.createElement("canvas");
    c.width = c.height = 512;
    var g = c.getContext("2d");
    var grd = g.createRadialGradient(190, 150, 20, 256, 270, 380);
    grd.addColorStop(0, "#145E58");
    grd.addColorStop(0.42, "#0E1A2B");
    grd.addColorStop(1, "#070E16");
    g.fillStyle = grd;
    g.fillRect(0, 0, 512, 512);
    g.strokeStyle = "rgba(255,255,255,0.045)";
    for (var i = 0; i <= 512; i += 32) {
      g.beginPath();
      g.moveTo(i, 0);
      g.lineTo(i, 512);
      g.stroke();
      g.beginPath();
      g.moveTo(0, i);
      g.lineTo(512, i);
      g.stroke();
    }
    var tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  function makeParticles(THREE, count) {
    var positions = new Float32Array(count * 3);
    for (var i = 0; i < count; i++) {
      var r = 2.4 + Math.random() * 2.4;
      var a = Math.random() * Math.PI * 2;
      var y = (Math.random() - 0.5) * 4.2;
      positions[i * 3] = Math.cos(a) * r;
      positions[i * 3 + 1] = y;
      positions[i * 3 + 2] = Math.sin(a) * r;
    }
    var geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    return new THREE.Points(geo, new THREE.PointsMaterial({
      color: 0x5fd3cb,
      size: mobileQuery.matches ? 0.035 : 0.028,
      transparent: true,
      opacity: 0.75,
      depthWrite: false,
      sizeAttenuation: true
    }));
  }

  function clamp(n, a, b) {
    return Math.max(a, Math.min(b, n));
  }
})();
