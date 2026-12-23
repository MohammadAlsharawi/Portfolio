# SEO Audit & Implementation Report — Mohammad Alsharawi portfolio

Production origin used everywhere: `https://mohammad-alsharawi-portfolio.vercel.app`
(confirmed live, HTTP 200, before changes). Nothing below claims the site is verified in Google Search Console, indexed, or ranked — those steps need your Google account (see section 6).

## 1. Audit — what was found before the changes

| Area | Finding | Status |
|---|---|---|
| robots.txt / sitemap.xml | Both returned **404** on production | Fixed |
| Canonical URLs | None | Fixed (absolute, per page) |
| Structured data | Only a minimal `Person` on the home page | Fixed (`@graph` on every page) |
| Social metadata | Relative `og:image` (invalid for crawlers), no Twitter large card, no `og:url` | Fixed |
| Arabic content | Translated **in the browser by JavaScript** → Google never saw Arabic text; Arabic keywords could not rank | Fixed: static `/ar/` pages + hreflang |
| Titles / descriptions | Generic ("Contact | Mohammad Alsharawi"), no role/skill terms | Rewritten per page, EN + AR |
| Headings | "Next chapter" blocks used `<h2>` on every page (noise in the outline) | Now paragraphs; one `<h1>` per page, no skipped levels |
| 404 handling | Default Vercel 404 | Custom `404.html` (`noindex`) |
| Clean URLs / hosting config | No `vercel.json` | Added (security + caching headers) |
| Images | 1 MB PNG logo, 2.4 MB of certificate JPGs, 143 KB portrait for a 42 px avatar; numeric filenames (`7.jpg`) | WebP variants, 96 px avatar, descriptive filenames, width/height on every image |
| Render-blocking | Font Awesome CSS blocked first paint | Loaded non-blocking (`media=print` swap + `<noscript>`) |
| LCP | Hero text/portrait sat at `opacity:0` until a staggered reveal | Portrait + description now paint immediately under the entrance curtain |
| JS rendering | Content is in static HTML (no client rendering) | OK — verified |
| Duplicate content | `/` and `/index.html` both serve the home page | Mitigated by canonical (`/`) |
| `noindex` | None on production | OK; only `404.html` and `/ar/certifications.html` carry it intentionally |

## 2. Keyword & positioning strategy (built only on what the portfolio supports)

Realism first: a personal portfolio on a `vercel.app` subdomain will not outrank established sites for head terms like "Laravel developer". The strategy therefore targets, in order of realism:

**Tier 1 — brand (high chance):** `Mohammad Alsharawi`, `Mohammad Ahmad Alsharawi`, `محمد الشعراوي`, `محمد أحمد الشعراوي` (+ "Laravel", "developer", "portfolio").
**Tier 2 — specific long-tail (realistic with content over time):**
- EN: `Laravel Filament admin dashboard developer`, `Laravel REST API developer`, `Laravel ERP system developer`, `Laravel instructor and mentor`, `Laravel backend developer and AI engineer`, `PHP MySQL backend developer portfolio`.
- AR: `مطور لارافيل` / `مطور Laravel`, `مطور باك اند Laravel`, `مهندس ذكاء اصطناعي ومطور Backend`, `مدرب لارافيل`.
**Tier 3 — competitive head terms (long-term, content-dependent):** `Laravel developer`, `backend developer`, `PHP developer`, `API development`. Not realistic to expect soon; the content plan (section 7) is how to grow toward them.

Where each term lives: home (role + stack), About (profile + supporting facts), Skills (stack), Projects (ERP / Laravel+Filament+MySQL case studies), Services (what is offered), Experience (instructor/mentor role). Terms are used once, naturally, in titles, descriptions, headings and body copy — no stuffing.

