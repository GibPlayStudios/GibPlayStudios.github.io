/* Home page hero carousel: a new game every 5 seconds. It waits while the pointer or keyboard is on it,
   stops once a dot is chosen, and never turns on its own for visitors who prefer reduced motion. */
(function () {
  "use strict";
  var root = document.querySelector("[data-hero]");
  if (!root) return;
  var slides = root.querySelectorAll(".hero-slide");
  var dotBox = root.querySelector(".hero-dots");
  var dots = dotBox.querySelectorAll("button");
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  var index = 0, held = false, chosen = false;

  function show(next) {
    index = (next + slides.length) % slides.length;
    slides.forEach(function (slide, i) { slide.classList.toggle("is-active", i === index); });
    dots.forEach(function (dot, i) {
      if (i === index) dot.setAttribute("aria-current", "true");
      else dot.removeAttribute("aria-current");
    });
  }

  dots.forEach(function (dot, i) {
    dot.addEventListener("click", function () { chosen = true; show(i); });
  });
  root.addEventListener("pointerenter", function () { held = true; });
  root.addEventListener("pointerleave", function () { held = false; });
  root.addEventListener("focusin", function () { held = true; });
  root.addEventListener("focusout", function () { held = false; });
  dotBox.hidden = false;
  window.setInterval(function () {
    if (!held && !chosen && !reduced.matches && !document.hidden) show(index + 1);
  }, 5000);
})();
