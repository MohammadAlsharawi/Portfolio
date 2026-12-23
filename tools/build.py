# -*- coding: utf-8 -*-
"""Run:  python tools/build.py   (needs Pillow)
Generates the portfolio's static HTML pages (English + /ar/), sitemap.xml, robots.txt, 404.html and
the optimised image variants. Generates the portfolio's static HTML pages from shared partials + the
site's real content (skills parsed from the previous skills.html, certificates
from the previous certifications.html, text from the previous pages)."""
import html, json, re, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "tools" / "data"   # source snapshots of the skills + certificate lists
esc = html.escape
KEYS = set()


def L(key):
    KEYS.add(key)
    return f'data-lang="{key}"'


def dims(rel):
    try:
        with Image.open(ROOT / rel) as im:
            return im.size
    except Exception:
        return (1100, 800)


# --------------------------------------------------------------------------
# site map — journey order
# --------------------------------------------------------------------------
JOURNEY = [
    ("index", "nav-home", "Home"),
    ("about", "nav-about", "About"),
    ("experience", "nav-experience", "Experience"),
    ("education", "nav-education", "Education"),
    ("certifications", "nav-certifications", "Certifications"),
    ("skills", "nav-skills", "Skills"),
    ("projects", "nav-projects", "Projects"),
    ("services", "nav-services", "Services"),
    ("volunteers", "nav-Volunteering", "Volunteering"),
    ("contact", "nav-contact", "Contact"),
]
NAME = "Mohammad Ahmad Alsharawi"
EMAIL = "eng.mohammadalsharawi@gmail.com"
WA = "https://wa.me/963939795817"
GH = "https://github.com/MohammadAlsharawi"
GL = "https://gitlab.com/MohammedAlsharawi"
LI = "https://www.linkedin.com/in/mohammad-alsharawi?utm_source=share&utm_campaign=share_via&utm_content=profile&utm_medium=ios_app"

FONTS = ("https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500..800&family=Inter:wght@400..700"
         "&family=JetBrains+Mono:wght@400;500&family=Noto+Sans+Arabic:wght@400;500;600;700;800&display=swap")
FA = ("https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css")
FA_SRI = "sha512-SnH5WK+bZxgPHs44uWIX+LLJAJ9/2PkPKZ5QiAj6Ta86w+fsb2TkcmfRyVX3pBnMFcV7oQPJkl9QevSCWr3W6A=="
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%2307090c'/%3E"
           "%3Ctext x='32' y='43' font-family='Arial,Helvetica,sans-serif' font-weight='700' font-size='28' text-anchor='middle' fill='%234be3ff'%3EMA%3C/text%3E%3C/svg%3E")

BOOT = ("(function(d){var r=d.documentElement;r.classList.add('js');"
        "var m=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;"
        "r.classList.add(m?'no-motion':'is-entering');"
        "setTimeout(function(){if(!window.__pfReady){r.classList.remove('is-entering','js');}},5000);})(document);")


def head(page, title="", desc="", extra=""):
    """Real <head> is composed per language in make_head(); this marks where it goes."""
    return f"<!--HEAD:{page}-->\n"


def nav(active):
    quick = [("about", "nav-about", "About"), ("experience", "nav-experience", "Experience"),
             ("projects", "nav-projects", "Projects"), ("contact", "nav-contact", "Contact")]
    links = "\n".join(
        f'        <a class="nav__link" href="{p}.html"{" aria-current=\"page\"" if p == active else ""} {L(k)}>{e}</a>'
        for p, k, e in quick)
    menu = "\n".join(
        f'        <li><a class="menu__link" style="--i:{i}" data-n="{i + 1:02d}" href="{"index" if p == "index" else p}.html"{" aria-current=\"page\"" if p == active else ""}>'
        f'<small>{i + 1:02d}</small><span class="menu__l" {L(k)}>{e}</span><i class="menu__go" aria-hidden="true">→</i></a></li>'
        for i, (p, k, e) in enumerate(JOURNEY))
    return f"""<body>
  <a class="skip-link" href="#main" {L('skip')}>Skip to content</a>
  <div class="progress" aria-hidden="true"></div>
  <div class="curtain" aria-hidden="true">
    <div class="curtain__label">
      <span class="curtain__count">000</span>
      <span class="curtain__title" {L('brand-name')}>{NAME}</span>
      <span class="curtain__bar"><i></i></span>
    </div>
  </div>

  <header class="nav">
    <div class="wrap nav__inner">
      <a class="brand" href="index.html" aria-label="{NAME} — Home">
        <img class="brand__img" src="assets/images/mohammad-alsharawi-avatar.webp" width="96" height="96" alt="">
        <span class="brand__name" {L('brand-short')}>Mohammad Alsharawi</span>
      </a>
      <nav class="nav__links" aria-label="Primary">
{links}
      </nav>
      <div class="nav__tools">
        <!--LANG-->
        <button class="chip-btn menu-btn" type="button" aria-expanded="false" aria-controls="menu">
          <span class="menu-btn__bars" aria-hidden="true"><i></i><i></i></span>
          <span {L('menu')}>Menu</span>
        </button>
      </div>
    </div>
  </header>

  <div class="drawer-scrim" data-menu-close aria-hidden="true"></div>
  <div class="menu" id="menu" role="dialog" aria-modal="true" aria-labelledby="menu-title">
    <div class="menu__bg" aria-hidden="true"><span class="menu__ghost"></span></div>
    <div class="menu__head">
      <p class="menu__label mono" id="menu-title"><span {L('menu-title')}>Index</span></p>
      <button class="menu__close" type="button" data-menu-close>
        <span class="menu__close-t mono" {L('menu-close')}>Close</span>
        <span class="menu__close-x" aria-hidden="true"><i></i><i></i></span>
      </button>
    </div>
    <nav class="menu__nav" aria-label="Site index">
      <ol class="menu__list">
{menu}
      </ol>
    </nav>
    <div class="menu__foot">
      <span class="mono" {L('menu-foot')}>AI Engineer &amp; Backend Developer</span>
      {socials()}
    </div>
  </div>

  <main id="main" tabindex="-1">
"""


def socials():
    return f"""<div class="socials">
        <a class="social" href="mailto:{EMAIL}" aria-label="Email"><i class="fas fa-envelope" aria-hidden="true"></i></a>
        <a class="social" href="{WA}" target="_blank" rel="noopener" aria-label="WhatsApp"><i class="fab fa-whatsapp" aria-hidden="true"></i></a>
        <a class="social" href="{GH}" target="_blank" rel="noopener" aria-label="GitHub"><i class="fab fa-github" aria-hidden="true"></i></a>
        <a class="social" href="{GL}" target="_blank" rel="noopener" aria-label="GitLab"><i class="fab fa-gitlab" aria-hidden="true"></i></a>
        <a class="social" href="{LI}" target="_blank" rel="noopener" aria-label="LinkedIn"><i class="fab fa-linkedin" aria-hidden="true"></i></a>
      </div>"""


def next_chapter(page):
    i = [p for p, _, _ in JOURNEY].index(page)
    nxt = JOURNEY[(i + 1) % len(JOURNEY)]
    p, k, e = nxt
    return f"""
    <a class="next" href="{p}.html" data-cursor="Go">
      <div class="wrap">
        <span class="eyebrow" {L('next-chapter')}>Next chapter</span>
        <div class="next__row">
          <p class="display display--md next__t" {L(k)}>{e}</p>
          <span class="next__a" aria-hidden="true">→</span>
        </div>
      </div>
    </a>
"""


def footer(scripts=""):
    return f"""  </main>

  <footer class="footer">
    <div class="wrap">
      <div class="footer__mark" aria-hidden="true" {L('footer-mark')}>Alsharawi</div>
      <div class="footer__row">
        <p>&copy; <span data-year>2026</span> <span {L('footer-name')}>{NAME}</span>. <span {L('rights')}>All rights reserved.</span></p>
        {socials()}
      </div>
    </div>
  </footer>

  <button class="to-top" type="button" aria-label="Back to top"><i class="fas fa-arrow-up" aria-hidden="true"></i></button>

  <script src="assets/js/main.js" defer></script>
{scripts}</body>
</html>
"""


TL_SCRIPT = '  <script src="assets/js/timeline.js" defer></script>\n'
COMP_SCRIPT = '  <script src="assets/js/components.js" defer></script>\n'


def hero(num, eyebrow_key, eyebrow, title_html, title_key, sub_key, sub, sub_extra=""):
    return f"""
    <section class="hero hero--page" data-camera>
      <div class="hero__bg" aria-hidden="true"><div class="hero__grid-lines"></div></div>
      <div class="hero__glow" aria-hidden="true"></div>
      <div class="wrap hero__body">
        <span class="eyebrow" data-r>{num} — <span {L(eyebrow_key)}>{eyebrow}</span></span>
        <h1 class="display display--xl hero__name" data-split {L(title_key)}>{title_html}</h1>
        <p class="hero__sub" data-r data-d="350" {L(sub_key)}>{sub}</p>{sub_extra}
      </div>
      <div class="wrap hero__meta">
        <span class="scroll-cue mono"><i></i><span {L('scroll')}>Scroll</span></span>
        <span class="mono hide-sm" {L('brand-name')}>{NAME}</span>
      </div>
    </section>
"""


def hud():
    return '    <div class="tl-hud" aria-hidden="true"><span class="tl-hud__n">01</span><span class="tl-hud__bar"><i></i></span><span class="tl-hud__t"></span></div>\n'


def tl_item(i, label, big, small, kicker, title, body, tags="", media="", title_key=None):
    side = "right" if i % 2 == 0 else "left"
    tk = f" {L(title_key)}" if title_key else ""
    return f"""        <li class="tl__item" data-side="{side}" data-label="{esc(label)}">
          <div class="tl__meta"><span class="tl__big">{big}</span><span class="tl__small">{small}</span></div>
          <span class="tl__node" aria-hidden="true"><i></i></span>
          <article class="tl__card">
{media}            <div class="tl__kicker">{kicker}</div>
            <h3 class="tl__title"{tk}>{title}</h3>
{body}{tags}
          </article>
        </li>
"""


def tag(icon, text, color=None, key=None):
    style = f' style="color:{color}"' if color else ""
    k = f" {L(key)}" if key else ""
    return f'<span class="tag"><i class="{icon}"{style} aria-hidden="true"></i><span{k}>{text}</span></span>'


def timeline(items_html):
    return f"""
    <section class="section section--tl" aria-labelledby="tl-h">
      <h2 class="sr-only" id="tl-h" {L('milestones')}>Milestones</h2>
      <div class="wrap">
        <div class="tl" data-timeline>
          <div class="tl__rail" aria-hidden="true"></div>
          <ol class="tl__list">
{items_html}          </ol>
        </div>
      </div>
    </section>
"""


