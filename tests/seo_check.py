#!/usr/bin/env python3
"""SEO + structured-data checks for dortkol.app (stdlib only).

  python3 tests/seo_check.py                 # checks the built files in this repo (CI)
  python3 tests/seo_check.py --live          # checks https://dortkol.app as deployed
  python3 tests/seo_check.py --live --external   # also requests every App Store / outbound URL
  python3 tests/seo_check.py --json out.json     # writes the findings as JSON

Findings are ERROR (fails the run), WARN or INFO. Rules come from Google's structured-data
documentation (required properties, feature support) and github.com/ookyet/web3-identity-seo.
"""
import argparse, html, json, os, re, sys, urllib.request
from datetime import date, datetime, timedelta, timezone

SITE = "https://dortkol.app"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RETIRED = {"FAQPage": "FAQ rich results removed (May 2026)", "HowTo": "HowTo rich results retired (Sep 2023)",
           "SearchAction": "sitelinks search box retired (Nov 2024)"}
NO_RICH_RESULT = {"CollectionPage", "WebPage", "ItemList", "Person"}
SIGNAL_ONLY = {"Organization": "feeds the logo / knowledge panel, no rich-result card",
               "WebSite": "feeds the site name shown in results, no rich-result card"}
# hreflang: ISO 639-1 language, optional ISO 15924 script, optional ISO 3166-1 region
HREFLANG = re.compile(r"^(x-default|[a-z]{2}(-[A-Z][a-z]{3})?(-[A-Z]{2})?)$")
OG_LOCALE = re.compile(r"^[a-z]{2,3}_[A-Z]{2}$")
DATETIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?(\.\d+)?(Z|[+-]\d{2}:\d{2})$")

findings = []


def add(level, page, code, msg):
    findings.append({"level": level, "page": page, "code": code, "message": msg})


class Fetcher:
    def __init__(self, live, external):
        self.live, self.external, self.cache = live, external, {}

    def get(self, url):
        if url in self.cache:
            return self.cache[url]
        if self.live or not url.startswith(SITE):
            if not self.live and not self.external:
                return None, ""
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (seo_check)"})
                r = urllib.request.urlopen(req, timeout=30)
                res = (r.status, r.read().decode("utf-8", "replace") if "text" in r.headers.get("Content-Type", "")
                       or "xml" in r.headers.get("Content-Type", "") else "")
            except urllib.error.HTTPError as e:
                res = (e.code, "")
            except Exception as e:  # network error
                res = (str(e), "")
        else:
            path = url[len(SITE):].split("#")[0] or "/"
            f = os.path.join(ROOT, path.lstrip("/"))
            if path.endswith("/"):
                f = os.path.join(f, "index.html")
            if os.path.isfile(f):
                txt = open(f, encoding="utf-8").read() if f.endswith((".html", ".xml", ".txt")) else ""
                res = (200, txt)
            else:
                res = (404, "")
        self.cache[url] = res
        return res


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def types_of(n):
    t = n.get("@type")
    return t if isinstance(t, list) else [t] if t else []


def visible_text(h):
    body = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", h.split("<body", 1)[-1])
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)))


