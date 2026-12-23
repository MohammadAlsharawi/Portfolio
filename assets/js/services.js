/* ==========================================================================
   Services — "one connected route".
   A spine runs through the six services. As the reader scrolls it fills with
   signal colour, each service node lights up when the route reaches it, and
   each card enters from its own side of the spine.
   Only transform / opacity are driven; reads are batched before writes.
   ========================================================================== */
(() => {
  'use strict';

  function init() {
    const { register, clamp, reduce, $, $$ } = window.PF;
    const route = $('[data-route]');
    if (!route) return;
    const items = $$('.rt', route);
    const nodes = items.map(it => $('.rt__node', it));
    if (!items.length) return;

    // The spine runs from the first node's centre to the last node's centre.
    const layout = () => {
      const r = route.getBoundingClientRect();
      const a = nodes[0].getBoundingClientRect();
      const z = nodes[nodes.length - 1].getBoundingClientRect();
      const top = a.top - r.top + a.height / 2;
      const bottom = z.top - r.top + z.height / 2;
      route.style.setProperty('--s-top', top.toFixed(1) + 'px');
      route.style.setProperty('--s-h', Math.max(0, bottom - top).toFixed(1) + 'px');
    };
    layout();
    if ('ResizeObserver' in window) new ResizeObserver(layout).observe(route);
    window.addEventListener('resize', layout);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);

    if (reduce) {
      items.forEach(it => it.classList.add('is-in', 'is-passed'));
      route.style.setProperty('--rp', 1);
      return;
    }

    // entrance: each card slides in from its own side of the route
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.12 });
    items.forEach(it => io.observe(it));

    let active = -1;
    const update = (el, vh) => {
      const line = vh * 0.55;                          // the "camera" reading line
      const boxes = nodes.map(n => n.getBoundingClientRect());
      const first = boxes[0], last = boxes[boxes.length - 1];
      const y0 = first.top + first.height / 2;
      const y1 = last.top + last.height / 2;
      const p = clamp((line - y0) / Math.max(1, y1 - y0));
      route.style.setProperty('--rp', p.toFixed(4));
      let cur = -1;
      boxes.forEach((r, i) => {
        const passed = r.top + r.height / 2 < line + 2;
        if (passed) cur = i;
        items[i].classList.toggle('is-passed', passed);
      });
      if (cur !== active) {
        if (active > -1) items[active].classList.remove('is-active');
        if (cur > -1) items[cur].classList.add('is-active');
        active = cur;
      }
    };
    register(route, update);
  }

  if (window.PF) init();
  else document.addEventListener('pf:ready', init, { once: true });
})();
