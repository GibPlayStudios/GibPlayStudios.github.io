// The ad landing game: tap or stroke Bitz until the hearts are full, then Bitz jumps into a Home Screen widget.
// No network calls, storage or tracking. The purr is generated here; there is no recording.
(function () {
  "use strict";
  var VERSION = "p15";
  var root = document.querySelector("[data-play]");
  if (!root) return;
  var words = root.dataset;
  var title = root.querySelector("h1"), stage = root.querySelector(".stage"), room = stage.querySelector("canvas.room");
  var tap = stage.querySelector(".tap"), home = stage.querySelector(".home"), slot = stage.querySelector(".slot");
  var widget = slot.querySelector("canvas"), open = stage.querySelector(".open");
  var meter = root.querySelector(".meter"), hearts = meter.querySelectorAll("svg"), button = root.querySelector("[data-pet]");
  var again = root.querySelector(".again"), skip = root.querySelector("[data-skip]");
  var sound = root.querySelector("[data-sound]");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  var ctx = room.getContext("2d"), wctx = widget.getContext("2d");

  // The grown-up Bitz (tools/bitz-art): the sheet's first row sits and blinks, the second is petted, eyes closed.
  var SIT = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], PET = [12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23];
  var CELL = 48, COLS = 12, SPOT = [80, 101], ANCHOR = [24, 43];
  var VIEW = [56, 64];                    // top left corner of the 48x48 close-up of the 160x112 room
  var W = 36, AT = [18, 31];              // the widget is 36x36 room pixels, with Bitz's feet at AT
  var FULL = hearts.length;
  var love = 0, petUntil = 0, done = false, images = {}, timers = [];
  var lastPointer = null, lastStroke = 0, lastHeart = 0;
  var audio = null, volume = null, soundOn = false, byKeyboard = false;

  function load(name) {
    return new Promise(function (ok, fail) {
      var img = new Image();
      img.onload = function () { images[name] = img; ok(); };
      img.onerror = fail;
      img.src = "/assets/play/" + name + ".png?v=" + VERSION;
    });
  }

  function frame(now, petting) {
    var list = petting ? PET : SIT;
    return reduce.matches ? list[0] : list[Math.floor(now / (petting ? 110 : 250)) % list.length];
  }

  function drawCat(target, f, x, y) {
    target.drawImage(images["play-cat"], (f % COLS) * CELL, Math.floor(f / COLS) * CELL, CELL, CELL, x, y, CELL, CELL);
  }

  function drawScene(target, left, top, f) {
    target.drawImage(images["play-bg"], -left, -top);
    if (f !== null) drawCat(target, f, SPOT[0] - ANCHOR[0] - left, SPOT[1] - ANCHOR[1] - top);
    target.drawImage(images["play-fg"], -left, -top);
  }

  function draw(now) {
    if (!done) drawScene(ctx, VIEW[0], VIEW[1], frame(now, now < petUntil));
    else drawScene(wctx, SPOT[0] - AT[0], SPOT[1] - AT[1], slot.classList.contains("full") ? frame(now, true) : null);
    if (volume) volume.gain.setTargetAtTime(soundOn && (now < petUntil || done && !root.dataset.quiet) ? 0.9 : 0, audio.currentTime, 0.12);
    requestAnimationFrame(draw);
  }

  function later(ms, fn) { timers.push(setTimeout(fn, ms)); }

  function floatHeart(x, y) {
    if (reduce.matches) return;
    var heart = hearts[0].cloneNode(true);
    heart.setAttribute("class", "float on");
    heart.style.left = x + "px";
    heart.style.top = y + "px";
    stage.appendChild(heart);
    setTimeout(function () { heart.remove(); }, 900);
  }

  // A tap is a whole heart at once; a stroke adds up to it bit by bit and only now and then floats one.
  function addLove(amount, x, y) {
    var now = performance.now();
    if (done || love >= FULL) return;
    love = Math.min(FULL, love + amount);
    petUntil = now + (amount >= 1 ? 900 : 500);
    tap.hidden = true;
    title.textContent = words.purr;
    if (amount >= 1 || now - lastHeart > 170) {
      lastHeart = now;
      var box = stage.getBoundingClientRect();
      floatHeart(x === undefined ? box.width * (0.3 + Math.random() * 0.4) : x, y === undefined ? box.height * 0.45 : y);
    }
    hearts.forEach(function (h, i) { h.classList.toggle("on", love >= i + 1); });
    if (love >= FULL) { button.disabled = true; later(500, jump); }
  }

  function at(e) {
    var box = stage.getBoundingClientRect();
    return [e.clientX - box.left, e.clientY - box.top];
  }

  function down(e) {
    lastPointer = at(e);
    lastStroke = performance.now();
    addLove(1, lastPointer[0], lastPointer[1]);
  }

  // Stroking fills three hearts a second at most, so the hearts follow the finger instead of jumping to full.
  function move(e) {
    if (!e.buttons && e.pointerType !== "touch") return;
    var p = at(e), now = performance.now();
    if (lastPointer && Math.abs(p[0] - lastPointer[0]) + Math.abs(p[1] - lastPointer[1]) >= 3) {
      addLove(Math.min(now - lastStroke, 100) * 3 / 1000, p[0], p[1]);
      lastPointer = p;
      lastStroke = now;
    } else if (!lastPointer) {
      lastPointer = p;
      lastStroke = now;
    }
  }

  function press(e) {
    byKeyboard = e.detail === 0;              // a keyboard or VoiceOver "click" has no click count
    addLove(1);
  }

  // Bitz leaves the room and lands in the widget on a Home Screen.
  function jump() {
    done = true;
    title.textContent = words.jump;
    button.hidden = true;
    var box = stage.getBoundingClientRect(), unit = box.width / room.width;
    home.hidden = false;
    stage.querySelectorAll(".float").forEach(function (h) { h.remove(); });
    var to = slot.getBoundingClientRect(), small = to.width / W;
    if (reduce.matches) return land();
    var cat = document.createElement("canvas");
    cat.width = cat.height = CELL;
    cat.className = "jumper";
    cat.style.width = cat.style.height = CELL * unit + "px";
    stage.appendChild(cat);
    drawCat(cat.getContext("2d"), PET[0], 0, 0);
    var x0 = (SPOT[0] - ANCHOR[0] - VIEW[0]) * unit, y0 = (SPOT[1] - ANCHOR[1] - VIEW[1]) * unit;
    var x1 = to.left - box.left + (AT[0] - ANCHOR[0]) * small, y1 = to.top - box.top + (AT[1] - ANCHOR[1]) * small;
    var start = 0;
    requestAnimationFrame(function step(now) {
      if (!cat.isConnected) return;
      start = start || now + 350;
      var p = Math.min(1, Math.max(0, (now - start) / 800));
      var x = x0 + (x1 - x0) * p, y = y0 + (y1 - y0) * p - Math.sin(Math.PI * p) * box.height * 0.2;
      cat.style.transform = "translate(" + x + "px," + y + "px) scale(" + (1 + (small / unit - 1) * p) + ")";
      if (p < 1) return requestAnimationFrame(step);
      cat.remove();
      land();
    });
  }

  function land() {
    slot.classList.add("full");
    later(reduce.matches ? 0 : 900, function () {
      title.textContent = words.end;
      again.style.visibility = "";
      open.hidden = false;                   // the whole Home Screen now opens the App Store too
      skip.classList.add("bounce");
      if (byKeyboard) skip.focus({ preventScroll: true });
      later(2000, function () { root.dataset.quiet = "1"; });
    });
  }

  function reset() {
    timers.forEach(clearTimeout);
    timers = [];
    love = 0; petUntil = 0; done = false; lastPointer = null; byKeyboard = false;
    delete root.dataset.quiet;
    stage.querySelectorAll(".jumper, .float").forEach(function (c) { c.remove(); });
    hearts.forEach(function (h) { h.classList.remove("on"); });
    slot.classList.remove("full");
    skip.classList.remove("bounce");
    home.hidden = open.hidden = true;
    meter.hidden = button.hidden = tap.hidden = false;
    again.style.visibility = "hidden";       // keeps its place, so nothing moves between the two screens
    button.disabled = false;
    title.textContent = words.start;
  }

  // A purr is soft noise that swells about 25 times a second, with a slower breath on top.
  function makePurr() {
    var AudioContext = window.AudioContext || window.webkitAudioContext;
    audio = new AudioContext();
    var noise = audio.createBuffer(1, audio.sampleRate * 2, audio.sampleRate), data = noise.getChannelData(0), last = 0;
    for (var i = 0; i < data.length; i++) { last = (last + 0.08 * (Math.random() * 2 - 1)) / 1.02; data[i] = last * 3; }
    var source = audio.createBufferSource(), band = audio.createBiquadFilter(), flutter = audio.createGain();
    var lfo = audio.createOscillator(), depth = audio.createGain();
    source.buffer = noise; source.loop = true;
    band.type = "bandpass"; band.frequency.value = 240; band.Q.value = 0.7;
    flutter.gain.value = 0.55; lfo.type = "triangle"; lfo.frequency.value = 26; depth.gain.value = 0.45;
    volume = audio.createGain(); volume.gain.value = 0;
    lfo.connect(depth); depth.connect(flutter.gain);
    source.connect(band); band.connect(flutter); flutter.connect(volume); volume.connect(audio.destination);
    source.start(); lfo.start();
  }

  function toggleSound() {
    if (!audio) makePurr();
    soundOn = !soundOn;
    if (soundOn) { audio.resume(); petUntil = Math.max(petUntil, performance.now() + 900); }
    sound.setAttribute("aria-pressed", soundOn);
    sound.setAttribute("aria-label", soundOn ? words.soundOn : words.soundOff);
  }

  // The game replaces the end card only once its pictures are here.
  Promise.all(["play-bg", "play-cat", "play-fg"].map(load)).then(function () {
    root.querySelector(".still").hidden = true;
    stage.hidden = false;
    again.hidden = false;
    sound.hidden = !(window.AudioContext || window.webkitAudioContext);
    reset();
    stage.addEventListener("pointerdown", down);
    stage.addEventListener("pointermove", move);
    stage.addEventListener("pointerup", function () { lastPointer = null; });
    button.addEventListener("click", press);
    sound.addEventListener("click", toggleSound);
    again.addEventListener("click", reset);
    document.addEventListener("visibilitychange", function () {
      if (audio) audio[document.hidden || !soundOn ? "suspend" : "resume"]();
    });
    requestAnimationFrame(draw);
  });
}());
