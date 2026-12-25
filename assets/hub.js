/* IVIA Solutions group hub: reveals, mask-rise headlines, orbit, iris transitions, doors, menu, contact form. */
(function () {
  'use strict';
  var W = window, D = document, M = W.Motion;
  var $ = function (s, r) { return (r || D).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || D).querySelectorAll(s)); };
  var safe = function (f) { try { f(); } catch (e) { if (W.console) console.warn('[hub]', e); } };
  var calm = W.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var lite = W.innerWidth < 900;

  /* ---------- reveals */
  safe(function () {
    var show = function (el) { el.classList.add('in'); setTimeout(function () { el.removeAttribute('data-r'); }, 1500); };
    var els = $$('[data-r]');
    if (!('IntersectionObserver' in W) || calm) { els.forEach(show); return; }
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); show(e.target); } });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0 });
    els.forEach(function (el) { io.observe(el); });
  });
  W.__tk = 1;

  /* ---------- headlines: words slide up out of a line mask */
  safe(function () {
    var seen = null;
    var play = function (h) {
      var inner = $$('.w > span', h);
      if (M && M.animate) M.animate(inner, { y: ['105%', '0%'] }, { duration: 1.1, delay: M.stagger(0.07, { startDelay: h.tagName === 'H1' ? (h.closest('.hero') ? 1.9 : 0.2) : 0 }), ease: [0.76, 0, 0.24, 1] });
      else inner.forEach(function (s, i) { s.style.transition = 'transform 1.1s cubic-bezier(.76,0,.24,1) ' + (i * 0.07) + 's'; s.style.transform = 'none'; });
    };
    if (!calm && 'IntersectionObserver' in W) seen = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { seen.unobserve(e.target); play(e.target); } });
    }, { rootMargin: '0px 0px -6% 0px' });
    $$('[data-words]').forEach(function (h) {
      var words = h.textContent.trim().split(/\s+/);
      h.setAttribute('aria-label', h.textContent.trim());
      h.innerHTML = words.map(function (w) { return '<span class="w" aria-hidden="true"><span>' + w.replace(/&/g, '&amp;').replace(/</g, '&lt;') + '</span></span>'; }).join(' ');
      h.classList.add('split');
      if (calm) return;
      $$('.w > span', h).forEach(function (s) { s.style.transform = 'translateY(105%)'; });
      if (seen) seen.observe(h); else play(h);
    });
  });

  /* ---------- header gets a backdrop once scrolled; live India clock */
  safe(function () {
    var hdr = $('#hdr'), on = null;
    var tick = function () { var y = scrollY > 30; if (y !== on) { on = y; hdr.classList.toggle('solid', y); } };
    addEventListener('scroll', tick, { passive: true }); tick();
    var c = $$('.clock b'); if (!c.length) return;
    var f = new Intl.DateTimeFormat('en-US', { hour: '2-digit', minute: '2-digit', hour12: true, timeZone: 'Asia/Kolkata' });
    var t = function () { var v = f.format(new Date()); c.forEach(function (e) { e.textContent = v; }); };
    t(); setInterval(t, 15000);
  });

  /* ---------- menu (same menu on phone and desktop) */
  safe(function () {
    var btn = $('.menu-btn'), menu = $('#menu'), root = D.documentElement, last = null;
    var set = function (open) {
      root.classList.toggle('menu-open', open); btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (open) { last = D.activeElement; setTimeout(function () { var a = $('a', menu); a && a.focus(); }, 300); } else if (last) last.focus();
    };
    btn.addEventListener('click', function () { set(!root.classList.contains('menu-open')); });
    D.addEventListener('keydown', function (e) {
      if (!root.classList.contains('menu-open')) return;
      if (e.key === 'Escape') set(false);
      if (e.key === 'Tab') {
        var f = $$('a,button', menu).concat([btn]), i = f.indexOf(D.activeElement);
        if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus(); }
        else if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); f[0].focus(); }
      }
    });
    $$('a', menu).forEach(function (a) { a.addEventListener('click', function () { set(false); }); });
  });

  /* ---------- iris transition: a dark circle grows from the click, then opens on the next page */
  safe(function () {
    var iris = $('.iris'); if (!iris || calm) return;
    var root = D.documentElement;
    if (root.classList.contains('ir-in')) {
      try { sessionStorage.removeItem('ir'); } catch (e) {}
      requestAnimationFrame(function () { requestAnimationFrame(function () { iris.classList.add('out'); }); });
      setTimeout(function () { root.classList.remove('ir-in'); iris.classList.remove('out'); }, 900);
    }
    D.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href]');
      if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target || a.hasAttribute('download')) return;
      var u = new URL(a.href, location.href);
      if (!/^https?:$/.test(u.protocol) || !/(^|\.)iviasolutions\.in$|^localhost$|^127\.0\.0\.1$/.test(u.hostname)) return;
      if (u.pathname === location.pathname && u.host === location.host) return;
      e.preventDefault();
      iris.style.setProperty('--ix', e.clientX + 'px'); iris.style.setProperty('--iy', e.clientY + 'px');
      iris.classList.add('go');
      if (u.host === location.host) { try { sessionStorage.setItem('ir', '1'); } catch (x) {} }
      setTimeout(function () { location.href = u.href; }, 600);
    });
    addEventListener('pageshow', function (e) { if (e.persisted) iris.classList.remove('go'); });
  });

  /* ---------- orbit: three company nodes circle the IVIA core; hovering a company anywhere lights its node */
  safe(function () {
    var svg = $('.orbit'); if (!svg) return;
    var tilt = [-24, 36, 96], nodes = $$('.on', svg), rx = 250, ry = 88, a0 = [0.4, 2.5, 4.6];
    var place = function (t) {
      nodes.forEach(function (g, i) {
        var a = a0[i] + t, r = tilt[i] * Math.PI / 180;
        var x = rx * Math.cos(a), y = ry * Math.sin(a);
        var X = 300 + x * Math.cos(r) - y * Math.sin(r), Y = 300 + x * Math.sin(r) + y * Math.cos(r);
        $('.od', g).setAttribute('cx', X.toFixed(1)); $('.od', g).setAttribute('cy', Y.toFixed(1));
        $('.ol', g).setAttribute('x2', X.toFixed(1)); $('.ol', g).setAttribute('y2', Y.toFixed(1));
        var tx = $('.ot', g), dx = X - 300, dy = Y - 300, side = Math.abs(dx) > Math.abs(dy) * 0.6; tx.setAttribute('text-anchor', side ? (dx > 0 ? 'start' : 'end') : 'middle'); tx.setAttribute('x', (side ? X + (dx > 0 ? 18 : -18) : X).toFixed(1)); tx.setAttribute('y', (side ? Y + 4 : dy > 0 ? Y + 30 : Y - 20).toFixed(1));
      });
    };
    place(0);
    /* desktop: fit the diagram into the larger free box (right of the headline's longest line, or above it), so it never crosses text */
    var hero = svg.parentNode, h1 = $('h1', hero), sub = $('.hero-sub', hero), bar = $('.hero-bar', hero), hdr = $('header');
    var fit = function () {
      if (innerWidth < 900) { svg.removeAttribute('style'); $$('.ot', svg).forEach(function (t) { t.style.fontSize = ''; }); return; }
      svg.style.position = 'absolute'; svg.style.minHeight = '0'; svg.style.margin = '0';
      var H = hero.getBoundingClientRect(), top = (hdr ? hdr.getBoundingClientRect().bottom : 90) - H.top + 8, rgt = 0, rg = document.createRange();
      rg.selectNodeContents(h1); [].forEach.call(rg.getClientRects(), function (r) { if (r.width) rgt = Math.max(rgt, r.right); });
      var hT = h1.getBoundingClientRect().top - H.top, lo = Math.min(sub.getBoundingClientRect().top, bar.getBoundingClientRect().top) - H.top - 16;
      var A = { l: rgt - H.left + 24, t: top, w: H.width - (rgt - H.left) - 48, h: lo - top }, B = { l: 0, t: top, w: H.width, h: hT - 16 - top };
      var sc = function (b) { return b.w > 0 && b.h > 0 ? Math.min(b.w / 820, b.h / 600) : 0; }, b = sc(A) >= sc(B) ? A : B;
      svg.style.left = b.l + 'px'; svg.style.top = b.t + 'px'; svg.style.width = b.w + 'px'; svg.style.height = Math.max(b.h, 0) + 'px';
      var k = sc(b); $$('.ot', svg).forEach(function (t) { t.style.fontSize = k ? Math.min(24, 12 / k).toFixed(1) + 'px' : ''; });
    };
    fit(); addEventListener('resize', fit); addEventListener('load', fit); if (document.fonts) document.fonts.ready.then(fit);
    $$('[data-co]').forEach(function (el) {
      if (el.closest('.orbit')) return;
      var g = $('.on[data-co=' + el.getAttribute('data-co') + ']', svg); if (!g) return;
      el.addEventListener('mouseenter', function () { g.classList.add('hot'); });
      el.addEventListener('mouseleave', function () { g.classList.remove('hot'); });
      el.addEventListener('focus', function () { g.classList.add('hot'); });
      el.addEventListener('blur', function () { g.classList.remove('hot'); });
    });
    if (calm) return;
    var speed = lite ? 0.000085 : 0.00014, t = 0, prev = 0, run = true, vis = true;
    var loop = function (now) {
      if (!run) return;
      if (prev) t += (now - prev) * speed * (svg.matches(':hover') ? 0.3 : 1);
      prev = now; place(t); requestAnimationFrame(loop);
    };
    var start = function () { if (!run && vis && !D.hidden) { run = true; prev = 0; requestAnimationFrame(loop); } };
    if ('IntersectionObserver' in W) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; if (!vis) run = false; else start(); }).observe(svg);
    D.addEventListener('visibilitychange', function () { if (D.hidden) run = false; else start(); });
    requestAnimationFrame(loop);
  });

  /* ---------- film: nothing downloads until Play is pressed */
  safe(function () {
    var f = $('.film'); if (!f) return;
    var v = $('video', f), b = $('button', f);
    v.controls = false; b.hidden = false;
    f.addEventListener('click', function () { if (b.hidden) return; b.hidden = true; v.controls = true; v.focus(); var p = v.play(); if (p) p.catch(function () {}); });
  });

  /* ---------- doors on touch screens: the door in the middle of the screen fills with its colour */
  safe(function () {
    var doors = $$('.door'); if (!doors.length || !lite || !('IntersectionObserver' in W)) return;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { e.target.classList.toggle('lit', e.isIntersecting); });
    }, { rootMargin: '-40% 0px -40% 0px' });
    doors.forEach(function (d) { io.observe(d); });
  });

  /* ---------- together: line draws with scroll */
  safe(function () {
    var tog = $('.tog'); if (!tog || calm) { if (tog) tog.style.setProperty('--p', 1); return; }
    if (M && M.scroll) M.scroll(function (p) { tog.style.setProperty('--p', p.toFixed(3)); }, { target: tog, offset: ['start 80%', 'end 60%'] });
    else tog.style.setProperty('--p', 1);
  });

  /* ---------- footer wordmark letters rise when reached */
  safe(function () {
    var w = $('.ft-word'); if (!w) return;
    if (!('IntersectionObserver' in W)) { w.classList.add('in'); return; }
    var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { w.classList.add('in'); io.disconnect(); } }, { threshold: 0.2 });
    io.observe(w);
  });

  /* ---------- buttons squish on press */
  safe(function () {
    if (calm || !M || !M.press) return;
    M.press('.btn', function (el) { M.animate(el, { scale: 0.96 }, { duration: 0.15 }); return function () { M.animate(el, { scale: 1 }, { type: M.spring, stiffness: 500, damping: 18 }); }; });
  });

  /* ---------- contact form -> the same lead endpoint the chat uses */
  safe(function () {
    var f = $('#lead'); if (!f) return;
    var msg = $('.f-msg', f), btn = $('button[type=submit]', f);
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var bad = null;
      $$('[required]', f).forEach(function (i) {
        var ok = i.value.trim() && (i.type !== 'email' || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(i.value.trim()));
        i.setAttribute('aria-invalid', ok ? 'false' : 'true'); if (!ok && !bad) bad = i;
      });
      if (bad) { msg.className = 'f-msg err'; msg.textContent = 'Please fill in your name, a valid email and a short message.'; bad.focus(); return; }
      var fd = new FormData(f), email = fd.get('email');
      fd.append('_subject', 'IVIA group enquiry'); fd.append('contact', email);
      fd.append('source', 'IVIA Solutions group contact form'); fd.append('page', location.pathname);
      try { var at = W.ivAttribution ? W.ivAttribution() : {}; Object.keys(at).forEach(function (k) { if (at[k] != null && at[k] !== '') fd.append(k, at[k]); }); } catch (x) {}
      var url = (W.IVIA_CHAT && W.IVIA_CHAT.LEAD_FORM) || 'https://ivia-chat.bhavay0011.workers.dev/lead';
      btn.disabled = true; msg.className = 'f-msg'; msg.textContent = 'Sending…';
      fetch(url, { method: 'POST', body: fd, headers: { Accept: 'application/json' } }).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        msg.className = 'f-msg ok'; msg.textContent = 'Thanks, your message is with the team. We will reply within a working day.';
        f.reset(); try { W.ivTrack && W.ivTrack('generate_lead', { method: 'contact_form' }); } catch (x) {}
      }).catch(function () {
        msg.className = 'f-msg err'; msg.innerHTML = 'That did not send. Please email <a href="mailto:connect@iviasolutions.in">connect@iviasolutions.in</a> or WhatsApp us.';
      }).then(function () { btn.disabled = false; });
    });
  });
})();
