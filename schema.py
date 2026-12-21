"""JSON-LD for dortkol.app, rendered into each page by build.py (the only place it is made).

Follows the entity-graph rules of github.com/ookyet/web3-identity-seo:
  - one Person is the primary entity; the Organization is a thin brand shell
    (name, url, description, logo, founder) and carries no sameAs or identifiers
    (tests/seo_check.py warns: those anchors belong on the Person)
  - one page entity per URL: CollectionPage on the hub pages, ProfilePage on /about/
  - ProfilePage.mainEntity is a typed, named node, not a bare @id
  - no FAQPage / HowTo (retired), no SearchAction (the site has no search page)
  - nothing that is not true or not on the page: no ratings, reviews, ENS or credentials
"""
import json, struct

hub = json.load(open("hub.json", encoding="utf-8"))
facts = json.load(open("schema.json", encoding="utf-8"))
APP_NAMES = ", ".join(a["name"] for a in json.load(open("content.json", encoding="utf-8"))["apps"])
SITE = hub["site_url"].rstrip("/")
BRAND = hub["brand"]
P = facts["person"]

ORG_ID = f"{SITE}/#organization"
SITE_ID = f"{SITE}/#website"
PERSON_ID = f"{SITE}/#person"
ABOUT_URL = f"{SITE}/about/"
LOGO = f"{SITE}/assets/logo.png"
OG = f"{SITE}/assets/og.png"


def _png_size(path):
    """Pixel size of a PNG, read from the IHDR, so the logo and share image stay honest."""
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        raise ValueError(f"{path} is not a PNG")
    return struct.unpack(">II", head[16:24])


LOGO_W, LOGO_H = _png_size("assets/logo.png")
OG_W, OG_H = _png_size("assets/og.png")


def brand_description(lang=None):
    """The homepage sentence for this language: the hub line plus the real app names."""
    text = hub["text"].get(lang) or hub["text"]["en"]
    return f"{text[1]} {APP_NAMES}."


def person_ref():
    return {"@type": "Person", "@id": PERSON_ID, "name": P["name"], "url": ABOUT_URL}


def person(description=None):
    node = {
        "@type": "Person", "@id": PERSON_ID, "name": P["name"], "alternateName": P["alternateName"],
        "url": ABOUT_URL, "jobTitle": P["jobTitle"], "worksFor": {"@id": ORG_ID},
        "knowsAbout": P["knowsAbout"], "sameAs": P["sameAs"],
    }
    if description:  # the byline shown on the profile page
        node["description"] = description
    return node


def organization(lang="en"):
    return {
        "@type": "Organization", "@id": ORG_ID, "name": BRAND, "alternateName": "Dortkol Apps",
        "url": f"{SITE}/", "description": brand_description(lang),
        "logo": {"@type": "ImageObject", "url": LOGO, "width": LOGO_W, "height": LOGO_H},
        "founder": person_ref(),
    }


def website(langs, lang="en"):
    return {
        "@type": "WebSite", "@id": SITE_ID, "name": BRAND, "alternateName": "Dortkol Apps",
        "url": f"{SITE}/", "description": brand_description(lang), "inLanguage": list(langs),
        "publisher": {"@type": "Organization", "@id": ORG_ID, "name": BRAND},
    }


def app_node(app, lang, text, site_url, shot_url):
    f = facts["apps"][app["key"]]
    node = {
        "@type": "MobileApplication", "@id": f"{SITE}/#app-{app['key']}", "name": app["name"],
        "description": f'{text["lead"]} {text["about"]}', "url": site_url,
        "image": f'{SITE}/assets/apps/{app["key"]}/icon.png', "screenshot": shot_url,
        "applicationCategory": f["category"], "operatingSystem": f["os"],
        "author": person_ref(),
        "publisher": {"@type": "Organization", "@id": ORG_ID, "name": BRAND},
    }
    if f["store_name"]:  # the App Store titles of the app (they differ by storefront)
        node["alternateName"] = f["store_name"]
    if f["live"]:
        # Free download in every storefront. Rich Results Test flags a missing priceCurrency even at
        # price 0, so the currency of the developer's home storefront (TR) is given.
        node.update({
            "installUrl": app["ios"], "downloadUrl": app["ios"], "sameAs": [app["ios"]],
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "TRY", "url": app["ios"]},
        })
    if f["released"]:
        node["datePublished"] = f["released"]
    if f["content_rating"]:
        node["contentRating"] = f["content_rating"]
    return node


def hub_graph(lang, langs, canonical, title, description, apps_word, apps):
    """apps: list of (app, text, site_url, shot_url) in page order."""
    # Each language home is the root of that language (the about pages treat it the same way),
    # so the trail is a single crumb rather than a made-up parent.
    page = {
        "@type": "CollectionPage", "@id": f"{canonical}#webpage", "url": canonical, "name": title,
        "description": description, "inLanguage": lang, "isPartOf": {"@id": SITE_ID},
        "about": {"@id": ORG_ID}, "publisher": {"@type": "Organization", "@id": ORG_ID, "name": BRAND},
        "primaryImageOfPage": {"@type": "ImageObject", "url": OG, "width": OG_W, "height": OG_H},
        "breadcrumb": {"@type": "BreadcrumbList", "@id": f"{canonical}#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": BRAND, "item": canonical}]},
        "mainEntity": {"@type": "ItemList", "@id": f"{canonical}#apps", "name": f"{BRAND} — {apps_word}"},
    }
    item_list = {
        "@type": "ItemList", "@id": f"{canonical}#apps", "name": f"{BRAND} — {apps_word}",
        "numberOfItems": len(apps), "itemListOrder": "https://schema.org/ItemListUnordered",
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": app_node(a, lang, t, u, s)}
                            for i, (a, t, u, s) in enumerate(apps)],
    }
    return [organization(lang), website(langs, lang), page, item_list, person()]


def profile_graph(lang, langs, url, title, description, byline, created, modified):
    page = {
        "@type": "ProfilePage", "@id": f"{url}#webpage", "url": url, "name": title,
        "description": description, "inLanguage": lang, "isPartOf": {"@id": SITE_ID},
        "dateCreated": created, "dateModified": modified,
        "publisher": {"@type": "Organization", "@id": ORG_ID, "name": BRAND},
        "primaryImageOfPage": {"@type": "ImageObject", "url": OG, "width": OG_W, "height": OG_H},
        "mainEntity": person_ref(),
        "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": BRAND,
             "item": f"{SITE}/" if lang == "en" else f"{SITE}/{lang}/"},
            {"@type": "ListItem", "position": 2, "name": title, "item": url}]},
    }
    return [organization(lang), website(langs, lang), page, person(byline)]


def script(graph):
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    return '<script type="application/ld+json">\n' + data.replace("</", "<\\/") + "\n</script>\n"
