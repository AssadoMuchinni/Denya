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

  /* ---------- 2. Scroll effects ---------- */
  var reveals = Array.prototype.slice.call(document.querySelectorAll('[data-reveal]'));
  var hero = document.querySelector('[data-parallax="hero"]');
  var pair = document.querySelector('[data-pair]');
  var pairImgs = pair ? pair.querySelectorAll('[data-pair-img]') : [];
  var pol = document.querySelector('[data-pol]');
  var polFrame = pol ? pol.querySelector('.pol-frame') : null;
  var polBtn = pol ? pol.querySelector('.pol-btn') : null;

  function update() {
    var vh = window.innerHeight || 900;

    // photos rise in as they come into view
    reveals.forEach(function (el) {
      var top = el.getBoundingClientRect().top;
      var delay = parseFloat(el.getAttribute('data-delay') || '0');
      var r = ease(clamp((vh - top) / (vh * 0.4) - delay));
      el.style.opacity = r.toFixed(3);
      el.style.transform = 'translateY(' + Math.round((1 - r) * 80) + 'px)';
    });

    // hero photo drifts slower than the page
    if (hero) {
      var y = Math.min(160, Math.max(0, window.scrollY * 0.25));
      hero.style.transform = 'translateY(' + Math.round(y) + 'px)';
    }

    // the two black-and-white photos move against each other
    if (pair) {
      var pr = pair.getBoundingClientRect();
      var sp = clamp((vh - pr.top) / (vh + pr.height));
      pairImgs.forEach(function (img) {
        var dir = parseFloat(img.getAttribute('data-pair-img'));
        img.style.transform = 'translateY(' + Math.round((0.5 - sp) * 140 * dir) + 'px)';
      });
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

  /* ---------- 4. Book page: photo strip ----------
     Photos sit in one row (.strip). Each .slide is one screen wide.
     On a computer (900px and wider) two portrait photos share a slide; on a phone each photo is its own slide.
     The Book / Polaroids buttons switch which row is shown. Arrows and the ← → keys move one slide. */
  var strips = Array.prototype.slice.call(document.querySelectorAll('[data-strip]'));
  if (strips.length) {
    var countEl = document.querySelector('[data-strip-count]');
    var wide = window.matchMedia('(min-width: 900px)');
    var two = function (n) { return (n < 10 ? '0' : '') + n; };
    // remember every photo of each strip once, in order
    var photos = strips.map(function (st) { return Array.prototype.slice.call(st.querySelectorAll('img')); });
    var isPortrait = function (img) { return (+img.getAttribute('height')) > (+img.getAttribute('width')); };
    var layout = function () {
      strips.forEach(function (st, k) {
        var imgs = photos[k], groups = [], i = 0;
        while (i < imgs.length) {
          if (wide.matches && isPortrait(imgs[i]) && imgs[i + 1] && isPortrait(imgs[i + 1])) { groups.push([imgs[i], imgs[i + 1]]); i += 2; }
          else { groups.push([imgs[i]]); i += 1; }
        }
        st.innerHTML = '';
        groups.forEach(function (g) {
          var sl = document.createElement('div');
          sl.className = 'slide' + (g.length === 2 ? ' is-pair' : '');
          g.forEach(function (img) { img.loading = 'eager'; sl.appendChild(img); });
          st.appendChild(sl);
        });
        st.scrollLeft = 0;
      });
      update();
    };
    var active = function () { return strips.filter(function (st) { return !st.hidden; })[0]; };
    var current = function () { var st = active(); return Math.round(st.scrollLeft / st.clientWidth); };
    var update = function () {
      var st = active(); if (!st || !countEl) { return; }
      var slides = st.children, idx = Math.min(current(), slides.length - 1), first = 1;
      for (var k = 0; k < idx; k++) { first += slides[k].children.length; }
      var n = slides[idx] ? slides[idx].children.length : 1;
      var total = photos[strips.indexOf(st)].length;
      countEl.textContent = two(first) + (n === 2 ? '–' + two(first + 1) : '') + ' / ' + two(total);
    };
    var go = function (step) {
      var st = active(), n = st.children.length;
      var to = (current() + step + n) % n;
      st.scrollTo({ left: to * st.clientWidth, behavior: reduceMotion ? 'auto' : 'smooth' });
    };
    strips.forEach(function (st) {
      var t; st.addEventListener('scroll', function () { clearTimeout(t); t = setTimeout(update, 60); }, { passive: true });
    });
    var prevBtn = document.querySelector('[data-strip-prev]');
    var nextBtn = document.querySelector('[data-strip-next]');
    if (prevBtn) { prevBtn.addEventListener('click', function () { go(-1); }); }
    if (nextBtn) { nextBtn.addEventListener('click', function () { go(1); }); }
    document.addEventListener('keydown', function (e) {
      if (menu && !menu.hidden) { return; }
      if (e.key === 'ArrowLeft') { go(-1); }
      if (e.key === 'ArrowRight') { go(1); }
    });
    // Book / Polaroids switch (also opens Polaroids when the link ends in #polaroids)
    var toggles = Array.prototype.slice.call(document.querySelectorAll('[data-show]'));
    var showSet = function (name) {
      strips.forEach(function (st) { st.hidden = st.getAttribute('data-strip') !== name; st.scrollLeft = 0; });
      toggles.forEach(function (b) {
        var on = b.getAttribute('data-show') === name;
        b.classList.toggle('is-active', on); b.setAttribute('aria-selected', on ? 'true' : 'false');
      });
      update();
    };
    toggles.forEach(function (b) { b.addEventListener('click', function () { showSet(b.getAttribute('data-show')); }); });
    if (wide.addEventListener) { wide.addEventListener('change', layout); }
    layout();
    if (location.hash === '#polaroids') { showSet('polaroids'); }
  }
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
