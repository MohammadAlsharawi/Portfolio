# Mohammad Alsharawi — Portfolio

Static portfolio in pure HTML, CSS and vanilla JavaScript (no framework, no animation library), deployed on Vercel.
Production: https://mohammad-alsharawi-portfolio.vercel.app

## Structure
- `*.html` — English pages (journey order: Home → About → Experience → Education → Certifications → Skills → Projects → Services → Volunteering → Contact).
- `ar/*.html` — static Arabic (RTL) versions, linked to the English pages with `hreflang`.
- `assets/css/style.css` — design system. `assets/js/` — `main.js` (motion engine), `timeline.js` (timeline camera), `components.js` (contact form, certificate lightbox).
- `sitemap.xml`, `robots.txt`, `404.html`, `vercel.json` — SEO / hosting. `.vercelignore` keeps `tools/` and `docs/` out of production.
- `docs/SEO-AUDIT-REPORT.md` — audit, keyword strategy, Search Console steps, content plan. `docs/article-template.html` — template for future articles.

## Generated pages
The HTML pages, `/ar/` copies, sitemap, robots, 404 and optimised images are produced by:

    pip install pillow
    python tools/build.py        # regenerate everything
    python tools/verify_seo.py   # audit titles, canonicals, hreflang, JSON-LD, links, assets

Edit content in `tools/build.py` (page copy, metadata, `SITE` origin), `tools/data/ar.json` (Arabic strings) and
`tools/data/*.html` (skills and certificate lists), then rebuild. Editing the generated HTML directly also works, but the
next build overwrites it.

## Notes
- Contact form opens the visitor's mail client unless EmailJS ids are filled in at the top of `assets/js/components.js`.
- External resources: Google Fonts (Plus Jakarta Sans, Inter, JetBrains Mono, Noto Sans Arabic) and Font Awesome 6.5.2 (CDN).