def check_jsonld(url, h, F, facts):
    blocks = re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', h, re.S)
    if len(blocks) != 1:
        add("ERROR", url, "ld-count", f"{len(blocks)} JSON-LD blocks (expected exactly 1, server-rendered)")
        if not blocks:
            return None
    try:
        data = json.loads(blocks[0])
    except json.JSONDecodeError as e:
        add("ERROR", url, "ld-parse", f"JSON-LD does not parse: {e}")
        return None
    if data.get("@context") not in ("https://schema.org", "https://schema.org/"):
        add("ERROR", url, "ld-context", f'@context is {data.get("@context")!r}')
    graph = data.get("@graph", [data])
    nodes = list(walk(graph))

    # @id definitions and references
    defined = {}
    for n in nodes:
        if "@id" in n and len(set(n) - {"@id", "@type", "name"}) > 0:
            for t in types_of(n):
                prev = defined.setdefault(n["@id"], t)
                if prev != t:
                    add("ERROR", url, "id-type-clash", f'{n["@id"]} defined as {prev} and {t}')
    for n in nodes:
        if "@id" in n and set(n) <= {"@id", "@type", "name"} and n["@id"] not in defined:
            add("ERROR", url, "id-dangling", f'reference to {n["@id"]} has no node with that @id on the page')
        if "@id" in n and not str(n["@id"]).startswith(SITE):
            add("WARN", url, "id-foreign", f'@id {n["@id"]} is not on {SITE}')

    all_types = {t for n in nodes for t in types_of(n)}
    for t, why in RETIRED.items():
        if t in all_types:
            add("ERROR", url, "retired-type", f"{t} present: {why}")
    for n in nodes:
        if "potentialAction" in n:
            add("ERROR", url, "retired-type", "potentialAction present (no search page; SearchAction retired)")
        for k in ("aggregateRating", "review"):
            if k in n:
                add("ERROR", url, "fabricated-rating",
                    f"{k} on {types_of(n)}: ratings/reviews must be first-party and visible on the page; "
                    "App Store ratings may not be aggregated")

    top = {}
    for n in graph:
        for t in types_of(n):
            top.setdefault(t, []).append(n)

    # one page entity
    pages = [n for t in ("WebPage", "CollectionPage", "ProfilePage", "AboutPage") for n in top.get(t, [])]
    if len(pages) != 1:
        add("ERROR", url, "page-entity", f"{len(pages)} page entities (expected exactly 1)")
    page = pages[0] if pages else {}
    canon = re.findall(r'<link rel="canonical" href="([^"]+)"', h)
    if page and canon and page.get("url") != canon[0]:
        add("ERROR", url, "page-url", f'page entity url {page.get("url")} != canonical {canon[0]}')
    lang = re.search(r'<html lang="([^"]+)"', h).group(1)
    if page and page.get("inLanguage") != lang:
        add("ERROR", url, "page-lang", f'inLanguage {page.get("inLanguage")} != <html lang> {lang}')
    me = page.get("mainEntity")
    if page and (not isinstance(me, dict) or "@type" not in me or "name" not in me):
        add("ERROR", url, "mainentity-typed", "mainEntity must be a typed, named node (bare @id trips Search Console)")

    # Organization (logo / organization features)
    for o in top.get("Organization", []):
        for k in ("name", "url", "logo"):
            if k not in o:
                add("ERROR", url, "org-required", f"Organization missing {k}")
        logo = o.get("logo", {})
        lurl = logo.get("url") if isinstance(logo, dict) else logo
        if lurl:
            st, _ = F.get(lurl)
            if st not in (200, None):
                add("ERROR", url, "org-logo", f"logo {lurl} returns {st}")
            if isinstance(logo, dict) and min(logo.get("width", 0), logo.get("height", 0)) < 112:
                add("ERROR", url, "org-logo-size", "logo must be at least 112x112")
        for k in ("sameAs", "identifier"):
            if k in o:
                add("WARN", url, "org-thin", f"Organization carries {k}; identity anchors belong on the Person")
    # WebSite (site names)
    for w in top.get("WebSite", []):
        if w.get("url") != SITE + "/":
            add("ERROR", url, "website-url", f'WebSite.url must be the homepage, is {w.get("url")}')
        if "name" not in w:
            add("ERROR", url, "website-required", "WebSite missing name")
    # ItemList
    for il in top.get("ItemList", []):
        els = il.get("itemListElement", [])
        if il.get("numberOfItems") not in (None, len(els)):
            add("ERROR", url, "itemlist-count", f'numberOfItems {il.get("numberOfItems")} != {len(els)} elements')
        if [e.get("position") for e in els] != list(range(1, len(els) + 1)):
            add("ERROR", url, "itemlist-position", "positions are not 1..n")
    # Software applications
    text = visible_text(h)
    for n in nodes:
        ts = set(types_of(n))
        if ts & {"SoftwareApplication", "MobileApplication", "WebApplication"} and len(n) > 3:
            name = n.get("name", "?")
            if "name" not in n:
                add("ERROR", url, "app-required", "application missing name")
            if name not in text:
                add("ERROR", url, "app-visible", f"{name} is marked up but not visible on the page")
            off = n.get("offers")
            if not off:
                add("INFO", url, "app-no-offer", f"{name}: no offers (app not on the App Store)")
            elif "price" not in off:
                add("ERROR", url, "app-price", f"{name}: offers.price is required")
            elif "priceCurrency" not in off:
                add("ERROR", url, "app-currency",
                    f"{name}: offers.priceCurrency missing (Rich Results Test flags it, even at price 0)")
            for k in ("applicationCategory", "operatingSystem"):
                if k not in n:
                    add("WARN", url, "app-recommended", f"{name}: recommended property {k} missing")
            if "aggregateRating" not in n and "review" not in n:
                add("INFO", url, "app-not-eligible",
                    f"{name}: not eligible for the software-app rich result (needs first-party aggregateRating "
                    "or review visible on the page). Left out on purpose.")
            key = str(n.get("@id", "")).rsplit("-", 1)[-1]
            fact = facts["apps"].get(key)
            if fact and not fact["live"] and (n.get("installUrl") or n.get("offers")):
                add("ERROR", url, "app-not-live", f"{name} is not on the App Store but carries install/offer data")
            for k in ("installUrl", "downloadUrl", "image", "screenshot"):
                if n.get(k):
                    st, _ = F.get(n[k])
                    if st not in (200, None):
                        add("ERROR", url, "app-url", f"{name}.{k} {n[k]} returns {st}")
    # ProfilePage
    for p in top.get("ProfilePage", []):
        me = p.get("mainEntity", {})
        person = next((n for n in top.get("Person", []) if n.get("@id") == me.get("@id")), me)
        if person.get("name") not in text:
            add("ERROR", url, "profile-visible", "ProfilePage person name not visible on the page")
        for k in ("dateCreated", "dateModified"):
            if k not in p:
                add("WARN", url, "profile-recommended", f"ProfilePage recommended property {k} missing")
            elif not DATETIME.match(str(p[k])):
                add("ERROR", url, "profile-datetime",
                    f"ProfilePage.{k} {p[k]!r} must be an ISO 8601 date-time with time zone (Rich Results Test)")
        for k in ("description", "image", "sameAs"):
            if k not in person:
                add("INFO" if k == "image" else "WARN", url, "profile-person",
                    f"Person recommended property {k} missing" + (" (no real photo available; not invented)" if k == "image" else ""))
    # BreadcrumbList
    for b in (n for n in nodes if "BreadcrumbList" in types_of(n)):
        els = b.get("itemListElement", [])
        if len(els) < 2:
            add("ERROR", url, "breadcrumb-short", "BreadcrumbList needs at least two items")
        for i, e in enumerate(els):
            if e.get("position") != i + 1 or "name" not in e or (i < len(els) - 1 and "item" not in e):
                add("ERROR", url, "breadcrumb", f"breadcrumb item {i + 1} missing position/name/item")
            if "item" in e:
                st, _ = F.get(e["item"])
                if st not in (200, None):
                    add("ERROR", url, "breadcrumb-url", f'breadcrumb URL {e["item"]} returns {st}')
    for t in sorted(all_types & NO_RICH_RESULT):
        add("INFO", url, "no-rich-result", f"{t}: semantic only, no Google rich result of its own"
            + (" (Google's carousel supports only Course, Movie, Recipe, Restaurant)" if t == "ItemList" else ""))
    for t in sorted(all_types & set(SIGNAL_ONLY)):
        add("INFO", url, "google-signal", f"{t}: {SIGNAL_ONLY[t]}")
    return data


