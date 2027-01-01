#!/usr/bin/env python3
"""Checks schema.json against the live App Store (public iTunes lookup API), so the JSON-LD never
claims something the store no longer says. Fails when a fact drifted; prints what to change.

  python3 tests/appstore_check.py

Checked per app: released or not, storefront titles (TR/US/DE/GB), free download, primary genre,
minimum iOS version, release date, age rating. The about text must name exactly the released apps. Ratings are printed for information only: Google does
not allow App Store ratings to be marked up on this site, so they never go into the JSON-LD.
"""
import json, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORES = ("tr", "us", "de", "gb")
GENRE = {"HealthApplication": "Health & Fitness", "LifestyleApplication": "Lifestyle",
         "MultimediaApplication": "Photo & Video", "FinanceApplication": "Finance",
         "ReferenceApplication": "Reference", "UtilitiesApplication": "Utilities"}


def lookup(app_id, country):
    url = f"https://itunes.apple.com/lookup?id={app_id}&country={country}"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
        res = json.load(r)["results"]
    return res[0] if res else None


def main():
    facts = json.load(open(os.path.join(ROOT, "schema.json"), encoding="utf-8"))
    problems = []
    for key, f in facts["apps"].items():
        got = {c: lookup(f["store_id"], c) for c in STORES}
        live = any(got.values())
        if live != f["live"]:
            problems.append(f'{key}: live is {f["live"]} in schema.json, App Store says {live}')
        if not live:
            print(f"{key}: not on the App Store (id {f['store_id']})")
            continue
        names = []
        for c in STORES:
            if got[c] and got[c]["trackName"] not in names:
                names.append(got[c]["trackName"])
        r = next(v for v in got.values() if v)
        checks = {
            "store_name": (f["store_name"], names),
            "free": (True, all(v["price"] == 0 for v in got.values() if v)),
            "genre": (GENRE.get(f["category"]), r["primaryGenreName"]),
            "os": (f["os"], f'iOS {r["minimumOsVersion"]} or later'),
            "released": (f["released"], r["releaseDate"][:10]),
            "content_rating": (f["content_rating"], r["contentAdvisoryRating"]),
        }
        for what, (want, have) in checks.items():
            if want != have:
                problems.append(f"{key}: {what} is {want!r} in schema.json, App Store says {have!r}")
        ratings = {c: (v["averageUserRating"], v["userRatingCount"]) for c, v in got.items() if v and v["userRatingCount"]}
        print(f"{key}: v{r['version']}, ratings (info only, not marked up): {ratings or 'none'}")
    # The about text names the apps that are in the stores: all of them, and no app that is not released.
    names = {a["key"]: a["name"] for a in json.load(open(os.path.join(ROOT, "content.json"), encoding="utf-8"))["apps"]}
    for lang, a in facts["about"].items():
        for key, f in facts["apps"].items():
            if (names[key] in a["body"]) != f["live"]:
                problems.append(f'about ({lang}): {names[key]} is {"missing from" if f["live"] else "named in"} the text, but live is {f["live"]}')
    for p in problems:
        print("DRIFT", p)
    print("OK" if not problems else f"{len(problems)} fact(s) out of date: update schema.json, then python3 build.py")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