# ==========================================================================
# PAGES
# ==========================================================================
def build_index():
    certs = parse_certs()
    marquee_items = ["Laravel", "Machine Learning", "Deep Learning", "LLM Applications", "RAG Systems", "Python",
                     "Filament", "MySQL", "REST APIs", "Neural Networks", "Computer Vision", "Docker", "Cybersecurity"]
    group = "".join(f'<span class="marquee__item">{m}</span>' for m in marquee_items)
    expertise = [
        ("highlights-ai", "AI Solutions", "highlights-ai-d", "ML/DL/LLM production systems"),
        ("highlights-laravel", "Laravel Backend", "highlights-laravel-d", "Scalable APIs & dashboards"),
        ("highlights-integration", "Production Integration", "highlights-integration-d", "AI integration in production systems"),
        ("highlights-architecture", "Clean Architecture", "highlights-architecture-d", "Clean architecture and production-readiness"),
        ("highlights-scalable", "Scalable Development", "highlights-scalable-d", "Scalable, intelligent systems that solve real business problems"),
    ]
    exp_html = "\n".join(
        f"""        <div class="expertise__row" data-r>
          <span class="expertise__n">{i + 1:02d}</span>
          <h3 class="expertise__t" {L(k)}>{t}</h3>
          <p class="expertise__d" {L(dk)}>{d}</p>
        </div>""" for i, (k, t, dk, d) in enumerate(expertise))

    chapter_defs = [
        ("about", "nav-about", "About", "about-hero-desc", "AI Engineer and Backend Developer passionate about building intelligent production systems."),
        ("experience", "nav-experience", "Experience", "experience-hero-desc", "Comprehensive experience in AI engineering and backend development with production systems."),
        ("education", "nav-education", "Education", "education-hero-desc", "Academic background in Artificial Intelligence Engineering."),
        ("certifications", "nav-certifications", "Certifications", "certs-hero-desc", "Professional certifications validating my technical expertise."),
        ("skills", "nav-skills", "Skills", "skills-hero-desc", "Comprehensive technical expertise across AI, backend, DevOps, security, and more."),
        ("projects", "nav-projects", "Projects", "projects-hero-desc", "Selected work, presented as engineering case studies."),
        ("services", "nav-services", "Services", "services-hero-desc", "From personal and corporate websites to ERP systems, AI solutions and custom web applications."),
        ("volunteers", "nav-Volunteering", "Volunteering", "vol-hero-desc", "My volunteering journey and leadership experience."),
        ("contact", "nav-contact", "Contact", "contact-hero-desc", "Feel free to contact me anytime."),
    ]
    chapters = "\n".join(
        f"""        <a class="chapter" href="{p}.html" data-r>
          <span class="chapter__n">{i + 2:02d}</span>
          <span class="chapter__t" {L(k)}>{e}</span>
          <span class="chapter__d" {L(dk)}>{d}</span>
          <span class="chapter__a" aria-hidden="true">→</span>
        </a>""" for i, (p, k, e, dk, d) in enumerate(chapter_defs))

    ld = json.dumps({
        "@context": "https://schema.org", "@type": "Person", "name": NAME,
        "jobTitle": "AI Engineer & Backend Developer", "email": EMAIL,
        "sameAs": [GH, GL, LI],
        "knowsAbout": ["Artificial Intelligence", "Machine Learning", "Deep Learning", "LLM applications", "Laravel", "Backend development"],
    }, ensure_ascii=False)

    out = head("index", "Mohammad Alsharawi — AI Engineer & Backend Developer",
               "Portfolio of Mohammad Ahmad Alsharawi: AI Engineer and Backend Developer building intelligent, production-ready systems with Laravel, machine learning, deep learning and LLM applications.",
               f'\n  <script type="application/ld+json">{ld}</script>')
    out += nav("index")
    out += f"""
    <section class="hero" data-camera>
      <div class="hero__bg" aria-hidden="true"><canvas class="hero__field"></canvas><div class="hero__grid-lines"></div></div>
      <div class="hero__glow" aria-hidden="true"></div>
      <div class="wrap hero__body">
        <div class="hero__layout">
          <div>
            <span class="eyebrow" data-r {L('hero-eyebrow')}>Portfolio</span>
            <h1 class="display hero__name" style="font-size:clamp(2.5rem,1rem + 5.2vw,5.9rem)" data-split {L('hero-name')}>Mohammad Ahmad <em>Alsharawi</em></h1>
            <div class="hero__role" data-r data-d="350">
              <strong {L('hero-subtitle')}>AI Engineer &amp; Backend Developer</strong>
              <span class="mono muted" {L('hero-academic')}>Informatics and Communications Engineering - Artificial Intelligence Major</span>
            </div>
            <p class="hero__desc" {L('hero-desc')}>Passionate AI Engineer and Backend Developer specializing in Laravel advanced systems, Machine Learning, Deep Learning, LLM applications. Building intelligent production-ready systems that scale.</p>
            <div class="hero__cta" data-r data-d="500">
              <a href="projects.html" class="btn btn--solid" data-magnetic><i class="fas fa-eye" aria-hidden="true"></i> <span {L('view-projects')}>View Projects</span></a>
              <a href="CV/Mohammad_Ahmed_Alsharawi.pdf" class="btn" download data-magnetic><i class="fas fa-download" aria-hidden="true"></i> <span {L('download-cv')}>Download CV</span></a>
              <a href="contact.html" class="btn" data-magnetic><i class="fas fa-envelope" aria-hidden="true"></i> <span {L('contact-me')}>Contact Me</span></a>
            </div>
          </div>
          <div class="portrait">
            <div class="portrait__frame">{PORTRAIT_HERO}</div>
            <span class="portrait__tag mono"><i></i><span {L('portrait-tag')}>AI · Backend</span></span>
          </div>
        </div>
      </div>
      <div class="wrap hero__meta">
        <span class="scroll-cue mono"><i></i><span {L('scroll')}>Scroll</span></span>
        <span class="mono hide-sm" {L('menu-foot')}>AI Engineer &amp; Backend Developer</span>
      </div>
    </section>

    <div class="marquee" aria-hidden="true">
      <div class="marquee__track"><div class="marquee__group">{group}</div><div class="marquee__group">{group}</div></div>
    </div>

    <section class="section" aria-labelledby="expertise-h">
      <div class="wrap">
        <div class="sec-head">
          <span class="eyebrow" data-r>01 — <span {L('chapter-focus')}>Focus</span></span>
          <h2 class="display display--md" id="expertise-h" data-split {L('core-expertise')}>Core <em>Expertise</em></h2>
        </div>
        <div class="expertise">
{exp_html}
        </div>
      </div>
    </section>

    <section class="section--tight" aria-label="Numbers">
      <div class="wrap">
        <div class="stats">
          <div class="stat" data-r><div class="stat__n"><span data-count="{len(certs)}">{len(certs)}</span></div><p class="stat__l" {L('stat-certs')}>Certifications</p></div>
          <div class="stat" data-r data-d="100"><div class="stat__n"><span data-count="5">5</span></div><p class="stat__l" {L('stat-projects')}>Featured projects</p></div>
          <div class="stat" data-r data-d="200"><div class="stat__n"><span data-count="4">4</span></div><p class="stat__l" {L('stat-roles')}>Professional roles</p></div>
          <div class="stat" data-r data-d="300"><div class="stat__n"><span data-count="87">87</span><sup>%</sup></div><p class="stat__l" {L('stat-degree')}>Progress to graduation</p></div>
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="chapters-h">
      <div class="wrap">
        <div class="sec-head">
          <span class="eyebrow" data-r>02 — <span {L('chapter-journey')}>The journey</span></span>
          <h2 class="display display--md" id="chapters-h" data-split {L('explore')}>Explore the <em>portfolio</em></h2>
        </div>
        <div class="chapters">
{chapters}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap closing">
        <span class="eyebrow eyebrow--plain" data-r {L('closing-eyebrow')}>Have a system in mind?</span>
        <h2 class="display" data-split {L('closing-title')}>Let&rsquo;s build something <em>intelligent</em></h2>
        <a class="btn btn--solid btn--big" href="contact.html" data-magnetic><span {L('start-project')}>Start Your Project</span> <span class="arrow" aria-hidden="true">→</span></a>
      </div>
    </section>
"""
    out += footer()
    emit("index", out)


def build_about():
    out = head("about", "About — Mohammad Alsharawi",
               "About Mohammad Ahmad Alsharawi — fifth-year Artificial Intelligence student at Arab International University, AI Engineer and Laravel backend developer fluent in Arabic and English.")
    out += nav("about")
    out += hero("02", "nav-about", "About", "About <em>me</em>", "about-me", "about-hero-desc",
                "AI Engineer and Backend Developer passionate about building intelligent production systems.")
    out += f"""
    <section class="section">
      <div class="wrap about-grid">
        <div class="portrait" data-r="fade">
          <div class="portrait__frame">{PORTRAIT_ABOUT}</div>
          <span class="portrait__tag mono"><i></i><span {L('portrait-tag')}>AI · Backend</span></span>
        </div>
        <div>
          <span class="eyebrow" data-r {L('who-i-am')}>Who I Am</span>
          <p class="manifesto" style="margin-block:1.6rem 2rem" data-scrub {L('who-i-am-desc')}><strong>{NAME}</strong>, fifth-year student at Arab International University (AIU) majoring in Artificial Intelligence. Expected graduation: July 2027.</p>
          <p class="lede muted" data-r {L('about-specialization')}>Fluent in Arabic and English. Main specialization: AI Engineer &amp; Backend Developer (Laravel).</p>
          <p class="muted" style="margin-top:1.4rem;max-width:62ch" data-r {L('about-work')}>I build backend systems with Laravel and PHP — REST APIs, MySQL databases and Filament admin dashboards — and apply machine learning, deep learning and LLM techniques to real products. My work includes ERP systems, a platform for an educational non-profit and a website for a UK security company.</p>
          <p style="margin-top:1.2rem;display:flex;flex-wrap:wrap;gap:.6rem 1.6rem" data-r>
            <a class="link-line" href="projects.html" {L('link-projects')}>See the projects</a>
            <a class="link-line" href="skills.html" {L('link-skills')}>Browse the tech stack</a>
            <a class="link-line" href="experience.html" {L('link-experience')}>Read the experience</a>
          </p>
        </div>
      </div>
    </section>

    <section class="section--tight">
      <div class="wrap about-grid">
        <div class="sec-head" style="margin:0">
          <span class="eyebrow" data-r>01 — <span {L('my-focus')}>My Focus</span></span>
          <h2 class="display display--md" data-split {L('my-focus')}>My <em>Focus</em></h2>
        </div>
        <ul class="focus-list">
          <li data-r><small>01</small><span {L('focus-ai')}>Artificial Intelligence &amp; Machine Learning</span></li>
          <li data-r data-d="80"><small>02</small><span {L('focus-dl')}>Deep Learning &amp; LLM Applications</span></li>
          <li data-r data-d="160"><small>03</small><span {L('focus-backend')}>Backend Development &amp; Laravel Advanced Systems</span></li>
          <li data-r data-d="240"><small>04</small><span {L('focus-integration')}>AI Integration in Production Systems</span></li>
        </ul>
      </div>
    </section>

    <section class="section">
      <div class="wrap about-grid">
        <div class="sec-head" style="margin:0">
          <span class="eyebrow" data-r>02 — <span {L('professional-goal')}>Professional Goal</span></span>
          <h2 class="display display--md" data-split {L('professional-goal')}>Professional <em>Goal</em></h2>
        </div>
        <p class="manifesto" data-scrub {L('goal-desc')}>Building scalable, intelligent systems that solve real business problems. I focus on clean architecture, production-readiness, and seamless AI-backend integration.</p>
      </div>
    </section>

    <section class="section--tight">
      <div class="wrap about-grid">
        <div class="sec-head" style="margin:0">
          <span class="eyebrow" data-r>03 — <span {L('languages')}>Languages</span></span>
          <h2 class="display display--md" data-split {L('languages')}>Languages</h2>
        </div>
        <div class="lang-pair" data-r>
          <div><b {L('lang-ar')}>Arabic</b><span class="muted" {L('lang-native')}>Native</span></div>
          <div><b {L('lang-en')}>English</b><span class="muted" {L('lang-fluent')}>Fluent</span></div>
        </div>
      </div>
    </section>
"""
    out += next_chapter("about") + footer()
    emit("about", out)


