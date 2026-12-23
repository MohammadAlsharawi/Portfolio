/* ==========================================================================
   Portfolio engine — vanilla JS, no dependencies.
   One rAF loop that runs only on scroll/resize; every effect writes CSS
   custom properties (transform/opacity only) so nothing triggers layout.
   Exposes window.PF for timeline.js / components.js.
   ========================================================================== */
(() => {
  'use strict';

  const root = document.documentElement;
  const reduce = root.classList.contains('no-motion');
  const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));

  /* ---------- frame loop: runs on scroll / resize only ------------------- */
  const live = new Map();          // element -> { fn, leave }
  const inView = new Set();
  const globalFns = [];
  let raf = 0;

  const request = () => { if (!raf) raf = requestAnimationFrame(frame); };
  function frame() {
    raf = 0;
    const vh = window.innerHeight;
    const sy = window.scrollY;
    globalFns.forEach(fn => fn(sy, vh));
    inView.forEach(el => live.get(el).fn(el, vh, sy));
  }

  const liveObserver = new IntersectionObserver(entries => {
    entries.forEach(({ target, isIntersecting }) => {
      const rec = live.get(target);
      if (!rec) return;
      if (isIntersecting) { inView.add(target); request(); }
      else { inView.delete(target); rec.leave && rec.leave(target); }
    });
  }, { rootMargin: '25% 0px 25% 0px' });

  function register(el, fn, leave) {
    live.set(el, { fn, leave });
    liveObserver.observe(el);
  }

  window.addEventListener('scroll', request, { passive: true });
  window.addEventListener('resize', request);

  /* ---------- global scroll effects ------------------------------------- */
  const nav = $('.nav');
  const progress = $('.progress');
  const toTop = $('.to-top');
  globalFns.push((sy, vh) => {
    nav && nav.classList.toggle('is-scrolled', sy > 24);
    toTop && toTop.classList.toggle('is-visible', sy > vh * 0.9);
    if (progress) {
      const max = root.scrollHeight - vh;
      progress.style.setProperty('--page-p', max > 0 ? clamp(sy / max).toFixed(4) : 0);
    }
  });
  toTop && toTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }));

  /* ---------- text splitting -------------------------------------------- */
  function splitWords(el, masked) {
    const words = [];
    let i = 0;
    const build = (src, dest) => {
      src.childNodes.forEach(node => {
        if (node.nodeType === 3) {
          node.textContent.split(/(\s+)/).forEach(part => {
            if (!part) return;
            if (/^\s+$/.test(part)) { dest.appendChild(document.createTextNode(' ')); return; }
            const w = document.createElement('span');
            w.className = 'w';
            if (masked) {
              const inner = document.createElement('span');
              inner.className = 'wi';
              inner.style.setProperty('--i', i++);
              inner.textContent = part;
              w.appendChild(inner);
            } else {
              w.textContent = part;
            }
            words.push(w);
            dest.appendChild(w);
          });
        } else if (node.nodeType === 1) {
          const clone = node.cloneNode(false);
          if (node.tagName !== 'BR') build(node, clone);
          dest.appendChild(clone);
        }
      });
    };
    const frag = document.createDocumentFragment();
    build(el, frag);
    el.textContent = '';
    el.appendChild(frag);
    return words;
  }

  function prepareText() {
    $$('[data-split]').forEach(el => { el.classList.add('split'); splitWords(el, true); });
    $$('[data-stagger]').forEach(group => {
      Array.from(group.children).forEach((child, i) => {
        child.setAttribute('data-r', '');
        child.style.setProperty('--d', i * 90);
      });
    });
    $$('[data-d]').forEach(el => el.style.setProperty('--d', el.dataset.d));
  }

  /* scroll-scrubbed paragraph: words light up as the reader arrives */
  function initScrub() {
    $$('[data-scrub]').forEach(el => {
      if (reduce) return;
      el.classList.add('scrub');
      const words = splitWords(el, false);
      let last = -1;
      register(el, (node, vh) => {
        const r = node.getBoundingClientRect();
        const p = clamp((vh * 0.85 - r.top) / (vh * 0.55 + r.height * 0.6));
        const n = Math.round(p * words.length);
        if (n === last) return;
        last = n;
        words.forEach((w, i) => w.classList.toggle('on', i < n));
      });
    });
  }

  /* ---------- reveals --------------------------------------------------- */
  function startReveals() {
    const targets = $$('[data-r], .split, .ring');
    if (reduce || !('IntersectionObserver' in window)) {
      targets.forEach(el => el.classList.add('is-in'));
      return;
    }
    const io = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-in');
        io.unobserve(entry.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    targets.forEach(el => io.observe(el));
  }

  /* ---------- counters (real numbers only; final value lives in HTML) ---- */
  function initCounters() {
    $$('[data-count]').forEach(el => {
      const target = parseFloat(el.dataset.count);
      if (Number.isNaN(target)) return;
      if (reduce) { el.textContent = target; return; }
      el.textContent = '0';
      const io = new IntersectionObserver(([entry]) => {
        if (!entry.isIntersecting) return;
        io.disconnect();
        const start = performance.now();
        const dur = 1700;
        const tick = now => {
          const t = clamp((now - start) / dur);
          const eased = 1 - Math.pow(2, -10 * t);
          el.textContent = Math.round(target * (t >= 1 ? 1 : eased));
          if (t < 1) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
      }, { threshold: 0.6 });
      io.observe(el);
    });
  }

  /* ---------- hero camera + parallax ------------------------------------ */
  function initCamera() {
    $$('[data-camera]').forEach(hero => {
      if (reduce) return;
      register(hero, (el) => {
        const r = el.getBoundingClientRect();
        el.style.setProperty('--out', clamp(-r.top / (r.height * 0.9)).toFixed(4));
      });
    });
    $$('[data-parallax]').forEach(el => {
      if (reduce) return;
      const speed = parseFloat(el.dataset.parallax) || 0.1;
      register(el, (node, vh) => {
        const r = node.getBoundingClientRect();
        const y = (r.top + r.height / 2 - vh / 2) * -speed;
        node.style.setProperty('--py', y.toFixed(1) + 'px');
      });
    });
  }

  /* ---------- hero neural field (canvas) -------------------------------- */
  function initField() {
    const canvas = $('.hero__field');
    if (!canvas || !canvas.getContext) return;
    const ctx = canvas.getContext('2d');
    const hero = canvas.closest('.hero');
    let w = 0, h = 0, nodes = [], running = false, frameId = 0;
    const mouse = { x: -9999, y: -9999 };

    const resize = () => {
      const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      const r = canvas.getBoundingClientRect();
      w = r.width; h = r.height;
      canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const count = Math.round(clamp(w * h / 17000, 24, 80));
      nodes = Array.from({ length: count }, () => ({
        x: Math.random() * w, y: Math.random() * h,
        vx: (Math.random() - 0.5) * 0.28, vy: (Math.random() - 0.5) * 0.28,
        r: Math.random() * 1.4 + 0.7
      }));
      if (reduce) draw();
    };

    function draw() {
      ctx.clearRect(0, 0, w, h);
      const link = Math.min(150, w / 6);
      for (let i = 0; i < nodes.length; i++) {
        const a = nodes[i];
        if (!reduce) {
          const mdx = mouse.x - a.x, mdy = mouse.y - a.y;
          const md = Math.hypot(mdx, mdy);
          if (md < 200 && md > 1) { a.x += (mdx / md) * 0.35; a.y += (mdy / md) * 0.35; }
          a.x += a.vx; a.y += a.vy;
          if (a.x < -20) a.x = w + 20; else if (a.x > w + 20) a.x = -20;
          if (a.y < -20) a.y = h + 20; else if (a.y > h + 20) a.y = -20;
        }
        for (let j = i + 1; j < nodes.length; j++) {
          const b = nodes[j];
          const d = Math.hypot(a.x - b.x, a.y - b.y);
          if (d < link) {
            ctx.strokeStyle = `rgba(75,227,255,${(1 - d / link) * 0.22})`;
            ctx.lineWidth = 1;
            ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
          }
        }
        const md = Math.hypot(mouse.x - a.x, mouse.y - a.y);
        if (md < 180) {
          ctx.strokeStyle = `rgba(75,227,255,${(1 - md / 180) * 0.55})`;
          ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(mouse.x, mouse.y); ctx.stroke();
        }
        ctx.fillStyle = 'rgba(236,232,223,.55)';
        ctx.beginPath(); ctx.arc(a.x, a.y, a.r, 0, 6.2832); ctx.fill();
      }
    }

    const loop = () => { if (!running) return; draw(); frameId = requestAnimationFrame(loop); };
    const start = () => { if (running || reduce || document.hidden) return; running = true; loop(); };
    const stop = () => { running = false; cancelAnimationFrame(frameId); };

    resize();
    let resizeTimer;
    window.addEventListener('resize', () => { clearTimeout(resizeTimer); resizeTimer = setTimeout(resize, 150); });
    document.addEventListener('visibilitychange', () => (document.hidden ? stop() : isVisible && start()));
    let isVisible = true;
    new IntersectionObserver(([e]) => { isVisible = e.isIntersecting; isVisible ? start() : stop(); }).observe(hero);

    hero.addEventListener('pointermove', e => {
      const r = canvas.getBoundingClientRect();
      mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top;
    }, { passive: true });
    hero.addEventListener('pointerleave', () => { mouse.x = mouse.y = -9999; });
  }

  /* glow that follows the pointer across any hero */
  function initGlow() {
    if (reduce || !finePointer) return;
    $$('.hero').forEach(hero => {
      let ticking = false, px = 0, py = 0;
      hero.addEventListener('pointermove', e => {
        const r = hero.getBoundingClientRect();
        px = ((e.clientX - r.left) / r.width) * 100; py = ((e.clientY - r.top) / r.height) * 100;
        if (ticking) return;
        ticking = true;
        requestAnimationFrame(() => {
          hero.style.setProperty('--gx', px.toFixed(1) + '%');
          hero.style.setProperty('--gy', py.toFixed(1) + '%');
          ticking = false;
        });
      }, { passive: true });
    });
  }

  /* ---------- magnetic buttons + 3D tilt -------------------------------- */
  function initPointerFx() {
    if (reduce || !finePointer) return;
    $$('[data-magnetic]').forEach(el => {
      el.addEventListener('pointermove', e => {
        const r = el.getBoundingClientRect();
        el.style.setProperty('--mx', ((e.clientX - (r.left + r.width / 2)) * 0.28).toFixed(1) + 'px');
        el.style.setProperty('--my', ((e.clientY - (r.top + r.height / 2)) * 0.4).toFixed(1) + 'px');
      });
      el.addEventListener('pointerleave', () => { el.style.setProperty('--mx', '0px'); el.style.setProperty('--my', '0px'); });
    });
    $$('[data-tilt]').forEach(el => {
      const plate = $('.plate', el) || el;
      el.addEventListener('pointermove', e => {
        const r = el.getBoundingClientRect();
        const nx = (e.clientX - r.left) / r.width - 0.5;
        const ny = (e.clientY - r.top) / r.height - 0.5;
        plate.style.setProperty('--rx', (ny * -7).toFixed(2) + 'deg');
        plate.style.setProperty('--ry', (nx * 9).toFixed(2) + 'deg');
        plate.style.setProperty('--lx', ((nx + 0.5) * 100).toFixed(1) + '%');
        plate.style.setProperty('--ly', ((ny + 0.5) * 100).toFixed(1) + '%');
      });
      el.addEventListener('pointerleave', () => { plate.style.setProperty('--rx', '0deg'); plate.style.setProperty('--ry', '0deg'); });
    });
    $$('.next').forEach(el => {
      el.addEventListener('pointermove', e => {
        const r = el.getBoundingClientRect();
        el.style.setProperty('--cx', (((e.clientX - r.left) / r.width) * 100).toFixed(1) + '%');
        el.style.setProperty('--cy', (((e.clientY - r.top) / r.height) * 100).toFixed(1) + '%');
      });
    });
  }

  /* ---------- custom cursor (fine pointers only) ------------------------- */
  function initCursor() {
    if (reduce || !finePointer) return;
    const ring = document.createElement('div');
    ring.className = 'cursor';
    ring.setAttribute('aria-hidden', 'true');
    ring.innerHTML = '<span class="cursor__text"></span>';
    document.body.appendChild(ring);
    const label = ring.firstChild;
    let tx = 0, ty = 0, x = 0, y = 0, active = false;

    const tick = () => {
      x += (tx - x) * 0.2; y += (ty - y) * 0.2;
      ring.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0)`;
      if (Math.abs(tx - x) + Math.abs(ty - y) > 0.3) requestAnimationFrame(tick); else active = false;
    };
    window.addEventListener('pointermove', e => {
      if (e.pointerType !== 'mouse') return;
      tx = e.clientX; ty = e.clientY;
      ring.classList.add('is-on');
      if (!active) { active = true; requestAnimationFrame(tick); }
    }, { passive: true });
    document.addEventListener('pointerleave', () => ring.classList.remove('is-on'));
    document.addEventListener('pointerover', e => {
      const cue = e.target.closest('[data-cursor]');
      const hit = e.target.closest('a, button, summary, [role="button"], input, textarea, label');
      ring.classList.toggle('is-label', !!cue);
      ring.classList.toggle('is-link', !cue && !!hit);
      label.textContent = cue ? cue.dataset.cursor : '';
    });
  }

  /* ---------- side menu (drawer) ---------------------------------------- */
  const menu = $('#menu');
  const menuBtn = $('.menu-btn');
  const scrim = $('.drawer-scrim');
  const lockables = () => $$('main, .footer, .skip-link, .nav, .progress');
  const ghost = menu && $('.menu__ghost', menu);
  const menuLinks = menu ? $$('.menu__link', menu) : [];
  let settle = 0;
  const showGhost = (el) => { if (ghost) ghost.textContent = (el && el.dataset.n) || ''; };
  const currentLink = () => menuLinks.find(l => l.getAttribute('aria-current') === 'page') || menuLinks[0];
  function setMenu(open) {
    if (!menu || !menuBtn) return;
    menu.classList.toggle('is-open', open);
    if (scrim) scrim.classList.toggle('is-open', open);
    menuBtn.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('is-locked', open);
    clearTimeout(settle);
    menu.classList.remove('is-drag');
    menu.style.transform = '';
    if (open) {
      showGhost(currentLink());
      settle = setTimeout(() => menu.classList.add('is-settled'), 1100);
    } else menu.classList.remove('is-settled');
    lockables().forEach(el => (open ? el.setAttribute('inert', '') : el.removeAttribute('inert')));
    if (open) setTimeout(() => { const t = currentLink(); t && t.focus({ preventScroll: true }); }, 140);
    else menuBtn.focus({ preventScroll: true });
  }
  if (menu && menuBtn) {
    menuBtn.addEventListener('click', () => setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'));
    $$('[data-menu-close]').forEach(el => el.addEventListener('click', () => setMenu(false)));
    document.addEventListener('keydown', e => {
      if (!menu.classList.contains('is-open')) return;
      if (e.key === 'Escape') { setMenu(false); return; }
      if (e.key === 'Tab') {                                   // keep focus inside the drawer
        const f = $$('a[href], button', menu).filter(x => x.offsetParent !== null);
        if (!f.length) return;
        const first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
    menuLinks.forEach(l => {
      l.addEventListener('mouseenter', () => showGhost(l));
      l.addEventListener('focus', () => showGhost(l));
    });
    $('.menu__list', menu).addEventListener('mouseleave', () => showGhost(currentLink()));
    // swipe toward the edge to close (touch)
    let sx = 0, sy = 0, dx = 0, drag = false, decided = false;
    const sd = () => (document.documentElement.dir === 'rtl' ? -1 : 1);
    menu.addEventListener('pointerdown', e => { if (e.pointerType !== 'touch') return; sx = e.clientX; sy = e.clientY; dx = 0; drag = true; decided = false; });
    menu.addEventListener('pointermove', e => {
      if (!drag) return;
      const mx = e.clientX - sx, my = e.clientY - sy;
      if (!decided && (Math.abs(mx) > 8 || Math.abs(my) > 8)) { decided = true; if (Math.abs(my) > Math.abs(mx)) { drag = false; return; } menu.classList.add('is-drag'); }
      if (!decided) return;
      dx = Math.max(0, mx * sd());
      menu.style.transform = `translateX(${dx * sd()}px)`;
    });
    const end = () => {
      if (!drag) return; drag = false;
      menu.classList.remove('is-drag');
      if (dx > 90) setMenu(false); else menu.style.transform = '';
      dx = 0;
    };
    menu.addEventListener('pointerup', end);
    menu.addEventListener('pointercancel', end);
  }

  /* ---------- services: expandable editorial index ---------------------- */
  const svcx = $('[data-svcx]');
  if (svcx) {
    const rows = $$('.sx', svcx);
    const openRow = (row, scroll) => {
      rows.forEach(r => {
        const on = r === row;
        r.classList.toggle('is-open', on);
        $('.sx__btn', r).setAttribute('aria-expanded', String(on));
      });
      if (scroll) setTimeout(() => {
        const top = row.getBoundingClientRect().top;
        if (top < 90 || top > innerHeight * .55) window.scrollTo({ top: scrollY + top - 90, behavior: reduce ? 'auto' : 'smooth' });
      }, 500);
    };
    rows.forEach(r => {
      const btn = $('.sx__btn', r);
      btn.addEventListener('click', () => {
        if (r.classList.contains('is-open')) { r.classList.remove('is-open'); btn.setAttribute('aria-expanded', 'false'); }
        else openRow(r, true);
      });
      btn.addEventListener('keydown', e => {
        const i = rows.indexOf(r);
        const go = e.key === 'ArrowDown' ? i + 1 : e.key === 'ArrowUp' ? i - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? rows.length - 1 : -1;
        if (go >= 0 && go < rows.length) { e.preventDefault(); $('.sx__btn', rows[go]).focus(); }
      });
      r.addEventListener('pointermove', e => {
        const b = r.getBoundingClientRect();
        r.style.setProperty('--px', (e.clientX - b.left) + 'px');
        r.style.setProperty('--py', (e.clientY - b.top) + 'px');
      });
    });
    const fromHash = () => {
      const row = location.hash && rows.find(r => '#' + r.id === location.hash);
      openRow(row || rows[0], !!row);
    };
    fromHash();
    window.addEventListener('hashchange', fromHash);
  }

  /* ---------- page transitions (curtain) -------------------------------- */
  const curtain = $('.curtain');
  const curtainTitle = $('.curtain__title');
  const curtainCount = $('.curtain__count');

  function leaveTo(href, title) {
    if (!curtain || reduce) { window.location.href = href; return; }
    if (curtainTitle && title) curtainTitle.textContent = title;
    if (curtainCount) curtainCount.textContent = '';
    curtain.style.setProperty('--load', 0);
    curtain.classList.remove('is-out');
    curtain.classList.add('is-in');
    setTimeout(() => { window.location.href = href; }, 620);
  }

  document.addEventListener('click', e => {
    const a = e.target.closest('a[href]');
    if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if ((a.target && a.target !== '_self') || a.hasAttribute('download')) return;
    let url;
    try { url = new URL(a.href, window.location.href); } catch (_) { return; }
    if (url.protocol !== window.location.protocol || url.host !== window.location.host) return;
    if (!/(\.html|\/)$/.test(url.pathname)) return;
    if (url.pathname === window.location.pathname) return;       // same page: let hashes behave natively
    e.preventDefault();
    if (menu && menu.classList.contains('is-open')) setMenu(false);
    const labelEl = a.querySelector('.menu__link > span, .chapter__t, .next__t') || a;
    leaveTo(url.href, (labelEl.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40));
  });

  window.addEventListener('pageshow', e => {
    if (e.persisted && curtain) { curtain.classList.remove('is-in', 'is-out'); }
  });

  /* ---------- entrance sequence ----------------------------------------- */
  function enter() {
    const finish = () => {
      root.classList.remove('is-entering');
      curtain && curtain.classList.remove('is-out');
      window.__pfReady = true;
    };
    const lift = () => {
      if (!curtain || reduce) { finish(); startReveals(); return; }
      curtain.classList.add('is-out');
      setTimeout(startReveals, 260);
      curtain.addEventListener('animationend', finish, { once: true });
      setTimeout(finish, 1500);
    };

    const isHome = /(^|\/)(index\.html)?$/.test(window.location.pathname);
    let seen = false;
    try { seen = sessionStorage.getItem('pf-intro') === '1'; } catch (_) { /* storage blocked */ }

    if (!reduce && curtain && isHome && !seen) {
      try { sessionStorage.setItem('pf-intro', '1'); } catch (_) { /* ignore */ }
      const dur = 1100;
      const t0 = performance.now();
      const step = now => {
        const t = clamp((now - t0) / dur);
        const e = 1 - Math.pow(1 - t, 3);
        curtain.style.setProperty('--load', e.toFixed(3));
        if (curtainCount) curtainCount.textContent = String(Math.round(e * 100)).padStart(3, '0');
        if (t < 1) requestAnimationFrame(step); else setTimeout(lift, 180);
      };
      requestAnimationFrame(step);
    } else {
      if (curtainCount) curtainCount.textContent = '';
      const wait = Promise.race([
        document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve(),
        new Promise(r => setTimeout(r, 450))
      ]);
      wait.then(() => setTimeout(lift, reduce ? 0 : 60));
    }
  }

  /* ---------- skills scroll-spy ----------------------------------------- */
  function initSkillsNav() {
    const links = $$('.skills-nav a');
    if (!links.length) return;
    const map = new Map(links.map(a => [a.getAttribute('href').slice(1), a]));
    const io = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        links.forEach(l => { l.classList.remove('is-active'); l.removeAttribute('aria-current'); });
        const link = map.get(entry.target.id);
        if (link) { link.classList.add('is-active'); link.setAttribute('aria-current', 'true'); }
      });
    }, { rootMargin: '-35% 0px -55% 0px' });
    $$('.skill-cat').forEach(sec => io.observe(sec));
  }

  /* ---------- small utilities ------------------------------------------- */
  function initMisc() {
    $$('[data-year]').forEach(el => { el.textContent = new Date().getFullYear(); });
    $$('img').forEach(img => {
      const mark = () => img.classList.add('is-missing');
      img.addEventListener('error', mark, { once: true });
      if (img.complete && img.naturalWidth === 0 && img.getAttribute('src')) mark();
    });
  }

  /* ---------- boot ------------------------------------------------------- */
  function boot() {
    root.classList.add('is-booted');
    initMisc();
    prepareText();
    initScrub();
    initCamera();
    initField();
    initGlow();
    initPointerFx();
    initCursor();
    initCounters();
    initSkillsNav();
    window.PF = { register, request, clamp, reduce, $, $$, finePointer };
    document.dispatchEvent(new CustomEvent('pf:ready'));
    request();
    enter();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