**Deliberately not claimed** (not supported by the portfolio): "workshops delivered", client testimonials, awards, employer names beyond what is listed, a physical location, "freelance availability". The only teaching evidence is the *Laravel Instructor & Mentor* role (2025–2026), which is what the pages say. If you do deliver workshops, add a dated page with real details first, then target that keyword.

## 3. What was implemented

- **Per-page** `<title>`, meta description, canonical, `robots` (`index,follow,max-image-preview:large`), Open Graph (+ `og:locale`, image 1200×630 with alt), Twitter `summary_large_image`.
- **hreflang** `en` / `ar` / `x-default` (head + sitemap), reciprocal. `/ar/certifications.html` is `noindex` (its content is English certificate titles — avoiding thin duplicate content) and has no hreflang.
- **JSON-LD** (`@graph`): `WebSite`, `Person` (name variants, `knowsAbout`, `knowsLanguage`, `sameAs` GitHub/GitLab/LinkedIn — no email/phone), page types `WebPage` / `ProfilePage` (About) / `ContactPage` / `CollectionPage` (Projects), `BreadcrumbList` on inner pages, `ItemList` of `CreativeWork` (Projects) and `Service` (Services). No ratings, reviews, prices or credentials were invented. `alumniOf` is intentionally omitted (you have not graduated yet).
- **Arabic**: 9 static pages under `/ar/` (`lang="ar" dir="rtl"`), header/menu/headings/body translated; the EN/AR button is now a real link between counterparts. The old JS translator (`language.js`) was removed (less JS, crawlable content).
- **Internal linking**: chapter links, next-chapter links, contextual links in About, breadcrumbs, project index.
- **Technical**: `robots.txt`, `sitemap.xml` (19 URLs, `lastmod` from git history), `404.html`, `vercel.json` (7-day asset cache + `nosniff`, referrer and permissions headers), `.vercelignore` (keeps `tools/`, `docs/`, README out of production).
- **Images**: descriptive names (`ai-training-2026.jpg`), `<picture>` WebP for portrait and project logos, 720 px WebP thumbnails for certificates (full JPG only loads in the lightbox), alt text on all images.
- **Generator**: `tools/build.py` regenerates all pages, the Arabic copy, sitemap, robots and images; `tools/verify_seo.py` audits the output.

## 4. Preview deployments
Vercel adds `X-Robots-Tag: noindex` to preview deployments by default, and every page's canonical points at the production origin, so previews cannot compete with production. Do not remove that default. Never add a `noindex` rule to `vercel.json` for production.

## 5. Verification performed (local build, 2026-12-23)
- `python tools/verify_seo.py`: **PASS** on all 19 sitemap URLs — title/description lengths, canonical == sitemap URL, `og:url`, absolute `og:image`, one `<h1>`, no heading-level jumps, alt text on every image, JSON-LD parses and contains the Person node, hreflang reciprocity, every internal link/asset exists, `noindex` only where intended, robots.txt references the sitemap.
- Browser sweep (Chrome): 40 page loads (EN+AR, desktop+mobile) — **0 console errors, 0 failed requests, 0 horizontal overflow**; interaction tests (menu, page curtain, lightbox, form validation, EN↔AR navigation) pass.
- Local lab metrics (unthrottled, localhost): LCP ≈ 0.15 s (repeat visit) / 0.8–1.4 s (first visit incl. the 1.1 s intro), CLS ≈ 0.001. Real-world values will be higher — measure on production with PageSpeed Insights.
- **Not yet possible from here:** testing the *production* URLs of the new files (they are not deployed until you push), the Rich Results Test, and Search Console. See section 6.

