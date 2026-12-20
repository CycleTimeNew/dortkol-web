#!/usr/bin/env python3
"""Builds dortkol.app: one page per language that presents the four apps.

  hub.json      brand, site URL and the two hub sentences per language
  content.json  snapshot of the app sites' own text (made by collect.py)
  sitebase.py   languages and the country routing tables (same as the app sites)

Also builds the blog (blog.py, posts/) with sitemap.xml and robots.txt.

Run: python3 build.py   (after collect.py when an app site's text or screens change)
"""
import json, os
from sitebase import LANGS, RTL, COUNTRY, TZ, DEFAULT, esc
import blog

hub = json.load(open("hub.json", encoding="utf-8"))
content = json.load(open("content.json", encoding="utf-8"))
APPS = content["apps"]
SITE_URL = hub["site_url"].rstrip("/")
W, H = 430, 860


def url_for(lang, from_lang):
    up = "" if from_lang == DEFAULT else "../"
    return up + ("index.html" if lang == DEFAULT else f"{lang}/index.html")


def screen(app, lang):
    have = app["screen_locales"]
    for cand in (lang, lang.split("-")[0], "en", have[0]):
        if cand in have:
            return cand


def page(lang):
    a = "" if lang == DEFAULT else "../"
    apps_word, lead = hub["text"][lang]
    T = content["text"][lang]
    ui = T["ui"]
    brand = hub["brand"]
    arrow = "‹" if lang in RTL else "›"
    N = len(APPS)
    icon = lambda app: f'{a}assets/apps/{app["key"]}/icon.png'
    shot = lambda app: f'{a}assets/apps/{app["key"]}/{screen(app, lang)}.webp'
    site = lambda app: app["url"] + "/" + ("" if lang == DEFAULT else lang + "/")
    host = lambda app: app["url"].split("//")[1]

    alternates = "".join(
        f'<link rel="alternate" hreflang="{l}" href="{SITE_URL}/{"" if l == DEFAULT else l + "/"}">\n'
        for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/">\n'
    canonical = f'{SITE_URL}/{"" if lang == DEFAULT else lang + "/"}'
    names = ", ".join(app["name"] for app in APPS)

    hero_icons = "".join(
        f'<a href="#{app["key"]}" class="hub-app"><img src="{icon(app)}" width="88" height="88" alt="">'
        f'<span>{esc(app["name"])}</span></a>' for app in APPS)
    steps = "".join(
        f'<li class="chapter feature{" is-active" if i == 0 else ""}" data-step="{i}" id="{app["key"]}">'
        f'<div class="step-card"><span class="step-num" aria-hidden="true">{i + 1:02d}<i>/{N:02d}</i></span>'
        f'<img class="chapter-icon" src="{icon(app)}" width="56" height="56" alt="">'
        f'<h3>{esc(app["name"])}</h3><p class="chapter-lead">{esc(T[app["key"]]["lead"])}</p>'
        f'<p>{esc(T[app["key"]]["about"])}</p>'
        f'<a href="{site(app)}" class="text-link">{host(app)} {arrow}</a></div>'
        f'<img class="chapter-shot" src="{shot(app)}" width="{W}" height="{H}" loading="lazy" alt="{esc(app["name"])}"></li>'
        for i, app in enumerate(APPS))
    story_imgs = "".join(
        f'<img class="story-shot" data-shot="{i}" src="{shot(app)}" width="{W}" height="{H}" alt="" style="--i:{i}">'
        for i, app in enumerate(APPS))
    dots = "".join(f'<i class="{"is-on" if i == 0 else ""}"></i>' for i in range(N))
    cards = "".join(
        f'<article class="card hub-card" data-reveal><img src="{icon(app)}" width="64" height="64" alt="" loading="lazy">'
        f'<h3>{esc(app["name"])}</h3><p>{esc(T[app["key"]]["lead"])}</p>'
        f'<div class="hub-links"><a href="{site(app)}" class="pill pill-sm">{host(app)}</a>'
        f'<a href="{app["ios"]}" class="text-link" aria-label="{esc(ui["ios_aria"])} — {esc(app["name"])}">App Store {arrow}</a></div></article>'
        for app in APPS)
    langs_opts = "".join(
        f'<option value="{url_for(l, lang)}" data-lang="{l}"{" selected" if l == lang else ""}>{esc(n)}</option>'
        for l, n in LANGS.items())

    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{"rtl" if lang in RTL else "ltr"}">
<head>
<meta charset="UTF-8">
<script>document.documentElement.className+=" js"+(matchMedia("(prefers-reduced-motion: reduce)").matches?"":" motion");</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(brand)} — {esc(names)}</title>
<meta name="description" content="{esc(lead)} {esc(names)}.">
<meta property="og:title" content="{esc(brand)}">
<meta property="og:description" content="{esc(lead)}">
<meta property="og:locale" content="{lang.replace("-", "_")}">
<meta property="og:url" content="{canonical}">
<link rel="canonical" href="{canonical}">
{alternates}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{a}styles.css">
<link rel="icon" type="image/svg+xml" href="{a}assets/favicon.svg">
{'<script src="lang.js"></script>' if lang == DEFAULT else ""}
</head>
<body>
<div class="scroll-progress" aria-hidden="true"><span id="scrollBar"></span></div>

