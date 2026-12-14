/* =========================================================
   DENYA — the small amount of JavaScript the site needs:
   1. the ☰ menu
   2. scroll effects (photos rise in, parallax, the polaroid that grows)
   3. the photo viewer on the Book page
   ========================================================= */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var clamp = function (x) { return Math.max(0, Math.min(1, x)); };
  var ease = function (r) { return 1 - Math.pow(1 - r, 3); };

  /* ---------- 1. Menu ---------- */
  var menu = document.getElementById('menu');
  document.querySelectorAll('[data-menu-open]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      if (!menu) { return; }
      menu.hidden = false;
      document.body.style.overflow = 'hidden';
      var first = menu.querySelector('a, button');
      if (first) { first.focus(); }
    });
  });
  function closeMenu() {
    if (!menu || menu.hidden) { return; }
    menu.hidden = true;
    document.body.style.overflow = '';
  }
  document.querySelectorAll('[data-menu-close]').forEach(function (btn) { btn.addEventListener('click', closeMenu); });
  if (menu) {
    menu.addEventListener('keydown', function (e) { if (e.key === 'Escape') { closeMenu(); } });
    menu.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', closeMenu); });
  }

  /* ---------- 2. Photos: a quiet fade when each one finishes loading ----------
     Agency and magazine sites keep photos still: no sliding or popping on scroll.
     A photo that is not loaded yet starts invisible and fades in over 0.8 s once it arrives;
     a photo the browser already has shows straight away. (The hero has its own fade.) */
  Array.prototype.slice.call(document.querySelectorAll('img:not(.hero-img)')).forEach(function (img) {
    if (img.complete && img.naturalWidth) { return; }
    img.classList.add('fade-in');
    var done = function () { img.classList.add('is-loaded'); };
    img.addEventListener('load', done); img.addEventListener('error', done);
  });

  /* ---------- 2b. Scroll effects (the Home polaroid only) ---------- */
  var hero = document.querySelector('[data-parallax="hero"]');
  var pol = document.querySelector('[data-pol]');
  var polFrame = pol ? pol.querySelector('.pol-frame') : null;
  var polBtn = pol ? pol.querySelector('.pol-btn') : null;

  function update() {
    var vh = window.innerHeight || 900;

    // hero photo drifts slower than the page
    if (hero) {
      var y = Math.min(160, Math.max(0, window.scrollY * 0.25));
      hero.style.transform = 'translateY(' + Math.round(y) + 'px)';
    }

    // the polaroid: grows 50%, turns black and white, then shows the button
    if (pol && polFrame) {
      var r2 = pol.getBoundingClientRect();
      var p = clamp((vh * 0.95 - (r2.top + r2.height / 2)) / (vh * 0.5));
      var z = ease(p);
      polFrame.style.transform = 'scale(' + (1 + 0.5 * z).toFixed(3) + ')';
      polFrame.style.filter = 'grayscale(' + z.toFixed(3) + ')';
      if (polBtn) {
        var b = clamp((p - 0.6) / 0.4);
        polBtn.style.opacity = b.toFixed(3);
        polBtn.style.pointerEvents = b > 0.5 ? 'auto' : 'none';
        polBtn.tabIndex = b > 0.5 ? 0 : -1;
      }
    }
  }

  if (!reduceMotion) {
    var ticking = false;
    var onScroll = function () {
      if (ticking) { return; }
      ticking = true;
      requestAnimationFrame(function () { ticking = false; update(); });
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    update();
  }

  /* ---------- 3. Pre-load the other pages in the background ----------
     After the home page has fully loaded, quietly download the Polaroids page,
     its photos and the start of the Book, so tapping them later opens instantly.
     Skipped when the phone is in data-saver mode. */
  var heroImg = document.querySelector('.hero-img');
  if (heroImg && heroImg.complete && heroImg.naturalWidth) { heroImg.classList.add('is-loaded'); }
  var list = (document.body.getAttribute('data-prefetch') || '').split(/\s+/).filter(Boolean);
  var saveData = navigator.connection && navigator.connection.saveData;
  if (list.length && !saveData) {
    window.addEventListener('load', function () {
      var go = function () {
        list.forEach(function (url) {
          if (/\.html$/.test(url)) {
            var l = document.createElement('link'); l.rel = 'prefetch'; l.href = url; document.head.appendChild(l);
          } else {
            (new Image()).src = url;
          }
        });
      };
      if ('requestIdleCallback' in window) { requestIdleCallback(go, { timeout: 2000 }); } else { setTimeout(go, 800); }
    });
  }

  /* ---------- 4. Book page: no script needed — the photos are a plain list going down the page ---------- */
})();

/* ---------- 5. Home: phone browser bars follow the hero colour ----------
   While the hero is on screen the page background (and the theme colour) is the sky colour,
   so the strips behind the phone's clock and browser bar match the photo. Past the hero → white. */
(function () {
  var hero = document.querySelector('.hero');
  if (!hero || !document.body.classList.contains('page-home')) return;
  var meta = document.querySelector('meta[name="theme-color"]');
  var past = null;
  function check() {
    var now = window.scrollY > hero.offsetHeight - 80;
    if (now === past) return;
    past = now;
    document.body.classList.toggle('past-hero', now);
    if (meta) meta.setAttribute('content', now ? '#ffffff' : '#a5b2c1');
  }
  window.addEventListener('scroll', check, { passive: true });
  window.addEventListener('resize', check);
  check();
})();