def build_experience():
    out = head("experience", "Experience — Mohammad Alsharawi",
               "Professional experience of Mohammad Alsharawi: AI Engineer, Laravel Developer, Laravel Instructor & Mentor and ASP.NET Developer & Project Manager.")
    out += nav("experience")
    out += hero("03", "nav-experience", "Experience", "Professional <em>experience</em>", "my-experience", "experience-hero-desc",
                "Comprehensive experience in AI engineering and backend development with production systems.")
    out += hud()
    live = '<span class="pill pill--live" data-lang="experience-now">Present</span>'
    roles = [
        dict(label="AI Engineer", big="2025", small="2025 – Present", kicker=f'<span data-lang="role-label">Role</span>{live}',
             title="AI Engineer", title_key="ai-engineer",
             body='            <p class="tl__text" data-lang="exp-ai-d">Developing intelligent systems with ML, DL, LLM integration, RAG systems, neural networks, and production AI deployments.</p>\n',
             tags=[("fas fa-brain", "Machine Learning", "#ff6b6b", "machine-learning"), ("fas fa-layer-group", "Deep Learning", "#4ecdc4", "deep-learning"), ("fas fa-robot", "LLM", "#45b7d1", "llm")]),
        dict(label="Laravel Developer", big="2024", small="2024 – Present", kicker=f'<span data-lang="role-label">Role</span>{live}',
             title="Laravel Developer", title_key="laravel-dev",
             body='            <p class="tl__text" data-lang="exp-laravel-d">Scalable backend systems, APIs, database optimization, production architectures.</p>\n',
             tags=[("fab fa-laravel", "Laravel", "#ff2d20", "laravel"), ("fas fa-database", "MySQL", None, "mysql"), ("fas fa-plug", "REST APIs", None, "rest-apis")]),
        dict(label="Laravel Instructor & mentor", big="2025", small="2025 – 2026", kicker='<span data-lang="role-label">Role</span>',
             title="Laravel Instructor &amp; mentor", title_key="exp-instructor",
             body='            <p class="tl__text">Aqavia company</p>\n            <p class="tl__text">Albuquerque, NM 87110, US</p>\n',
             tags=[("fab fa-laravel", "Laravel", "#ff2d20", "laravel"), ("fas fa-database", "MySQL", None, "mysql"), ("fas fa-plug", "REST APIs", None, "rest-apis")]),
        dict(label="ASP.NET Developer & Project Manager", big="2022", small="2022 – 2023", kicker='<span data-lang="role-label">Role</span>',
             title="ASP.NET Developer &amp; Project Manager", title_key="aspdotnet-dev",
             body='            <p class="tl__text" data-lang="exp-asp-d">Project management, .NET backend, database integration, team coordination.</p>\n',
             tags=[("fab fa-dotnet", "ASP.NET", "#8b6cf0", None), ("fas fa-code", "C#", None, "csharp"), ("fas fa-server", "SQL Server", None, None)]),
    ]
    for r in roles:
        KEYS.update(re.findall(r'data-lang="([^"]+)"', r["kicker"] + r["body"]))
    items = ""
    for i, r in enumerate(roles):
        tags = '            <div class="tl__tags">' + "".join(tag(*t) for t in r["tags"]) + "</div>\n"
        items += tl_item(i, r["label"], r["big"], r["small"], r["kicker"], r["title"], r["body"], tags, "", r["title_key"])
    out += timeline(items)
    out += next_chapter("experience") + footer(TL_SCRIPT)
    emit("experience", out)


def build_education():
    out = head("education", "Education — Mohammad Alsharawi",
               "Education of Mohammad Alsharawi: Informatics and Communications Engineering, Artificial Intelligence major, Arab International University (AIU) — expected graduation July 2027.")
    out += nav("education")
    out += hero("04", "nav-education", "Education", "Academic <em>background</em>", "my-education", "education-hero-desc",
                "Academic background in Artificial Intelligence Engineering.")
    out += hud()
    out += f"""
    <section class="section--tight">
      <div class="wrap about-grid">
        <div class="ring" data-r="fade" style="--v:87">
          <svg class="ring__svg" viewBox="0 0 120 120" role="img" aria-label="Progress to graduation: about 87 percent">
            <circle class="ring__track" cx="60" cy="60" r="54"/>
            <circle class="ring__bar" cx="60" cy="60" r="54" pathLength="100"/>
            <text class="ring__num" x="60" y="74">~<tspan data-count="87">87</tspan><tspan font-size="22">%</tspan></text>
          </svg>
          <div><p class="mono" style="color:var(--signal)" {L('progress-grad')}>Progress to Graduation</p><p class="muted" {L('progress-sub')}>Academic journey completion</p></div>
        </div>
        <div>
          <span class="eyebrow" data-r {L('aiu-short')}>Arab International University</span>
          <h2 class="display display--md" style="margin-block:1.2rem 1.6rem" data-split {L('aiu-university')}>Arab International University (AIU)</h2>
          <p class="lede" data-r {L('edu-faculty')}>Informatics and Communications Engineering</p>
          <p class="lede muted" style="margin-top:.6rem" data-r {L('major-ai')}>Major: Artificial Intelligence</p>
        </div>
      </div>
    </section>
"""
    items = tl_item(0, "Fifth Year", "Year&nbsp;5", '<span data-lang="edu-in-progress">In progress</span>',
                    '<span data-lang="edu-label">Education</span><span class="pill pill--live" data-lang="experience-now">Present</span>',
                    "Arab International University (AIU)",
                    '            <p class="tl__text" data-lang="edu-faculty">Informatics and Communications Engineering</p>\n            <p class="tl__text" data-lang="major-ai">Major: Artificial Intelligence</p>\n            <p class="tl__text" data-lang="fifth-year">Fifth Year</p>\n',
                    "", "", "aiu-university")
    items += tl_item(1, "Expected graduation", "2027", '<span data-lang="edu-expected">Expected</span>',
                     '<span data-lang="edu-label">Education</span>',
                     "Graduation",
                     '            <p class="tl__text" data-lang="grad-2027">Expected Graduation: July 2027</p>\n            <p class="tl__text" data-lang="hero-academic">Informatics and Communications Engineering - Artificial Intelligence Major</p>\n',
                     "", "", "edu-graduation")
    KEYS.update(["edu-in-progress", "edu-label", "experience-now", "edu-faculty", "major-ai", "fifth-year", "grad-2027", "hero-academic", "edu-expected"])
    out += timeline(items)
    out += next_chapter("education") + footer(TL_SCRIPT)
    emit("education", out)


def parse_certs():
    src = (DATA / "certifications.html").read_text(encoding="utf-8")
    block = src[src.index("const certsDataX = ["):src.index("const sortedCertsX")]
    certs = []
    for m in re.finditer(r'\{\s*title:\s*"(.*?)",\s*date:\s*"(.*?)",\s*displayDate:\s*"(.*?)",\s*image:\s*"(.*?)",\s*desc:\s*"(.*?)"\s*\}', block, re.S):
        t, d, dd, img, desc = [x.strip() for x in m.groups()]
        certs.append(dict(title=re.sub(r"\s+", " ", t), date=d, display=dd, image=img, desc=desc))
    certs.sort(key=lambda c: c["date"], reverse=True)     # stable: ties keep source order
    return prepare_cert_images(certs)