<nav class="global-nav" aria-label="{esc(ui["nav_label"])}">
  <div class="gn-inner">
    <a href="#top" class="gn-brand">{esc(brand)}</a>
    {"".join(f'<a href="#{app["key"]}">{esc(app["name"])}</a>' for app in APPS)}{f'<a href="blog/">{esc(blog.ui(lang)["blog"])}</a>' if lang in BLOG_LANGS else ""}
  </div>
</nav>

<div class="sub-nav">
  <div class="sn-inner">
    <a href="#top" class="sn-title">{esc(brand)}</a>
    <a href="#apps" class="pill pill-sm">{esc(apps_word)}</a>
  </div>
</div>

<main id="top">

<section class="tile tile-light hero hub-hero" id="hero">
  <div class="hero-copy">
  <h1>{esc(brand)}</h1>
  <p class="lead">{esc(lead)}</p>
  <div class="hub-apps">{hero_icons}</div>
  </div>
</section>

<section class="tile tile-dark story" id="story">
  <div class="story-body">
    <div class="story-stage" aria-hidden="true">
      <div class="glow"></div>
      <div class="phone" style="aspect-ratio:{W}/{H}"><div class="reel">{story_imgs}</div></div>
      <div class="story-dots">{dots}</div>
    </div>
    <ol class="story-steps">{steps}</ol>
  </div>
</section>

<section class="tile tile-parchment" id="apps">
  <h2 data-reveal>{esc(apps_word)}</h2>
  <p class="tagline center">{esc(lead)}</p>
  <div class="card-grid">{cards}</div>
</section>

</main>

<footer class="footer">
  <div class="footer-inner">
    <div class="footer-bottom">
      <p class="copyright">Copyright © <span id="year"></span> {esc(brand)}. {esc(ui["rights"])}</p>
      <label class="lang-select"><span class="sr-only">{esc(ui["language"])}</span>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.5" d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Zm0 0c2.5 2.4 3.8 5.4 3.8 9s-1.3 6.6-3.8 9m0-18C9.5 5.4 8.2 8.4 8.2 12s1.3 6.6 3.8 9M3.5 9h17M3.5 15h17"/></svg>
        <select id="langSelect" aria-label="{esc(ui["language"])}">{langs_opts}</select>
      </label>
    </div>
  </div>
</footer>

<script src="{a}script.js"></script>
</body>
</html>
"""


BLOG_LANGS = set()


def main():
    global BLOG_LANGS
    BLOG_LANGS = blog.langs(LANGS)
    for lang in LANGS:
        out = "index.html" if lang == DEFAULT else f"{lang}/index.html"
        if lang != DEFAULT:
            os.makedirs(lang, exist_ok=True)
        open(out, "w", encoding="utf-8").write(page(lang))
    built = list(LANGS)
    for src, dst in (("partials/lang.js", "lang.js"), ("partials/middleware.js", "middleware.js")):
        js = open(src, encoding="utf-8").read()
        js = js.replace("__LANGS__", json.dumps(built)).replace("__COUNTRY__", json.dumps(COUNTRY, separators=(",", ":")))
        js = js.replace("__TZ__", json.dumps(TZ, separators=(",", ":")))
        open(dst, "w", encoding="utf-8").write(js)
    print(f"built {len(built)} languages")
    blog.build({
        "brand": hub["brand"], "name": hub["brand"], "owner": hub["brand"], "site_url": SITE_URL,
        "default": DEFAULT, "langs": LANGS, "rtl": RTL, "favicon": "assets/favicon.svg",
        "cta": {l: hub["text"][l][0] for l in LANGS}, "cta_anchor": "apps",
        "nav_label": {l: content["text"][l]["ui"]["nav_label"] for l in LANGS},
    }, built)


if __name__ == "__main__":
    main()