## 6. Manual actions (need you)
1. **Deploy**: commit and push (Vercel redeploys). Then open `https://mohammad-alsharawi-portfolio.vercel.app/robots.txt`, `/sitemap.xml`, `/ar/`, `/does-not-exist` (should show the custom 404 with status 404).
2. **Validate**: Google Rich Results Test and validator.schema.org on `/`, `/about.html`, `/projects.html`; PageSpeed Insights on `/` (mobile).
3. **Google Search Console** (https://search.google.com/search-console):
   1. *Add property* → **URL prefix** → `https://mohammad-alsharawi-portfolio.vercel.app/` (a "Domain" property needs DNS access, which `vercel.app` does not give you).
   2. Verify with the **HTML tag** method: paste the `<meta name="google-site-verification" content="…">` tag into `make_head()` in `tools/build.py` (next to the `robots` meta), run `python tools/build.py`, push, then click *Verify*. (Or use the HTML-file method: place the downloaded file in the repo root.) Keep it permanently.
   3. *Sitemaps* → submit `sitemap.xml`. Status should become "Success" with 19 discovered URLs.
   4. *URL Inspection* → inspect `/` and `/ar/` (and About, Projects, Services) → **Request indexing**. Check "Page is indexed", the canonical Google chose, and mobile usability.
   5. Monitor: *Pages* (indexing coverage and reasons), *Performance* (queries, clicks, impressions, CTR, average position — filter by country and by `/ar/`), *Enhancements* (Breadcrumbs), *Core Web Vitals* (appears after enough real-user data, weeks).
   6. Indexing can take days to weeks; no ranking is guaranteed.
4. **Domain**: a `vercel.app` subdomain works, but a short custom domain (e.g. your name) is a stronger long-term brand asset. When you add one: set it as primary in Vercel, redirect the old domain to it, change `SITE` in `tools/build.py`, rebuild, add the new property in Search Console and use *Change of address* if you migrate.
5. **Off-site signals** (only real ones): link the portfolio from your GitHub profile/README, LinkedIn "Website" field, GitLab, and any project pages you own (e.g. credit links in the Rifad / All New Tech / art-expo sites if the owners agree).
6. Review and correct the Arabic copy if you want different wording (`tools/data/ar.json`).

## 7. Content plan for topical authority (no fake content added)
Pages that earn long-tail traffic are specific and original. Suggested first articles (write from your real experience; use `docs/article-template.html`, which already carries `BlogPosting` markup):
1. *Building an admin dashboard for a non-profit with Laravel and Filament* (Rifad) — architecture, roles/permissions, lessons.
2. *Designing a booking & scheduling ERP: lessons from an advertising-screens project* (Blink).
3. *A practical Laravel REST API checklist: auth, validation, versioning, errors*.
4. *Laravel + MySQL: indexing and query habits that avoid slow dashboards*.
5. *Adding an LLM/RAG feature to a Laravel application* (bridges your AI + backend profile — a rare combination).
6. *What I teach in a Laravel course (outline)* — only if you publish a real syllabus; it supports the "Laravel instructor" intent.
Each article: unique title/description, one `<h1>`, code samples, link back to relevant project/skills pages, 800+ useful words, published with a real date. Add an `/articles/` index and extend `write_sitemap()` in `tools/build.py`. Arabic versions of the best ones will target the less competitive Arabic searches.

## 8. Known limitations
- The portfolio is a single-author site on a free subdomain; rankings depend on content, links and time, none of which can be forced.
- Arabic pages mix Arabic UI/descriptions with English technical names, project names and certificate titles (intentional).
- Certificate images contain text that is not machine-readable by search engines; their descriptions are on the page.
- `lastmod` in the sitemap comes from git history; keep it honest (only change when content changes).

## 9. Update — Services expansion
`services.html` / `ar/services.html` now present five categories (personal & corporate websites, restaurant digital solutions, ERP & business systems, AI-powered solutions, custom web applications) with anchors (`#web`, `#menu`, `#erp`, `#ai`, `#app`), followed by the six original core capabilities. Titles, descriptions and the `Service` ItemList JSON-LD were updated in English and Arabic. Only the ERP offering is backed by published case studies; restaurant, website and RAG items are described as offered services, not as past projects. Add real examples to `projects` when they exist.