def build_certs():
    certs = parse_certs()
    out = head("certifications", "Certifications — Mohammad Alsharawi",
               f"{len(certs)} certifications by Mohammad Alsharawi across artificial intelligence, machine learning, deep learning, cybersecurity, CompTIA A+, software engineering and web development.")
    out += nav("certifications")
    out += hero("05", "nav-certifications", "Certifications", "Proof of <em>practice</em>", "certs-title", "certs-hero-desc",
                "Professional certifications validating my technical expertise.")
    out += hud()
    items, last_year, n = "", None, 0
    for c in certs:
        year = c["date"][:4]
        if year != last_year:
            items += f'        <li class="tl__chapter" aria-hidden="true"><span>{year}</span></li>\n'
            last_year = year
        w, h = dims(c["image"])
        full = esc(c["image"])
        title = esc(c["title"])
        parts = c["display"].split("-")
        big = f"{parts[0]}<em>.</em>{parts[1]}" if len(parts) == 3 else year
        small = year if len(parts) == 3 else '<span data-lang="year-only">Year</span>'
        media = (f'            <button class="tl__media" type="button" data-lightbox data-cursor="View" data-full="{full}" data-w="{w}" data-h="{h}" '
                 f'data-title="{title}" data-date="{esc(c["display"])}" data-desc="{esc(c["desc"])}" aria-label="View certificate: {title}">'
                 f'<img src="{esc(c["thumb"])}" width="{c["tw"]}" height="{c["th"]}" alt="Certificate: {title} ({esc(c["display"])})" loading="lazy" decoding="async"></button>\n')
        body = f'            <p class="tl__text">{esc(c["desc"])}</p>\n'
        kicker = f'<span class="pill" data-lang="cert-label">Certificate</span><span><i class="fas fa-calendar-alt" aria-hidden="true"></i> {esc(c["display"])}</span>'
        items += tl_item(n, c["title"], big, small, kicker, c["title"].replace("&", "&amp;"), body, "", media)
        n += 1
    KEYS.update(["cert-label", "year-only"])
    # items are built with chapters interleaved; alternate sides only over real items (n handled above)
    out += f"""
    <section class="section--tight">
      <div class="wrap"><p class="lede" data-r><span data-count="{len(certs)}">{len(certs)}</span> <span {L('certs-count')}>certificates, newest first — select any to view it in full.</span></p></div>
    </section>
"""
    out += timeline(items)
    out += f"""
    <dialog class="lightbox" id="lightbox" aria-label="Certificate viewer">
      <button class="lightbox__close" type="button" aria-label="Close" onclick="this.closest('dialog').close()"><i class="fas fa-xmark" aria-hidden="true"></i></button>
      <div class="lightbox__grid">
        <div class="lightbox__img"><img src="" alt="" width="1100" height="800"></div>
        <div class="lightbox__info">
          <span class="eyebrow lightbox__count">01 / {len(certs):02d}</span>
          <h2 class="lightbox__title"></h2>
          <p class="mono muted lightbox__date"></p>
          <p class="muted lightbox__desc"></p>
          <div class="lightbox__ctl">
            <button class="chip-btn" type="button" data-lb-prev aria-label="Previous certificate"><i class="fas fa-arrow-left" aria-hidden="true"></i></button>
            <button class="chip-btn" type="button" data-lb-next aria-label="Next certificate"><i class="fas fa-arrow-right" aria-hidden="true"></i></button>
          </div>
        </div>
      </div>
    </dialog>
"""
    out += next_chapter("certifications") + footer(TL_SCRIPT + COMP_SCRIPT)
    emit("certifications", out)


def lum(hexcol):
    h = hexcol.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255


FIX_ICONS = {"fa-brain-circuit": "fa-sliders", "fa-hackerrank": "fa-user-secret"}   # not in Font Awesome Free


def build_skills():
    src = (DATA / "skills.html").read_text(encoding="utf-8")
    cats = re.split(r'<div class="skills-category">', src)[1:]
    parsed = []
    for blk in cats:
        title_key, title = re.search(r'<h2 class="section-title" data-lang="([^"]+)">(.*?)</h2>', blk, re.S).groups()
        cards = re.findall(r'<i class="([^"]+)"[^>]*?color:\s*(#[0-9a-fA-F]{3,6});[^>]*></i>\s*<h3 data-lang="([^"]+)">(.*?)</h3>', blk, re.S)
        parsed.append((title_key, title.strip(), cards))
    total = sum(len(c[2]) for c in parsed)
    out = head("skills", "Skills & Tech Stack — Mohammad Alsharawi",
               "Technical skills of Mohammad Alsharawi across AI/ML, backend systems (Laravel), DevOps, security, cloud integrations and project leadership.")
    out += nav("skills")
    out += hero("06", "nav-skills", "Skills", "Tech <em>stack</em>", "skills-title", "skills-hero-desc",
                "Comprehensive technical expertise across AI, backend, DevOps, security, and more.")
    navlist, sections = "", ""
    for i, (tk, title, cards) in enumerate(parsed):
        sid = f"cat-{i + 1}"
        navlist += f'          <li><a href="#{sid}"><small>{i + 1:02d}</small><span {L(tk)}>{title}</span></a></li>\n'
        grid = ""
        for cls, color, key, name in cards:
            for bad, good in FIX_ICONS.items():
                cls = cls.replace(bad, good)
            cls = re.sub(r"\s+", " ", cls).strip()
            if lum(color) < 0.34:
                color = "#4be3ff"
            grid += f'            <div class="skill" style="--c:{color}"><i class="{cls}" aria-hidden="true"></i><span {L(key)}>{name.strip()}</span></div>\n'
        sections += f"""        <section class="skill-cat" id="{sid}" aria-labelledby="{sid}-h">
          <div class="skill-cat__head"><h2 class="skill-cat__t" id="{sid}-h" {L(tk)}>{title}</h2><span class="skill-cat__c">{len(cards):02d}</span></div>
          <div class="skill-grid" data-stagger>
{grid}          </div>
        </section>
"""
    out += f"""
    <section class="section">
      <div class="wrap skills-layout">
        <aside class="skills-nav" aria-label="Skill categories"><ol>
{navlist}        </ol></aside>
        <div>
{sections}        </div>
      </div>
    </section>
"""
    out += next_chapter("skills") + footer()
    emit("skills", out)


PROJECTS = [
    dict(id="blink", title="Blink Advertising ERP", key="blink", img="assets/images/blink-erp.png", plate="#ffffff", layout="wide", pad="9%",
         desc="End-to-end ERP system built for Blink Advertising to manage bookings and schedules across Flex, Electronic, and Outdoor screens organized into time periods. Includes an interactive street map showing each billboard or screen location with full details and video previews, automated notifications, and four report types for each screen category.",
         roles=["Project Manager"], tech=[], links=[]),
    dict(id="dual", title="Dual-Workspace ERP (Eman Shbeeb Agency &amp; Digital Arts Project)", key="dual", img="assets/images/eman-shbeeb-logo.png", plate="#ffffff", layout="split-l", pad="10%",
         desc="Unified ERP system combining two management environments within a single platform for the same owner to run Eman Shbeeb Agency and the Digital Arts Project (sponsored by the Ministry of Culture), covering finances, employees, volunteers, users, and permissions.",
         roles=["Full-Stack Developer &amp; Project Manager"], tech=[], links=[]),
    dict(id="rifad", title="Rifad", key="rifad", img="assets/images/rifad.jpg", plate="#ffffff", layout="split-r", pad="5%",
         desc="Rifad is a non-governmental, nonprofit educational foundation dedicated to empowering teachers, developing students, and rebuilding the future of education in Syria through innovative programs, expert training, and community-driven initiatives.",
         roles=["Project Management", "Laravel API Development", "Admin Dashboard Development using Filament"], tech=["Laravel", "Filament", "MySQL"],
         links=[("https://www.rifad.org/", "Live", "fas fa-globe"), ("https://github.com/MohammadAlsharawi/Rifad_organization.git", "GitHub", "fab fa-github")]),
    dict(id="ant", title="All New Tech UK", key="ant", img="assets/images/allnewtech.jpg", plate="#000000", layout="center", pad="3%",
         desc="All New Tech is a UK-based security and technology solutions provider specialising in CCTV systems, alarm systems, access control, and smart automation for residential and commercial properties, with a strong focus on reliability, performance, and peace of mind.",
         roles=["Project Management", "Laravel API Development", "Admin Dashboard Development using Filament"], tech=["Laravel", "Filament", "MySQL"],
         links=[("https://www.allnewtech.co.uk/", "Live", "fas fa-globe"), ("https://github.com/MohammadAlsharawi/All-New-Tech-UK.git", "GitHub", "fab fa-github")]),
    dict(id="dae", title="Digital Art Exhibition – Ministry of Culture", key="dae", img="assets/images/DAE.png", plate="#00103a", layout="split-l", pad="0%",
         desc="A platform to promote contemporary digital and interactive arts as a natural extension of traditional visual arts. The platform aims to strengthen the presence of digital arts within the cultural ecosystem, creating a supportive hub for creative freelancers and artists across domains such as Graphic Design, Digital Painting, Calligraphy, Photography, Motion Graphics, and Video Editing. Beyond functioning as a virtual gallery, the website serves as an educational and interactive portal where visitors can discover, explore, and directly register for specialized workshops and lectures hosted through the platform.",
         roles=["Project Manager"], tech=[],
         links=[("https://art-expo.moc.gov.sy/", "Live", "fas fa-globe"), ("https://github.com/MohammadAlsharawi/art-expo", "GitHub", "fab fa-github")]),
]


def build_projects():
    out = head("projects", "Projects — Mohammad Alsharawi",
               "Selected engineering case studies by Mohammad Alsharawi: Blink Advertising ERP, a dual-workspace ERP, Rifad, All New Tech UK and the Digital Art Exhibition for the Ministry of Culture.")
    out += nav("projects")
    out += hero("07", "nav-projects", "Projects", "Selected <em>work</em>", "projects-title", "projects-hero-desc",
                "Selected work, presented as engineering case studies.")
    idx = "\n".join(
        f'          <a href="#{p["id"]}" data-r><span class="mono muted">{i + 1:02d}</span><span class="t">{p["title"]}</span><span class="arrow" aria-hidden="true">↓</span></a>'
        for i, p in enumerate(PROJECTS))
    out += f"""
    <section class="section--tight" aria-label="Project index">
      <div class="wrap"><nav class="index-list" aria-label="Projects">
{idx}
        </nav></div>
    </section>
"""
    for i, p in enumerate(PROJECTS):
        w, h = dims(p["img"])
        roles = "".join(f"<li>{r}</li>" for r in p["roles"])
        tech = ""
        if p["tech"]:
            tech = ('<div><h3 class="case__h" data-lang="tech">Tech</h3><div class="tl__tags" style="margin:0">'
                    + "".join(f'<span class="tag">{t}</span>' for t in p["tech"]) + "</div></div>")
            KEYS.add("tech")
        links = ""
        if p["links"]:
            links = '<div class="case__links">' + "".join(
                f'<a class="btn" href="{u}" target="_blank" rel="noopener noreferrer" data-magnetic><i class="{ic}" aria-hidden="true"></i> <span>{lbl}</span> <span class="arrow" aria-hidden="true">↗</span></a>'
                for u, lbl, ic in p["links"]) + "</div>"
        live = p["links"][0][0] if p["links"] else None
        cue = f' data-cursor="Visit"' if live else ""
        plate = (f'<div class="plate" style="--plate:{p["plate"]};--ar:{w} / {h};--pad:{p["pad"]}">{pic(p["img"], re.sub("&amp;", "&", p["title"]) + " — project logo", 1200, "loading=\"lazy\" decoding=\"async\"")}</div>')
        media = f'<a href="{live}" target="_blank" rel="noopener noreferrer" aria-label="Visit {esc(re.sub("&amp;", "&", p["title"]))}">{plate}</a>' if live else plate
        head_block = (f'<span class="case__n" data-r>{i + 1:02d} / {len(PROJECTS):02d}</span>'
                      f'<h2 class="case__title{" case__title--long" if len(p["title"]) > 34 else ""}" id="{p["id"]}-h" data-split>{p["title"]}</h2>'
                      f'<p class="case__desc" data-r data-lang="{p["key"]}-desc">{p["desc"]}</p>')
        KEYS.add(f'{p["key"]}-desc')
        roles_block = f'<div><h3 class="case__h" data-lang="my-role">My Role</h3><ul class="case__roles">{roles}</ul></div>'
        KEYS.add("my-role")
        body_inner = (f'<div class="case__head">{head_block}</div><div class="case__aside case__cols" data-r>{roles_block}{tech}</div>{links}'
                      if p["layout"] == "wide" else f'{head_block}<div class="case__cols" data-r>{roles_block}{tech}</div>{links}')
        out += f"""
    <article class="case" id="{p['id']}" data-layout="{p['layout']}" aria-labelledby="{p['id']}-h">
      <span class="case__ghost" aria-hidden="true" data-parallax="0.08">{i + 1:02d}</span>
      <div class="wrap case__grid">
        <div class="case__media" data-tilt data-r="fade"{cue}>{media}</div>
        <div class="case__body">{body_inner}</div>
      </div>
    </article>
"""
    out += next_chapter("projects") + footer()
    emit("projects", out)