# vercel.json, compiled by @vercel/routing-utils: /index.html -> / and
# /:path+/index.html -> /:path+/ (308). Destinations are not sources, so a second hop does not match.
INDEX_HTML_ROOT = re.compile(r"^/index\.html$")
INDEX_HTML_NESTED = re.compile(r"^(?:/((?:[^/]+?)(?:/(?:[^/]+?))*))/index\.html$")
CRAWLERS = ("Googlebot", "Bingbot", "Applebot", "DuckDuckBot", "YandexBot", "Baiduspider",
            "Slurp", "facebookexternalhit", "Twitterbot", "LinkedInBot")


def index_html_redirect(path):
    if INDEX_HTML_ROOT.match(path):
        return "/"
    m = INDEX_HTML_NESTED.match(path)
    return f"/{m.group(1)}/" if m else None


def check_index_html_policy():
    """index.html must not be a crawlable URL: no links to it, and vercel.json 308s it to the directory."""
    cfg_path = os.path.join(ROOT, "vercel.json")
    try:
        cfg = json.load(open(cfg_path, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        add("ERROR", "vercel.json", "index-html-redirect", f"vercel.json is missing or invalid: {e}")
        cfg = {}
    rules = [(r.get("source"), r.get("destination"), r.get("permanent")) for r in cfg.get("redirects") or []]
    for rule in (("/index.html", "/", True), ("/:path+/index.html", "/:path+/", True)):
        if rule not in rules:
            add("ERROR", "vercel.json", "index-html-redirect", f"missing permanent redirect {rule[0]} -> {rule[1]}")
    if cfg.get("cleanUrls") is True:
        add("ERROR", "vercel.json", "index-html-redirect",
            "cleanUrls sends /path/index.html to /path (no trailing slash), not the canonical directory URL")
    if cfg.get("trailingSlash") is False:
        add("ERROR", "vercel.json", "index-html-redirect",
            "trailingSlash false 308s the directory destination on to the slash-less URL")
    if cfg.get("trailingSlash") is not True:
        add("ERROR", "vercel.json", "trailing-slash",
            "trailingSlash true is required so /about 308s to the canonical /about/")
    cases = {
        "/index.html": "/",
        "/tr/index.html": "/tr/",
        "/tr/blog/index.html": "/tr/blog/",
        "/blog/four-apps-dortkol-apps/index.html": "/blog/four-apps-dortkol-apps/",
        "/zh-Hans/index.html": "/zh-Hans/",
        "/": None,
        "/tr/": None,
        "/blog/": None,
    }
    for src, want in cases.items():
        got = index_html_redirect(src)
        if got != want:
            add("ERROR", "vercel.json", "index-html-redirect", f"{src} redirects to {got}, want {want}")
        elif got is not None and index_html_redirect(got) is not None:
            add("ERROR", "vercel.json", "index-html-redirect", f"{src} -> {got} redirects again (loop)")

    for rel in ("middleware.js", "partials/middleware.js", "lang.js", "partials/lang.js"):
        text = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        low = text.lower()
        for name in CRAWLERS:
            if name.lower() not in low:
                add("ERROR", rel, "crawler-bypass", f"does not bypass {name}")
        if re.search(r"""["'][^"']*index\.html""", text):
            add("ERROR", rel, "index-html-link", "still navigates to index.html")
        gate = max(low.find("user-agent"), low.find("useragent"))
        hop = text.find("Response.redirect" if rel.endswith("middleware.js") else "location.replace")
        if gate == -1 or hop == -1 or gate > hop:
            add("ERROR", rel, "crawler-bypass", "user-agent check must run before the redirect")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--external", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    F = Fetcher(a.live, a.external)
    facts = json.load(open(os.path.join(ROOT, "schema.json"), encoding="utf-8"))

    st, sm = F.get(SITE + "/sitemap.xml")
    if st != 200:
        add("ERROR", "/sitemap.xml", "sitemap", f"sitemap returns {st}")
        sm = ""
    st, rb = F.get(SITE + "/robots.txt")
    if st != 200 or f"Sitemap: {SITE}/sitemap.xml" not in rb:
        add("ERROR", "/robots.txt", "robots", "robots.txt missing or does not point to the sitemap")
    if re.search(r"(?mi)^disallow:\s*/\s*$", rb or ""):
        add("ERROR", "/robots.txt", "robots", "robots.txt blocks the whole site")

    entries = {}
    for blk in re.findall(r"<url>(.*?)</url>", sm, re.S):
        loc = re.search(r"<loc>([^<]+)</loc>", blk).group(1)
        lm = re.search(r"<lastmod>([^<]+)</lastmod>", blk)
        entries[loc] = {"alts": dict(re.findall(r'hreflang="([^"]+)" href="([^"]+)"', blk)),
                        "lastmod": lm.group(1) if lm else None}
        if "index.html" in loc or any("index.html" in href for href in entries[loc]["alts"].values()):
            add("ERROR", loc, "index-html-link", "sitemap URL contains index.html")
        # "Future" = later than today anywhere on Earth (UTC+14): build dates are Istanbul dates.
        if lm and lm.group(1) > (datetime.now(timezone.utc) + timedelta(hours=14)).date().isoformat():
            add("ERROR", loc, "sitemap-lastmod", f"lastmod {lm.group(1)} is in the future")
    if not a.live:  # lastmod must come from lastmod.json (changes only when the page changes)
        man = os.path.join(ROOT, "lastmod.json")
        known = json.load(open(man, encoding="utf-8")) if os.path.exists(man) else {}
        for loc, e in entries.items():
            if known.get(loc, {}).get("date") != e["lastmod"]:
                add("ERROR", loc, "sitemap-lastmod", "sitemap lastmod does not match lastmod.json; run build.py")

    if not a.live:  # every built page must be in the sitemap
        for d, _, files in os.walk(ROOT):
            if "index.html" in files and "/." not in d and "node_modules" not in d:
                rel = os.path.relpath(d, ROOT)
                u = SITE + "/" + ("" if rel == "." else rel + "/")
                if u not in entries:
                    add("ERROR", u, "sitemap-missing", "built page is not in sitemap.xml")
        check_index_html_policy()

    pages, titles = {}, {}
    for loc, e in entries.items():
        st, h = F.get(loc)
        if st != 200:
            add("ERROR", loc, "status", f"sitemap URL returns {st}")
            continue
        pages[loc] = h
        if "index.html" in h:
            add("ERROR", loc, "index-html-link", "page links to index.html")
        canon = re.findall(r'<link rel="canonical" href="([^"]+)"', h)
        if canon != [loc]:
            add("ERROR", loc, "canonical", f"canonical {canon} should be exactly [{loc}]")
        if re.search(r'<meta name="robots" content="[^"]*noindex', h):
            add("ERROR", loc, "noindex", "page in sitemap is noindex")
        alts = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', h))
        for code in alts:
            if not HREFLANG.match(code):
                add("ERROR", loc, "hreflang-code", f'hreflang "{code}" is not ISO 639-1 (+script/region); Google ignores it')
        if loc not in alts.values():
            add("ERROR", loc, "hreflang-self", "page does not list itself in hreflang")
        if "x-default" not in alts:
            add("WARN", loc, "hreflang-xdefault", "no x-default")
        if alts != e["alts"]:
            add("ERROR", loc, "hreflang-sitemap", "hreflang in <head> differs from the sitemap alternates")
        e["page_alts"] = alts
        title = html.unescape(re.search(r"<title>(.*?)</title>", h, re.S).group(1))
        titles.setdefault(title, []).append(loc)
        desc = re.search(r'<meta name="description" content="([^"]*)"', h)
        if not desc or not desc.group(1).strip():
            add("ERROR", loc, "meta-description", "missing meta description")
        ogl = re.search(r'og:locale" content="([^"]+)"', h)
        if ogl and not OG_LOCALE.match(ogl.group(1)):
            add("WARN", loc, "og-locale", "og:locale is not language_TERRITORY (e.g. tr_TR)")
        check_jsonld(loc, h, F, facts)
        # visible App Store links must work / must not point at unreleased apps
        for app_key, fact in facts["apps"].items():
            if not fact["live"] and fact.get("store_id") and f'id{fact["store_id"]}' in h:
                add("ERROR", loc, "dead-store-link", f"page links the App Store for {app_key}, which is not released")

    # hreflang reciprocity
    for loc, e in entries.items():
        for code, target in e.get("page_alts", {}).items():
            if code == "x-default" or target == loc:
                continue
            back = entries.get(target, {}).get("page_alts")
            if back is not None and loc not in back.values():
                add("ERROR", loc, "hreflang-return", f"{target} ({code}) does not link back")
    for t, locs in titles.items():
        if len(locs) > 1:
            add("WARN", locs[0], "title-duplicate", f"{len(locs)} language versions share the title {t!r}")

    order = {"ERROR": 0, "WARN": 1, "INFO": 2}
    findings.sort(key=lambda f: (order[f["level"]], f["code"], f["page"]))
    counts = {k: sum(f["level"] == k for f in findings) for k in order}
    seen = set()
    for f in findings:  # print each code+message once, with a page count
        key = (f["level"], f["code"], re.sub(r"https://\S+", "", f["message"]))
        if key in seen:
            continue
        seen.add(key)
        n = sum(1 for g in findings if (g["level"], g["code"], re.sub(r"https://\S+", "", g["message"])) == key)
        print(f'{f["level"]:5} {f["code"]:20} {f["message"]}  [{n} page(s), e.g. {f["page"]}]')
    print(f"\n{len(pages)} pages checked: {counts['ERROR']} errors, {counts['WARN']} warnings, {counts['INFO']} notes")
    if a.json:
        json.dump({"counts": counts, "findings": findings}, open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if counts["ERROR"] else 0)


if __name__ == "__main__":
    main()
