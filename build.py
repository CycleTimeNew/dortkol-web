#!/usr/bin/env python3
"""Builds dortkol.app: one page per language that presents the four apps.

  hub.json      brand, site URL and the two hub sentences per language
  content.json  snapshot of the app sites' own text (made by collect.py)
  sitebase.py   languages and the country routing tables (same as the app sites)

Run: python3 build.py   (after collect.py when an app site's text or screens change)
"""
import hashlib, json, os
from datetime import date, datetime
from zoneinfo import ZoneInfo
from sitebase import LANGS, RTL, COUNTRY, TZ, DEFAULT, esc
import schema
import blog

hub = json.load(open("hub.json", encoding="utf-8"))
content = json.load(open("content.json", encoding="utf-8"))
APPS = content["apps"]
SITE_URL = hub["site_url"].rstrip("/")
W, H = 430, 860


def url_for(lang, from_lang):
    """Directory URL of a language home, relative to the page that links to it.

    English is / on the root page and ../ from a language directory. Other
    languages keep the trailing slash (/tr/, ../tr/) so the href is never index.html.
    """
    if from_lang == DEFAULT:
        return "/" if lang == DEFAULT else f"{lang}/"
    return "../" if lang == DEFAULT else f"../{lang}/"


def screen(app, lang):
    have = app["screen_locales"]
    for cand in (lang, lang.split("-")[0], "en", have[0]):
        if cand in have:
            return cand


# Google accepts only ISO 639-1 codes in hreflang; Filipino has none, so it is announced as Tagalog (tl).
HREFLANG = {"fil": "tl"}
# og:locale wants language_TERRITORY (Facebook's locale list).
OG_LOCALE = {
    "en": "en_US", "tr": "tr_TR", "de": "de_DE", "fr": "fr_FR", "es": "es_ES", "it": "it_IT", "pt": "pt_PT",
    "nl": "nl_NL", "sv": "sv_SE", "da": "da_DK", "nb": "nb_NO", "fi": "fi_FI", "pl": "pl_PL", "cs": "cs_CZ",
    "sk": "sk_SK", "hu": "hu_HU", "ro": "ro_RO", "bg": "bg_BG", "el": "el_GR", "uk": "uk_UA", "ru": "ru_RU",
    "hr": "hr_HR", "sr": "sr_RS", "sl": "sl_SI", "lt": "lt_LT", "lv": "lv_LV", "et": "et_EE", "ar": "ar_AR",
    "he": "he_IL", "fa": "fa_IR", "ur": "ur_PK", "hi": "hi_IN", "bn": "bn_IN", "ta": "ta_IN", "te": "te_IN",
    "mr": "mr_IN", "th": "th_TH", "vi": "vi_VN", "id": "id_ID", "ms": "ms_MY", "fil": "tl_PH",
    "zh-Hans": "zh_CN", "zh-Hant": "zh_TW", "ja": "ja_JP", "ko": "ko_KR", "kk": "kk_KZ", "az": "az_AZ",
    "uz": "uz_UZ", "sw": "sw_KE",
}
MODIFIED = "__MODIFIED__"


def hl(lang):
    return HREFLANG.get(lang, lang)


TZ_SITE = ZoneInfo("Europe/Istanbul")


class Lastmod:
    """lastmod.json keeps, per URL, a hash of the page and when it last changed (date + ISO time in
    Europe/Istanbul), so the sitemap's lastmod and ProfilePage.dateModified move only when a page
    really changes, not on every build."""
    def __init__(self, path="lastmod.json"):
        self.path = path
        self.data = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}

    def stamp(self, url, text):
        h = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
        if self.data.get(url, {}).get("hash") != h:
            now = datetime.now(TZ_SITE).replace(microsecond=0)
            self.data[url] = {"hash": h, "date": now.date().isoformat(), "time": now.isoformat()}
        e = self.data[url]
        return e.get("time") or f'{e["date"]}T00:00:00+03:00'  # Google wants a full DateTime

    def save(self):
        json.dump(self.data, open(self.path, "w", encoding="utf-8"), indent=1, sort_keys=True)
        open(self.path, "a").write("\n")


LASTMOD = Lastmod()


