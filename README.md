# Mohammad Alsharawi — Portfolio

Static portfolio built with pure HTML, CSS and vanilla JavaScript. No build step, no framework, no animation library.
Open `index.html` (or serve the folder with any static server).

## Structure
- `*.html` — one page per chapter (journey order: Home → About → Experience → Education → Certifications → Skills → Projects → Services → Volunteering → Contact). Each page links to the next chapter.
- `assets/css/style.css` — design system (tokens, typography, components, timeline, case studies, RTL, reduced-motion).
- `assets/js/main.js` — motion engine: one scroll-driven rAF loop, reveals, hero camera/parallax, neural-field canvas, cursor, magnetic buttons, menu, page curtain.
- `assets/js/timeline.js` — the signature timeline "camera" shared by Experience, Education, Certifications and Volunteering.
- `assets/js/components.js` — contact form and certificate lightbox (native `<dialog>`).
- `assets/js/language.js` — English / Arabic (RTL) switcher; English lives in the HTML, Arabic strings live in this file.

## Editing content
- Timeline items are `<li class="tl__item">` blocks; copy one to add a milestone (sides alternate automatically in CSS order).
- Certificates: add a `.tl__item` with a `[data-lightbox]` button (see `certifications.html`).
- Contact form uses the visitor's mail client unless EmailJS ids are filled in at the top of `components.js`.

## External resources (CDN)
Google Fonts (Instrument Serif, Inter, JetBrains Mono, Noto Sans Arabic) and Font Awesome 6.5.2 (already used before the redesign).