SVC_CATS = [
    dict(k="svc-web", motif="web", t="Personal & Corporate Websites",
         d="A clear, fast and professional digital presence, from a personal portfolio to a full company website, shaped around your industry and your audience.",
         b=["Personal portfolios and professional websites", "Corporate and business portfolio websites",
            "Company websites and digital presence", "Custom websites tailored to your industry"],
         link=("about.html", "svc-web-link", "See this portfolio as an example")),
    dict(k="svc-app", motif="custom", t="Custom Websites & Web Applications",
         d="Websites and web applications built around your requirements instead of a template: the interface, the logic behind it and the admin tools to run it.",
         b=["Custom web application development", "Custom websites tailored to different industries and business needs",
            "Admin panels and dashboards with Laravel and Filament", "Tailored software solutions based on your business requirements"],
         link=("projects.html", "svc-app-link", "Explore the projects")),
    dict(k="svc-rest", motif="menu", t="Restaurant Digital Menu Systems",
         d="Digital experiences for restaurants and hospitality: menus guests can open from a table, and websites that make a venue easy to find and choose.",
         b=["Interactive digital restaurant menus", "QR-based menu systems", "Restaurant websites",
            "Custom digital experiences for hospitality businesses"], link=None),
    dict(k="svc-erp", motif="erp", t="ERP & Business Management Systems",
         d="Custom systems that bring daily operations into one place, so teams track, approve and report without spreadsheets and manual hand-offs.",
         b=["Custom ERP systems", "Business management applications", "Administrative dashboards",
            "Workflow automation", "Integrated systems for managing business operations"],
         link=("projects.html", "svc-erp-link", "View the ERP case studies")),
    dict(k="svc-ai", motif="ai", t="AI-Powered Applications & Intelligent Solutions",
         d="Practical AI added to real products: models connected to your data and your existing systems, built to remove repetitive work and speed up decisions.",
         b=["AI-powered web applications", "Integration of AI models into existing systems", "Intelligent automation solutions",
            "AI-powered assistants and chatbots", "Custom solutions using Large Language Models (LLMs)",
            "Smart data processing and AI-driven business workflows",
            "RAG-based applications and knowledge retrieval, where applicable"],
         link=("skills.html", "svc-ai-link", "See the AI and machine learning skills")),
    dict(k="svc-api", motif="api", t="Backend Development & REST APIs",
         d="The engine under the product: secure, well-structured backends and APIs that your web and mobile apps can rely on, built on a carefully designed database.",
         b=["Backend systems and REST APIs", "Database architecture and management", "Third-party API integrations",
            "Authentication and scalable architecture"],
         link=("skills.html", "svc-api-link", "See the backend skills")),
]

# Technical "blueprint" diagrams, drawn in SVG (no raster images). Lines trace in when a panel opens.
SVC_ART = {
 "web": '<svg viewBox="0 0 320 220" class="sart" aria-hidden="true"><rect class="d" x="20" y="20" width="280" height="180" rx="10"/><path class="d" d="M20 52h280"/><circle class="f" cx="38" cy="36" r="4"/><circle class="f" cx="54" cy="36" r="4"/><circle class="f" cx="70" cy="36" r="4"/><path class="d" d="M44 84h120M44 104h84M44 124h104"/><rect class="d" x="188" y="76" width="92" height="64" rx="6"/><path class="d" d="M188 128l26-24 20 18 14-10 32 16"/><path class="d e" d="M44 164h56"/></svg>',
 "custom": '<svg viewBox="0 0 320 220" class="sart" aria-hidden="true"><rect class="d" x="20" y="20" width="280" height="180" rx="10"/><path class="d" d="M92 20v180M92 56h208"/><path class="d" d="M36 44h40M36 76h40M36 100h28M36 124h34"/><path class="d e" d="M36 76h40"/><rect class="d" x="108" y="72" width="84" height="48" rx="6"/><rect class="d" x="208" y="72" width="76" height="48" rx="6"/><path class="d" d="M108 148v36M132 164v20M156 156v28M180 140v44M204 170v14"/><path class="d" d="M228 190l8-36 14 22 8-12 18 26"/><path class="d e" d="M240 96l22 20 5-12 13 5z"/></svg>',
 "menu": '<svg viewBox="0 0 320 220" class="sart" aria-hidden="true"><rect class="d" x="104" y="14" width="112" height="192" rx="16"/><path class="d" d="M140 26h40"/><path class="d" d="M124 62h72M124 82h52M124 118h72M124 138h44"/><circle class="d e" cx="190" cy="168" r="12"/><path class="d" d="M20 70h44v44H20zM28 78h12v12H28zM44 94h12v12H44z"/><path class="d" d="M64 92h40" stroke-dasharray="3 5"/><path class="d" d="M256 70c0 14 8 20 8 30v38M272 70v68M288 70c0 14-8 20-8 30v38"/><path class="d" d="M240 150h60"/></svg>',
 "erp": '<svg viewBox="0 0 320 220" class="sart" aria-hidden="true"><rect class="d" x="124" y="82" width="72" height="56" rx="8"/><path class="d e" d="M144 110h32"/><rect class="d" x="24" y="24" width="68" height="44" rx="6"/><rect class="d" x="228" y="24" width="68" height="44" rx="6"/><rect class="d" x="24" y="152" width="68" height="44" rx="6"/><rect class="d" x="228" y="152" width="68" height="44" rx="6"/><path class="d" d="M92 46h18l14 36M228 46h-18l-14 36M92 174h18l14-36M228 174h-18l-14-36"/><path class="d" d="M36 56l12-8 10 4 14-10M240 58v-12M252 58v-20M264 58v-26"/></svg>',
 "ai": '<svg viewBox="0 0 320 220" class="sart" aria-hidden="true"><g class="d"><path d="M40 50L130 30M40 50L130 90M40 110L130 30M40 110L130 90M40 110L130 150M40 170L130 90M40 170L130 150M130 30L220 70M130 90L220 70M130 90L220 130M130 150L220 130M130 150L220 70M220 70L290 110M220 130L290 110"/></g><g class="f"><circle cx="40" cy="50" r="7"/><circle cx="40" cy="110" r="7"/><circle cx="40" cy="170" r="7"/><circle cx="130" cy="30" r="7"/><circle cx="130" cy="90" r="7"/><circle cx="130" cy="150" r="7"/><circle cx="220" cy="70" r="7"/><circle cx="220" cy="130" r="7"/></g><circle class="d e" cx="290" cy="110" r="13"/></svg>',
 "api": '<svg viewBox="0 0 320 220" class="sart" aria-hidden="true"><path class="d" d="M20 32h160v78H20zM20 52h160"/><path class="d e" d="M36 82l14 8-14 8M62 98h28"/><path class="d" d="M100 110v26M100 136h60M160 136V110"/><ellipse class="d" cx="240" cy="48" rx="46" ry="14"/><path class="d" d="M194 48v50c0 8 20 14 46 14s46-6 46-14V48M194 74c0 8 20 14 46 14s46-6 46-14"/><path class="d" d="M240 112v34M240 146h-80"/><rect class="d" x="60" y="156" width="100" height="40" rx="6"/><path class="d" d="M76 176h36M124 176h20"/></svg>',
}

CORE = [
    ("fas fa-robot", "ai-ml-sol", "AI/ML Solutions", "ai-ml-sol-desc", "Custom AI models, ML pipelines, LLM integration for your applications. Machine Learning, Deep Learning, production deployment."),
    ("fab fa-laravel", "laravel-backend", "Laravel Backend", "laravel-backend-desc", "Scalable APIs, authentication, enterprise dashboards with Laravel advanced architecture."),
    ("fas fa-plug", "ai-integration", "AI Integration", "ai-integration-desc", "Seamless AI into existing systems and production environments with clean, scalable architecture."),
    ("fas fa-server", "custom-apis", "Custom APIs", "custom-apis-desc", "RESTful APIs, real-time systems, microservices with high performance and security."),
    ("fas fa-cogs", "system-arch", "System Architecture", "system-arch-desc", "Clean architecture consulting, scalable system design and implementation following best practices."),
    ("fas fa-headset", "tech-consult", "Technical Consulting", "tech-consult-desc", "Expert guidance on AI, backend, system design and optimization strategies."),
]