def social(title, text, lang, url):
    """Open Graph / Twitter tags shared by every page."""
    return (f'<meta name="author" content="{esc(schema.P["name"])}">\n'
            f'<meta property="og:type" content="website">\n'
            f'<meta property="og:site_name" content="{esc(hub["brand"])}">\n'
            f'<meta property="og:title" content="{esc(title)}">\n'
            f'<meta property="og:description" content="{esc(text)}">\n'
            f'<meta property="og:locale" content="{OG_LOCALE[lang]}">\n'
            f'<meta property="og:url" content="{url}">\n'
            f'<meta property="og:image" content="{schema.OG}">\n'
            f'<meta property="og:image:width" content="1200">\n'
            f'<meta property="og:image:height" content="630">\n'
            f'<meta property="og:image:alt" content="{esc(hub["brand"])}">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            f'<meta name="twitter:title" content="{esc(title)}">\n'
            f'<meta name="twitter:description" content="{esc(text)}">\n'
            f'<meta name="twitter:image" content="{schema.OG}">\n')


ABOUT_LANGS = ("en", "tr")


def about_url(lang):
    return f'{SITE_URL}/{"" if lang == DEFAULT else lang + "/"}about/'


def about_page(lang):
    """The developer's profile page (ProfilePage + Person). English and Turkish only."""
    A = schema.facts["about"][lang]
    up = "../" if lang == DEFAULT else "../../"
    home = "../"
    name = schema.P["name"]
    url = about_url(lang)
    title = f'{name} — {A["title"]} | {hub["brand"]}'
    ld = schema.script(schema.profile_graph(lang, LANGS, url, f'{name} — {A["title"]}', A["lead"], A["lead"],
                                            A["created"], MODIFIED))
    alternates = "".join(f'<link rel="alternate" hreflang="{hl(l)}" href="{about_url(l)}">\n' for l in ABOUT_LANGS)
    alternates += f'<link rel="alternate" hreflang="x-default" href="{about_url(DEFAULT)}">\n'
    T = content["text"][lang]
    cards = "".join(
        f'<article class="card hub-card"><img src="{up}assets/apps/{app["key"]}/icon.png" width="64" height="64" alt="" loading="lazy">'
        f'<h3>{esc(app["name"])}</h3><p>{esc(T[app["key"]]["lead"])}</p>'
        f'<div class="hub-links"><a href="{app["url"]}/{"" if lang == DEFAULT else lang + "/"}" class="pill pill-sm">{app["url"].split("//")[1]}</a></div></article>'
        for app in APPS)
    sa = schema.P["sameAs"]
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="ltr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(A["body"])}">
{social(f'{name} — {A["title"]}', A["lead"], lang, url)}<link rel="canonical" href="{url}">
{alternates}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}styles.css">
<link rel="icon" type="image/svg+xml" href="{up}assets/favicon.svg">
{ld}</head>
<body>
<div class="sub-nav">
  <div class="sn-inner">
    <a href="{home}" class="sn-title">{esc(hub["brand"])}</a>
    <a href="{home}#apps" class="pill pill-sm">{esc(A["home"])}</a>
  </div>
</div>
<main id="top">
<section class="tile tile-light hero hub-hero" id="hero">
  <div class="hero-copy">
  <p class="tagline">{esc(A["title"])}</p>
  <h1>{esc(name)}</h1>
  <p class="lead">{esc(A["lead"])}</p>
  <p class="about-body">{esc(A["body"])}</p>
  <p class="hub-links about-links"><a href="{sa[0]}" class="pill pill-sm" rel="me">{esc(A["appstore"])}</a>
  <a href="{sa[1]}" class="pill pill-sm" rel="me">{esc(A["github"])}</a>
  <a href="{sa[2]}" class="pill pill-sm" rel="me">Instagram</a></p>
  </div>
</section>
<section class="tile tile-parchment" id="apps">
  <h2>{esc(A["apps"])}</h2>
  <div class="card-grid">{cards}</div>
</section>
</main>
<footer class="footer">
  <div class="footer-inner">
    <div class="footer-bottom">
      <p class="copyright">Copyright © <span id="year"></span> {esc(hub["brand"])}. {esc(T["ui"]["rights"])}</p>
    </div>
  </div>
