/* Christmas version of the site: falling snow that piles up on the cards, Santa, lights and a snowy footer.
   On by itself from 1 December to 6 January. ?xmas=on or ?xmas=off in the address overrides that, for previews.
   Loaded in <head> without defer, so the winter colours are there at the first paint. No storage, no cookies. */
(function () {
  "use strict";
  var root = document.documentElement, now = new Date();
  var forced = /[?&]xmas=(on|off)\b/.exec(location.search);
  var season = now.getMonth() === 11 || (now.getMonth() === 0 && now.getDate() <= 6);
  if (forced ? forced[1] === "off" : !season) return;
  root.classList.add("xmas");

  var ART = "/assets/xmas/";
  // The Planet Theory page is a night sky: the winter version keeps it dark.
  if (/^\/PlanetTheory\//.test(location.pathname)) root.classList.add("xmas-dark");
  // The Bitz page itself (not support or privacy) turns pine green and berry red.
  if (/^\/Bitz\/((tr|de|fr)\/)?(index\.html)?$/.test(location.pathname)) root.classList.add("xmas-green");
  var WORDS = {
    en: ["Merry Christmas and Happy Holidays!", "Pause the snow"],
    tr: ["Mutlu Noeller ve mutlu yıllar!", "Karı durdur"],
    de: ["Frohe Weihnachten und schöne Feiertage!", "Schnee anhalten"],
    fr: ["Joyeux Noël et bonnes fêtes\u00a0!", "Arrêter la neige"]
  }[root.lang] || ["Merry Christmas and Happy Holidays!", "Pause the snow"];
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)");

  function el(tag, cls, parent) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (parent) parent.appendChild(node);
    return node;
  }
  function picture(name) { var img = new Image(); img.src = ART + name + ".svg"; return img; }
  function rand(a, b) { return a + Math.random() * (b - a); }

  function init() {
    var body = document.body, page = /page-(\w+)/.exec(body.className)[1];
    var pixel = body.classList.contains("theme-bitz");
    decorate(page);
    // Support and privacy are for reading: lights and the footer scene only.
    if (page === "support" || page === "privacy") return;
    snow(page, pixel);
  }

  function decorate(page) {
    var header = document.querySelector(".site-header"), footer = document.querySelector(".site-footer");
    var lights = el("div", "xmas-lights", header);
    lights.setAttribute("aria-hidden", "true");
    el("i", "", lights); el("i", "", lights);

    var scene = el("div", "xmas-scene");
    scene.innerHTML = '<svg viewBox="0 0 1200 60" preserveAspectRatio="none" aria-hidden="true" focusable="false">' +
      '<path fill="#c9dbe9" d="M0 30C160 4 330 8 520 26S900 40 1200 8V60H0z"/>' +
      '<path fill="#fff" d="M0 38C200 14 380 24 600 28S1000 44 1200 22V60H0z"/></svg>';
    var wrap = el("div", "wrap", scene);
    [["tree", "t1"], ["tree", "t2"], ["tree", "t3"], ["snowman", "man"]].forEach(function (item) {
      var img = el("img", item[1], wrap);
      img.alt = ""; img.src = ART + item[0] + ".svg";
    });
    // The Planet Theory page says "Coming soon" and nothing else.
    if (page !== "planet") el("p", "", wrap).textContent = WORDS[0];
    footer.parentNode.insertBefore(scene, footer);

    if (page === "bitz") decorateBitz();
    // Bitz's winter room in place of the autumn one, on the studio homepage.
    if (page !== "home") return;
    document.querySelectorAll('img[src$="scene-autumn-day.png"]').forEach(function (img) { img.src = "/assets/bitz/art/scene-winter-day.png"; });
    document.querySelectorAll('img[src$="theme-lanternNight.png"]').forEach(function (img) { img.src = "/assets/bitz/art/theme-gingerbread.png"; });
    var hat = el("img", "xmas-hat pixel", document.querySelector(".hero-chip"));
    hat.alt = ""; hat.src = ART + "hat.svg";
  }

  /* The Bitz page: decorations around the pictures of the app, never in them. */
  function decorateBitz() {
    function sprite(name, cls, parent) {
      var img = el("img", cls, parent);
      img.alt = ""; img.src = ART + name + ".svg";
      return img;
    }
    sprite("hat", "xmas-hat pixel", document.querySelector(".bitz-title"));
    var stage = document.querySelector(".stage");
    sprite("garland", "xmas-garland", stage.querySelector(".stage-frame"));
    var corner = el("div", "xmas-corner", stage);
    corner.setAttribute("aria-hidden", "true");
    ["snowman", "tree", "gift1", "gift2"].forEach(function (name) { sprite(name, name, corner); });
    // A small ornament beside each section's label.
    var names = ["gift1", "tree", "stocking", "candycane", "snowman", "gift2", "hat"];
    document.querySelectorAll("main .eyebrow").forEach(function (label, i) { sprite(names[i % names.length], "xmas-mark", label); });
    var night = document.querySelector(".section-night"), lights = el("div", "xmas-lights", night);
    lights.setAttribute("aria-hidden", "true"); el("i", "", lights); el("i", "", lights);
    // The two winter themes come first in the row.
    var row = document.querySelector(".themes");
    ["northernLights", "gingerbread"].forEach(function (name) {
      var tile = row && row.querySelector('img[src$="theme-' + name + '.png"]');
      if (tile) row.insertBefore(tile.closest("li"), row.firstChild);
    });
    // Scroll snapping holds on to the tile that was first before.
    if (row) requestAnimationFrame(function () { row.scrollLeft = 0; });
  }

  function snow(page, pixel) {
    var sky = el("canvas", "xmas-sky", document.body), ctx = sky.getContext("2d");
    var layer = el("div", "xmas-piles", document.body);
    sky.setAttribute("aria-hidden", "true"); layer.setAttribute("aria-hidden", "true");
    var ratio = Math.min(window.devicePixelRatio || 1, 2), W = 0, H = 0;
    var STEP = 4, ROOM = 30, SINK = 26;           // pile column width; canvas space above and below a card's edge
    var flakes = [], gifts = [], piles = [], santa = null, nextSanta = 1.5, wind = 0, pointer = null;
    var art = { santa: picture("santa"), reindeer: picture("reindeer"), gifts: [picture("gift1"), picture("gift2")] };
    var dark = window.matchMedia("(prefers-color-scheme: dark)");
    var paused = reduced.matches, last = 0, running = false;

    /* Piles */
    function addPiles(selector, max) {
      document.querySelectorAll(selector).forEach(function (target) {
        if (target.closest(".themes")) return;   // tiles in the sideways-scrolling row move under their piles
        var canvas = el("canvas", "", layer);
        piles.push({ target: target, canvas: canvas, c: canvas.getContext("2d"), max: max, w: 0, h: [], dirty: true });
      });
    }
    if (page === "home") { addPiles(".game-card, .contact-card", 17); addPiles(".principles li", 12); addPiles(".hero .btn", 7); }
    else if (page === "bitz") { addPiles(".stage-frame, .framed", 17); addPiles(".tile, .panel", 13); addPiles(".bitz-hero .btn", 7); }

    function measure() {
      piles.forEach(function (p) {
        var r = p.target.getBoundingClientRect(), w = Math.round(r.width);
        p.x = r.left + window.scrollX; p.y = r.top + window.scrollY;
        if (w !== p.w) {
          p.w = w; p.r = Math.min(parseFloat(getComputedStyle(p.target).borderTopLeftRadius) || 0, 24);
          p.h = [];
          var a = rand(0, 6), b = rand(0, 6);
          for (var i = 0; i <= Math.ceil(w / STEP); i++) {
            p.h.push(p.max * (0.42 + 0.14 * Math.sin(i * 0.11 + a) + 0.08 * Math.sin(i * 0.31 + b)));
          }
          p.canvas.width = w * ratio; p.canvas.height = (ROOM + SINK) * ratio;
          p.canvas.style.width = w + "px"; p.canvas.style.height = ROOM + SINK + "px";
          p.dirty = true;
        }
        p.canvas.style.left = p.x + "px"; p.canvas.style.top = p.y - ROOM + "px";
        p.canvas.style.display = w ? "" : "none";
      });
    }
    // How far the card's rounded corner has dropped at this column.
    function drop(p, x) {
      var d = Math.min(x, p.w - x);
      return d >= p.r ? 0 : p.r - Math.sqrt(Math.max(0, p.r * p.r - (p.r - d) * (p.r - d)));
    }
    function edge(p, x) { return Math.min(1, Math.max(0, Math.min(x, p.w - x) - p.r * 0.3) / 16); }
    function top(p, x) {
      var h = p.h[Math.max(0, Math.min(p.h.length - 1, Math.round(x / STEP)))] || 0;
      return drop(p, x) - h * Math.sqrt(edge(p, x));
    }
    function outline(p, c, lift) {
      var from = p.r * 0.3, to = p.w - from, x;
      var snap = pixel ? function (v) { return Math.round(v / 3) * 3; } : function (v) { return v; };
      c.beginPath();
      c.moveTo(from, ROOM + drop(p, from));
      for (x = from; x <= to; x += STEP) {
        c.lineTo(x, ROOM + snap(top(p, x) + lift));
        if (pixel) c.lineTo(x + STEP, ROOM + snap(top(p, x) + lift));
      }
      for (x = to; x >= from; x -= STEP) c.lineTo(x, ROOM + drop(p, x) + edge(p, x) * p.max * (0.2 + 0.12 * Math.sin(x * 0.07 + p.w)));
      c.closePath();
    }
    function drawPile(p) {
      var c = p.c;
      c.setTransform(ratio, 0, 0, ratio, 0, 0);
      c.clearRect(0, 0, p.w, ROOM + SINK);
      outline(p, c, 0); c.fillStyle = "#b9cfe1"; c.fill();
      c.save(); c.clip(); c.translate(0, -2.5);
      outline(p, c, 0); c.fillStyle = "#fff"; c.fill();
      c.restore();
      outline(p, c, 0); c.strokeStyle = "rgba(126, 160, 190, 0.45)"; c.lineWidth = 1; c.stroke();
      p.dirty = false;
    }
    function pileUp(p, x, amount) {
      var mid = Math.round(x / STEP);
      for (var i = mid - 4; i <= mid + 4; i++) {
        if (p.h[i] !== undefined) p.h[i] = Math.min(p.max, p.h[i] + amount * (1 - Math.abs(i - mid) / 5));
      }
      p.dirty = true;
    }
    // The pointer brushes the snow off.
    function brush(x, y) {
      piles.forEach(function (p) {
        if (x < p.x || x > p.x + p.w || y < p.y - p.max - 8 || y > p.y + 10) return;
        var mid = Math.round((x - p.x) / STEP), off = 0;
        for (var i = mid - 4; i <= mid + 4; i++) {
          if (p.h[i] === undefined) continue;
          var cut = Math.min(p.h[i] - 1, 3.5 * (1 - Math.abs(i - mid) / 5));
          if (cut > 0) { p.h[i] -= cut; off += cut; }
        }
        if (off < 1) return;
        p.dirty = true;
        for (var n = 0; n < 3 && flakes.length < 260; n++) {
          flakes.push({ x: x + rand(-10, 10), y: y - window.scrollY - 6, r: rand(1.4, 2.6), v: rand(-60, -10), g: 190, sway: 0, phase: 0, dx: rand(-50, 50), once: true });
        }
      });
    }

    /* Flakes */
    function flake(anywhere) {
      var near = Math.random();
      return { x: rand(-20, W + 20), y: anywhere ? rand(-H, H) : rand(-40, -5), r: 1.5 + near * 2.9, v: 28 + near * 48, g: 0, sway: rand(6, 20), phase: rand(0, 6), dx: 0 };
    }
    function resize() {
      W = root.clientWidth; H = window.innerHeight;
      sky.width = W * ratio; sky.height = H * ratio;
      var count = Math.min(150, Math.round(W * H / 8500));
      flakes.length = Math.min(flakes.length, count);
      while (flakes.length < count) flakes.push(flake(true));
      measure();
    }

    /* Santa flies over the top of the page and drops presents. */
    function launch() {
      var size = W < 640 ? 2 : 3, length = (28 + 8 + 20 + 3 + 20) * size;
      var header = document.querySelector(".site-header").offsetHeight;
      // Where the page is one column, the open sky is above the hero art, not behind the text at the top.
      var art = W < 900 && document.querySelector(".hero-carousel");
      var y = art ? art.getBoundingClientRect().top + window.scrollY - 20 * size : header + (W < 640 ? 26 : 34);
      santa = { size: size, length: length, x: -length, y: y, t: 0, speed: Math.max(95, W / 11), drops: [0.25, 0.5, 0.75].map(function (f) { return f * W; }) };
    }
    function present(x, y) {
      gifts.push({ x: x, y: y, v: 20, img: art.gifts[gifts.length % 2], phase: rand(0, 6), rest: 0, on: null });
    }
    function sprite(img, x, y, size) {
      if (img.complete && img.naturalWidth) ctx.drawImage(img, x, y, img.naturalWidth / 4 * size, img.naturalHeight / 4 * size);
    }

    function step(dt, time) {
      var sy = window.scrollY, sx = window.scrollX;
      wind = Math.sin(time * 0.21) * 12 + Math.sin(time * 0.57) * 6;
      var visible = piles.filter(function (p) { return p.w && p.y - sy > -40 && p.y - sy < H + 40; });
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      ctx.clearRect(0, 0, W, H);

      // Fainter on dark backgrounds, where white snow would compete with the pale text in front of it.
      ctx.fillStyle = page === "bitz" || (pixel && dark.matches) ? "rgba(255, 255, 255, 0.45)" : page === "planet" ? "rgba(255, 255, 255, 0.8)" : "#fff";
      for (var i = flakes.length - 1; i >= 0; i--) {
        var f = flakes[i], before = f.y, landed = false;
        f.v += f.g * dt; f.y += f.v * dt;
        f.x += (f.dx + wind + Math.cos(time + f.phase) * f.sway) * dt;
        if (f.v > 0) {
          for (var k = 0; k < visible.length && !landed; k++) {
            var p = visible[k], x = f.x + sx - p.x;
            if (x < p.r * 0.5 || x > p.w - p.r * 0.5) continue;
            var line = p.y - sy + top(p, x);
            if (before <= line && f.y >= line) { pileUp(p, x, f.r * 0.36); landed = true; }
          }
        }
        if (landed || f.y > H + 6 || f.x < -40 || f.x > W + 40) {
          if (f.once) { flakes.splice(i, 1); continue; }
          f = flakes[i] = flake(false);
        }
        if (pixel) {
          var s = f.r > 2.5 ? 6 : 3;
          ctx.fillRect(Math.round(f.x / 3) * 3, Math.round(f.y / 3) * 3, s, s);
        } else { ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.284); ctx.fill(); }
      }

      nextSanta -= dt;
      if (!santa && nextSanta <= 0 && sy < H * 0.6) launch();
      if (santa) {
        santa.t += dt; santa.x += santa.speed * dt;
        var z = santa.size, bob = Math.sin(santa.t * 2.2) * 5, y0 = santa.y - sy + bob;
        santa.box = [santa.x, y0, santa.length, 23 * z];
        ctx.strokeStyle = "#8f1f2b"; ctx.lineWidth = z * 0.7;
        ctx.beginPath(); ctx.moveTo(santa.x + 25 * z, y0 + 11 * z);
        ctx.quadraticCurveTo(santa.x + 40 * z, y0 + 16 * z, santa.x + 70 * z, y0 + 10 * z + Math.sin(santa.t * 6 + 1) * 3); ctx.stroke();
        sprite(art.santa, santa.x, y0, z);
        sprite(art.reindeer, santa.x + 36 * z, y0 + 1 * z + Math.sin(santa.t * 6) * 3, z);
        sprite(art.reindeer, santa.x + 59 * z, y0 - 1 * z + Math.sin(santa.t * 6 + 1) * 3, z);
        if (santa.drops.length && santa.x > santa.drops[0]) { santa.drops.shift(); present(santa.x + 8 * z, y0 + 18 * z + sy); }
        if (santa.x > W + 20) { santa = null; nextSanta = 22; }
      }

      gifts = gifts.filter(function (g) {
        var size = W < 640 ? 2 : 3, half = 4.5 * size;
        if (g.on) { g.rest += dt; g.y = g.on.y + top(g.on, g.x - g.on.x) - 9 * size + 3; }
        else {
          var foot = g.y + 9 * size;
          g.v = Math.min(150, g.v + 120 * dt); g.y += g.v * dt; g.x += Math.sin(time * 2 + g.phase) * 14 * dt;
          visible.forEach(function (p) {
            var x = g.x - p.x;
            if (g.on || x < half || x > p.w - half) return;
            var line = p.y + top(p, x);
            if (foot <= line + 3 && g.y + 9 * size >= line) g.on = p;
          });
        }
        ctx.globalAlpha = Math.max(0, Math.min(1, 9 - g.rest));
        sprite(g.img, g.x - half - sx, g.y - sy, size);
        ctx.globalAlpha = 1;
        return g.rest < 9 && g.y - sy < H + 60;
      });
      piles.forEach(function (p) { if (p.dirty && p.w) drawPile(p); });
    }

    function frame(ms) {
      if (paused || document.hidden) { running = false; return; }
      var dt = Math.min(0.05, (ms - last) / 1000 || 0); last = ms;
      step(dt, ms / 1000);
      requestAnimationFrame(frame);
    }
    function start() {
      root.classList.toggle("xmas-still", paused);
      if (paused) { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, sky.width, sky.height); piles.forEach(drawPile); }
      else if (!running && !document.hidden) { running = true; last = performance.now(); requestAnimationFrame(frame); }
    }

    /* A visible way to stop the motion. */
    var button = el("button", "xmas-toggle", document.body);
    button.type = "button";
    button.innerHTML = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" aria-hidden="true" focusable="false">' +
      [0, 60, 120, 180, 240, 300].map(function (a) { return '<path transform="rotate(' + a + ' 12 12)" d="M12 12V2M9.4 3.4 12 6l2.6-2.6M10 7l2 2 2-2"/>'; }).join("") + '<path class="slash" stroke-width="2.6" d="M4 20 20 4"/></svg>';
    button.setAttribute("aria-label", WORDS[1]);
    button.title = button.getAttribute("aria-label");
    function sync() { button.setAttribute("aria-pressed", String(paused)); start(); }
    button.addEventListener("click", function () { paused = !paused; sync(); });

    window.addEventListener("resize", function () { resize(); if (paused) piles.forEach(drawPile); });
    if ("ResizeObserver" in window) new ResizeObserver(function () { measure(); if (paused) piles.forEach(drawPile); }).observe(document.body);
    document.addEventListener("visibilitychange", start);
    document.addEventListener("pointermove", function (e) { if (!paused) brush(e.pageX, e.pageY); }, { passive: true });
    document.addEventListener("pointerdown", function (e) {   // Santa drops one more when he is clicked
      var b = santa && santa.box;
      if (!paused && b && !e.target.closest("a, button") && e.clientX > b[0] && e.clientX < b[0] + b[2] && e.clientY > b[1] && e.clientY < b[1] + b[3]) present(e.pageX, e.pageY);
    });
    // Petting Bitz earns a present, dropped in front of the room.
    var pet = document.querySelector("[data-pet]");
    if (pet) pet.addEventListener("click", function () {
      if (paused || gifts.length > 7) return;
      var r = pet.getBoundingClientRect();
      present(r.left + window.scrollX + rand(0.15, 0.85) * r.width, r.top + window.scrollY - 90);
    });
    resize(); sync();
    window.addEventListener("load", function () { measure(); setTimeout(function () { measure(); if (paused) piles.forEach(drawPile); }, 1200); });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