def build_services():
    out = head("services", "Services — Mohammad Alsharawi",
               "Websites, restaurant menus, ERP systems, AI solutions and custom web applications from Mohammad Alsharawi.")
    out += nav("services")
    out += hero("08", "nav-services", "Services", "Professional <em>services</em>", "services-title", "services-hero-desc",
                "High-quality AI and backend development services for your business.")
    rows = ""
    for i, c in enumerate(SVC_CATS):
        m = c["motif"]
        bl = "\n".join(f'              <li {L(f"{c["k"]}-b{j + 1}")}>{t}</li>' for j, t in enumerate(c["b"]))
        link = ""
        if c["link"]:
            href, lk, lt = c["link"]
            link = f'\n            <a class="sx__link" href="{href}"><span {L(lk)}>{lt}</span> <i class="fas fa-arrow-right" aria-hidden="true"></i></a>'
        rows += f"""
        <li class="sx sx--{m}" id="{m}" style="--i:{i}">
          <h2 class="sx__h">
            <button class="sx__btn" type="button" id="sx-{m}-b" aria-expanded="false" aria-controls="sx-{m}-p">
              <span class="sx__n mono">{i + 1:02d}</span>
              <span class="sx__t" {L(c["k"] + "-t")}>{c["t"]}</span>
              <span class="sx__i" aria-hidden="true"><i></i><i></i></span>
            </button>
          </h2>
          <div class="sx__panel" id="sx-{m}-p" role="region" aria-labelledby="sx-{m}-b">
            <div class="sx__in">
              <div class="sx__txt">
                <p class="sx__d" {L(c["k"] + "-d")}>{c["d"]}</p>
                <ul class="sx__list">
{bl}
                </ul>{link}
              </div>
              <figure class="sx__fig" aria-hidden="true">
                {SVC_ART[m]}
                <figcaption class="mono">{i + 1:02d} / {len(SVC_CATS):02d}</figcaption>
              </figure>
            </div>
          </div>
        </li>"""
    core = "\n".join(
        f"""        <div class="service" data-r>
          <span class="service__n">{i + 1:02d}</span>
          <h3 class="service__t"><i class="{ic}" aria-hidden="true"></i><span {L(k)}>{t}</span></h3>
          <p class="service__d" {L(dk)}>{d}</p>
        </div>""" for i, (ic, k, t, dk, d) in enumerate(CORE))
    out += f"""
    <section class="section svc-intro">
      <div class="wrap">
        <p class="lede" data-r {L('svc-lede')}>From a personal website to a complete business system: I design and build the whole product, the interface, the backend, the data and the intelligence behind it.</p>
      </div>
    </section>
    <section class="svcx" data-svcx aria-label="Services">
      <div class="wrap">
        <ol class="svcx__list">{rows}
        </ol>
      </div>
    </section>
    <section class="section">
      <div class="wrap">
        <h2 class="display display--md" data-r {L('svc-core-title')}>Core engineering capabilities</h2>
        <p class="lede" data-r {L('svc-core-desc')}>The foundation under every service above.</p>
{core}
        <div style="margin-top:clamp(3rem,8vh,5rem);text-align:center" data-r>
          <a class="btn btn--solid btn--big" href="contact.html" data-magnetic><i class="fas fa-rocket" aria-hidden="true"></i> <span {L('start-project')}>Start Your Project</span></a>
        </div>
      </div>
    </section>
"""
    out += next_chapter("services") + footer()
    emit("services", out)


def build_volunteers():
    out = head("volunteers", "Volunteering — Mohammad Alsharawi",
               "Volunteering and leadership experience of Mohammad Alsharawi: Digital Arts Project (Ministry of Culture) and Emirati Marshals.")
    out += nav("volunteers")
    out += hero("09", "nav-Volunteering", "Volunteering", "Giving <em>back</em>", "vol-title", "vol-hero-desc",
                "My volunteering journey and leadership experience.")
    out += hud()
    live = '<span class="pill pill--live" data-lang="experience-now">Present</span>'
    vol = [
        ("Digital Arts Project – Team & Technical Project Manager", "Digital Arts Project – Team &amp; Technical Project Manager", "2026", "Aug 2026 — Present", live,
         '            <p class="tl__text">Damascus, Syria (Sponsored by the Ministry of Culture)</p>\n            <p class="tl__text" data-lang="vol-1-d">Progressed from a volunteer role to leading the software development project, and currently manage the volunteer team, logistics operations, and software team to deliver initiative events and workflows smoothly.</p>\n'),
        ("Emirati Marshals - Team Leader", "Emirati Marshals - Team Leader", "2020", "Nov 2020 — Jun 2022", "",
         '            <p class="tl__text" data-lang="vol-2-d">Promoted to Team Leader where I managed volunteers, organized tasks, coordinated events, and supervised volunteer teams during activities and campaigns.</p>\n'),
        ("Emirati Marshals - Volunteer", "Emirati Marshals - Volunteer", "2019", "Oct 2019 — Nov 2020", "",
         '            <p class="tl__text" data-lang="vol-3-d">Worked as a general volunteer participating in organizing events, helping teams, supporting logistics, and assisting in humanitarian and community activities.</p>\n'),
    ]
    KEYS.update(["vol-1-d", "vol-2-d", "vol-3-d", "experience-now"])
    items = ""
    for i, (label, title, big, small, kick, body) in enumerate(vol):
        items += tl_item(i, label, big, small, f'<span data-lang="vol-label">Volunteering</span>{kick}', title, body)
    KEYS.add("vol-label")
    out += timeline(items)
    out += next_chapter("volunteers") + footer(TL_SCRIPT)
    emit("volunteers", out)


def build_contact():
    out = head("contact", "Contact — Mohammad Alsharawi",
               "Get in touch with Mohammad Alsharawi — email, WhatsApp, GitHub, GitLab or LinkedIn, or send a message through the form.")
    out += nav("contact")
    out += hero("10", "nav-contact", "Contact", "Let&rsquo;s <em>talk</em>", "contact-title", "contact-hero-desc",
                "Feel free to contact me anytime.")
    rows = [
        ("fas fa-envelope", "Email", "contact-email", EMAIL, f"mailto:{EMAIL}", ""),
        ("fab fa-whatsapp", "WhatsApp", None, "+963 939 795 817", WA, ' target="_blank" rel="noopener"'),
        ("fab fa-github", "GitHub", None, "MohammadAlsharawi", GH, ' target="_blank" rel="noopener"'),
        ("fab fa-gitlab", "GitLab", None, "MohammedAlsharawi", GL, ' target="_blank" rel="noopener"'),
        ("fab fa-linkedin", "LinkedIn", None, "mohammad-alsharawi", LI, ' target="_blank" rel="noopener"'),
        ("fas fa-file-arrow-down", "CV", "contact-cv", "Mohammad_Ahmed_Alsharawi.pdf", "CV/Mohammad_Ahmed_Alsharawi.pdf", " download"),
    ]
    rows_html = "\n".join(
        f"""          <a class="contact-row" href="{href}"{attrs} data-r data-d="{i * 70}"><i class="{ic}" aria-hidden="true"></i><span><small>{lbl}</small>{val}</span><span class="arrow" aria-hidden="true">↗</span></a>"""
        for i, (ic, lbl, k, val, href, attrs) in enumerate(rows))
    out += f"""
    <section class="section">
      <div class="wrap contact-grid">
        <div>
          <span class="eyebrow" data-r {L('connect-me')}>Connect With Me</span>
          <h2 class="display display--md" style="margin-top:1.2rem" data-split {L('contact-big')}>Have a project, an idea, or a <em>question?</em></h2>
          <div class="contact-rows">
{rows_html}
          </div>
        </div>
        <form class="form" id="contact-form" novalidate data-r data-error-text="Please fill in your name, a valid email and your message." data-ok-text="Thank you — your message was sent." data-mail-text="Opening your email app…" data-fail-text="The message could not be sent. Please use the email link instead.">
          <h2 class="display display--sm" {L('send-message')}>Send Message</h2>
          <div class="field"><input type="text" id="f-name" name="name" placeholder=" " autocomplete="name" required><label for="f-name" {L('name')}>Your Name</label></div>
          <div class="field"><input type="email" id="f-email" name="email" placeholder=" " autocomplete="email" required><label for="f-email" {L('email')}>Your Email</label></div>
          <div class="field"><input type="text" id="f-subject" name="subject" placeholder=" "><label for="f-subject" {L('subject')}>Subject</label></div>
          <div class="field"><textarea id="f-msg" name="message" rows="5" placeholder=" " required></textarea><label for="f-msg" {L('message')}>Your Message</label></div>
          <button class="btn btn--solid btn--big" type="submit" data-magnetic><i class="fas fa-paper-plane" aria-hidden="true"></i> <span {L('send-message')}>Send Message</span></button>
          <p class="form__status" role="status" aria-live="polite"></p>
        </form>
      </div>
    </section>
"""
    out += next_chapter("contact") + footer(COMP_SCRIPT)
    emit("contact", out)



# ==========================================================================
# SEO LAYER — images, metadata, structured data, Arabic pages, sitemap
# ==========================================================================
import datetime, subprocess

SITE = "https://mohammad-alsharawi-portfolio.vercel.app"      # production origin (no trailing slash)
BRAND = "Mohammad Alsharawi"
IMGDIR = ROOT / "assets" / "images"
OG_REL = "assets/images/mohammad-alsharawi-og.jpg"
PORTRAIT_REL = "assets/images/mohammad-alsharawi-portrait.jpg"
AR = json.loads((DATA / "ar.json").read_text(encoding="utf-8"))
RAW = {}
N_CERTS = 0
NO_AR_INDEX = {"certifications"}          # Arabic copy exists for UX but is noindex (certificate titles are English)


def emit(page, html_):
    RAW[page] = html_


def _save_webp(src, out, maxw, q=82):
    im = Image.open(src)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    im.save(out, "WEBP", quality=q, method=6)
    return im.size


def ensure_webp(rel, maxw):
    """Create <name>.webp next to the source if it is genuinely smaller. Returns the rel path or None."""
    src = ROOT / rel
    out = src.with_suffix(".webp")
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        _save_webp(src, out, maxw)
    if out.stat().st_size >= src.stat().st_size:
        out.unlink()
        return None
    return out.relative_to(ROOT).as_posix()


def pic(rel, alt, maxw=1200, extra=""):
    w, h = dims(rel)
    web = ensure_webp(rel, maxw)
    img = f'<img src="{rel}" width="{w}" height="{h}" alt="{esc(alt)}" {extra}>'
    return f'<picture><source srcset="{web}" type="image/webp">{img}</picture>' if web else img


def slugify(t, n=64):
    t = re.sub(r"[^a-z0-9]+", "-", t.lower().replace("&", " and ").replace("+", " plus ")).strip("-")
    return t[:n].rstrip("-")


def prepare_cert_images(certs):
    """Descriptive file names (ai-training-2026.jpg), plus 720px WebP thumbnails for the cards."""
    thumbs = IMGDIR / "certificates" / "thumbs"
    thumbs.mkdir(parents=True, exist_ok=True)
    used = set()
    for c in certs:
        old = ROOT / c["image"]
        base = f'{slugify(c["title"])}-{c["date"][:4]}'
        name, i = base, 2
        while name in used:
            name, i = f"{base}-{i}", i + 1
        used.add(name)
        new = IMGDIR / "certificates" / f"{name}.jpg"
        if old.exists() and not new.exists():
            old.rename(new)
        c["image"] = new.relative_to(ROOT).as_posix()
        t = thumbs / f"{name}.webp"
        if not t.exists():
            _save_webp(new, t, 720, 80)
        with Image.open(t) as im:
            c["tw"], c["th"] = im.size
        c["thumb"] = t.relative_to(ROOT).as_posix()
    return certs


def prepare_images():
    old = IMGDIR / "profile.jpg"
    if old.exists():
        old.rename(ROOT / PORTRAIT_REL)
    av = IMGDIR / "mohammad-alsharawi-avatar.webp"
    if not av.exists():
        im = Image.open(ROOT / PORTRAIT_REL).convert("RGB").crop((230, 90, 790, 650)).resize((96, 96), Image.LANCZOS)
        im.save(av, "WEBP", quality=82)
    ensure_og()


