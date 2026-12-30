// The ad landing game: pet Bitz three times, then Bitz jumps into a Home Screen widget.
// No network calls, storage or tracking.
(function () {
  "use strict";
  var root = document.querySelector("[data-play]");
  if (!root) return;
  var words = root.dataset;
  var title = root.querySelector("h1"), stage = root.querySelector(".stage"), room = stage.querySelector("canvas.room");
  var tap = stage.querySelector(".tap"), home = stage.querySelector(".home"), slot = stage.querySelector(".slot");
  var meter = root.querySelector(".meter"), hearts = meter.querySelectorAll("img"), button = root.querySelector("[data-pet]");
  var end = root.querySelector(".end"), again = root.querySelector(".again"), skip = root.querySelector("[data-skip]");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  var ctx = room.getContext("2d");

  // Frames from the stage sheet (assets/bitz/art/stage.js, autumn day, facing right).
  var SIT = [4, 4, 4, 4, 5, 4, 4, 4, 4, 14, 4, 4], PET = [15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26];
  var CELL = 48, COLS = 12, SPOT = [80, 101], ANCHOR = [24, 43], CROP = 28; // the room is 160 wide; show 104
  var pets = 0, petUntil = 0, lastPet = 0, done = false, images = {}, timers = [];

  function load(name) {
    return new Promise(function (ok, fail) {
      var img = new Image();
      img.onload = function () { images[name] = img; ok(); };
      img.onerror = fail;
      img.src = "/assets/bitz/art/" + name + ".png";
    });
  }

  function frame(now) {
    var list = now < petUntil ? PET : SIT;
    return list[Math.floor(now / (now < petUntil ? 110 : 250)) % list.length];
  }

  function drawCat(target, f, x, y) {
    target.drawImage(images["stage-autumn-day-cat"], (f % COLS) * CELL, Math.floor(f / COLS) * CELL, CELL, CELL, x, y, CELL, CELL);
  }

  function draw(now) {
    if (!done) {
      ctx.drawImage(images["stage-autumn-day-bg"], -CROP, 0);
      drawCat(ctx, reduce.matches ? (now < petUntil ? PET[3] : SIT[0]) : frame(now), SPOT[0] - ANCHOR[0] - CROP, SPOT[1] - ANCHOR[1]);
      ctx.drawImage(images["stage-autumn-day-fg"], -CROP, 0);
    }
    requestAnimationFrame(draw);
  }

  function later(ms, fn) { timers.push(setTimeout(fn, ms)); }

  function pet() {
    var now = performance.now();
    if (done || pets >= 3 || !images["stage-autumn-day-cat"] || now - lastPet < 500) return;
    lastPet = now;
    petUntil = now + 1300;
    hearts[pets].classList.add("on");
    pets += 1;
    tap.hidden = true;
    title.textContent = words.purr;
    if (pets === 3) { button.disabled = true; later(1100, jump); }
  }

  // Bitz leaves the room and lands in the widget on a Home Screen.
  function jump() {
    done = true;
    title.textContent = words.jump;
    var box = stage.getBoundingClientRect(), unit = box.width / 104;
    home.hidden = false;
    meter.hidden = button.hidden = true;
    var to = slot.getBoundingClientRect();
    if (reduce.matches) return land();
    var cat = document.createElement("canvas");
    cat.width = cat.height = CELL;
    cat.className = "jumper";
    cat.style.width = cat.style.height = CELL * unit + "px";
    stage.appendChild(cat);
    drawCat(cat.getContext("2d"), PET[0], 0, 0);
    var x0 = (SPOT[0] - ANCHOR[0] - CROP) * unit, y0 = (SPOT[1] - ANCHOR[1]) * unit;
    var x1 = to.left - box.left + to.width / 2 - ANCHOR[0] * unit, y1 = to.top - box.top + to.height * 0.8 - ANCHOR[1] * unit;
    var start = 0;
    requestAnimationFrame(function step(now) {
      if (!cat.isConnected) return;
      start = start || now + 350;
      var p = Math.min(1, Math.max(0, (now - start) / 800));
      var x = x0 + (x1 - x0) * p, y = y0 + (y1 - y0) * p - Math.sin(Math.PI * p) * box.height * 0.3;
      cat.style.transform = "translate(" + x + "px," + y + "px) scale(" + (1 - 0.35 * p) + ")";
      if (p < 1) return requestAnimationFrame(step);
      cat.remove();
      land();
    });
  }

  function land() {
    slot.classList.add("full");
    later(reduce.matches ? 0 : 900, function () {
      title.textContent = words.end;
      end.hidden = false;
      skip.hidden = true;
      end.querySelector("a").focus({ preventScroll: true });
      end.scrollIntoView({ block: "nearest" });
    });
  }

  function reset() {
    timers.forEach(clearTimeout);
    timers = [];
    pets = 0; petUntil = 0; done = false;
    stage.querySelectorAll(".jumper").forEach(function (c) { c.remove(); });
    hearts.forEach(function (h) { h.classList.remove("on"); });
    slot.classList.remove("full");
    home.hidden = end.hidden = true;
    meter.hidden = button.hidden = tap.hidden = skip.hidden = false;
    button.disabled = false;
    title.textContent = words.start;
  }

  // The game replaces the end card only once its pictures are here.
  Promise.all(["stage-autumn-day-bg", "stage-autumn-day-cat", "stage-autumn-day-fg"].map(load)).then(function () {
    root.querySelector(".still").hidden = true;
    stage.hidden = false;
    again.hidden = false;
    reset();
    room.addEventListener("pointerdown", pet);
    room.addEventListener("pointermove", function (e) { if (e.buttons || e.pointerType === "touch") pet(); });
    button.addEventListener("click", pet);
    again.addEventListener("click", function () { reset(); window.scrollTo(0, 0); });
    requestAnimationFrame(draw);
  });
}());
