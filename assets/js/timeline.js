/* ==========================================================================
   Timeline "camera" — signature interaction.
   As the reader scrolls, the camera travels down the rail:
     • the central line draws itself (--tl-p)
     • each milestone gets a focus value --f (0..1) from its distance to the
       viewport's reading line; CSS turns that into scale / depth / opacity
     • the nearest milestone becomes active: node fills, glows and pings
     • passed milestones keep a lit node
   Reads are batched before writes, and only transform/opacity are driven.
   ========================================================================== */
(() => {
  'use strict';

  function init() {
    const { register, clamp, reduce, $, $$ } = window.PF;
    const hud = $('.tl-hud');
    const hudN = hud && $('.tl-hud__n', hud);
    const hudT = hud && $('.tl-hud__t', hud);

    $$('[data-timeline]').forEach(tl => {
      const items = $$('.tl__item', tl);
      if (!items.length) return;

      const total = items.length;
      const pad = n => String(n).padStart(2, '0');
      let activeIndex = -1;
      const lastF = new Array(total).fill(-1);

      if (reduce) {
        items.forEach(it => { it.style.setProperty('--f', 1); it.classList.add('is-passed'); });
        tl.style.setProperty('--tl-p', 1);
        return;
      }

      const readingLine = 0.52;     // fraction of viewport height the camera "looks at"

      const update = (el, vh) => {
        const rect = tl.getBoundingClientRect();
        const cy = vh * readingLine;

        // 1 — read
        const boxes = items.map(it => it.getBoundingClientRect());

        // 2 — write
        const first = boxes[0], last = boxes[total - 1];
        const startY = first.top + first.height / 2;
        const endY = last.top + last.height / 2;
        const p = clamp((cy - startY) / Math.max(1, endY - startY));
        tl.style.setProperty('--tl-p', p.toFixed(4));
        if (hud) hud.style.setProperty('--tl-p', p.toFixed(4));

        let best = -1, bestF = 0;
        boxes.forEach((r, i) => {
          const centre = r.top + r.height / 2;
          const dead = r.height * 0.22;
          const d = Math.max(0, Math.abs(cy - centre) - dead);
          let f = clamp(1 - d / (vh * 0.62));
          f = f * f * (3 - 2 * f);                              // smoothstep
          if (Math.abs(f - lastF[i]) > 0.004) {
            lastF[i] = f;
            items[i].style.setProperty('--f', f.toFixed(3));
          }
          if (f > bestF) { bestF = f; best = i; }
          items[i].classList.toggle('is-passed', centre < cy + 4);
        });

        if (best !== activeIndex && bestF > 0.45) {
          if (activeIndex > -1) items[activeIndex].classList.remove('is-active');
          activeIndex = best;
          items[best].classList.add('is-active');
          if (hud) {
            hudN.textContent = `${pad(best + 1)} / ${pad(total)}`;
            hudT.textContent = items[best].dataset.label || '';
          }
        }

        if (hud) hud.classList.toggle('is-on', rect.top < vh * 0.55 && rect.bottom > vh * 0.45);
      };

      register(tl, update, () => {
        if (hud) hud.classList.remove('is-on');
      });
    });
  }

  if (window.PF) init();
  else document.addEventListener('pf:ready', init, { once: true });
})();