def ensure_og():
    out = ROOT / OG_REL
    if out.exists():
        return
    from PIL import ImageDraw, ImageFont
    def font(names, size):
        for n in names:
            try:
                return ImageFont.truetype(n, size)
            except OSError:
                continue
        return ImageFont.load_default()
    bold = ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf", "DejaVuSans-Bold.ttf"]
    reg = ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf", "DejaVuSans.ttf"]
    mono = ["C:/Windows/Fonts/consola.ttf", "DejaVuSansMono.ttf"]
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), (7, 9, 12))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 96):
        d.line([(x, 0), (x, H)], fill=(16, 20, 26))
    for y in range(0, H, 96):
        d.line([(0, y), (W, y)], fill=(16, 20, 26))
    port = Image.open(ROOT / PORTRAIT_REL).convert("RGB").crop((190, 90, 830, 730)).resize((420, 420), Image.LANCZOS)
    mask = Image.new("L", (420, 420), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 419, 419), 18, fill=255)
    im.paste(port, (710, 105), mask)
    d.rounded_rectangle((706, 101, 1134, 529), 20, outline=(75, 227, 255), width=2)
    d.text((70, 130), "PORTFOLIO", font=font(mono, 24), fill=(75, 227, 255))
    d.line([(70, 172), (150, 172)], fill=(75, 227, 255), width=2)
    d.text((66, 205), "Mohammad", font=font(bold, 92), fill=(236, 232, 223))
    d.text((66, 305), "Alsharawi", font=font(bold, 92), fill=(75, 227, 255))
    d.text((70, 440), "Laravel Backend Developer", font=font(reg, 34), fill=(236, 232, 223))
    d.text((70, 488), "& AI Engineer", font=font(reg, 34), fill=(150, 160, 171))
    im.save(out, "JPEG", quality=86, optimize=True)


# ---------------- page metadata (honest: only what the portfolio supports) ----------------
def meta(page, lang):
    n = N_CERTS
    M = {
     "en": {
      "index": (f"{BRAND} — Laravel Backend Developer & AI Engineer",
                "Portfolio of Mohammad Alsharawi, a Laravel and PHP backend developer and AI engineer: REST APIs, MySQL, Filament dashboards, ERP systems and machine learning."),
      "about": (f"About {BRAND} — Backend Developer & AI Engineer",
                "Mohammad Alsharawi is a fifth-year Artificial Intelligence student at Arab International University and a Laravel backend developer, fluent in Arabic and English."),
      "experience": (f"Experience: Laravel Developer & AI Engineer | {BRAND}",
                     "Professional experience of Mohammad Alsharawi: AI Engineer, Laravel Developer, Laravel Instructor & Mentor, and ASP.NET Developer & Project Manager."),
      "education": (f"Education: AI Engineering at AIU | {BRAND}",
                    "Mohammad Alsharawi studies Informatics and Communications Engineering (Artificial Intelligence major) at Arab International University, with graduation expected in July 2027."),
      "certifications": (f"{n} Certifications: AI, Cybersecurity, CompTIA A+ | {BRAND}",
                         f"{n} certificates earned by Mohammad Alsharawi in artificial intelligence, machine learning, deep learning, cybersecurity, CompTIA A+, software engineering and web development."),
      "skills": (f"Skills: Laravel, PHP, MySQL, REST APIs & AI/ML | {BRAND}",
                 "Technical skills of Mohammad Alsharawi: Laravel, PHP, MySQL, REST APIs and Filament on the backend, plus machine learning, deep learning, LLMs, Docker, Git and security."),
      "projects": (f"Projects: Laravel ERP Systems & Web Platforms | {BRAND}",
                   "Project case studies by Mohammad Alsharawi: an advertising ERP, a dual-workspace ERP, Rifad, All New Tech UK and the Digital Art Exhibition for the Ministry of Culture."),
      "services": (f"Services: Websites, ERP, AI & Custom Web Apps | {BRAND}",
                   "Services by Mohammad Alsharawi: personal and corporate websites, restaurant QR menus, ERP systems, AI solutions and custom Laravel web applications with REST APIs."),
      "volunteers": (f"Volunteering & Leadership | {BRAND}",
                     "Volunteering and leadership experience of Mohammad Alsharawi, including the Digital Arts Project sponsored by the Ministry of Culture and the Emirati Marshals."),
      "contact": (f"Contact {BRAND} | Laravel Backend & AI Projects",
                  "Contact Mohammad Alsharawi about Laravel backend, API and AI projects by email, WhatsApp, GitHub, GitLab or LinkedIn, or send a message through the form."),
     },
     "ar": {
      "index": ("محمد الشعراوي — مطوّر Laravel Backend ومهندس ذكاء اصطناعي",
                "الموقع الشخصي لمحمد الشعراوي، مطوّر Backend بخبرة في Laravel وPHP وMySQL وواجهات REST API ولوحات Filament، ومهندس ذكاء اصطناعي في التعلم الآلي والتعلم العميق."),
      "about": ("نبذة عن محمد الشعراوي — مطوّر Backend ومهندس ذكاء اصطناعي",
                "محمد الشعراوي طالب في السنة الخامسة اختصاص الذكاء الاصطناعي في الجامعة العربية الدولية ومطوّر Laravel Backend، يتقن العربية والإنجليزية."),
      "experience": ("الخبرة: مطوّر Laravel ومهندس ذكاء اصطناعي | محمد الشعراوي",
                     "الخبرة المهنية لمحمد الشعراوي: مهندس ذكاء اصطناعي، مطوّر Laravel، مدرّب ومرشد Laravel، ومطوّر ASP.NET ومدير مشروع."),
      "education": ("التعليم: هندسة الذكاء الاصطناعي في AIU | محمد الشعراوي",
                    "يدرس محمد الشعراوي هندسة المعلوماتية والاتصالات باختصاص الذكاء الاصطناعي في الجامعة العربية الدولية، والتخرج المتوقع في تموز 2027."),
      "certifications": ("شهادات محمد الشعراوي في الذكاء الاصطناعي والأمن السيبراني",
                         "شهادات محمد الشعراوي في الذكاء الاصطناعي والتعلم الآلي والتعلم العميق والأمن السيبراني وCompTIA A+ وهندسة البرمجيات وتطوير الويب."),
      "skills": ("المهارات: Laravel وPHP وMySQL وREST API والذكاء الاصطناعي | محمد الشعراوي",
                 "المهارات التقنية لمحمد الشعراوي: Laravel وPHP وMySQL وواجهات REST API وFilament في الـ Backend، إضافة إلى التعلم الآلي والتعلم العميق والنماذج اللغوية وDocker وGit والأمن."),
      "projects": ("المشاريع: أنظمة ERP ومنصات ويب بـ Laravel | محمد الشعراوي",
                   "دراسات حالة لمشاريع محمد الشعراوي: نظام ERP لشركة إعلانات، ونظام ERP بمساحتَي عمل، وريفاد، وAll New Tech UK، ومعرض الفنون الرقمية لوزارة الثقافة."),
      "services": ("الخدمات: مواقع وأنظمة ERP وحلول ذكاء اصطناعي | محمد الشعراوي",
                   "خدمات محمد الشعراوي: مواقع شخصية ومواقع شركات، قوائم طعام رقمية وQR للمطاعم، أنظمة ERP، حلول الذكاء الاصطناعي وتطبيقات ويب مخصصة بـ Laravel وواجهات REST API."),
      "volunteers": ("العمل التطوعي والقيادة | محمد الشعراوي",
                     "الخبرة التطوعية والقيادية لمحمد الشعراوي، ومنها مشروع الفنون الرقمية برعاية وزارة الثقافة وفرق Emirati Marshals."),
      "contact": ("تواصل مع محمد الشعراوي | مشاريع Laravel والذكاء الاصطناعي",
                  "تواصل مع محمد الشعراوي بخصوص مشاريع Laravel Backend وواجهات API والذكاء الاصطناعي عبر البريد أو واتساب أو GitHub أو GitLab أو LinkedIn، أو أرسل رسالة من النموذج."),
     },
    }
    return M[lang][page]


def url_for(page, lang):
    if lang == "en":
        return SITE + ("/" if page == "index" else f"/{page}.html")
    return SITE + ("/ar/" if page == "index" else f"/ar/{page}.html")


def has_ar(page):
    return page not in NO_AR_INDEX


def person_node():
    return {
        "@type": "Person", "@id": SITE + "/#person", "name": BRAND,
        "alternateName": ["Mohammad Ahmad Alsharawi", "محمد أحمد الشعراوي", "محمد الشعراوي"],
        "url": SITE + "/", "image": SITE + "/" + PORTRAIT_REL,
        "jobTitle": "Backend Developer & AI Engineer",
        "description": "Laravel and PHP backend developer and AI engineer building REST APIs, MySQL-backed systems, Filament dashboards and machine-learning solutions.",
        "sameAs": [GH, GL, "https://www.linkedin.com/in/mohammad-alsharawi"],
        "knowsAbout": ["Laravel", "PHP", "MySQL", "REST API development", "Filament", "Backend development", "Machine learning",
                       "Deep learning", "LLM applications", "Retrieval-augmented generation", "ASP.NET", "Artificial intelligence"],
        "knowsLanguage": ["ar", "en"],
    }