</footer>
<script src="{up}script.js"></script>
</body>
</html>
"""


def sitemap(extra=()):
    hub_alt = "".join(f'<xhtml:link rel="alternate" hreflang="{hl(l)}" href="{SITE_URL}/{"" if l == DEFAULT else l + "/"}"/>'
                      for l in LANGS) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/"/>'
    ab_alt = "".join(f'<xhtml:link rel="alternate" hreflang="{hl(l)}" href="{about_url(l)}"/>' for l in ABOUT_LANGS) \
        + f'<xhtml:link rel="alternate" hreflang="x-default" href="{about_url(DEFAULT)}"/>'
    urls = [(f'{SITE_URL}/{"" if l == DEFAULT else l + "/"}', hub_alt) for l in LANGS]
    urls += [(about_url(l), ab_alt) for l in ABOUT_LANGS]
    urls += [(u, "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{x}"/>' for h, x in alts))
             for u, _, alts in extra]
    body = "".join(f"<url><loc>{u}</loc><lastmod>{LASTMOD.data[u]['date']}</lastmod>{alt}</url>\n" for u, alt in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + body + "</urlset>\n")


def lang_links(lang, label):
    """Plain links to every language home, under the language menu.

    The menu is a <select> that only script can follow, so without these links no page
    leads to the other languages: crawlers find links in <a href>, not in <option>.
    script.js remembers the choice on click, as the menu does.
    """
    items = "".join(
        f'<li><a href="{url_for(l, lang)}" lang="{l}" hreflang="{hl(l)}" data-lang="{l}"{" aria-current=" + chr(34) + "page" + chr(34) if l == lang else ""}>{esc(n)}</a></li>'
        for l, n in LANGS.items())
    return f'<nav class="lang-links" aria-label="{esc(label)}"><ul>{items}</ul></nav>'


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
        f'<link rel="alternate" hreflang="{hl(l)}" href="{SITE_URL}/{"" if l == DEFAULT else l + "/"}">\n'
        for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/">\n'
    canonical = f'{SITE_URL}/{"" if lang == DEFAULT else lang + "/"}'
    names = ", ".join(app["name"] for app in APPS)
    title = f"{brand} — {lead.rstrip('.。।۔')}"  # localized, so the 49 versions don't share one title
    description = f"{lead} {names}."
    ld = schema.script(schema.hub_graph(
        lang, LANGS, canonical, title, description, apps_word,
        [(app, T[app["key"]], site(app), f'{SITE_URL}/assets/apps/{app["key"]}/{screen(app, lang)}.webp')
         for app in APPS]))
    about = "about/" if lang in ("en", "tr") else f"{a}about/"

    hero_icons = "".join(
        f'<a href="#{app["key"]}" class="hub-app"><img src="{icon(app)}" width="88" height="88" alt="">'
        f'<span>{esc(app["name"])}</span></a>' for app in APPS)
    steps = "".join(
        f'<li class="chapter feature{" is-active" if i == 0 else ""}" data-step="{i}" id="{app["key"]}">'
        f'<div class="step-card"><span class="step-num" aria-hidden="true">{i + 1:02d}<i>/{N:02d}</i></span>'
        f'<img class="chapter-icon" src="{icon(app)}" width="56" height="56" alt="">'
        f'<h2>{esc(app["name"])}</h2><p class="chapter-lead">{esc(T[app["key"]]["lead"])}</p>'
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
        + (f'<a href="{app["ios"]}" class="text-link" aria-label="{esc(ui["ios_aria"])} — {esc(app["name"])}">App Store {arrow}</a>'
           if schema.facts["apps"][app["key"]]["live"] else "")  # no store link for an app that is not released
        + (f'<a href="{app["android"]}" class="text-link" aria-label="{esc(ui["android_aria"])} — {esc(app["name"])}">Google Play {arrow}</a>'
           if app["android"] else "")
        + '</div></article>'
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
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{social(brand, lead, lang, canonical)}<link rel="canonical" href="{canonical}">
{alternates}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{a}styles.css">
<link rel="icon" type="image/svg+xml" href="{a}assets/favicon.svg">
{'<script src="lang.js"></script>' if lang == DEFAULT else ""}
{ld}</head>
<body>
<div class="scroll-progress" aria-hidden="true"><span id="scrollBar"></span></div>

<nav class="global-nav" aria-label="{esc(ui["nav_label"])}">
  <div class="gn-inner">
    <a href="#top" class="gn-brand">{esc(brand)}</a>
    {"".join(f'<a href="#{app["key"]}">{esc(app["name"])}</a>' for app in APPS)}{f'<a href="blog/" class="gn-blog">{esc(blog.ui(lang)["blog"])}</a>' if lang in BLOG_LANGS else ""}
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
      <p class="copyright">Copyright © <span id="year"></span> {esc(brand)}. {esc(ui["rights"])} · <a href="{about}" rel="author">{esc(schema.P["name"])}</a>{f' · <a href="blog/">{esc(blog.ui(lang)["blog"])}</a>' if lang in BLOG_LANGS else ""}</p>
      <label class="lang-select"><span class="sr-only">{esc(ui["language"])}</span>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.5" d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Zm0 0c2.5 2.4 3.8 5.4 3.8 9s-1.3 6.6-3.8 9m0-18C9.5 5.4 8.2 8.4 8.2 12s1.3 6.6 3.8 9M3.5 9h17M3.5 15h17"/></svg>
        <select id="langSelect" aria-label="{esc(ui["language"])}">{langs_opts}</select>
      </label>
    </div>
    {lang_links(lang, ui["language"])}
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
        text = page(lang)
        LASTMOD.stamp(f'{SITE_URL}/{"" if lang == DEFAULT else lang + "/"}', text)
        open(out, "w", encoding="utf-8").write(text)
    for lang in ABOUT_LANGS:
        out = "about/index.html" if lang == DEFAULT else f"{lang}/about/index.html"
        os.makedirs(os.path.dirname(out), exist_ok=True)
        text = about_page(lang)
        when = LASTMOD.stamp(about_url(lang), text)
        open(out, "w", encoding="utf-8").write(text.replace(MODIFIED, when))
    posts = blog.build({
        "brand": hub["brand"], "name": hub["brand"], "owner": hub["brand"], "site_url": SITE_URL,
        "default": DEFAULT, "langs": LANGS, "rtl": RTL, "favicon": "assets/favicon.svg",
        "og_image": "assets/og.png", "hreflang": hl, "og_locale": OG_LOCALE,
        "org_id": schema.ORG_ID, "site_id": schema.SITE_ID,
        "graph_for": lambda lang: [schema.organization(lang), schema.website(LANGS, lang), schema.person()],
        "og_width": schema.OG_W, "og_height": schema.OG_H,
        "timezone": "+03:00",  # Europe/Istanbul; a post records a date, stamped at midnight
        "cta": {l: hub["text"][l][0] for l in LANGS}, "cta_anchor": "apps",
        "nav_label": {l: content["text"][l]["ui"]["nav_label"] for l in LANGS},
        "labels": {l: {"language": content["text"][l]["ui"]["language"], "rights": content["text"][l]["ui"]["rights"]} for l in LANGS},
    }, LANGS, sitemap_files=False)
    for u, _, _ in posts:  # blog pages get their lastmod the same way as every other page
        LASTMOD.stamp(u, open(u[len(SITE_URL) + 1:] + "index.html", encoding="utf-8").read())
    open("sitemap.xml", "w", encoding="utf-8").write(sitemap(posts))
    LASTMOD.save()
    open("robots.txt", "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    built = list(LANGS)
    for src, dst in (("partials/lang.js", "lang.js"), ("partials/middleware.js", "middleware.js")):
        js = open(src, encoding="utf-8").read()
        js = js.replace("__LANGS__", json.dumps(built)).replace("__COUNTRY__", json.dumps(COUNTRY, separators=(",", ":")))
        js = js.replace("__TZ__", json.dumps(TZ, separators=(",", ":")))
        open(dst, "w", encoding="utf-8").write(js)
    print(f"built {len(built)} languages")


if __name__ == "__main__":
    main()