def jsonld(page, lang):
    title, desc = meta(page, lang)
    url = url_for(page, lang)
    label = {p: (k, e) for p, k, e in JOURNEY}[page][1]
    label = AR.get({p: k for p, k, _ in JOURNEY}[page], label) if lang == "ar" else label
    wp_type = {"about": "ProfilePage", "contact": "ContactPage", "projects": "CollectionPage"}.get(page, "WebPage")
    wp = {"@type": wp_type, "@id": url + "#webpage", "url": url, "name": title, "description": desc,
          "inLanguage": lang, "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#person"},
          "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + "/" + OG_REL, "width": 1200, "height": 630}}
    if wp_type == "ProfilePage":
        wp["mainEntity"] = {"@id": SITE + "/#person"}
    graph = [
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": BRAND + " — Portfolio",
         "inLanguage": ["en", "ar"], "publisher": {"@id": SITE + "/#person"}},
        person_node(), wp,
    ]
    if page != "index":
        home = url_for("index", lang)
        graph.append({"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": AR["nav-home"] if lang == "ar" else "Home", "item": home},
            {"@type": "ListItem", "position": 2, "name": label, "item": url}]})
        wp["breadcrumb"] = {"@id": url + "#breadcrumb"}
    if page == "projects":
        items = []
        for i, pr in enumerate(PROJECTS):
            work = {"@type": "CreativeWork", "name": re.sub("&amp;", "&", pr["title"]),
                    "description": AR.get(pr["key"] + "-desc", pr["desc"]) if lang == "ar" else pr["desc"],
                    "creator": {"@id": SITE + "/#person"}, "inLanguage": lang}
            if pr["links"]:
                work["url"] = pr["links"][0][0]
            items.append({"@type": "ListItem", "position": i + 1, "item": work})
        graph.append({"@type": "ItemList", "@id": url + "#projects", "itemListElement": items})
        wp["mainEntity"] = {"@id": url + "#projects"}
    if page == "services":
        items = []
        for i, c in enumerate(SVC_CATS):
            items.append({"@type": "ListItem", "position": i + 1, "item": {
                "@type": "Service", "name": AR[c["k"] + "-t"] if lang == "ar" else c["t"].replace("&amp;", "&"),
                "description": AR[c["k"] + "-d"] if lang == "ar" else c["d"],
                "url": url + "#" + c["motif"], "serviceType": c["t"],
                "provider": {"@id": SITE + "/#person"}, "inLanguage": lang}})
        for ic, k, t, dk, d in CORE:
            items.append({"@type": "ListItem", "position": len(items) + 1, "item": {
                "@type": "Service", "name": AR[k] if lang == "ar" else t, "description": AR[dk] if lang == "ar" else d,
                "provider": {"@id": SITE + "/#person"}, "inLanguage": lang}})
        graph.append({"@type": "ItemList", "@id": url + "#services", "itemListElement": items})
        wp["mainEntity"] = {"@id": url + "#services"}
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))


def make_head(page, lang):
    title, desc = meta(page, lang)
    url = url_for(page, lang)
    pre = "" if lang == "en" else "../"
    robots = "noindex,follow" if (lang == "ar" and not has_ar(page) and page in NO_AR_INDEX) else "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"
    alts = ""
    if has_ar(page):
        alts = (f'\n  <link rel="alternate" hreflang="en" href="{url_for(page, "en")}">'
                f'\n  <link rel="alternate" hreflang="ar" href="{url_for(page, "ar")}">'
                f'\n  <link rel="alternate" hreflang="x-default" href="{url_for(page, "en")}">')
    og_img = SITE + "/" + OG_REL
    preload = ""
    if page == "index":
        web = ensure_webp(PORTRAIT_REL, 840)
        preload = f'\n  <link rel="preload" as="image" href="{pre}{web}" type="image/webp" fetchpriority="high">'
    locale = "en_US" if lang == "en" else "ar_AR"
    other = "ar_AR" if lang == "en" else "en_US"
    d, t = esc(desc), esc(title)
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{'ltr' if lang == 'en' else 'rtl'}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{t}</title>
  <meta name="description" content="{d}">
  <meta name="robots" content="{robots}">
  <link rel="canonical" href="{url}">{alts}
  <meta name="author" content="{BRAND}">
  <meta name="theme-color" content="#07090c">
  <meta property="og:type" content="{'profile' if page == 'about' else 'website'}">
  <meta property="og:site_name" content="{BRAND}">
  <meta property="og:locale" content="{locale}">
  <meta property="og:locale:alternate" content="{other}">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{t}">
  <meta property="og:description" content="{d}">
  <meta property="og:image" content="{og_img}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{BRAND} — Laravel backend developer and AI engineer">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{t}">
  <meta name="twitter:description" content="{d}">
  <meta name="twitter:image" content="{og_img}">
  <meta name="twitter:image:alt" content="{BRAND} — Laravel backend developer and AI engineer">
  <link rel="icon" href="{FAVICON}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="preconnect" href="https://cdnjs.cloudflare.com" crossorigin>
  <script>{BOOT}</script>{preload}
  <link rel="stylesheet" href="{FONTS}">
  <link rel="stylesheet" href="{pre}assets/css/style.css">
  <link rel="stylesheet" href="{FA}" integrity="{FA_SRI}" crossorigin="anonymous" referrerpolicy="no-referrer" media="print" onload="this.media='all'">
  <noscript><link rel="stylesheet" href="{FA}" integrity="{FA_SRI}" crossorigin="anonymous"></noscript>
  <script type="application/ld+json">{jsonld(page, lang)}</script>
</head>
"""


def arabize(body):
    pat = re.compile(r'<(?P<tag>[a-zA-Z0-9]+)(?P<a1>[^>]*?)\sdata-lang="(?P<key>[^"]+)"(?P<a2>[^>]*)>(?P<body>.*?)</(?P=tag)>', re.S)
    def sub(m):
        k = m.group("key")
        inner = html.escape(AR[k], quote=False) if k in AR else m.group("body")
        return f'<{m.group("tag")}{m.group("a1")}{m.group("a2")}>{inner}</{m.group("tag")}>'
    out = pat.sub(sub, body)
    out = out.replace('data-error-text="Please fill in your name, a valid email and your message."', 'data-error-text="يرجى إدخال اسمك وبريد إلكتروني صحيح ورسالتك."')
    out = out.replace('data-ok-text="Thank you — your message was sent."', 'data-ok-text="شكرًا لك — تم إرسال رسالتك."')
    out = out.replace('data-mail-text="Opening your email app…"', 'data-mail-text="جارٍ فتح تطبيق البريد…"')
    out = out.replace('data-fail-text="The message could not be sent. Please use the email link instead."', 'data-fail-text="تعذّر إرسال الرسالة. يرجى استخدام رابط البريد الإلكتروني."')
    return out


def finalize(page, lang):
    body = re.sub(r"<!--HEAD:\w+-->\n", "", RAW[page])
    if lang == "en":
        body = re.sub(r'\sdata-lang="[^"]*"', "", body)
        link = (f'<a class="chip-btn lang-btn" href="{"ar/" if page == "index" else f"ar/{page}.html"}" hreflang="ar" lang="ar" '
                f'aria-label="العربية — النسخة العربية">AR</a>')
    else:
        body = arabize(body)
        body = re.sub(r'(href|src|data-full|srcset)="(assets|CV)/', r'\1="../\2/', body)
        link = (f'<a class="chip-btn lang-btn" href="{"../" if page == "index" else f"../{page}.html"}" hreflang="en" lang="en" '
                f'aria-label="English version">EN</a>')
    body = body.replace("<!--LANG-->", link)
    return make_head(page, lang) + body


def lastmod(rel):
    f = ROOT / rel
    try:
        dirty = subprocess.run(["git", "status", "--porcelain", "--", rel], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if not dirty:
            d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel], cwd=ROOT, capture_output=True, text=True).stdout.strip()
            if d:
                return d
    except OSError:
        pass
    return datetime.date.today().isoformat()


def write_sitemap():
    rows = []
    for p, _, _ in JOURNEY:
        rel = "index.html" if p == "index" else f"{p}.html"
        lm = lastmod(rel)
        alt = ""
        if has_ar(p):
            alt = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{url_for(p, l)}"/>' for h, l in (("en", "en"), ("ar", "ar"), ("x-default", "en")))
        rows.append((url_for(p, "en"), lm, alt))
        if has_ar(p):
            arel = "ar/index.html" if p == "index" else f"ar/{p}.html"
            rows.append((url_for(p, "ar"), lastmod(arel), alt))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for loc, lm, alt in rows:
        xml.append(f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{lm}</lastmod>{alt}\n  </url>")
    xml.append("</urlset>\n")
    (ROOT / "sitemap.xml").write_text("\n".join(xml), encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")


def build_404():
    body = nav("") + f"""
    <section class="hero hero--page" data-camera>
      <div class="hero__bg" aria-hidden="true"><div class="hero__grid-lines"></div></div>
      <div class="hero__glow" aria-hidden="true"></div>
      <div class="wrap hero__body">
        <span class="eyebrow" data-r>404</span>
        <h1 class="display display--xl hero__name" data-split>Page not <em>found</em></h1>
        <p class="hero__sub" data-r data-d="350">The page you are looking for does not exist or has moved. Try the home page or the main sections below.</p>
        <div class="hero__cta" style="margin-top:2rem" data-r data-d="500">
          <a class="btn btn--solid" href="index.html" data-magnetic>Home</a>
          <a class="btn" href="projects.html" data-magnetic>Projects</a>
          <a class="btn" href="contact.html" data-magnetic>Contact</a>
        </div>
      </div>
    </section>
""" + footer()
    body = re.sub(r'\sdata-lang="[^"]*"', "", body).replace("<!--LANG-->", '<a class="chip-btn lang-btn" href="/ar/" hreflang="ar" lang="ar" aria-label="العربية">AR</a>')
    body = re.sub(r'(href|src)="(?!https?:|mailto:|#|/|data:)([^"]+)"', r'\1="/\2"', body)
    head404 = f"""<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Page not found | {BRAND}</title>
  <meta name="robots" content="noindex,follow">
  <meta name="theme-color" content="#07090c">
  <link rel="icon" href="{FAVICON}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <script>{BOOT}</script>
  <link rel="stylesheet" href="{FONTS}">
  <link rel="stylesheet" href="/assets/css/style.css">
  <link rel="stylesheet" href="{FA}" integrity="{FA_SRI}" crossorigin="anonymous" referrerpolicy="no-referrer" media="print" onload="this.media='all'">
</head>
"""
    (ROOT / "404.html").write_text(head404 + body, encoding="utf-8")


PORTRAIT_HERO = PORTRAIT_ABOUT = ""

if __name__ == "__main__":
    prepare_images()
    N_CERTS = len(parse_certs())
    PORTRAIT_ALT = "Portrait of Mohammad Alsharawi, Laravel backend developer and AI engineer"
    PORTRAIT_HERO = pic(PORTRAIT_REL, PORTRAIT_ALT, 840, 'data-parallax="0.06" fetchpriority="high"')
    PORTRAIT_ABOUT = pic(PORTRAIT_REL, PORTRAIT_ALT, 840, 'data-parallax="0.05" loading="lazy" decoding="async"')
    for fn in (build_index, build_about, build_experience, build_education, build_certs, build_skills,
               build_projects, build_services, build_volunteers, build_contact):
        fn()
    (ROOT / "ar").mkdir(exist_ok=True)
    for p, _, _ in JOURNEY:
        (ROOT / ("index.html" if p == "index" else f"{p}.html")).write_text(finalize(p, "en"), encoding="utf-8")
        (ROOT / "ar" / ("index.html" if p == "index" else f"{p}.html")).write_text(finalize(p, "ar"), encoding="utf-8")
    build_404()
    write_sitemap()
    missing = sorted(k for k in KEYS if k not in AR)
    print("built", len(RAW), "pages x2 languages; keys without Arabic:", missing)
